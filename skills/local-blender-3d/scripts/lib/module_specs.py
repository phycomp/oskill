"""Parametric module specs for house / env modules (design §6).

Every spec is procedural, self-owned, identity-transform after build, pivot at
ground contact. Dimensions are target outer bounds in centimetres; geometry is
built from primitives with 5-15 mm overlap at joins. The QA gate checks the
actual exported bounds against dimensions_m within 1 cm, so builders must keep
parts inside the declared outer box.

Helpers produce part dicts consumed by geometry.build_geometry().
"""

import copy

from . import provenance

CM = 0.01  # cm -> m


# ---------------------------------------------------------------------------
# part helpers
# ---------------------------------------------------------------------------
def box(size, loc=(0.0, 0.0, 0.0), mat="default", rot=(0, 0, 0), bevel=0.0):
    return {
        "type": "box",
        "size": list(size),
        "location": list(loc),
        "rotation_deg": list(rot),
        "material": mat,
        "bevel": bevel,
    }


def cyl(
    radius,
    depth,
    loc=(0.0, 0.0, 0.0),
    mat="default",
    vertices=24,
    rot=(0, 0, 0),
    smooth=True,
    bevel=0.0,
):
    return {
        "type": "cylinder",
        "radius": radius,
        "depth": depth,
        "location": list(loc),
        "rotation_deg": list(rot),
        "material": mat,
        "vertices": vertices,
        "smooth": smooth,
        "bevel": bevel,
    }


def sphere(radius, loc=(0.0, 0.0, 0.0), mat="default", subdivisions=2):
    return {
        "type": "sphere",
        "radius": radius,
        "location": list(loc),
        "rotation_deg": [0, 0, 0],
        "material": mat,
        "subdivisions": subdivisions,
        "smooth": True,
    }


def cone(
    radius1,
    radius2,
    depth,
    loc=(0.0, 0.0, 0.0),
    mat="default",
    vertices=20,
    smooth=True,
):
    return {
        "type": "cone",
        "radius1": radius1,
        "radius2": radius2,
        "depth": depth,
        "location": list(loc),
        "rotation_deg": [0, 0, 0],
        "material": mat,
        "vertices": vertices,
        "smooth": smooth,
    }


def torus(major, minor, loc=(0.0, 0.0, 0.0), mat="default", smooth=True):
    return {
        "type": "torus",
        "major_radius": major,
        "minor_radius": minor,
        "location": list(loc),
        "rotation_deg": [0, 0, 0],
        "material": mat,
        "major_segments": 24,
        "minor_segments": 8,
        "smooth": smooth,
    }


# ---------------------------------------------------------------------------
# material palettes (procedural PBR, no external textures)
# ---------------------------------------------------------------------------
PAL = {
    "default": {
        "name": "plaster",
        "base_color": [0.82, 0.80, 0.76],
        "metallic": 0.0,
        "roughness": 0.85,
    },
    "concrete": {
        "name": "concrete",
        "base_color": [0.60, 0.61, 0.62],
        "metallic": 0.0,
        "roughness": 0.92,
    },
    "wood": {
        "name": "wood",
        "base_color": [0.52, 0.36, 0.22],
        "metallic": 0.0,
        "roughness": 0.70,
    },
    "darkwood": {
        "name": "darkwood",
        "base_color": [0.32, 0.22, 0.14],
        "metallic": 0.0,
        "roughness": 0.72,
    },
    "roof": {
        "name": "roof_tile",
        "base_color": [0.45, 0.20, 0.16],
        "metallic": 0.0,
        "roughness": 0.88,
    },
    "metal": {
        "name": "metal",
        "base_color": [0.55, 0.57, 0.60],
        "metallic": 0.75,
        "roughness": 0.35,
    },
    "glass": {
        "name": "glass",
        "base_color": [0.70, 0.85, 0.90],
        "metallic": 0.0,
        "roughness": 0.12,
    },
    "fabric": {
        "name": "fabric",
        "base_color": [0.30, 0.42, 0.52],
        "metallic": 0.0,
        "roughness": 0.95,
    },
    "leaf": {
        "name": "leaf",
        "base_color": [0.24, 0.45, 0.22],
        "metallic": 0.0,
        "roughness": 0.90,
    },
    "trunk": {
        "name": "trunk",
        "base_color": [0.36, 0.26, 0.18],
        "metallic": 0.0,
        "roughness": 0.92,
    },
    "grass": {
        "name": "grass",
        "base_color": [0.34, 0.52, 0.26],
        "metallic": 0.0,
        "roughness": 0.95,
    },
    "rock": {
        "name": "rock",
        "base_color": [0.48, 0.47, 0.45],
        "metallic": 0.0,
        "roughness": 0.95,
    },
    "asphalt": {
        "name": "asphalt",
        "base_color": [0.20, 0.21, 0.23],
        "metallic": 0.0,
        "roughness": 0.95,
    },
    "marking": {
        "name": "marking",
        "base_color": [0.90, 0.88, 0.72],
        "metallic": 0.0,
        "roughness": 0.80,
    },
    "water": {
        "name": "water",
        "base_color": [0.20, 0.45, 0.62],
        "metallic": 0.10,
        "roughness": 0.18,
    },
    "lamp": {
        "name": "lamp_glass",
        "base_color": [0.95, 0.90, 0.70],
        "metallic": 0.0,
        "roughness": 0.25,
    },
}


