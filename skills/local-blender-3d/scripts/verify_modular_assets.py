#!/usr/bin/env python3
"""QA gate verifier for modular assets (design §8).

Runs on plain python3 (stdlib) and drives Blender via `python-expr` subprocesses
so each reload/import happens in a fresh process. Never swallows errors.

Usage:
  python3 verify_modular_assets.py --dir dist
  python3 verify_modular_assets.py --dir dist/blocks --report dist/qa-report.json

Env: ASSET_STRICT=1 upgrades warnings (size) to failures. BLENDER_BIN overrides
the blender executable path.
"""

import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import manifest, provenance  # noqa: E402

BLENDER = os.environ.get("BLENDER_BIN", "/usr/sbin/blender")
STRICT = os.environ.get("ASSET_STRICT") == "1"
ID_RE = re.compile(r"^(house|env|block)_[A-Za-z0-9]+(_[A-Za-z0-9]+)*_(\d+x){2}\d+$")
# Block ids use a 2-D cell grid (design §5.7), not the 3-D cm module suffix.
BLOCK_ID_RE = re.compile(r"^block_[A-Za-z0-9]+(_[A-Za-z0-9]+)*_\d+x\d+$")
HEX_RE = re.compile(r"^[0-9a-f]{64}$")

REQUIRED_KEYS = (
    "schema_version",
    "id",
    "scope",
    "category",
    "variant",
    "dimensions_m",
    "pivot",
    "grid",
    "ground_contact",
    "geometry",
    "materials",
    "uv",
    "collision",
    "provenance",
    "files",
    "generated_at",
    "generator",
)
FORBIDDEN_PATH_PARTS = ("house-design/output", "house-mcp.blend")
BLOCK_REQUIRED_KEYS = (
    "schema_version",
    "id",
    "scope",
    "grid_m",
    "instances",
    "modules_used",
    "provenance_summary",
    "files",
    "generated_at",
    "generator",
)
INSTANCE_REQUIRED_KEYS = (
    "module_id",
    "cell",
    "level",
    "rotation_z_deg",
    "module_sha256",
)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_glb_header(path):
    """Gate 1 + 2: parse GLB header/JSON chunk, return (doc, meshes_count)."""
    with open(path, "rb") as fh:
        head = fh.read(20)
    if len(head) < 20:
        raise AssertionError("GLB too short")
    magic, version, length = struct.unpack("<4sII", head[:12])
    if magic != b"glTF" or version != 2:
        raise AssertionError("bad GLB magic/version: %r %s" % (magic, version))
    if length != os.path.getsize(path):
        raise AssertionError("GLB header length != file size")
    chunk_len, chunk_type = struct.unpack("<I4s", head[12:20])
    if chunk_type != b"JSON":
        raise AssertionError("first GLB chunk is not JSON")
    with open(path, "rb") as fh:
        fh.seek(20)
        doc = json.loads(fh.read(chunk_len).decode("utf-8").rstrip("\0 "))
    if not doc.get("meshes") or not doc.get("buffers"):
        raise AssertionError("GLB has no meshes/buffers")
    return doc, len(doc["meshes"])


BLEND_EXPR = r"""
import bpy, json
def geo_facts():
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('GEO_')]
    verts = sum(len(o.data.vertices) for o in objs)
    if objs:
        lo = [min((o.matrix_world @ v.co)[i] for o in objs for v in o.data.vertices) for i in range(3)]
        hi = [max((o.matrix_world @ v.co)[i] for o in objs for v in o.data.vertices) for i in range(3)]
        o = objs[0]
        scale = [round(o.scale[i], 6) for i in range(3)]
        rot = [round(o.rotation_euler[i], 6) for i in range(3)]
        loc = [round(o.location[i], 6) for i in range(3)]
        uv = min(len(x.data.uv_layers) for x in objs)
        slots = min(len(x.material_slots) for x in objs)
    else:
        lo = hi = scale = rot = loc = [0.0] * 3
        uv = slots = 0
    return dict(verts=verts, lo=lo, hi=hi, scale=scale, rot=rot, loc=loc,
                uv=uv, slots=slots, geonames=[o.name for o in objs])
print('FACTS_BLEND', json.dumps(geo_facts()))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)
gobjs = [o for o in bpy.data.objects if o.type == 'MESH']
glo = [min((o.matrix_world @ v.co)[i] for o in gobjs for v in o.data.vertices) for i in range(3)] if gobjs else [0.0] * 3
ghi = [max((o.matrix_world @ v.co)[i] for o in gobjs for v in o.data.vertices) for i in range(3)] if gobjs else [0.0] * 3
print('FACTS_GLB', json.dumps(dict(
    glb_verts=sum(len(o.data.vertices) for o in gobjs),
    glo=glo, ghi=ghi,
    names=[o.name for o in bpy.data.objects])))
"""

