#!/usr/bin/env python3
"""Self-contained Blender model generator. No network, no external 3D APIs.

Usage:
  blender -b --factory-startup --python generate_model.py -- OUTDIR

Produces: <name>.blend, <name>.glb, <name>.png, <name>.manifest.json
The same file is used by the local CLI and (copied) by the box service.
"""
import bpy
import hashlib
import json
import math
import os
import sys
from mathutils import Vector

NAME = "selfbuilt_emblem"


def outdir_from_argv():
    if "--" not in sys.argv:
        raise SystemExit("usage: blender -b -P generate_model.py -- OUTDIR")
    tail = sys.argv[sys.argv.index("--") + 1:]
    if not tail:
        raise SystemExit("usage: blender -b -P generate_model.py -- OUTDIR")
    return os.path.abspath(tail[0])


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in (bpy.data.meshes, bpy.data.materials,
                       bpy.data.cameras, bpy.data.lights):
        for block in list(collection):
            if block.users == 0:
                collection.remove(block)


def pbr(name, color, metallic, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (
        float(color[0]), float(color[1]), float(color[2]), 1.0)
    bsdf.inputs["Metallic"].default_value = float(metallic)
    bsdf.inputs["Roughness"].default_value = float(roughness)
    return mat


def bevel(obj, width=0.06, segments=3):
    mod = obj.modifiers.new("Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"


def build_model():
    """Assembly: pedestal + body + halo ring + cap. Parts overlap at joins."""
    charcoal = pbr("MAT_charcoal", (0.10, 0.12, 0.16), 0.15, 0.55)
    cobalt = pbr("MAT_cobalt", (0.10, 0.34, 0.72), 0.65, 0.28)
    gold = pbr("MAT_gold", (0.92, 0.68, 0.20), 0.85, 0.22)

    bpy.ops.mesh.primitive_cylinder_add(radius=1.25, depth=0.22,
                                        vertices=64, location=(0, 0, 0.11))
    base = bpy.context.active_object
    base.name = "GEO_pedestal"
    base.data.materials.append(charcoal)
    bevel(base, 0.035, 3)
    bpy.ops.object.shade_smooth()

    bpy.ops.mesh.primitive_cube_add(size=1.45, location=(0, 0, 1.02))
    body = bpy.context.active_object
    body.name = "GEO_body"
    body.rotation_euler = (0, 0, math.radians(22))
    body.data.materials.append(cobalt)
    bevel(body, 0.10, 4)

    bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=0.075,
                                     major_segments=72, minor_segments=20,
                                     location=(0, 0, 1.02))
    ring = bpy.context.active_object
    ring.name = "GEO_halo"
    ring.rotation_euler = (math.radians(90), 0, 0)
    ring.data.materials.append(gold)
    bpy.ops.object.shade_smooth()

    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.28, subdivisions=3,
                                          location=(0, 0, 1.98))
    cap = bpy.context.active_object
    cap.name = "GEO_cap"
    cap.data.materials.append(gold)
    bpy.ops.object.shade_smooth()

    return [base, body, ring, cap]


def setup_stage(target):
    bpy.ops.mesh.primitive_plane_add(size=40)
    floor = bpy.context.active_object
    floor.name = "STAGE_floor"
    mat = pbr("MAT_floor", (0.28, 0.30, 0.34), 0.0, 0.9)
    floor.data.materials.append(mat)

    bpy.ops.object.camera_add(location=(5.0, -6.5, 4.0))
    cam = bpy.context.active_object
    cam.name = "CAM_hero"
    cam.rotation_euler = (
        (Vector((0, 0, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler())
    bpy.context.scene.camera = cam

    lights = (
        ("LGT_key", (4, -4, 7), 1400, (1.0, 0.94, 0.86), 5.0),
        ("LGT_fill", (-4, -3, 4), 550, (0.82, 0.90, 1.0), 6.0),
        ("LGT_rim", (0, 5, 5), 900, (0.80, 0.88, 1.0), 4.0),
    )
    for name, loc, energy, color, size in lights:
        bpy.ops.object.light_add(type="AREA", location=loc)
        lamp = bpy.context.active_object
        lamp.name = name
        lamp.data.energy = energy
        lamp.data.color = color
        lamp.data.shape = "DISK"
        lamp.data.size = size

    world = bpy.context.scene.world or bpy.data.worlds.new("WORLD")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg is None:
        bg = world.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.22, 0.25, 0.32, 1.0)
    bg.inputs["Strength"].default_value = 0.45


def choose_engine():
    scene = bpy.context.scene
    preferred = os.environ.get("MODEL_ENGINE", "CYCLES")
    order = [preferred] + [e for e in ("CYCLES", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT")
                           if e != preferred]
    for engine in order:
        try:
            scene.render.engine = engine
            return engine
        except (TypeError, ValueError):
            continue
    return scene.render.engine


def render_png(path):
    scene = bpy.context.scene
    engine = choose_engine()
    samples = int(os.environ.get("MODEL_SAMPLES", "32"))
    if engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
    elif hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = samples
    res = int(os.environ.get("MODEL_RES", "720"))
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return engine


def world_bounds(objects):
    low = [float("inf")] * 3
    high = [float("-inf")] * 3
    for obj in objects:
        for corner in obj.bound_box:
            p = obj.matrix_world @ Vector(corner)
            for i in range(3):
                low[i] = min(low[i], p[i])
                high[i] = max(high[i], p[i])
    return low, high


def main():
    outdir = outdir_from_argv()
    os.makedirs(outdir, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    clear_scene()
    parts = build_model()
    setup_stage(parts)

    blend = os.path.join(outdir, NAME + ".blend")
    glb = os.path.join(outdir, NAME + ".glb")
    png = os.path.join(outdir, NAME + ".png")

    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB",
                              use_selection=True)
    engine = render_png(png)

    low, high = world_bounds(parts)
    manifest = {
        "name": NAME,
        "generator": "bpy only / no external 3D API",
        "blender_version": bpy.app.version_string,
        "render_engine": engine,
        "objects": [
            {"name": o.name,
             "vertices": len(o.data.vertices),
             "polygons": len(o.data.polygons)}
            for o in parts
        ],
        "total_vertices": sum(len(o.data.vertices) for o in parts),
        "total_polygons": sum(len(o.data.polygons) for o in parts),
        "world_bbox_min": low,
        "world_bbox_max": high,
        "files": [
            {"name": os.path.basename(p), "bytes": os.path.getsize(p),
             "sha256": sha256(p)} for p in (blend, glb, png)
        ],
    }
    mp = os.path.join(outdir, NAME + ".manifest.json")
    with open(mp, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
    print("MODEL_MANIFEST " + mp)
    print("MODEL_STATS vertices=%d polygons=%d engine=%s" %
          (manifest["total_vertices"], manifest["total_polygons"], engine))
    return 0


if __name__ == "__main__":
    sys.exit(main())