def materials_for(keys):
    seen, out = set(), []
    for k in keys:
        if k in seen:
            continue
        seen.add(k)
        m = PAL[k]
        out.append(
            {
                "key": k,
                "name": m["name"],
                "base_color": m["base_color"],
                "metallic": m["metallic"],
                "roughness": m["roughness"],
            }
        )
    return out


# ---------------------------------------------------------------------------
# category builders: (w, d, h in metres) -> parts list
# ---------------------------------------------------------------------------
def b_foundation_slab(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "concrete", bevel=0.006)]


def b_foundation_strip(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "concrete", bevel=0.004)]


def b_foundation_pier(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "concrete", bevel=0.004)]


def b_floor_tile(w, d, h, mat="wood", gap=0.0):
    parts = []
    if mat == "wood":
        n = 5
        pw = (w - gap * (n - 1)) / n
        for i in range(n):
            x = -w / 2 + pw / 2 + i * (pw + gap)
            parts.append(box((pw, d * 0.98, h), (x, 0, h / 2), mat))
    else:
        parts.append(box((w * 0.98, d * 0.98, h), (0, 0, h / 2), mat, bevel=0.003))
    return parts


def b_floor_deck(w, d, h):
    parts = []
    n = 6
    gap = 0.006
    pw = (w - gap * (n - 1)) / n
    for i in range(n):
        x = -w / 2 + pw / 2 + i * (pw + gap)
        parts.append(box((pw, d * 0.97, h), (x, 0, h / 2), "wood"))
    return parts


def b_wall_solid(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "default", bevel=0.004)]


def b_wall_half(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "default", bevel=0.004)]


def b_wall_opening(w, d, h, hole_w, hole_h, sill=0.0):
    """Wall split into segments around a rectangular hole (no boolean)."""
    parts = []
    side = (w - hole_w) / 2
    top_z = sill + hole_h
    # left / right piers
    for sign in (-1, 1):
        x = sign * (hole_w / 2 + side / 2)
        parts.append(box((side + 0.006, d, h), (x, 0, h / 2), "default"))
    # header above hole
    if h - top_z > 0.001:
        parts.append(box((hole_w, d, h - top_z), (0, 0, (top_z + h) / 2), "default"))
    # sill below hole
    if sill > 0.001:
        parts.append(box((hole_w, d, sill), (0, 0, sill / 2), "default"))
    return parts


def b_wall_corner(w, d, h, t=0.2):
    """L or T corner: two wall runs meeting at the footprint corner."""
    parts = [
        box((w, t, h), (0, -d / 2 + t / 2, h / 2), "default"),
        box((t, d, h), (-w / 2 + t / 2, 0, h / 2), "default"),
    ]
    return parts