PNG_EXPR = r"""
import bpy, json
imgs = [bpy.data.images.load(p) for p in PNG_PATHS]
samps = [list(i.pixels[0::997]) for i in imgs]
ranges = [max(s) - min(s) for s in samps]
diffs = []
for a in range(len(samps)):
    for b in range(a + 1, len(samps)):
        diffs.append(max(abs(x - y) for x, y in zip(samps[a], samps[b])))
print('FACTS_PNG', json.dumps(dict(ranges=ranges, diffs=diffs)))
"""


def blender_expr(code, blend=None, timeout=180):
    cmd = [BLENDER, "-b"]
    if blend:
        cmd.append(blend)
    cmd += ["--python-expr", code]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    # Blender exits 0 even when --python-expr raises; surface tracebacks too.
    if proc.returncode != 0 or "Traceback (most recent call last)" in proc.stderr:
        raise AssertionError(
            "blender failed (rc=%d): %s" % (proc.returncode, proc.stderr[-1500:])
        )
    return proc.stdout


def parse_fact(output, key):
    for line in output.splitlines():
        if line.startswith(key + " "):
            return json.loads(line[len(key) + 1 :])
    raise AssertionError("missing %s in blender output" % key)


def probe_paths(blend, glb, pngs):
    code = BLEND_EXPR.replace("GLB_PATH", repr(glb))
    out = blender_expr(code, blend=blend)
    facts = parse_fact(out, "FACTS_BLEND")
    facts.update(parse_fact(out, "FACTS_GLB"))
    code_png = PNG_EXPR.replace("PNG_PATHS", repr(pngs))
    facts.update(parse_fact(blender_expr(code_png), "FACTS_PNG"))
    return facts


