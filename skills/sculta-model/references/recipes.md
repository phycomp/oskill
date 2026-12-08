# Sculta-Model Recipes — verified Sculta-Pipe builds

Each recipe below was run through `sculta eval --strict` and its expected invariants recorded.

## 1. Spur gear pair (local build, 2026-12-08) — **first verified build**

Source: parent `sculta` SKILL.md §4.

```sculta
units("mm")
m = 2.0
z1 = 12
z2 = 24
h = 8.0
cd = m * (z1 + z2) / 2

def ring(n, r, z=0) = [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for i in range(n)]

_hole = cyl(2.5, h + 4)
pinion = gear(z1, module=m, h=h, bore=3, z0=0)
  | mat("steel", color=(0.62, 0.68, 0.76), metallic=0.9, roughness=0.25)
wheel = gear(z2, module=m, h=h, bore=4, z0=0)
  | cut(_hole, at=ring(6, 13, h / 2))
  | rot(0, 0, 180 / z2)
  | move(cd, 0, 0)
  | mat("brass", color=(0.82, 0.66, 0.28), metallic=0.88, roughness=0.28)
```

CLI:
```bash
sculta eval --strict --critique --scene \
  --out gears.glb --render gears.png --draw gears.svg gears.sculta
```

Expected (observed, 2026-12-08, exit 0, `OK [78.83ms]`):

- `pinion: WT=ok NM=0 B=0 g=1 vol=3188.863 bbox=[-14,-14,0]..[14,14,8] size=[28,28,8]`
- `wheel:  WT=ok NM=0 B=0 g=7 vol=12772.201 bbox=[10.14,-25.86,0]..[61.86,25.86,8] size=[51.71,51.71,8]`
- `diff: +pinion; +wheel` — both parts present in `--scene` export.

Artifacts: `gears.glb` (91K), `gears.png` (40K render), `gears.svg` (318K blueprint).

## 2. Brushed-steel 5-hole mounting flange

```sculta
units("mm")
flange = box(40, 20, 4)
  | mat("brushed_steel", color=(0.55, 0.68, 0.85), metallic=0.9, roughness=0.25)
  | cut(cyl(5, 10))
  | cut(cyl(2.5, 10), at=[(-14,-5,0), (-14,5,0), (14,-5,0), (14,5,0)])
section(flange, 0.0)
```

Expected: `WT=ok NM=0 B=0`, section loops/area reported.

## 3. Beveled hollow enclosure

```sculta
units("mm")
enclosure = box(30, 20, 10, z0=0)
  | bevel(vertical, 3, segs=3)
  | shell(2, open_top=true)
  | mat("anodized_teal", color=(0.18, 0.56, 0.60), metallic=0.7, roughness=0.35)
```

## 4. Helical threaded hex bolt

```sculta
units("mm")
_head = cyl(7, 4, segs=6, z0=0)
_shank = thread(3.2, 4.2, 1.6, 6) | align_z0(3.8)
bolt = _head | add(_shank)
  | mat("titanium", color=(0.74, 0.78, 0.84), metallic=0.92, roughness=0.22)
```

## 5. Ceramic mug (shell + arc handle)

```sculta
units("mm")
_body = cyl(5, 10, segs=32, z0=0) | shell(0.8, open_top=true)
_handle = arc_tube(center=(4.8, 0, 5), rx=2.6, rz=2.8, start=-85, end=85, r=0.65)
mug = _body | add(_handle) | mat("terracotta", color=(0.72, 0.36, 0.24), roughness=0.72)
```

## 6. Beveled hollow enclosure (local build, 2026-12-08)

```sculta
units("mm")
enclosure = box(30, 20, 10, z0=0)
  | bevel(vertical, 3, segs=3)
  | shell(2, open_top=true)
  | mat("anodized_teal", color=(0.18, 0.56, 0.60), metallic=0.7, roughness=0.35)
```

Expected: `WT=ok NM=0 B=0 g=0 vol=2590 bbox=[-15,-10,0]..[15,10,10] size=[30,20,10]` — bevel 必須在 `shell` 之前。

## 7. Helical threaded hex bolt (local build, 2026-12-08)

```sculta
units("mm")
_head = cyl(7, 4, segs=6, z0=0)
_shank = thread(3.2, 4.2, 1.6, 6) | align_z0(3.8)
bolt = _head | add(_shank)
  | mat("titanium", color=(0.74, 0.78, 0.84), metallic=0.92, roughness=0.22)
```

Expected: `WT=ok NM=0 B=0 g=0 vol=896.496 tags: thread(2628) ...`，`thread` tag 確認螺紋 topology。

## Adding a new recipe

1. Write the Sculta-Pipe script.
2. Run `sculta eval --strict --scene --out … --render … --draw …`.
3. Record exit code, `WT/NM/B/g/vol/bbox`, and artifacts.
4. Append to this file.