def b_wall_pillar(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "concrete", bevel=0.004)]


def b_roof_gable(w, d, h):
    """Two slanted slabs meeting at ridge; eave overhang ~5 cm."""
    over = 0.05
    half_run = d / 2 + over
    slope_len = (half_run**2 + h**2) ** 0.5
    angle = math_degrees(__import__("math").atan2(h, half_run))
    parts = []
    for sign in (-1, 1):
        loc = (0, sign * half_run / 2, h / 2)
        rot = (sign * angle, 0, 0)
        parts.append(box((w + 2 * over, slope_len, 0.08), loc, "roof", rot=rot))
    return parts


def math_degrees(rad):
    import math

    return math.degrees(rad)


def b_roof_hip(w, d, h):
    """Four slanted slabs (simplified pyramid) plus ridge cap."""
    parts = []
    eave = 0.05
    for sign in (-1, 1):
        parts.append(
            box(
                (w + 2 * eave, d * 0.62, 0.08),
                (0, sign * d * 0.28, h * 0.35),
                "roof",
                rot=(sign * 24, 0, 0),
            )
        )
    for sign in (-1, 1):
        parts.append(
            box(
                (w * 0.62, d + 2 * eave, 0.08),
                (sign * w * 0.28, 0, h * 0.35),
                "roof",
                rot=(0, sign * 24, 0),
            )
        )
    parts.append(box((w * 0.5, d * 0.5, 0.08), (0, 0, h * 0.92), "roof"))
    return parts


def b_roof_flat(w, d, h):
    parapet = 0.12
    parts = [box((w, d, 0.12), (0, 0, 0.12 / 2), "concrete")]
    for sign in (-1, 1):
        parts.append(box((w, 0.08, h), (0, sign * (d / 2 - 0.04), h / 2), "concrete"))
        parts.append(box((0.08, d, h), (sign * (w / 2 - 0.04), 0, h / 2), "concrete"))
    return parts


def b_roof_eave(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "roof", bevel=0.003)]


def b_stair_straight(w, d, h, steps=12):
    parts = []
    tread = d / steps
    riser = h / steps
    for i in range(steps):
        z = (i + 1) * riser
        y = -d / 2 + tread * (i + 0.5)
        depth = tread + 0.01
        parts.append(box((w, depth, riser), (0, y, z - riser / 2), "wood"))
    return parts


def b_stair_landing(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "wood", bevel=0.004)]


def b_stair_railing(w, d, h, posts=5):
    parts = [box((w, d, 0.04), (0, 0, h), "metal")]
    for i in range(posts):
        x = -w / 2 + w * i / (posts - 1)
        parts.append(cyl(0.02, h, (x, 0, h / 2), "metal", vertices=12))
    return parts


def b_door_panel(w, d, h):
    parts = [box((w, d, h), (0, 0, h / 2), "darkwood", bevel=0.004)]
    parts.append(
        sphere(0.035, (w * 0.32, d / 2 + 0.01, h * 0.5), "metal", subdivisions=1)
    )
    return parts


def b_door_frame(w, d, h):
    t = 0.08
    parts = [
        box((t, d, h), (-w / 2 + t / 2, 0, h / 2), "darkwood"),
        box((t, d, h), (w / 2 - t / 2, 0, h / 2), "darkwood"),
        box((w, d, t), (0, 0, h - t / 2), "darkwood"),
    ]
    return parts


def b_window_frame(w, d, h):
    t = 0.08
    parts = [
        box((t, d, h), (-w / 2 + t / 2, 0, h / 2), "darkwood"),
        box((t, d, h), (w / 2 - t / 2, 0, h / 2), "darkwood"),
        box((w, d, t), (0, 0, t / 2), "darkwood"),
        box((w, d, t), (0, 0, h - t / 2), "darkwood"),
        box((0.04, d, h), (0, 0, h / 2), "darkwood"),
    ]
    return parts


def b_window_glass(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "glass")]