def verify_one(mpath, seen_ids):
    """Return (report_dict, failures, warnings). Raises AssertionError on crash."""
    with open(mpath, encoding="utf-8") as fh:
        mf = json.load(fh)
    aid = mf.get("id", "<unknown>")
    failures, warnings, checks = [], [], {}

    def fail(msg):
        failures.append(msg)

    def warn(msg):
        warnings.append(msg)

    def ok(name):
        checks[name] = "pass"

    # Gate 10: required manifest keys
    missing = [k for k in REQUIRED_KEYS if k not in mf]
    if missing:
        fail("G10 missing manifest keys: %s" % ",".join(missing))
    else:
        ok("G10")

    # Gate 14 (part 1): id regex + global uniqueness
    if not ID_RE.match(str(aid)):
        fail("G14 id fails regex: %s" % aid)
    if aid in seen_ids:
        fail("G14 duplicate id: %s" % aid)
    seen_ids.add(aid)

    # Gate 15: output path guard
    norm = os.path.normpath(os.path.abspath(mpath)).replace("\\", "/").lower()
    if any(p in norm for p in FORBIDDEN_PATH_PARTS):
        fail("G15 output path inside house-design/ or house-mcp.blend")

    # Gate 17: four-piece set
    outdir = os.path.dirname(mpath)
    roles = {}
    for entry in mf.get("files", []):
        roles.setdefault(entry.get("role"), []).append(entry.get("name"))
    for role in ("glb", "blend", "preview"):
        paths = roles.get(role, [])
        if not paths or not all(
            os.path.isfile(os.path.join(outdir, p))
            and os.path.getsize(os.path.join(outdir, p)) > 0
            for p in paths
        ):
            fail("G17 missing/empty %s file" % role)
    mp_name = aid + ".manifest.json"
    if not os.path.isfile(os.path.join(outdir, mp_name)):
        fail("G17 missing manifest file %s" % mp_name)
    if not failures:
        ok("G17")

    # Gate 12: sha256 + bytes match
    for entry in mf.get("files", []):
        p = os.path.join(outdir, entry.get("name", ""))
        try:
            with open(p, "rb"):
                pass
        except OSError:
            fail("G12 file not readable: %s" % entry.get("name"))
            continue
        if sha256(p) != entry.get("sha256"):
            fail("G12 sha256 mismatch: %s" % entry.get("name"))
        if os.path.getsize(p) != entry.get("bytes"):
            fail("G12 bytes mismatch: %s" % entry.get("name"))
    if not any(f.startswith("G12") for f in failures):
        ok("G12")

    # Gate 11: provenance / license
    for err in provenance.validate(mf.get("provenance"), mf.get("category")):
        fail("G11 provenance: %s" % err)
    if not any(f.startswith("G11") for f in failures):
        ok("G11")

    glb_name = (roles.get("glb") or [None])[0]
    blend_name = (roles.get("blend") or [None])[0]
    if not glb_name or not blend_name:
        fail("G1/G3 missing glb/blend role")
        return _report(aid, mf, checks, failures, warnings), failures, warnings

    glb_path = os.path.join(outdir, glb_name)
    blend_path = os.path.join(outdir, blend_name)

    # Gate 1 + 2: GLB header
    doc = None
    try:
        doc, _ = check_glb_header(glb_path)
        ok("G1")
        ok("G2")
    except (AssertionError, ValueError, OSError) as exc:
        fail("G1/G2 %s" % exc)

    # Gate 14 (part 2): no STAGE_* node in GLB
    if doc is not None:
        node_names = [n.get("name", "") for n in doc.get("nodes", [])]
        if any(n.startswith("STAGE_") for n in node_names):
            fail("G14 STAGE_* object leaked into GLB: %s" % node_names)
        else:
            ok("G14b")

    # Gates 3-9 + PNG facts via fresh Blender processes
    png_paths = [os.path.join(outdir, p) for p in roles.get("preview", [])]
    try:
        facts = probe_paths(blend_path, glb_path, png_paths)
    except AssertionError as exc:
        fail("G3-G9 probe failed: %s" % exc)
    else:
        # Gate 3: reloaded .blend vertices == manifest
        expect = mf.get("geometry", {}).get("vertices", -1)
        if facts["verts"] != expect:
            fail("G3 blend verts %d != manifest %s" % (facts["verts"], expect))
        else:
            ok("G3")

        # Gate 4: re-imported GLB is non-empty and geometrically intact.
        # glTF splits vertices at normal/UV seams, so raw vertex counts cannot
        # match the .blend; compare re-imported world bounds instead (≤1 cm).
        gv = facts["glb_verts"]
        if gv <= 0:
            fail("G4 re-imported GLB has zero vertices")
        elif any(
            abs(facts["ghi"][axis] - facts["hi"][axis]) > 0.01
            or abs(facts["glo"][axis] - facts["lo"][axis]) > 0.01
            for axis in range(3)
        ):
            fail(
                "G4 GLB bounds %s..%s differ >1cm from blend %s..%s"
                % (facts["glo"], facts["ghi"], facts["lo"], facts["hi"])
            )
        else:
            ok("G4")

        # Gate 5: outer bounds within 1 cm of dimensions_m
        dims = mf.get("dimensions_m", {})
        for axis, key in enumerate(("w", "d", "h")):
            actual = facts["hi"][axis] - facts["lo"][axis]
            want = float(dims.get(key, -1))
            if abs(actual - want) > 0.01:
                fail("G5 %s %.4f != declared %.4f (>1cm)" % (key, actual, want))
        if not any(f.startswith("G5") for f in failures):
            ok("G5")

        # Gate 6: ground contact min_z within 1 mm (tiling modules)
        min_z = facts["lo"][2]
        gnd = mf.get("ground_contact", {})
        if mf.get("pivot", {}).get("mode") == "footprint_center_ground":
            if abs(min_z - float(gnd.get("min_z", 0.0))) > 0.001:
                fail("G6 min_z %.5f != %.5f (>1mm)" % (min_z, gnd.get("min_z", 0)))
            else:
                ok("G6")

        # Gate 7: transform applied (scale≈1, rot≈0, origin at pivot)
        if (
            any(abs(s - 1.0) > 0.001 for s in facts["scale"])
            or any(abs(r) > 0.001 for r in facts["rot"])
            or any(abs(v) > 0.001 for v in facts["loc"])
        ):
            fail(
                "G7 transform not applied: scale=%s rot=%s loc=%s"
                % (facts["scale"], facts["rot"], facts["loc"])
            )
        else:
            ok("G7")

        # Gate 8: +Z up, +Y front, no negative scale (determinant > 0)
        det = facts["scale"][0] * facts["scale"][1] * facts["scale"][2]
        if det <= 0:
            fail("G8 non-positive scale determinant %s" % det)
        else:
            ok("G8")

        # Gate 9: UV layer + material slot per mesh, no external texture paths
        if facts["uv"] < 1:
            fail("G9 mesh has no UV layer")
        if facts["slots"] < 1:
            fail("G9 mesh has no material slot")
        if doc is not None:
            external = [
                img.get("uri")
                for img in doc.get("images", [])
                if img.get("uri") and not img["uri"].startswith("data:")
            ]
            if external:
                fail("G9 external texture URI in GLB: %s" % external)
        if not any(f.startswith("G9") for f in failures):
            ok("G9")

        # Gate 13: preview non-monochrome; multi-view diff if >1 view
        ranges = facts.get("ranges", [])
        diffs = facts.get("diffs", [])
        if not ranges or any(r <= 0.02 for r in ranges):
            fail("G13 preview is flat colour (ranges=%s)" % ranges)
        else:
            ok("G13a")
        if len(png_paths) > 1 and (not diffs or any(d == 0.0 for d in diffs)):
            fail("G13 multi-view previews identical (camera did not move)")
        elif len(png_paths) > 1:
            ok("G13b")

    # Gate 16: size limits
    if glb_name:
        size = os.path.getsize(glb_path)
        is_block = mf.get("scope") == "block"
        limit = 100 * 1024 * 1024 if is_block else 20 * 1024 * 1024
        if size > limit:
            msg = "G16 GLB %d bytes exceeds %d" % (size, limit)
            if STRICT:
                fail(msg)
            else:
                warn(msg)
        else:
            ok("G16")

    return _report(aid, mf, checks, failures, warnings), failures, warnings


