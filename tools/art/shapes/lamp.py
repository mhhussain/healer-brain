# lamp.py: the sanctuary lamp, built from shapes.
#   python lamp.py OUT_FOLDER
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

out = sys.argv[-1]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

pal = kit.Palette("lamp_colour", {
    "stone": "#7d8782", "stone_dk": "#5b6662", "stone_lt": "#9aa49c", "moss": "#3f7a5c",
    "brass": "#c99a3b", "brass_dk": "#8a6420", "candle": "#efe3c6", "wax": "#d9c9a3",
    "flame": "#ffd27a", "wick": "#2a2420", "barnacle": "#cfc8b4", "teal": "#45d3c2",
}, size=256)
glow = kit.Palette("lamp_glow", {k: ("#000000" if k not in ("flame", "teal") else
                                     {"flame": "#ffcf70", "teal": "#2aa596"}[k]) for k in pal.colours}, size=256)

parts = []
S = 8  # octagonal stone

# ---- pedestal: plinth, shaft with carved bands, capital
p = kit.prism("plinth", S, 0.40, 0.38, 0.10, rot=math.pi / 8); kit.bevel_mod(p, 0.015); pal.paint(p, "stone_dk"); parts.append(p)
p = kit.prism("plinth2", S, 0.34, 0.30, 0.07, z=0.10, rot=math.pi / 8); kit.bevel_mod(p, 0.012); pal.paint(p, "stone"); parts.append(p)
p = kit.prism("shaft", S, 0.25, 0.21, 0.50, z=0.17, rot=math.pi / 8); kit.bevel_mod(p, 0.01); pal.paint(p, "stone"); parts.append(p)
for z in (0.27, 0.53):  # carved rings
    p = kit.prism("band", S, 0.245, 0.235, 0.05, z=z, rot=math.pi / 8)
    p.scale = (1.06, 1.06, 1); kit.bevel_mod(p, 0.01); pal.paint(p, "stone_lt"); parts.append(p)
# a recessed panel on each face, a carved cross on the front
for i in range(4):
    a = math.pi / 2 * i
    pnl = kit.box("panel", 0.12, 0.02, 0.16, z=0.33, bevel=0.006)
    pnl.data.transform(Matrix.Translation((0, -0.225, 0)))
    pnl.data.transform(Matrix.Rotation(a, 4, "Z"))
    pal.paint(pnl, "stone_dk"); parts.append(pnl)
cross_v = kit.box("cross_v", 0.025, 0.02, 0.11, y=-0.237, z=0.355, bevel=0.004); pal.paint(cross_v, "stone_lt"); parts.append(cross_v)
cross_h = kit.box("cross_h", 0.075, 0.02, 0.025, y=-0.237, z=0.41, bevel=0.004); pal.paint(cross_h, "stone_lt"); parts.append(cross_h)
p = kit.prism("capital", S, 0.24, 0.31, 0.08, z=0.67, rot=math.pi / 8); kit.bevel_mod(p, 0.01); pal.paint(p, "stone"); parts.append(p)
p = kit.prism("cap_top", S, 0.31, 0.30, 0.05, z=0.75, rot=math.pi / 8); kit.bevel_mod(p, 0.012); pal.paint(p, "stone_lt"); parts.append(p)

# drowned touches: moss at the foot, a few barnacles
for i, a in enumerate((0.3, 1.2, 2.6, 3.4, 4.5, 5.6)):
    r = 0.37
    m = kit.sphere("moss", 0.08 + 0.02 * (i % 2), x=math.cos(a) * r, y=math.sin(a) * r, z=0.05, seg=6, rings=4, sz=0.55)
    pal.paint(m, "moss"); parts.append(m)
for (a, z, s) in ((0.9, 0.22, 0.025), (1.1, 0.25, 0.018), (4.0, 0.20, 0.022), (5.1, 0.6, 0.02), (2.2, 0.45, 0.018)):
    r = 0.235 if z > 0.17 else 0.30
    b = kit.prism("barnacle", 6, s, s * 0.55, s * 0.9, x=math.cos(a) * r, y=math.sin(a) * r, z=z - s * 0.4)
    b.data.transform(Matrix.Translation((-math.cos(a) * r, -math.sin(a) * r, -(z - s * 0.4))))
    b.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
    b.data.transform(Matrix.Rotation(a, 4, "Z"))
    b.data.transform(Matrix.Translation((math.cos(a) * r, math.sin(a) * r, z)))
    pal.paint(b, "barnacle"); parts.append(b)

# ---- lantern on top (z from 0.80)
Z = 0.80
p = kit.prism("lbase", 4, 0.21, 0.19, 0.05, z=Z, rot=math.pi / 4); kit.bevel_mod(p, 0.008); pal.paint(p, "brass_dk"); parts.append(p)
H = 0.26
half = 0.115
for sx in (-1, 1):  # corner posts
    for sy in (-1, 1):
        c = kit.box("post", 0.035, 0.035, H, x=sx * half, y=sy * half, z=Z + 0.05, bevel=0.006)
        pal.paint(c, "brass"); parts.append(c)
