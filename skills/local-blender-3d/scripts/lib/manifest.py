"""Manifest schema assembly and hashing (design §5.6 / §5.7 / §8)."""

import hashlib
import json
import os


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_entries(paths):
    """paths: iterable of absolute file paths -> list of file record dicts."""
    roles = {".glb": "glb", ".blend": "blend", ".png": "preview"}
    out = []
    for p in paths:
        ext = os.path.splitext(p)[1].lower()
        out.append(
            {
                "name": os.path.basename(p),
                "role": roles.get(ext, "other"),
                "bytes": os.path.getsize(p),
                "sha256": sha256(p),
            }
        )
    return out


def module_manifest(spec, asset_id, geometry, materials, files, engine):
    """Assemble the full modular-asset/1 manifest from built data."""
    import bpy

    return {
        "schema_version": "modular-asset/1",
        "id": asset_id,
        "scope": spec["scope"],
        "category": spec["category"],
        "variant": spec["variant"],
        "dimensions_m": spec["dimensions_m"],
        "pivot": spec["pivot"],
        "grid": spec.get("grid", {"cell_m": 4.0, "snap_m": 0.001}),
        "ground_contact": spec.get(
            "ground_contact", {"min_z": 0.0, "tolerance_m": 0.001}
        ),
        "geometry": {
            "vertices": geometry["vertices"],
            "polygons": geometry["polygons"],
            "objects": geometry["objects"],
        },
        "materials": materials,
        "uv": spec.get("uv", {"mode": "box_projected", "texel_density_m": 1.0}),
        "collision": {"mode": "none"},
        "provenance": spec["provenance"],
        "files": files,
        "generated_at": spec["generated_at"],
        "generator": {
            "script": "generate_modular_assets.py",
            "version": "1",
            "blender": bpy.app.version_string,
            "render_engine": engine,
        },
    }


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
    return path


def read_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)