def verify_block(mpath, seen_ids, modules_root=None):
    """Verify a modular-block/1 manifest (design §5.7).

    Reuses the same GLB/probe gates as modules where meaningful; block-specific
    gates check instance structure, modules_used, provenance_summary and the
    module GLB hash recorded at assembly time.
    """
    with open(mpath, encoding="utf-8") as fh:
        mf = json.load(fh)
    bid = mf.get("id", "<unknown>")
    failures, warnings, checks = [], [], {}

    def fail(msg):
        failures.append(msg)

    def warn(msg):
        warnings.append(msg)

    def ok(name):
        checks[name] = "pass"

    # G10: required block manifest keys
    missing = [k for k in BLOCK_REQUIRED_KEYS if k not in mf]
    if missing:
        fail("G10 missing block manifest keys: %s" % ",".join(missing))
    else:
        ok("G10")

    # G14: block id uses the 2-D grid form; scope must be block; globally unique
    if not BLOCK_ID_RE.match(str(bid)):
        fail("G14 block id fails regex: %s" % bid)
    if mf.get("scope") != "block":
        fail("G14 block scope != block: %s" % mf.get("scope"))
    if bid in seen_ids:
        fail("G14 duplicate id: %s" % bid)
    seen_ids.add(bid)

    # G15: output path guard
    norm = os.path.normpath(os.path.abspath(mpath)).replace("\\", "/").lower()
    if any(p in norm for p in FORBIDDEN_PATH_PARTS):
        fail("G15 output path inside house-design/ or house-mcp.blend")
    else:
        ok("G15")

    # G17: four-piece set (glb / blend / >=1 preview / manifest)
    outdir = os.path.dirname(mpath)
    roles = {}
    for entry in mf.get("files", []):
        roles.setdefault(entry.get("role"), []).append(entry.get("name"))
    for role in ("glb", "blend", "preview"):
        paths = roles.get(role, [])
        if not paths or not all(
            os.path.isfile(os.path.join(outdir, p))
            and os.path.getsize(os.path.join(outdir, p)) > 0
            for p in paths
        ):
            fail("G17 missing/empty %s file" % role)
    if not os.path.isfile(os.path.join(outdir, bid + ".manifest.json")):
        fail("G17 missing manifest file %s" % (bid + ".manifest.json"))
    if not any(f.startswith("G17") for f in failures):
        ok("G17")

    # G12: sha256 + bytes for every file entry
    for entry in mf.get("files", []):
        p = os.path.join(outdir, entry.get("name", ""))
        if not os.path.isfile(p):
            fail("G12 file not readable: %s" % entry.get("name"))
            continue
        if sha256(p) != entry.get("sha256"):
            fail("G12 sha256 mismatch: %s" % entry.get("name"))
        if os.path.getsize(p) != entry.get("bytes"):
            fail("G12 bytes mismatch: %s" % entry.get("name"))
    if not any(f.startswith("G12") for f in failures):
        ok("G12")

    # B1: instance structure (design §7.3 + §5.7)
    instances = mf.get("instances")
    if not isinstance(instances, list) or not instances:
        fail("B1 instances must be a non-empty list")
        instances = []
    for i, inst in enumerate(instances):
        if not isinstance(inst, dict):
            fail("B1 instance %d is not an object" % i)
            continue
        miss = [k for k in INSTANCE_REQUIRED_KEYS if k not in inst]
        if miss:
            fail("B1 instance %d missing %s" % (i, ",".join(miss)))
        cell = inst.get("cell")
        if (
            not isinstance(cell, (list, tuple))
            or len(cell) != 2
            or any(not isinstance(v, int) or isinstance(v, bool) for v in cell)
        ):
            fail("B1 instance %d cell must be [int, int]" % i)
        level = inst.get("level")
        if isinstance(level, bool) or not isinstance(level, int) or level < 0:
            fail("B1 instance %d level must be non-negative int" % i)
        sha = inst.get("module_sha256")
        if not isinstance(sha, str) or not HEX_RE.match(sha):
            fail("B1 instance %d module_sha256 is not 64-hex" % i)
    if not any(f.startswith("B1") for f in failures):
        ok("B1")

    # B2: modules_used is the sorted unique set of instance module ids
    used = sorted(
        {
            inst["module_id"]
            for inst in instances
            if isinstance(inst, dict) and isinstance(inst.get("module_id"), str)
        }
    )
    declared = mf.get("modules_used")
    if not isinstance(declared, list) or sorted(declared) != used:
        fail("B2 modules_used mismatch: declared=%s actual=%s" % (declared, used))
    else:
        ok("B2")

    # B3/B4: cross-check recorded hashes and origins against module manifests.
    # Skipping is only allowed when no --modules-dir is supplied (then warn).
    if modules_root:
        module_cache = {}
        summary = {"procedural": 0, "cc0": 0, "ai_generated": 0}
        for inst in instances:
            if not isinstance(inst, dict) or not isinstance(inst.get("module_id"), str):
                continue
            mid = inst["module_id"]
            if mid not in module_cache:
                hit = None
                for base, _dirs, files in os.walk(modules_root):
                    if mid + ".manifest.json" in files:
                        hit = os.path.join(base, mid + ".manifest.json")
                        break
                module_cache[mid] = hit
            mp = module_cache[mid]
            if mp is None:
                fail("B3 module manifest not found: %s" % mid)
                continue
            mmf = manifest.read_json(mp)
            glb = next(
                (e for e in mmf.get("files", []) if e.get("role") == "glb"), None
            )
            if glb is None or glb.get("sha256") != inst.get("module_sha256"):
                fail("B4 module_sha256 mismatch: %s" % mid)
            origin = (mmf.get("provenance") or {}).get("origin")
            if origin in summary:
                summary[origin] += 1
            elif origin:
                summary[origin] = 1
        if summary != mf.get("provenance_summary"):
            fail(
                "B3 provenance_summary mismatch: %s != %s"
                % (summary, mf.get("provenance_summary"))
            )
        else:
            ok("B3")
        if not any(f.startswith("B4") for f in failures):
            ok("B4")
    else:
        warn("B3/B4 module cross-check skipped (no --modules-dir)")

    # G1/G2: GLB header / JSON chunk
    glb_name = (roles.get("glb") or [None])[0]
    blend_name = (roles.get("blend") or [None])[0]
    if not glb_name or not blend_name:
        fail("G1/G3 missing glb/blend role")
        return _report(bid, mf, checks, failures, warnings), failures, warnings
    glb_path = os.path.join(outdir, glb_name)
    blend_path = os.path.join(outdir, blend_name)
    doc = None
    try:
        doc, _meshes = check_glb_header(glb_path)
        ok("G1")
        ok("G2")
    except (AssertionError, ValueError, OSError) as exc:
        fail("G1/G2 %s" % exc)

    # G14b / G9: no STAGE_* node and no external texture URI in the GLB
    if doc is not None:
        node_names = [n.get("name", "") for n in doc.get("nodes", [])]
        if any(n.startswith("STAGE_") for n in node_names):
            fail("G14 STAGE_* leaked into block GLB: %s" % node_names)
        else:
            ok("G14b")
        external = [
            img.get("uri")
            for img in doc.get("images", [])
            if img.get("uri") and not img["uri"].startswith("data:")
        ]
        if external:
            fail("G9 external texture URI in block GLB: %s" % external)

    # G4 / G13: fresh Blender probe. Block meshes are named GEO_<block>_* so the
    # shared BLEND_EXPR picks them up; G3 vertex equality does not apply here.
    png_paths = [os.path.join(outdir, p) for p in roles.get("preview", [])]
    try:
        facts = probe_paths(blend_path, glb_path, png_paths)
    except AssertionError as exc:
        fail("G4/G13 probe failed: %s" % exc)
    else:
        if facts["glb_verts"] <= 0:
            fail("G4 re-imported block GLB has zero vertices")
        elif any(
            abs(facts["ghi"][a] - facts["hi"][a]) > 0.01
            or abs(facts["glo"][a] - facts["lo"][a]) > 0.01
            for a in range(3)
        ):
            fail("G4 block GLB bounds differ >1cm from blend")
        else:
            ok("G4")
        ranges = facts.get("ranges", [])
        diffs = facts.get("diffs", [])
        if not ranges or any(r <= 0.02 for r in ranges):
            fail("G13 preview is flat colour (ranges=%s)" % ranges)
        else:
            ok("G13a")
        if len(png_paths) > 1 and (not diffs or any(d == 0.0 for d in diffs)):
            fail("G13 multi-view previews identical (camera did not move)")
        elif len(png_paths) > 1:
            ok("G13b")

    # G16: block GLB cap is 100 MB (module cap is 20 MB)
    size = os.path.getsize(glb_path)
    if size > 100 * 1024 * 1024:
        msg = "G16 block GLB %d bytes exceeds 100MB" % size
        if STRICT:
            fail(msg)
        else:
            warn(msg)
    else:
        ok("G16")

    return _report(bid, mf, checks, failures, warnings), failures, warnings


