"""Procedural geometry primitives, driven by module specs.

Part spec format (all lengths in metres, 1 BU = 1 m, +Z up, +Y front):
  {"type": "box"|"cylinder"|"sphere"|"torus"|"cone",
   "location": [x,y,z], "rotation_deg": [rx,ry,rz],
   "material": "<material name in spec>", "smooth": bool, "bevel": float,
   ...type-specific keys}

Build approach: each part is created as a primitive, has transform applied,
optional bevel applied, then all GEO_* parts are joined into one mesh named
GEO_<id>. This keeps the GLB clean (identity transform, single mesh) and makes
vertex counts deterministic for the manifest / QA gate.
"""

import math

import bpy
from mathutils import Vector


def pbr(name, color, metallic, roughness):
    """Create a PBR material; look shader nodes up by TYPE, never by name."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (
        float(color[0]),
        float(color[1]),
        float(color[2]),
        1.0,
    )
    bsdf.inputs["Metallic"].default_value = float(metallic)
    bsdf.inputs["Roughness"].default_value = float(roughness)
    return mat


def _apply_transform(obj):
    """Bake location/rotation/scale into mesh data so the object ends at the
    declared pivot with identity transform (design §5.3 / QA gates 7-8)."""
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)


def _apply_bevel(obj, width):
    mod = obj.modifiers.new("Bevel", type="BEVEL")
    mod.width = float(width)
    mod.segments = 3
    mod.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.select_set(False)


def _make_part(part, mat):
    """Create one primitive from a part dict and return the object."""
    kind = part["type"]
    loc = part.get("location", [0.0, 0.0, 0.0])
    rot = part.get("rotation_deg", [0.0, 0.0, 0.0])

    if kind == "box":
        size = part["size"]
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        obj = bpy.context.active_object
        obj.scale = (float(size[0]), float(size[1]), float(size[2]))
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(
            radius=float(part["radius"]),
            depth=float(part["depth"]),
            vertices=int(part.get("vertices", 32)),
            location=loc,
        )
        obj = bpy.context.active_object
    elif kind == "sphere":
        if "subdivisions" in part:
            bpy.ops.mesh.primitive_ico_sphere_add(
                radius=float(part["radius"]),
                subdivisions=int(part["subdivisions"]),
                location=loc,
            )
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=float(part["radius"]),
                segments=int(part.get("segments", 24)),
                ring_count=int(part.get("rings", 12)),
                location=loc,
            )
        obj = bpy.context.active_object
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_radius=float(part["major_radius"]),
            minor_radius=float(part["minor_radius"]),
            major_segments=int(part.get("major_segments", 32)),
            minor_segments=int(part.get("minor_segments", 10)),
            location=loc,
        )
        obj = bpy.context.active_object
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(
            radius1=float(part["radius1"]),
            radius2=float(part.get("radius2", 0.0)),
            depth=float(part["depth"]),
            vertices=int(part.get("vertices", 24)),
            location=loc,
        )
        obj = bpy.context.active_object
    else:
        raise ValueError(f"unknown part type: {kind}")

    obj.rotation_euler = tuple(math.radians(float(v)) for v in rot)
    _apply_transform(obj)

    if part.get("bevel"):
        _apply_bevel(obj, part["bevel"])

    if part.get("smooth") and kind in ("cylinder", "sphere", "torus", "cone"):
        for poly in obj.data.polygons:
            poly.use_smooth = True

    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def build_materials(spec, scope):
    """Return {material_key_or_name: bpy Material} from spec['materials'].

    Parts reference the palette key (e.g. 'default', 'roof'); a material's
    human-readable name is used only for the datablock label. Both the key and
    the name are registered so part/material references resolve either way.
    """
    out = {}
    for m in spec.get("materials", []):
        label = f"MAT_{scope}_{m['name']}"
        mat = pbr(
            label, m["base_color"], m.get("metallic", 0.0), m.get("roughness", 0.85)
        )
        out[m.get("key", m["name"])] = mat
        out[m["name"]] = mat
    return out


def build_geometry(spec, asset_id):
    """Build all parts of a module spec, join into one mesh, return the object.

    The returned object has identity transform; every part's transform was
    applied before joining. Object name is GEO_<asset_id>.
    """
    scope = spec["scope"]
    mats = build_materials(spec, scope)
    parts = []
    for i, part in enumerate(spec["parts"]):
        mat = mats.get(part.get("material")) if part.get("material") else None
        if part.get("material") and mat is None:
            raise ValueError(
                f"{asset_id}: part {i} references unknown material {part['material']}"
            )
        obj = _make_part(part, mat)
        obj.name = f"GEO_{asset_id}_p{i}"
        parts.append(obj)

    if not parts:
        raise ValueError(f"{asset_id}: spec has no parts")

    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    joined = bpy.context.view_layer.objects.active
    joined.name = f"GEO_{asset_id}"

    # A joined mesh may end up with multiple material slots (one per source
    # part). Deduplicate slots while preserving the mapping on each polygon.
    _dedupe_material_slots(joined)

    # Primitives do not exactly fill the declared target box (e.g. spheres are
    # rounded, roofs have eaves, planks leave gaps). Normalise the baked mesh
    # so its world bounds match dimensions_m exactly and min_z lands on the
    # declared ground contact. This keeps the 4 m grid + 1 mm snap contract
    # (design §10) and satisfies QA gates 5/6 without changing the object
    # transform (gates 7/8 stay identity).
    _normalize_bounds(joined, spec)
    return joined


def _normalize_bounds(obj, spec):
    """Scale/translate baked mesh vertices to the spec's declared outer box.

    Applied after transform_apply, so obj.matrix_world is identity and editing
    vertex coordinates is equivalent to editing world positions.
    """
    dims = spec["dimensions_m"]
    want = [float(dims[k]) for k in ("w", "d", "h")]
    low = [min(v.co[i] for v in obj.data.vertices) for i in range(3)]
    high = [max(v.co[i] for v in obj.data.vertices) for i in range(3)]
    span = [high[i] - low[i] for i in range(3)]
    for axis, width in enumerate(span):
        if width <= 1e-6:
            raise ValueError(
                "degenerate %s span %.9f; cannot normalise to declared bounds"
                % ("wdh"[axis], width)
            )
    target_min_z = float(spec.get("ground_contact", {}).get("min_z", 0.0))
    scale = [want[i] / span[i] for i in range(3)]
    for v in obj.data.vertices:
        v.co[0] = (v.co[0] - low[0]) * scale[0]
        v.co[1] = (v.co[1] - low[1]) * scale[1]
        v.co[2] = (v.co[2] - low[2]) * scale[2] + target_min_z
    obj.data.update()


def _dedupe_material_slots(obj):
    """Collapse duplicate material datablocks on an object into one slot each."""
    seen = {}
    remap = []
    for slot in obj.material_slots:
        mat = slot.material
        if mat is None:
            remap.append(None)
            continue
        if mat.name not in seen:
            seen[mat.name] = mat
        remap.append(mat.name)
    if len(obj.material_slots) <= 1:
        return
    unique = list(seen.values())
    obj.data.materials.clear()
    for mat in unique:
        obj.data.materials.append(mat)
    name_to_index = {m.name: i for i, m in enumerate(unique)}
    for poly in obj.data.polygons:
        old_name = (
            remap[poly.material_index] if poly.material_index < len(remap) else None
        )
        poly.material_index = name_to_index.get(old_name, 0) if old_name else 0


def world_bounds(objects):
    """Return (low, high) world-space bounds of a list of objects."""
    low = [float("inf")] * 3
    high = [float("-inf")] * 3
    for obj in objects:
        for corner in obj.bound_box:
            p = obj.matrix_world @ Vector(corner)
            for i in range(3):
                low[i] = min(low[i], p[i])
                high[i] = max(high[i], p[i])
    return low, high