def b_table(w, d, h):
    parts = [box((w, d, 0.05), (0, 0, h - 0.025), "wood", bevel=0.004)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(
                box(
                    (0.06, 0.06, h - 0.05),
                    (sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), (h - 0.05) / 2),
                    "darkwood",
                )
            )
    return parts


def b_chair(w, d, h):
    seat_h = h * 0.5
    parts = [box((w, d, 0.05), (0, 0, seat_h), "wood", bevel=0.004)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(
                box(
                    (0.04, 0.04, seat_h),
                    (sx * (w / 2 - 0.04), sy * (d / 2 - 0.04), seat_h / 2),
                    "darkwood",
                )
            )
    parts.append(
        box((w, 0.04, h - seat_h), (0, -d / 2 + 0.03, (h + seat_h) / 2), "wood")
    )
    return parts


def b_bed(w, d, h):
    parts = [box((w, d, h * 0.4), (0, 0, h * 0.2), "darkwood", bevel=0.006)]
    parts.append(box((w * 0.96, d * 0.94, 0.12), (0, 0, h * 0.4 + 0.06), "fabric"))
    parts.append(box((w, 0.08, h * 0.7), (0, -d / 2 + 0.04, h * 0.35), "darkwood"))
    return parts


def b_shelf(w, d, h, levels=4):
    parts = []
    for sx in (-1, 1):
        parts.append(box((0.04, d, h), (sx * (w / 2 - 0.02), 0, h / 2), "darkwood"))
    for i in range(levels + 1):
        z = h * i / levels
        parts.append(box((w, d, 0.03), (0, 0, z), "wood"))
    return parts


def b_counter(w, d, h):
    parts = [box((w, d, h * 0.92), (0, 0, h * 0.46), "darkwood", bevel=0.004)]
    parts.append(box((w + 0.02, d + 0.02, 0.04), (0, 0, h - 0.02), "concrete"))
    return parts


def b_sofa(w, d, h):
    parts = [box((w, d, h * 0.45), (0, 0, h * 0.225), "fabric", bevel=0.01)]
    parts.append(box((w, 0.12, h * 0.75), (0, -d / 2 + 0.06, h * 0.375), "fabric"))
    for sx in (-1, 1):
        parts.append(
            box((0.12, d, h * 0.6), (sx * (w / 2 - 0.06), 0, h * 0.3), "fabric")
        )
    return parts


# --- env builders -----------------------------------------------------------
def b_terrain_flat(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "grass", bevel=0.004)]


def b_terrain_slope(w, d, h):
    parts = [box((w, d, h * 0.5), (0, 0, h * 0.25), "rock")]
    parts.append(box((w, d, 0.1), (0, 0, h * 0.5), "grass", rot=(15, 0, 0)))
    return parts


def b_terrain_mound(w, d, h):
    parts = [box((w, d, h * 0.3), (0, 0, h * 0.15), "grass")]
    parts.append(sphere(h * 0.55, (0, 0, h * 0.35), "grass", subdivisions=2))
    return parts


def b_terrain_cliff(w, d, h):
    parts = [box((w, d, h), (0, 0, h / 2), "rock", bevel=0.008)]
    parts.append(box((w * 0.9, d * 0.1, h * 0.4), (0, d / 2 - 0.02, h * 0.8), "grass"))
    return parts


def b_road_straight(w, d, h):
    parts = [box((w, d, h), (0, 0, h / 2), "asphalt")]
    for sy in (-1, 1):
        parts.append(
            box((0.10, d * 0.95, 0.006), (sy * w * 0.22, 0, h + 0.003), "marking")
        )
    return parts


def b_road_curve(w, d, h):
    parts = [box((w, d, h), (0, 0, h / 2), "asphalt")]
    parts.append(box((w * 0.8, d * 0.8, 0.006), (0, 0, h + 0.003), "asphalt"))
    return parts


def b_road_intersection(w, d, h):
    parts = [box((w, d, h), (0, 0, h / 2), "asphalt")]
    for sx in (-1, 1):
        parts.append(
            box((0.10, d * 0.9, 0.006), (sx * w * 0.2, 0, h + 0.003), "marking")
        )
    return parts


