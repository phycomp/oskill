#!/usr/bin/env python3
"""Block assembler (design §7.3).

Reads blocks/<name>.layout.json, verifies every referenced module GLB against
its manifest sha256, imports all modules into one Blender scene, places them by
cell / level / rotation, then exports one block GLB + .blend + two preview PNGs
(top + aerial) + a modular-block/1 manifest.

No network, no external 3D API, no live-scene edits. Imported objects stay
separate (not flattened) and keep their module provenance in custom properties.

Usage:
  blender -b --factory-startup --python-exit-code 1 \
    --python scripts/assemble_block.py -- \
    --layout blocks/block_residential_4x4.layout.json \
    --modules dist --out dist

Env: MODEL_ENGINE, MODEL_SAMPLES, MODEL_RES, ASSET_STRICT=1.
"""

import argparse
import datetime
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import geometry, manifest, stage  # noqa: E402

LAYOUT_REQUIRED = ("name", "grid_m", "instances")
INSTANCE_REQUIRED = ("module_id", "cell", "level", "rotation_z_deg")
PREVIEW_VIEWS = ("top", "aerial")
GENERATED = "generated_at"


def parse_args():
    tail = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", required=True)
    ap.add_argument(
        "--modules", required=True, help="root containing modules/<scope>/<id>/"
    )
    ap.add_argument("--out", required=True, help="root for blocks/<name>/ output")
    return ap.parse_args(tail)


def guard_output(outdir):
    """Refuse paths under house-design/ or containing house-mcp.blend."""
    norm = os.path.normpath(os.path.abspath(outdir))
    low = norm.replace("\\", "/").lower()
    if "house-design/output" in low or "house-mcp.blend" in low:
        raise SystemExit(f"REFUSED output path (live scene guard): {norm}")
    return norm


def load_layout(path):
    data = manifest.read_json(path)
    missing = [k for k in LAYOUT_REQUIRED if k not in data]
    if missing:
        raise SystemExit("layout missing keys: %s" % ",".join(missing))
    grid = float(data["grid_m"])
    if grid <= 0:
        raise SystemExit("layout grid_m must be > 0")
    level_h = float(data.get("floor_height_m", 2.8))
    if level_h <= 0:
        raise SystemExit("layout floor_height_m must be > 0")
    instances = data["instances"]
    if not isinstance(instances, list) or not instances:
        raise SystemExit("layout instances must be a non-empty list")
    for i, inst in enumerate(instances):
        miss = [k for k in INSTANCE_REQUIRED if k not in inst]
        if miss:
            raise SystemExit("instance %d missing keys: %s" % (i, ",".join(miss)))
        cell = inst["cell"]
        if (
            not isinstance(cell, (list, tuple))
            or len(cell) != 2
            or any(not isinstance(v, int) or isinstance(v, bool) for v in cell)
        ):
            raise SystemExit("instance %d cell must be [int, int]" % i)
        if (
            isinstance(inst["level"], bool)
            or not isinstance(inst["level"], int)
            or inst["level"] < 0
        ):
            raise SystemExit("instance %d level must be a non-negative int" % i)
        if not isinstance(inst["rotation_z_deg"], (int, float)):
            raise SystemExit("instance %d rotation_z_deg must be numeric" % i)
    return data, grid, level_h


def find_module_manifest(modules_root, module_id, cache):
    """Locate <id>.manifest.json under --modules; cache by id."""
    if module_id in cache:
        return cache[module_id]
    hit = None
    for base, _dirs, files in os.walk(modules_root):
        if module_id + ".manifest.json" in files:
            hit = os.path.join(base, module_id + ".manifest.json")
            break
    cache[module_id] = hit
    return hit


def resolve_instance(modules_root, inst, cache):
    """Return (module_manifest, glb_path, glb_sha256); fail closed on drift."""
    mid = inst["module_id"]
    mp = find_module_manifest(modules_root, mid, cache)
    if mp is None:
        raise SystemExit("module manifest not found: %s" % mid)
    mf = manifest.read_json(mp)
    if mf.get("id") != mid or mf.get("schema_version") != "modular-asset/1":
        raise SystemExit("module manifest id/schema mismatch: %s" % mp)
    glb_entry = next((e for e in mf.get("files", []) if e.get("role") == "glb"), None)
    if glb_entry is None:
        raise SystemExit("module %s has no glb file entry" % mid)
    glb = os.path.join(os.path.dirname(mp), glb_entry["name"])
    if not os.path.isfile(glb):
        raise SystemExit("module GLB missing: %s" % glb)
    actual = manifest.sha256(glb)
    if actual != glb_entry.get("sha256"):
        raise SystemExit(
            "module GLB sha256 drift: %s expected %s got %s"
            % (mid, glb_entry.get("sha256"), actual)
        )
    return mf, glb, actual


