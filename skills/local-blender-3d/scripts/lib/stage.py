"""Preview stage: camera, three-point light, render (design §7.4).

STAGE_* objects are preview-only and never exported to GLB. Engine/solver enums
are never hardcoded: probe and try/except, per local-blender-3d discipline.
"""

import math
import os

import bpy
from mathutils import Vector


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights,
    ):
        for block in list(collection):
            if block.users == 0:
                collection.remove(block)


def _pbr(name, color, metallic, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def choose_engine():
    preferred = os.environ.get("MODEL_ENGINE", "CYCLES")
    order = [preferred] + [
        e for e in ("CYCLES", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if e != preferred
    ]
    scene = bpy.context.scene
    for engine in order:
        try:
            scene.render.engine = engine
            return engine
        except (TypeError, ValueError):
            continue
    return scene.render.engine


def setup_stage(target, bounds, view="three_quarter"):
    """Create STAGE_* floor, camera and lights aimed at the target bounds.

    view: 'three_quarter' (modules) or 'top'/'aerial' (blocks).
    """
    low, high = bounds
    center = Vector(
        ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, (low[2] + high[2]) / 2)
    )
    span = max(high[i] - low[i] for i in range(3)) or 1.0
    radius = max(span, 0.5)

    # floor
    bpy.ops.mesh.primitive_plane_add(
        size=radius * 8, location=(center.x, center.y, low[2] - 0.01)
    )
    floor = bpy.context.active_object
    floor.name = "STAGE_floor"
    floor.data.materials.append(_pbr("MAT_stage_floor", (0.30, 0.32, 0.36), 0.0, 0.95))

    # camera placement per view
    if view == "top":
        cam_loc = center + Vector((0, 0, radius * 3.2))
    elif view == "aerial":
        cam_loc = center + Vector((radius * 2.2, -radius * 2.2, radius * 2.6))
    else:  # three_quarter
        cam_loc = center + Vector((radius * 1.6, -radius * 2.0, radius * 1.3))
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.active_object
    cam.name = "STAGE_camera"
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.clip_end = max(100000.0, radius * 20)
    bpy.context.scene.camera = cam

    lights = (
        ("STAGE_key", (1, -1, 2), 1400, (1.0, 0.94, 0.86), radius * 1.2),
        ("STAGE_fill", (-1.2, -0.8, 1.2), 550, (0.82, 0.90, 1.0), radius * 1.5),
        ("STAGE_rim", (0, 1.4, 1.4), 900, (0.80, 0.88, 1.0), radius),
    )
    for name, direction, energy, color, size in lights:
        loc = center + Vector(direction) * radius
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
    return cam


def render_png(path, view="three_quarter"):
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