def b_road_sidewalk(w, d, h):
    parts = [box((w, d, h), (0, 0, h / 2), "concrete")]
    for i in range(4):
        parts.append(
            box((0.006, d * 0.96, 0.002), (-w / 2 + w * i / 4, 0, h + 0.001), "rock")
        )
    return parts


def b_road_curb(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "concrete", bevel=0.004)]


def b_veg_tree(w, d, h, tiers=3):
    parts = [cyl(w * 0.08, h * 0.62, (0, 0, h * 0.31), "trunk", vertices=12)]
    for i in range(tiers):
        z = h * (0.55 + i * 0.15)
        r = w * (0.42 - i * 0.08)
        parts.append(sphere(r, (0, 0, z), "leaf", subdivisions=2))
    return parts


def b_veg_bush(w, d, h):
    parts = []
    for dx, dy in ((-0.2, 0), (0.2, 0), (0, 0.2), (0, -0.2)):
        parts.append(
            sphere(min(w, d) * 0.30, (dx * w, dy * d, h * 0.5), "leaf", subdivisions=1)
        )
    return parts


def b_veg_grass(w, d, h):
    parts = [box((w, d, h * 0.4), (0, 0, h * 0.2), "grass")]
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            parts.append(
                cone(
                    0.02,
                    0.0,
                    h * 0.6,
                    (sx * w * 0.25, sy * d * 0.25, h * 0.7),
                    "grass",
                    vertices=6,
                )
            )
    return parts


def b_veg_hedge(w, d, h):
    parts = [box((w, d, h * 0.5), (0, 0, h * 0.25), "leaf", bevel=0.02)]
    for i in range(5):
        x = -w / 2 + w * (i + 0.5) / 5
        parts.append(sphere(d * 0.45, (x, 0, h * 0.6), "leaf", subdivisions=1))
    return parts


def b_rock_boulder(w, d, h):
    parts = [sphere(min(w, d) * 0.48, (0, 0, h * 0.42), "rock", subdivisions=2)]
    parts.append(
        box((w * 0.7, d * 0.7, h * 0.25), (0, 0, h * 0.12), "rock", bevel=0.03)
    )
    return parts


def b_rock_gravel(w, d, h):
    parts = [box((w, d, h * 0.3), (0, 0, h * 0.15), "rock")]
    for sx in (-0.3, 0, 0.3):
        for sy in (-0.3, 0.3):
            parts.append(
                sphere(
                    min(w, d) * 0.08, (sx * w, sy * d, h * 0.35), "rock", subdivisions=1
                )
            )
    return parts


def b_fence_post(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "darkwood", bevel=0.004)]


def b_fence_rail(w, d, h):
    return [box((w, d, h), (0, 0, h / 2), "darkwood")]


def b_fence_gate(w, d, h):
    parts = [box((w, d, 0.06), (0, 0, h * 0.8), "darkwood")]
    parts.append(box((w, d, 0.06), (0, 0, h * 0.2), "darkwood"))
    for sx in (-1, 1):
        parts.append(box((0.06, d, h), (sx * (w / 2 - 0.03), 0, h / 2), "darkwood"))
    for i in range(5):
        parts.append(
            box((0.04, d, h * 0.92), (-w / 2 + w * (i + 1) / 6, 0, h / 2), "darkwood")
        )
    return parts


def b_lamp_street(w, d, h):
    parts = [cyl(w * 0.10, h * 0.9, (0, 0, h * 0.45), "metal", vertices=16)]
    parts.append(box((w * 0.9, d * 0.9, h * 0.06), (w * 0.3, 0, h * 0.9), "metal"))
    parts.append(box((w * 0.5, d * 0.5, h * 0.05), (w * 0.5, 0, h * 0.87), "lamp"))
    return parts


def b_lamp_bollard(w, d, h):
    parts = [cyl(w * 0.4, h * 0.8, (0, 0, h * 0.4), "metal", vertices=16)]
    parts.append(cyl(w * 0.35, h * 0.15, (0, 0, h * 0.85), "lamp", vertices=16))
    return parts


