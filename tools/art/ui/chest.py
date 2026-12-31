"""Builds the chest that is opened at the end of a run: a body and a lid that turns on its hinge.

    python tools/art/ui/chest.py game/assets/ui/scene

Writes chest.glb with two meshes, "body" and "lid", coloured by vertex; the lid's origin is its hinge.
"""
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix, noise

out = sys.argv[1]
rnd = random.Random(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
W, D, H = 2.3, 1.42, .92   # wide, deep, high


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


WOOD = [rgb(c) for c in ('6E4526', '7D5230', '5D3A20', '744A2B')]
IRON, BRASS, DARK, GOLD = rgb('4C5A5E'), rgb('C08A3C'), rgb('1C1512'), rgb('F0B848')


class Part:
    def __init__(self, name):
        self.name = name; self.bm = bmesh.new(); self.col = self.bm.loops.layers.color.new('Color')

    def put(self, src, color, mx, metal=0.0, wear=.16):
        """Adds a small mesh, coloured, with wear along its edges and dirt in its low places."""
        src.transform(mx); src.normal_update()
        me = bpy.data.meshes.new('t'); src.to_mesh(me); src.free()
        start = len(self.bm.faces); self.bm.from_mesh(me); bpy.data.meshes.remove(me); self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[start:]:
            small = f.calc_area() < .004
            for l in f.loops:
                n = noise.noise(l.vert.co * 5.0) * .5 + noise.noise(l.vert.co * Vector((2, 14, 14))) * .5
                k = 1.0 + n * wear * 1.6 + (.35 if small else 0.0) * wear * 3
                l[self.col] = (*(min(1.0, max(0.0, c * k)) for c in color), metal)

    def box(self, color, at, size, bevel=.02, metal=0.0, turn=0.0, axis='X', cuts=0):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
        bmesh.ops.scale(b, vec=size, verts=b.verts)
        if cuts:
            e = [e for e in b.edges if abs((e.verts[0].co - e.verts[1].co).x) > size[0] * .9]
            bmesh.ops.subdivide_edges(b, edges=e, cuts=cuts)
        bmesh.ops.bevel(b, geom=[e for e in b.edges if e.calc_face_angle(0) > .5], offset=bevel, segments=2, affect='EDGES', profile=.6)
        self.put(b, color, Matrix.Translation(at) @ Matrix.Rotation(turn, 4, axis), metal)

    def ball(self, color, at, r, metal=1.0, flat=1.0):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=10, v_segments=6, radius=r)
        bmesh.ops.scale(b, vec=(1, flat, 1), verts=b.verts); self.put(b, color, Matrix.Translation(at), metal, .1)

    def arch(self, color, x0, x1, r0, r1, bevel, metal=0.0, n=14, a0=0.0, a1=math.pi):
        """A stretch of the lid's curve: from x0 to x1, between two radii, squashed to the lid's shape."""
        b = bmesh.new(); rows = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            c, s = math.cos(a), math.sin(a) * .86
            rows.append([b.verts.new((x, c * r, s * r)) for x, r in ((x0, r0), (x1, r0), (x1, r1), (x0, r1))])
        for i in range(n):
            for k in range(4):
                b.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % 4], rows[i][(k + 1) % 4]))
        b.faces.new(rows[0]); b.faces.new(rows[-1][::-1]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        bmesh.ops.bevel(b, geom=[e for e in b.edges if e.calc_face_angle(0) > .6], offset=bevel, segments=2, affect='EDGES', profile=.6)
        self.put(b, color, Matrix(), metal)

    def make(self, at=(0, 0, 0)):
        me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); o = bpy.data.objects.new(self.name, me); sc.collection.objects.link(o); o.location = at
        for p in me.polygons:
            p.use_smooth = False
        return o


body = Part('body')
# planks: front and back, sides, floor
for k in range(4):
    z = .12 + (k + .5) * (H - .12) / 4; h = (H - .12) / 4 - .012
    for y in (-D / 2 + .05, D / 2 - .05):
        body.box(rnd.choice(WOOD), (0, y, z), (W - .06, .1, h), .018, cuts=5)
    for x in (-W / 2 + .05, W / 2 - .05):
        body.box(rnd.choice(WOOD), (x, 0, z), (.1, D - .16, h), .018)
