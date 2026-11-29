#!/usr/bin/env python3
"""Prove a delivered model is non-empty and intact. Stdlib + Blender CLI only.

Usage: python3 verify_model.py OUTDIR
"""
import hashlib
import json
import os
import struct
import subprocess
import sys

BLENDER = os.environ.get("BLENDER_BIN", "/usr/sbin/blender")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_glb(path):
    with open(path, "rb") as fh:
        head = fh.read(20)
    if len(head) < 20:
        raise AssertionError("GLB too short")
    magic, version, length = struct.unpack("<4sII", head[:12])
    if magic != b"glTF" or version != 2:
        raise AssertionError("bad GLB magic/version: %r %s" % (magic, version))
    if length != os.path.getsize(path):
        raise AssertionError("GLB length mismatch")
    chunk_len, chunk_type = struct.unpack("<I4s", head[12:20])
    if chunk_type != b"JSON":
        raise AssertionError("first GLB chunk is not JSON")
    with open(path, "rb") as fh:
        fh.seek(20)
        doc = json.loads(fh.read(chunk_len).decode("utf-8").rstrip("\0 "))
    if not doc.get("meshes") or not doc.get("buffers"):
        raise AssertionError("GLB has no meshes/buffers")
    return len(doc["meshes"])


def blender_expr(code, blend=None):
    cmd = [BLENDER, "-b"]
    if blend:
        cmd.append(blend)
    cmd += ["--python-expr", code]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        raise AssertionError("blender failed: %s" % proc.stderr[-800:])
    return proc.stdout


def find_value(text, key):
    for line in text.splitlines():
        if line.startswith(key):
            return line[len(key):].strip()
    raise AssertionError("missing %s in blender output" % key)


def main():
    outdir = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    mp = os.path.join(outdir, "selfbuilt_emblem.manifest.json")
    with open(mp, encoding="utf-8") as fh:
        manifest = json.load(fh)
    assert manifest["total_vertices"] > 0, "manifest reports zero vertices"
    assert manifest["total_polygons"] > 0, "manifest reports zero polygons"
    lo, hi = manifest["world_bbox_min"], manifest["world_bbox_max"]
    assert any(hi[i] - lo[i] > 0.05 for i in range(3)), "degenerate bounding box"

    paths = {}
    for entry in manifest["files"]:
        path = os.path.join(outdir, entry["name"])
        assert os.path.isfile(path) and os.path.getsize(path) > 0, path
        assert sha256(path) == entry["sha256"], "sha256 mismatch: " + path
        paths[entry["name"]] = path

    meshes = check_glb(paths["selfbuilt_emblem.glb"])
    assert meshes > 0, "GLB has zero meshes"

    blend_out = blender_expr(
        "import bpy;print('VERIFY_BLEND_SUM',sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('STAGE_')))",
        paths["selfbuilt_emblem.blend"])
    blend_sum = int(find_value(blend_out, "VERIFY_BLEND_SUM "))
    assert blend_sum >= manifest["total_vertices"], "reloaded .blend lost vertices"

    glb_out = blender_expr(
        "import bpy;bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);"
        "bpy.ops.import_scene.gltf(filepath=%r);"
        "print('VERIFY_GLB_SUM',sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH'))"
        % paths["selfbuilt_emblem.glb"])
    glb_sum = int(find_value(glb_out, "VERIFY_GLB_SUM "))
    assert glb_sum > 0, "re-imported GLB has zero vertices"

    png_out = blender_expr(
        "import bpy;i=bpy.data.images.load(%r);p=list(i.pixels[0::997]);"
        "print('VERIFY_PNG_RANGE',max(p)-min(p),'VERIFY_PNG_N',len(p))"
        % paths["selfbuilt_emblem.png"])
    rng = float(find_value(png_out, "VERIFY_PNG_RANGE ").split()[0])
    assert rng > 0.02, "render is a flat colour (range=%s)" % rng

    print("VERIFY_OK vertices=%d polygons=%d glb_meshes=%d reloaded=%d glb_vertices=%d png_range=%.4f" %
          (manifest["total_vertices"], manifest["total_polygons"], meshes,
           blend_sum, glb_sum, rng))
    return 0


if __name__ == "__main__":
    sys.exit(main())