def b_water_pond(w, d, h):
    parts = [box((w, d, h * 0.6), (0, 0, h * 0.3), "concrete")]
    parts.append(box((w * 0.92, d * 0.92, 0.02), (0, 0, h * 0.62), "water"))
    return parts


def b_water_stream(w, d, h):
    parts = [box((w, d, h * 0.5), (0, 0, h * 0.25), "rock")]
    parts.append(box((w * 0.9, d * 0.9, 0.02), (0, 0, h * 0.52), "water"))
    return parts


def b_water_fountain(w, d, h):
    parts = [cyl(w * 0.45, h * 0.3, (0, 0, h * 0.15), "concrete", vertices=24)]
    parts.append(cyl(w * 0.10, h * 0.7, (0, 0, h * 0.5), "concrete", vertices=16))
    parts.append(torus(w * 0.28, 0.03, (0, 0, h * 0.32), "water"))
    return parts


# ---------------------------------------------------------------------------
# spec factory
# ---------------------------------------------------------------------------
PIVOT_TILING = {
    "mode": "footprint_center_ground",
    "location": [0.0, 0.0, 0.0],
    "axes": {"up": "+Z", "front": "+Y"},
}
PIVOT_SCATTER = {
    "mode": "ground_contact",
    "location": [0.0, 0.0, 0.0],
    "axes": {"up": "+Z", "front": "+Y"},
}
GRID = {"cell_m": 4.0, "snap_m": 0.001}
GROUND = {"min_z": 0.0, "tolerance_m": 0.001}
UV = {"mode": "box_projected", "texel_density_m": 1.0}

SCATTER_CATEGORIES = {"vegetation", "rock", "lamp"}


def make_spec(scope, category, variant, dims_cm, parts, mat_keys):
    w, d, h = (v * CM for v in dims_cm)
    asset_id = f"{scope}_{category}_{variant}_{dims_cm[0]}x{dims_cm[1]}x{dims_cm[2]}"
    return {
        "id": asset_id,
        "scope": scope,
        "category": category,
        "variant": variant,
        "dimensions_m": {"w": round(w, 4), "d": round(d, 4), "h": round(h, 4)},
        "pivot": copy.deepcopy(
            PIVOT_SCATTER if category in SCATTER_CATEGORIES else PIVOT_TILING
        ),
        "grid": copy.deepcopy(GRID),
        "ground_contact": copy.deepcopy(GROUND),
        "uv": copy.deepcopy(UV),
        "materials": materials_for(mat_keys),
        "parts": parts,
        "provenance": provenance.procedural(author_tool="bpy 5.2.3"),
    }