for zz in (Z + 0.05, Z + 0.05 + H - 0.03):  # rails top and bottom
    for (x, y, sx, sy) in ((0, -half, 2 * half, 0.03), (0, half, 2 * half, 0.03), (-half, 0, 0.03, 2 * half), (half, 0, 0.03, 2 * half)):
        r = kit.box("rail", sx, sy, 0.03, x=x, y=y, z=zz, bevel=0.005); pal.paint(r, "brass"); parts.append(r)
# a thin cross bar on each pane
for (x, y, sx, sy) in ((0, -half, 0.018, 0.02), (0, half, 0.018, 0.02), (-half, 0, 0.02, 0.018), (half, 0, 0.02, 0.018)):
    r = kit.box("bar", sx, sy, H - 0.04, x=x, y=y, z=Z + 0.07); pal.paint(r, "brass_dk"); parts.append(r)
# roof: a stepped pyramid with a ring on top
p = kit.prism("eave", 4, 0.2, 0.2, 0.03, z=Z + 0.05 + H, rot=math.pi / 4); kit.bevel_mod(p, 0.008); pal.paint(p, "brass_dk"); parts.append(p)
p = kit.prism("roof", 4, 0.19, 0.04, 0.10, z=Z + 0.08 + H, rot=math.pi / 4); kit.bevel_mod(p, 0.006); pal.paint(p, "brass"); parts.append(p)
p = kit.prism("knob", 8, 0.035, 0.03, 0.03, z=Z + 0.18 + H); pal.paint(p, "brass_dk"); parts.append(p)
t = kit.torus("ring", 0.04, 0.012, z=Z + 0.24 + H, major=10, minor=4, rot=Matrix.Rotation(math.pi / 2, 3, "X"))
pal.paint(t, "brass"); parts.append(t)
# candle
p = kit.prism("candle", 10, 0.055, 0.052, 0.12, z=Z + 0.05); pal.paint(p, "candle"); parts.append(p)
d = kit.sphere("drip", 0.03, x=0.04, y=-0.03, z=Z + 0.15, seg=6, rings=4, sz=1.4); pal.paint(d, "wax"); parts.append(d)
p = kit.prism("wick", 4, 0.006, 0.006, 0.02, z=Z + 0.17); pal.paint(p, "wick"); parts.append(p)
f = kit.sphere("flame", 0.025, z=Z + 0.205, seg=8, rings=5, sz=1.7); pal.paint(f, "flame"); parts.append(f)

for o in parts:
    kit.apply_all(o)
for o in parts:
    for idx, key in [(None, None)]:
        pass
# emissive swatches are painted with the same UVs, so the glow image lines up
solid = kit.join(parts, "lamp")
kit.smooth(solid, 35)

# glass: four teal panes, a second, see-through material
panes = []
for (x, y, sx, sy) in ((0, -half, 2 * half - 0.02, 0.008), (0, half, 2 * half - 0.02, 0.008),
                       (-half, 0, 0.008, 2 * half - 0.02), (half, 0, 0.008, 2 * half - 0.02)):
    g = kit.box("pane", sx, sy, H - 0.05, x=x, y=y, z=Z + 0.075); pal.paint(g, "teal"); panes.append(g)
glass = kit.join(panes, "lamp_glass")

mat = kit.material("lamp", pal.image, emission_image=glow.image, emission_strength=2.5)
gmat = kit.material("lamp_glass", pal.image, emission_image=glow.image, emission_strength=0.8, alpha=0.45, rough=0.2)
solid.data.materials.append(mat)
glass.data.materials.append(gmat)
glass.parent = solid

pal.save(os.path.join(out, "lamp_colour.png"))
glow.save(os.path.join(out, "lamp_glow.png"))

# lamp sits on the floor, centred, front to -Y (exports as +Z)
lo = min(v.co.z for v in solid.data.vertices)
hi = max(v.co.z for v in solid.data.vertices)
k = 1.2 / (hi - lo)
for o in (solid, glass):
    o.data.transform(Matrix.Scale(k, 4))
print("scaled by %.3f" % k)
print("height %.3f m, triangles %d + %d glass" % (hi - lo, kit.tris(solid), kit.tris(glass)))

bpy.ops.object.select_all(action="SELECT")
glb = os.path.join(out, "lamp.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_image_format="AUTO")
kit.name_images(glb)
print("wrote %s (%.0f KB)" % (glb, os.path.getsize(glb) / 1024))

# previews
floor = kit.box("floor", 4, 4, 0.02, z=-0.02)
fm = bpy.data.materials.new("floor"); fm.diffuse_color = (0.2, 0.25, 0.26, 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.16, 0.17, 1)
floor.data.materials.append(fm)
kit.render_views(os.path.join(out, "preview_lamp"), target_z=0.6, dist=3.2, views=((30, 22), (210, 22)))