def place_instance(glb_path, inst, grid, level_h, index, block_id):
    """Import one module GLB and apply cell/level/rotation to its root objects."""
    cell = inst["cell"]
    x = (cell[0] + 0.5) * grid
    y = (cell[1] + 0.5) * grid
    z = inst["level"] * level_h
    placement = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(
        math.radians(float(inst["rotation_z_deg"])), 4, "Z"
    )

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    new_objs = [o for o in bpy.data.objects if o not in before]
    if not new_objs:
        raise SystemExit("import produced no objects: %s" % glb_path)

    # Transform only roots so parented glTF nodes are not transformed twice.
    roots = [o for o in new_objs if o.parent not in new_objs]
    for obj in roots:
        obj.matrix_world = placement @ obj.matrix_world

    meshes = [o for o in new_objs if o.type == "MESH"]
    if not meshes:
        raise SystemExit("import produced no mesh: %s" % glb_path)
    for j, obj in enumerate(meshes):
        obj.name = "GEO_%s_%03d_%02d" % (block_id, index, j)
        obj["module_id"] = inst["module_id"]
        obj["cell"] = list(cell)
        obj["level"] = inst["level"]
        obj["rotation_z_deg"] = float(inst["rotation_z_deg"])
    return meshes


def update_index(out_root, mf_path, mf):
    """Merge the block entry into index.json using the generator's format."""
    dest = os.path.join(out_root, "manifests", "index.json")
    by_id = {}
    if os.path.isfile(dest):
        prior = manifest.read_json(dest)
        for entry in prior.get("modules", []):
            by_id[entry["id"]] = entry
    previews = [e["sha256"] for e in mf.get("files", []) if e.get("role") == "preview"]
    files = {e["role"]: e["sha256"] for e in mf.get("files", [])}
    if previews:
        files["preview"] = previews[0]
    by_id[mf["id"]] = {
        "id": mf["id"],
        "scope": mf["scope"],
        "manifest": os.path.relpath(mf_path, out_root).replace(os.sep, "/"),
        "files": files,
    }
    idx = sorted(by_id.values(), key=lambda x: x["id"])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    manifest.write_json(
        dest,
        {
            "schema_version": "modular-index/1",
            "generated_at": datetime.datetime.now(datetime.timezone.utc)
            .isoformat()
            .replace("+00:00", "Z"),
            "count": len(idx),
            "modules": idx,
        },
    )
    print("INDEX %s count=%d" % (dest, len(idx)))


def main():
    args = parse_args()
    layout_path = os.path.abspath(args.layout)
    modules_root = os.path.abspath(args.modules)
    out_root = guard_output(args.out)

    data, grid, level_h = load_layout(layout_path)
    block_id = data["name"]
    block_dir = os.path.join(out_root, "blocks", block_id)
    os.makedirs(block_dir, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    stage.clear_scene()

    cache = {}
    resolved = []
    for inst in data["instances"]:
        resolved.append(resolve_instance(modules_root, inst, cache))

    block_objects = []
    for i, ((_mf, glb, _sha), inst) in enumerate(zip(resolved, data["instances"])):
        block_objects.extend(place_instance(glb, inst, grid, level_h, i, block_id))
    print("ASSEMBLED %s objects=%d" % (block_id, len(block_objects)))

    blend = os.path.join(block_dir, block_id + ".blend")
    glb_out = os.path.join(block_dir, block_id + ".glb")
    pngs = [os.path.join(block_dir, "%s_%s.png" % (block_id, v)) for v in PREVIEW_VIEWS]
    mp = os.path.join(block_dir, block_id + ".manifest.json")

    # Save .blend before staging so STAGE_* never enters the deliverable.
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in block_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = block_objects[0]
    bpy.ops.export_scene.gltf(filepath=glb_out, export_format="GLB", use_selection=True)

    low, high = geometry.world_bounds(block_objects)
    engine = None
    for view, png in zip(PREVIEW_VIEWS, pngs):
        for obj in list(bpy.data.objects):
            if obj.name.startswith("STAGE_"):
                bpy.data.objects.remove(obj, do_unlink=True)
        stage.setup_stage(block_objects[0], (low, high), view=view)
        engine = stage.render_png(png, view=view)

    instances_out = []
    provenance_summary = {"procedural": 0, "cc0": 0, "ai_generated": 0}
    for (mod_mf, _glb, sha), inst in zip(resolved, data["instances"]):
        row = dict(inst)
        row["module_sha256"] = sha
        instances_out.append(row)
        origin = (mod_mf.get("provenance") or {}).get("origin")
        if origin in provenance_summary:
            provenance_summary[origin] += 1
        elif origin:
            provenance_summary[origin] = 1

    files = manifest.file_entries([glb_out, blend] + pngs)
    mf = {
        "schema_version": "modular-block/1",
        "id": block_id,
        "scope": "block",
        "grid_m": grid,
        "floor_height_m": level_h,
        "instances": instances_out,
        "modules_used": sorted({i["module_id"] for i in instances_out}),
        "provenance_summary": provenance_summary,
        "files": files,
        GENERATED: datetime.datetime.now(datetime.timezone.utc)
        .isoformat()
        .replace("+00:00", "Z"),
        "generator": {
            "script": "assemble_block.py",
            "version": "1",
            "blender": bpy.app.version_string,
            "render_engine": engine,
        },
    }
    manifest.write_json(mp, mf)
    update_index(out_root, mp, mf)
    print(
        "BLOCK %s instances=%d modules=%d"
        % (block_id, len(instances_out), len(mf["modules_used"]))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