def _house_specs():
    S = []
    add = lambda c, v, dim, parts, mats: S.append(
        make_spec("house", c, v, dim, parts, mats)
    )
    add(
        "foundation",
        "slab",
        (400, 400, 30),
        b_foundation_slab(4.0, 4.0, 0.3),
        ["concrete"],
    )
    add(
        "foundation",
        "strip",
        (400, 20, 30),
        b_foundation_strip(4.0, 0.2, 0.3),
        ["concrete"],
    )
    add(
        "foundation",
        "pier",
        (40, 40, 60),
        b_foundation_pier(0.4, 0.4, 0.6),
        ["concrete"],
    )
    add(
        "floor",
        "tile_wood",
        (400, 400, 10),
        b_floor_tile(4.0, 4.0, 0.1, "wood", 0.004),
        ["wood"],
    )
    add(
        "floor",
        "tile_concrete",
        (400, 400, 10),
        b_floor_tile(4.0, 4.0, 0.1, "concrete"),
        ["concrete"],
    )
    add("floor", "deck", (400, 400, 10), b_floor_deck(4.0, 4.0, 0.1), ["wood"])
    add("wall", "solid", (400, 20, 280), b_wall_solid(4.0, 0.2, 2.8), ["default"])
    add("wall", "half", (400, 20, 140), b_wall_half(4.0, 0.2, 1.4), ["default"])
    add(
        "wall",
        "door_opening",
        (400, 20, 280),
        b_wall_opening(4.0, 0.2, 2.8, 0.9, 2.1),
        ["default"],
    )
    add(
        "wall",
        "window_opening",
        (400, 20, 280),
        b_wall_opening(4.0, 0.2, 2.8, 1.2, 1.4, 0.9),
        ["default"],
    )
    add("wall", "corner_L", (200, 200, 280), b_wall_corner(2.0, 2.0, 2.8), ["default"])
    add("wall", "corner_T", (400, 200, 280), b_wall_corner(4.0, 2.0, 2.8), ["default"])
    add("wall", "pillar", (20, 20, 280), b_wall_pillar(0.2, 0.2, 2.8), ["concrete"])
    add("roof", "gable", (400, 400, 180), b_roof_gable(4.0, 4.0, 1.8), ["roof"])
    add("roof", "hip", (400, 400, 180), b_roof_hip(4.0, 4.0, 1.8), ["roof"])
    add(
        "roof",
        "flat_parapet",
        (400, 400, 120),
        b_roof_flat(4.0, 4.0, 1.2),
        ["concrete"],
    )
    add("roof", "eave", (400, 20, 20), b_roof_eave(4.0, 0.2, 0.2), ["roof"])
    add("stair", "straight", (120, 400, 280), b_stair_straight(1.2, 4.0, 2.8), ["wood"])
    add("stair", "landing", (400, 400, 20), b_stair_landing(4.0, 4.0, 0.2), ["wood"])
    add("stair", "railing", (400, 5, 100), b_stair_railing(4.0, 0.05, 1.0), ["metal"])
    add(
        "opening",
        "door_panel",
        (90, 4, 210),
        b_door_panel(0.9, 0.04, 2.1),
        ["darkwood", "metal"],
    )
    add(
        "opening",
        "door_frame",
        (100, 10, 220),
        b_door_frame(1.0, 0.1, 2.2),
        ["darkwood"],
    )
    add(
        "opening",
        "window_frame",
        (130, 10, 150),
        b_window_frame(1.3, 0.1, 1.5),
        ["darkwood"],
    )
    add(
        "opening",
        "window_glass",
        (120, 2, 140),
        b_window_glass(1.2, 0.02, 1.4),
        ["glass"],
    )
    add(
        "furniture",
        "table",
        (120, 80, 75),
        b_table(1.2, 0.8, 0.75),
        ["wood", "darkwood"],
    )
    add(
        "furniture",
        "chair",
        (45, 45, 90),
        b_chair(0.45, 0.45, 0.9),
        ["wood", "darkwood"],
    )
    add(
        "furniture", "bed", (160, 200, 60), b_bed(1.6, 2.0, 0.6), ["darkwood", "fabric"]
    )
    add(
        "furniture",
        "shelf",
        (100, 35, 180),
        b_shelf(1.0, 0.35, 1.8),
        ["darkwood", "wood"],
    )
    add(
        "furniture",
        "kitchen_counter",
        (200, 60, 90),
        b_counter(2.0, 0.6, 0.9),
        ["darkwood", "concrete"],
    )
    add("furniture", "sofa", (200, 90, 80), b_sofa(2.0, 0.9, 0.8), ["fabric"])
    return S