body.box(WOOD[2], (0, 0, .1), (W - .1, D - .1, .1), .02); body.box(DARK, (0, 0, .34), (W - .2, D - .2, .06), .01)
# iron: base, bands, corners, rim
body.box(IRON, (0, 0, .06), (W + .06, D + .06, .12), .03, 1.0)
for x in (-.68, .68):
    for y in (-D / 2 - .015, D / 2 + .015):
        body.box(IRON, (x, y, H / 2 + .04), (.17, .05, H - .06), .014, 1.0)
        for z in (.22, .5, .78):
            body.ball(BRASS, (x, y + math.copysign(.03, y), z), .034, 1.0, .6)
for x in (-W / 2, W / 2):
    for y in (-D / 2, D / 2):
        body.box(BRASS, (x * .995, y * .99, H / 2 + .02), (.13, .13, H - .02), .03, 1.0)
        body.ball(BRASS, (x, y, .06), .11)
for y in (-D / 2, D / 2):
    body.box(BRASS, (0, y, H - .035), (W, .08, .07), .018, 1.0)
for x in (-W / 2, W / 2):
    body.box(BRASS, (x, 0, H - .035), (.08, D, .07), .018, 1.0)
    # a rope handle on its two rings
    for y in (-.24, .24):
        body.ball(IRON, (x + math.copysign(.05, x), y, .62), .06)
    for i in range(9):
        a = math.pi * i / 8; body.ball(rgb('B89A6A'), (x + math.copysign(.08, x), math.cos(a) * .24, .62 - math.sin(a) * .2), .048, 0.0)
# the lock: an octagon plate with a keyhole
body.box(BRASS, (0, -D / 2 - .04, .68), (.42, .06, .4), .05, 1.0); body.box(IRON, (0, -D / 2 - .075, .66), (.24, .03, .24), .03, 1.0)
body.ball(DARK, (0, -D / 2 - .09, .69), .04, 0.0, .4); body.box(DARK, (0, -D / 2 - .09, .63), (.03, .02, .1), .004)
# what lies in it, heaped: coin
for i in range(170):
    a = rnd.uniform(0, math.tau); r = math.sqrt(rnd.random()); x, y = math.cos(a) * r * .95, math.sin(a) * r * .5
    z = .42 + .34 * (1 - r * r) + rnd.uniform(-.03, .03)
    b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=10, radius1=.085, radius2=.085, depth=.022)
    body.put(b, GOLD, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rnd.uniform(-.7, .7), 4, 'X') @ Matrix.Rotation(rnd.uniform(-.7, .7), 4, 'Y'), 1.0, .3)

lid = Part('lid')
R = D / 2
for i in range(7):   # staves along the curve
    a0, a1 = math.pi * i / 7 + .012, math.pi * (i + 1) / 7 - .012
    lid.arch(WOOD[(i * 2 + i // 3) % 4], -W / 2 + .06, W / 2 - .06, R - .1, R, .014, n=3, a0=a0, a1=a1)
for x in (-W / 2 + .03, W / 2 - .03):
    b = bmesh.new(); vs = [b.verts.new((x, math.cos(math.pi * i / 16) * (R - .04), math.sin(math.pi * i / 16) * .86 * (R - .04))) for i in range(17)]; b.faces.new(vs); r = bmesh.ops.extrude_face_region(b, geom=b.faces[:]); bmesh.ops.translate(b, vec=(math.copysign(-.07, x), 0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    lid.put(b, WOOD[2], Matrix())
for x in (-.68, .68):
    lid.arch(IRON, x - .085, x + .085, R - .02, R + .035, .014, 1.0)
    for i in range(1, 6):
        a = math.pi * i / 6; lid.ball(BRASS, (x, math.cos(a) * (R + .04), math.sin(a) * .86 * (R + .04)), .036, 1.0)
for x0 in (-W / 2 - .02, W / 2 - .1):
    lid.arch(BRASS, x0, x0 + .12, R - .06, R + .045, .02, 1.0)
for y in (-R, R):
    lid.box(BRASS, (0, y, .035), (W, .09, .07), .018, 1.0)
lid.box(BRASS, (0, -R - .06, .02), (.24, .06, .3), .04, 1.0)   # the hasp
for v in lid.bm.verts:
    v.co.y -= R   # so that it turns on its back edge
o1, o2 = body.make(), lid.make((0, R, H))
for o in (o1, o2):
    m = bpy.data.materials.new('chest'); o.data.materials.append(m)
print('triangles', [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (o1, o2)])
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'chest.glb'), export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_animations=False)