def _report(aid, mf, checks, failures, warnings):
    return {
        "id": aid,
        "scope": mf.get("scope"),
        "status": "fail" if failures else ("warn" if warnings else "pass"),
        "checks": checks,
        "failures": failures,
        "warnings": warnings,
    }


def discover(rootdir):
    out = []
    for base, _dirs, files in os.walk(rootdir):
        for name in files:
            if name.endswith(".manifest.json"):
                out.append(os.path.join(base, name))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--report")
    ap.add_argument(
        "--modules-dir",
        help="module output root; enables block B3/B4 hash + provenance cross-check",
    )
    args = ap.parse_args()

    root = os.path.abspath(args.dir)
    if not os.path.isdir(root):
        raise SystemExit("not a directory: %s" % root)

    manifests = discover(root)
    if not manifests:
        raise SystemExit("no *.manifest.json found under %s" % root)

    modules_root = os.path.abspath(args.modules_dir) if args.modules_dir else None
    if modules_root and not os.path.isdir(modules_root):
        raise SystemExit("not a directory: %s" % modules_root)

    seen_ids = set()
    reports, all_failures, all_warnings = [], [], []
    for mp in manifests:
        try:
            with open(mp, encoding="utf-8") as fh:
                schema = json.load(fh).get("schema_version")
            if schema == "modular-block/1":
                rep, fails, warns = verify_block(mp, seen_ids, modules_root)
            else:
                rep, fails, warns = verify_one(mp, seen_ids)
        except (AssertionError, OSError, ValueError, KeyError, TypeError) as exc:
            print("VERIFY_FAIL %s CRASH %s" % (os.path.basename(mp), exc))
            all_failures.append("CRASH %s: %s" % (mp, exc))
            continue
        reports.append(rep)
        for f in fails:
            print("VERIFY_FAIL %s %s" % (rep["id"], f))
        for w in warns:
            print("VERIFY_WARN %s %s" % (rep["id"], w))
        all_failures.extend(fails)
        all_warnings.extend(warns)

    summary = {
        "schema_version": "qa-report/1",
        "dir": root,
        "strict": STRICT,
        "count": len(reports),
        "passed": sum(1 for r in reports if r["status"] == "pass"),
        "warned": sum(1 for r in reports if r["status"] == "warn"),
        "failed": sum(1 for r in reports if r["status"] == "fail"),
        "modules": reports,
    }
    if args.report:
        dest = os.path.abspath(args.report)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2, ensure_ascii=False)
        print("VERIFY_REPORT %s" % dest)

    if all_failures:
        print("VERIFY_FAIL_TOTAL %d" % len(all_failures))
        return 1
    print("VERIFY_OK %d modules" % len(reports))
    return 0


if __name__ == "__main__":
    sys.exit(main())