def _env_specs():
    S = []
    add = lambda c, v, dim, parts, mats: S.append(
        make_spec("env", c, v, dim, parts, mats)
    )
    add("terrain", "flat", (400, 400, 20), b_terrain_flat(4.0, 4.0, 0.2), ["grass"])
    add(
        "terrain",
        "slope",
        (400, 400, 100),
        b_terrain_slope(4.0, 4.0, 1.0),
        ["rock", "grass"],
    )
    add("terrain", "mound", (400, 400, 120), b_terrain_mound(4.0, 4.0, 1.2), ["grass"])
    add(
        "terrain",
        "cliff",
        (400, 400, 200),
        b_terrain_cliff(4.0, 4.0, 2.0),
        ["rock", "grass"],
    )
    add(
        "road",
        "straight",
        (400, 800, 10),
        b_road_straight(4.0, 8.0, 0.1),
        ["asphalt", "marking"],
    )
    add("road", "curve_90", (400, 400, 10), b_road_curve(4.0, 4.0, 0.1), ["asphalt"])
    add(
        "road",
        "intersection",
        (400, 400, 10),
        b_road_intersection(4.0, 4.0, 0.1),
        ["asphalt", "marking"],
    )
    add(
        "road",
        "sidewalk",
        (400, 150, 12),
        b_road_sidewalk(4.0, 1.5, 0.12),
        ["concrete", "rock"],
    )
    add("road", "curb", (400, 15, 15), b_road_curb(4.0, 0.15, 0.15), ["concrete"])
    add(
        "vegetation",
        "tree_small",
        (200, 200, 400),
        b_veg_tree(2.0, 2.0, 4.0, 3),
        ["trunk", "leaf"],
    )
    add(
        "vegetation",
        "tree_medium",
        (300, 300, 600),
        b_veg_tree(3.0, 3.0, 6.0, 3),
        ["trunk", "leaf"],
    )
    add(
        "vegetation",
        "tree_large",
        (400, 400, 900),
        b_veg_tree(4.0, 4.0, 9.0, 4),
        ["trunk", "leaf"],
    )
    add("vegetation", "bush", (120, 120, 80), b_veg_bush(1.2, 1.2, 0.8), ["leaf"])
    add(
        "vegetation",
        "grass_patch",
        (200, 200, 5),
        b_veg_grass(2.0, 2.0, 0.05),
        ["grass"],
    )
    add("vegetation", "hedge", (400, 60, 100), b_veg_hedge(4.0, 0.6, 1.0), ["leaf"])
    add("rock", "boulder_a", (150, 120, 100), b_rock_boulder(1.5, 1.2, 1.0), ["rock"])
    add("rock", "boulder_b", (130, 130, 90), b_rock_boulder(1.3, 1.3, 0.9), ["rock"])
    add("rock", "boulder_c", (180, 140, 110), b_rock_boulder(1.8, 1.4, 1.1), ["rock"])
    add("rock", "gravel", (200, 200, 8), b_rock_gravel(2.0, 2.0, 0.08), ["rock"])
    add("fence", "post", (10, 10, 120), b_fence_post(0.1, 0.1, 1.2), ["darkwood"])
    add("fence", "rail", (400, 5, 8), b_fence_rail(4.0, 0.05, 0.08), ["darkwood"])
    add("fence", "gate", (400, 10, 120), b_fence_gate(4.0, 0.1, 1.2), ["darkwood"])
    add(
        "lamp", "street", (30, 30, 450), b_lamp_street(0.3, 0.3, 4.5), ["metal", "lamp"]
    )
    add(
        "lamp",
        "bollard",
        (15, 15, 80),
        b_lamp_bollard(0.15, 0.15, 0.8),
        ["metal", "lamp"],
    )
    add(
        "water",
        "pond",
        (400, 400, 15),
        b_water_pond(4.0, 4.0, 0.15),
        ["concrete", "water"],
    )
    add(
        "water",
        "stream",
        (400, 200, 15),
        b_water_stream(4.0, 2.0, 0.15),
        ["rock", "water"],
    )
    add(
        "water",
        "fountain",
        (300, 300, 150),
        b_water_fountain(3.0, 3.0, 1.5),
        ["concrete", "water"],
    )
    return S


ALL_SPECS = {}
for _spec in _house_specs() + _env_specs():
    if _spec["id"] in ALL_SPECS:
        raise ValueError(f"duplicate module id: {_spec['id']}")
    ALL_SPECS[_spec["id"]] = _spec


def get_spec(asset_id):
    return ALL_SPECS.get(asset_id)


def iter_specs(scope=None):
    for sid, spec in ALL_SPECS.items():
        if scope is None or spec["scope"] == scope:
            yield sid, spec


def ids(scope=None):
    return [sid for sid, _ in iter_specs(scope)]
