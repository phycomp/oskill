#!/usr/bin/env python3
"""Procedural modular asset generator (design §7.1).

One Blender process builds one module, then exits. No network, no external 3D
API, no live-scene edits. Produces per id:
  dist/modules/<scope>/<id>/{<id>.glb,<id>.blend,<id>.png,<id>.manifest.json}
Batch mode also writes dist/manifests/index.json.

Usage:
  blender -b --factory-startup --python-exit-code 1 \
    --python generate_modular_assets.py -- \
    --out dist --scope house --only house_wall_solid_400x20x280

  blender -b --factory-startup --python-exit-code 1 \
    --python generate_modular_assets.py -- --out dist --scope env --all

Env: MODEL_ENGINE, MODEL_SAMPLES, MODEL_RES, ASSET_STRICT=1.
"""

import argparse
import datetime
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import geometry, manifest, module_specs, provenance, stage  # noqa: E402


def parse_args():
    tail = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scope", choices=("house", "env"), required=True)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--only")
    group.add_argument("--all", action="store_true")
    return ap.parse_args(tail)


def guard_output(outdir):
    """Refuse paths under house-design/ or containing house-mcp.blend."""
    norm = os.path.normpath(os.path.abspath(outdir))
    low = norm.replace("\\", "/").lower()
    if "house-design/output" in low or "house-mcp.blend" in low:
        raise SystemExit(f"REFUSED output path (live scene guard): {norm}")
    return norm


def build_one(spec, out_root):
    asset_id = spec["id"]
    scope = spec["scope"]
    target = os.path.join(out_root, "modules", scope, asset_id)
    os.makedirs(target, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0

    stage.clear_scene()
    spec = dict(spec)
    spec["generated_at"] = (
        datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
    )

    geo_errors = provenance.validate(spec["provenance"], spec["category"])
    if geo_errors:
        raise ValueError(f"{asset_id}: provenance invalid: {geo_errors}")

    obj = geometry.build_geometry(spec, asset_id)
    low, high = geometry.world_bounds([obj])
    stage.setup_stage(obj, (low, high), view="three_quarter")

    blend = os.path.join(target, asset_id + ".blend")
    glb = os.path.join(target, asset_id + ".glb")
    png = os.path.join(target, asset_id + ".png")
    mp = os.path.join(target, asset_id + ".manifest.json")

    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True)
    engine = stage.render_png(png, view="three_quarter")

    # Geometry facts captured BEFORE stage objects exist / after join.
    geom = {
        "vertices": len(obj.data.vertices),
        "polygons": len(obj.data.polygons),
        "objects": [
            {
                "name": obj.name,
                "vertices": len(obj.data.vertices),
                "polygons": len(obj.data.polygons),
            }
        ],
    }
    # Material slots actually present on the exported object (human names).
    mats_out = []
    for i, slot in enumerate(obj.material_slots):
        label = slot.material.name if slot.material else None
        pbr = next(
            (m for m in spec["materials"] if label == f"MAT_{scope}_{m['name']}"), None
        )
        mats_out.append(
            {
                "slot": i,
                "name": label,
                "pbr": {
                    "base_color": pbr["base_color"] if pbr else [1.0, 1.0, 1.0],
                    "metallic": pbr.get("metallic", 0.0) if pbr else 0.0,
                    "roughness": pbr.get("roughness", 0.85) if pbr else 0.85,
                },
            }
        )

    files = manifest.file_entries([glb, blend, png])
    mf = manifest.module_manifest(spec, asset_id, geom, mats_out, files, engine)
    manifest.write_json(mp, mf)
    print(f"GENERATED {asset_id} verts={geom['vertices']} polys={geom['polygons']}")
    return mp


def write_index(out_root, manifests):
    """Write the id -> manifest/sha256 index, merging prior entries.

    Modules are generated one process at a time (sometimes one scope at a
    time), so a fresh-only index would drop previously built modules. New
    entries win by id; stale entries whose manifest no longer exists are
    discarded.
    """
    by_id = {}
    dest = os.path.join(out_root, "manifests", "index.json")
    if os.path.isfile(dest):
        prior = manifest.read_json(dest)
        for entry in prior.get("modules", []):
            mp = os.path.join(out_root, entry.get("manifest", ""))
            if os.path.isfile(mp):
                by_id[entry["id"]] = entry

    for mp in manifests:
        d = manifest.read_json(mp)
        rel = os.path.relpath(mp, out_root).replace(os.sep, "/")
        by_id[d["id"]] = {
            "id": d["id"],
            "scope": d["scope"],
            "manifest": rel,
            "files": {f["role"]: f["sha256"] for f in d["files"]},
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
    print(f"INDEX {dest} count={len(idx)}")


def main():
    args = parse_args()
    out_root = guard_output(args.out)

    existing = []
    if args.only:
        spec = module_specs.get_spec(args.only)
        if spec is None:
            raise SystemExit(f"unknown module id: {args.only}")
        if spec["scope"] != args.scope:
            raise SystemExit(
                f"{args.only} is scope={spec['scope']}, expected {args.scope}"
            )
        existing.append(build_one(spec, out_root))
    else:
        for sid, spec in module_specs.iter_specs(scope=args.scope):
            existing.append(build_one(spec, out_root))

    write_index(out_root, existing)
    return 0


if __name__ == "__main__":
    sys.exit(main())
