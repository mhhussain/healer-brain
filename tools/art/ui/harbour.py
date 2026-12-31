"""Builds Tollhaven's harbour by night, for behind the menus and for the dungeon cards.

    python tools/art/ui/harbour.py game /tmp/harbour           # the scene: models with their light painted in
    python tools/art/ui/harbour.py cards /tmp/harbour          # the two cards' pictures
    python tools/art/ui/harbour.py look /tmp/harbour           # a quick look from the title's camera

x runs to the right, y away from the viewer, z up, in metres. The quay the party stands on is at the
middle; the town is across the water. All the light is worked out here and painted into the
pictures the models wear, so the game draws them with no lights at all.
"""
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import numpy as np

mode, work = sys.argv[1], sys.argv[2]
os.makedirs(work, exist_ok=True)
rnd = random.Random(11)


def rgb(h, k=1.0):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92) * k for v in c]


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'Standard'

# ---------- materials: a colour, a lighter one it is brushed with, and green where the tide reaches
MATS = {
    'wood': ('2E2018', '6E4E34'), 'plank': ('4A3626', 'A07C56'), 'beam': ('1E1612', '4A3626'), 'drift': ('6A5840', 'B89C74'),
    'plaster': ('8A8468', 'E0D6B4'), 'plaster2': ('6A7A74', 'B4C4B4'), 'plaster3': ('8E6A52', 'D8A884'), 'stone': ('3E4C50', '8C9C9C'), 'rock': ('1C282C', '4C5C5C'),
    'slate': ('1E3A44', '4C7884'), 'tile': ('5A2A1E', 'B05E3E'), 'moss': ('1C3A2C', '4C8458'), 'iron': ('20282C', '56646A'), 'brass': ('7A5A28', 'E0B050'),
    'rope': ('6A5234', 'CDA66E'), 'red': ('6E2620', 'C8503A'), 'teal': ('1E5A58', '4EA094'), 'white': ('A8A48E', 'F0EAD0'), 'sail': ('8A7E64', 'E0D2AC'),
}
GLOW = {'lit': ('FFB347', 5.0), 'lamp': ('FFC86A', 26.0), 'drowned': ('5FE3D0', 5.0), 'beacon': ('FFE2A0', 30.0), 'dim': ('C8752A', 1.4)}
if mode == 'cards':   # seen by a camera, not baked: less, or they burn out
    GLOW.update(drowned=('4FD8C4', 1.15), lamp=('FFB84E', 2.6), lit=('FFA83E', 1.7), dim=('C06A24', .9))
_m = {}


def mat(name):
    if name in _m:
        return _m[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    if name in GLOW:
        c, k = GLOW[name]
        b.inputs['Base Color'].default_value = (*rgb(c), 1); b.inputs['Emission Color'].default_value = (*rgb(c), 1); b.inputs['Emission Strength'].default_value = k
    else:
        a, c = MATS[name]
        geo = n.new('ShaderNodeNewGeometry'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .9; no.inputs['Detail'].default_value = 8; no.inputs['Roughness'].default_value = .65
        l.new(geo.outputs['Position'], no.inputs['Vector'])
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .66
        r.color_ramp.elements[0].color = (*rgb(a), 1); r.color_ramp.elements[1].color = (*rgb(c), 1); l.new(no.outputs['Fac'], r.inputs[0])
        sep = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'], sep.inputs[0])
        rg = n.new('ShaderNodeMapRange'); rg.inputs[1].default_value = 1.6; rg.inputs[2].default_value = .2; l.new(sep.outputs[2], rg.inputs[0])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*rgb('24483A'), 1)
        l.new(rg.outputs[0], mx.inputs[0]); l.new(r.outputs[0], mx.inputs[6]); l.new(mx.outputs[2], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .75
    _m[name] = m
    return m


# ---------- shapes gathered into meshes

class Pile:
    def __init__(self, name):
        self.name, self.b, self.mats = name, bmesh.new(), []
        self.sway, self.layer = 0.0, self.b.verts.layers.float_color.new('Color')   # red: what rocks on the water, and when

    def idx(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def add(self, verts, faces, m, mx=None):
        i = self.idx(m); vs = [self.b.verts.new((mx or Matrix()) @ Vector(v)) for v in verts]
        for v in vs:
            v[self.layer] = (self.sway, 0, 0, 1)
        for f in faces:
            fc = self.b.faces.new([vs[k] for k in f]); fc.material_index = i

    def box(self, m, at, size, mx=None, turn=0.0, tilt=0.0, taper=1.0):
        x, y, z = [s / 2 for s in size]; t = taper
        v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * t, -y * t, z), (x * t, -y * t, z), (x * t, y * t, z), (-x * t, y * t, z)]
        M = (mx or Matrix()) @ Matrix.Translation(at) @ Euler((0, tilt, turn)).to_matrix().to_4x4()
        self.add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, M)

    def tube(self, m, prof, at=(0, 0, 0), n=12, mx=None):
        """A profile of (radius, height) turned about z."""
        v, f = [], []
        for r, z in prof:
            v += [(r * math.cos(k / n * math.tau), r * math.sin(k / n * math.tau), z) for k in range(n)]
        for i in range(len(prof) - 1):
            f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
        f += [tuple(range((len(prof) - 1) * n, len(prof) * n)), tuple(reversed(range(n)))]
        self.add(v, f, m, (mx or Matrix()) @ Matrix.Translation(at))

    def pole(self, m, a, b, r=.08, n=7, r2=None, mx=None):
        a, b = Vector(a), Vector(b); d = b - a
        M = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        self.tube(m, [(r, 0), (r2 if r2 is not None else r, d.length)], n=n, mx=(mx or Matrix()) @ M)

    def make(self):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.b, faces=self.b.faces[:])
        self.b.to_mesh(me); self.b.free()
        for m in self.mats:
            me.materials.append(mat(m))
        o = bpy.data.objects.new(self.name, me); sc.collection.objects.link(o)
        return o


def point(at, power, color='FFB45A', size=.25):
    d = bpy.data.lights.new('p', 'POINT'); d.energy = power; d.color = rgb(color); d.shadow_soft_size = size
    o = bpy.data.objects.new('p', d); o.location = at; sc.collection.objects.link(o); return o


# ---------- the town

def house(P, x, y, z, w, d, h, turn=0.0, roof='slate', wall='plaster', lit=.6, lean=0.0, jetty=.25, steep=1.15):
    """A leaning gabled house: stone foot, one or more floors each a little wider, timbers, windows."""
    M = Matrix.Translation((x, y, z)) @ Euler((0, lean, turn)).to_matrix().to_4x4()
    P.box('stone', (0, 0, .55), (w + .15, d + .15, 1.3), M)
    floors = max(1, round((h - 1.0) / 2.3)); fh = (h - 1.0) / floors; top = 1.1
    for f in range(floors):
        ww, dd = w + f * jetty, d + f * jetty; zz = 1.1 + f * fh
        P.box(wall, (0, 0, zz + fh / 2), (ww, dd, fh), M)
        for s in (-1, 1):   # corner posts and floor beams
            P.box('beam', (s * ww / 2, -dd / 2, zz + fh / 2), (.2, .2, fh), M)
        P.box('beam', (0, -dd / 2, zz + .05), (ww + .25, .24, .2), M)
        k = max(2, int(ww / 1.5))
        for i in range(k):
            wx = (i + .5) / k * ww - ww / 2
            if f == 0 and i == k // 2:
                P.box('wood', (wx, -dd / 2 - .04, zz + .72), (.95, .12, 1.75), M); P.box('beam', (wx, -dd / 2 - .08, zz + 1.68), (1.2, .2, .16), M)
                continue
            on = rnd.random() < lit
            P.box('beam', (wx, -dd / 2 - .03, zz + fh * .52), (.86, .12, 1.12), M)
            P.box(('lit' if rnd.random() < .7 else 'dim') if on else 'iron', (wx, -dd / 2 - .07, zz + fh * .52), (.64, .1, .9), M)
            P.box('beam', (wx, -dd / 2 - .12, zz + fh * .52), (.06, .06, .9), M); P.box('beam', (wx, -dd / 2 - .12, zz + fh * .52), (.64, .06, .06), M)
        top = zz + fh
    ww, dd = w + (floors - 1) * jetty, d + (floors - 1) * jetty
    rh = ww * .5 * steep; o = .35; e = .18
    # the gable faces the water
    P.add([(-ww / 2, -dd / 2, top), (ww / 2, -dd / 2, top), (0, -dd / 2, top + rh), (-ww / 2, dd / 2, top), (ww / 2, dd / 2, top), (0, dd / 2, top + rh)],
          [(0, 1, 2), (5, 4, 3)], wall, M)
    for s in (-1, 1):
        a, b = Vector((s * (ww / 2 + o), 0, top - o * steep)), Vector((0, 0, top + rh + .1)); L = (b - a).length; ang = math.atan2(b.z - a.z, b.x - a.x)
        n = 3
        for i in range(n):   # courses of slates, each lying over the one below
            c = a.lerp(b, (i + .5) / n)
            P.box(roof, (c.x, 0, c.z + .05), (L / n + .12, dd + .9 - i * .02, e), M @ Matrix.Translation((0, 0, 0)), tilt=-ang + (.045 if s < 0 else -.045))
        P.box('beam', ((a.x + b.x) / 2, -dd / 2 - .42, (a.z + b.z) / 2 + .02), (L, .12, .24), M, tilt=-ang)
    if rh > 1.6:
        P.box('beam', (0, -dd / 2 - .03, top + rh * .36), (.7, .1, .8), M); P.box('lit' if rnd.random() < lit else 'iron', (0, -dd / 2 - .07, top + rh * .36), (.5, .1, .6), M)
    P.box('stone', (ww * .24, dd * .2, top + rh * .85), (.6, .6, 1.5), M); P.box('beam', (ww * .24, dd * .2, top + rh * .85 + .8), (.78, .78, .14), M)


def rocks(P, x, y, z, r, n, m='rock', flat=.6):
    for i in range(n):
        a, d = rnd.uniform(0, math.tau), r * math.sqrt(rnd.random()); s = rnd.uniform(.5, 1.2) * r * .45
        M = Matrix.Translation((x + d * math.cos(a), y + d * math.sin(a), z)) @ Euler((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, 3))).to_matrix().to_4x4()
        P.box(m, (0, 0, 0), (s * 1.3, s, s * flat * 1.4), M, taper=rnd.uniform(.5, .8))


def lamppost(P, x, y, z, h=2.6, power=130, big=1.0, arm=None):
    P.pole('iron', (x, y, z), (x, y, z + h), .07 * big, 8, .05 * big); P.tube('iron', [(.2 * big, 0), (.12 * big, .25), (.08 * big, .5)], (x, y, z), 8)
    lx = x
    if arm:
        P.pole('iron', (x, y, z + h), (x + arm, y, z + h + .1), .04 * big, 6); lx = x + arm; h -= .55 * big
    lantern(P, lx, y, z + h, big, power)


LAMPS = []


def lantern(P, x, y, z, s=1.0, power=130):
    LAMPS.append((x, y, z + .3 * s, s))
    P.tube('iron', [(.2 * s, 0), (.22 * s, .06 * s), (.14 * s, .1 * s)], (x, y, z), 6)
    P.tube('lamp', [(.13 * s, .1 * s), (.17 * s, .3 * s), (.15 * s, .5 * s)], (x, y, z), 6)
    P.tube('iron', [(.24 * s, .5 * s), (.16 * s, .64 * s), (.03 * s, .78 * s)], (x, y, z), 6)
    for k in range(6):
        a = k / 6 * math.tau
        P.pole('iron', (x + .19 * s * math.cos(a), y + .19 * s * math.sin(a), z + .06 * s), (x + .19 * s * math.cos(a), y + .19 * s * math.sin(a), z + .52 * s), .014 * s, 4)
    if power:
        point((x, y - .34 * s, z + .12 * s), power * 2.2, size=.3)   # just clear of the glass


def boat(P, x, y, turn, L=5.0, mast=True, hull='teal', lamp=True, z=0.0):
    M = Matrix.Translation((x, y, z)) @ Euler((0, 0, turn)).to_matrix().to_4x4()
    n = 9; ribs = []
    for i in range(n):
        t = i / (n - 1); k = math.sin(t * math.pi) ** .55 * (1 if t < .5 else .5 + .5 * math.sin(t * math.pi) ** .5); w = max(.06, .95 * k) * L / 5
        up = .75 + .5 * abs(t - .45) ** 1.6 * 2.4
        ribs.append([(L * (t - .5), -w, up), (L * (t - .5), -w * .72, .12), (L * (t - .5), 0, -.25), (L * (t - .5), w * .72, .12), (L * (t - .5), w, up)])
    v = [p for r in ribs for p in r]; f = []
    for i in range(n - 1):
        for k in range(4):
            f.append((i * 5 + k, i * 5 + k + 1, (i + 1) * 5 + k + 1, (i + 1) * 5 + k))
    P.add(v, f, hull, M)
    for i in range(n - 1):
        for k in (0, 4):
            P.pole('drift', ribs[i][k], ribs[i + 1][k], .07, 5, mx=M)
    P.box('plank', (0, 0, .5), (L * .7, 1.3 * L / 5, .06), M)
    for t in (-.2, .12):
        P.box('drift', (L * t, 0, .8), (.3, 1.6 * L / 5, .07), M)
    if mast:
        P.pole('drift', (L * .08, 0, .3), (L * .08, 0, L * .95), .08, 7, .045, M); P.pole('drift', (L * .08, 0, L * .3), (-L * .45, 0, L * .36), .05, 6, .035, M)
        P.tube('sail', [(.12, 0), (.17, .2 * L), (.1, .5 * L)], mx=M @ Matrix.Translation((L * .06, 0, L * .33)) @ Euler((0, -1.52, 0)).to_matrix().to_4x4(), n=7)
        for e in ((-L * .48, 0, 1.0), (L * .5, 0, 1.1)):
            P.pole('rope', (L * .08, 0, L * .93), e, .018, 4, mx=M)
    if lamp:
        q = M @ Vector((-L * .42, 0, 1.0)); lantern(P, q.x, q.y, q.z, .8, 40)


def lighthouse(P, x, y, z, h=15.0):
    prof = [(2.1, 0), (1.95, 1.2)]
    P.tube('stone', [(2.6, -1.5), (2.5, .3), (2.2, .6)], (x, y, z), 16)
    bands = 5
    for i in range(bands):
        a, b = i / bands, (i + 1) / bands; r = lambda t: 1.95 - .75 * t
        P.tube('white' if i % 2 == 0 else 'red', [(r(a), .5 + a * h), (r(b), .5 + b * h)], (x, y, z), 18)
    t = z + .5 + h
    P.tube('iron', [(1.3, -.25), (1.9, 0), (1.9, .18), (1.2, .2)], (x, y, t), 18)
    for k in range(14):
        a = k / 14 * math.tau; P.pole('iron', (x + 1.8 * math.cos(a), y + 1.8 * math.sin(a), t + .1), (x + 1.8 * math.cos(a), y + 1.8 * math.sin(a), t + 1.0), .03, 4)
    P.tube('iron', [(1.84, .95), (1.84, 1.03), (1.74, 1.03), (1.74, .95)], (x, y, t), 18)
    P.tube('beacon', [(.62, .5), (.7, 1.1), (.62, 1.7)], (x, y, t), 12)
    for k in range(8):
        a = k / 8 * math.tau; P.pole('iron', (x + .98 * math.cos(a), y + .98 * math.sin(a), t + .15), (x + .98 * math.cos(a), y + .98 * math.sin(a), t + 2.0), .05, 5)
    P.tube('teal', [(1.25, 2.0), (1.0, 2.35), (.4, 2.9), (.1, 3.2), (.04, 3.9)], (x, y, t), 14)
    for zz, an in ((3.5, -1.7), (7.0, -1.3), (10.5, -1.75)):
        rr = 1.98 - .75 * zz / h; P.box('lit', (x + rr * math.cos(an), y + rr * math.sin(an), z + zz), (.5, .35, .8), turn=an + math.pi / 2)
    P.box('wood', (x - .1, y - 2.05, z + 1.4), (1.0, .4, 1.9)); point((x, y - 3.2, z + 2.8), 160)
    return Vector((x, y, t + 1.1))


def abbey(P, x, y, z, s=1.0, glow='drowned'):
    """The Drowned Abbey: a long nave with its roof half gone, a crossing, and the bell tower."""
    M = Matrix.Translation((x, y, z)) @ Matrix.Scale(s, 4)
    P.box('stone', (0, 0, 3.2), (15, 5, 6.4), M)
    for i in range(6):   # buttresses and tall lit windows
        bx = -6.6 + i * 2.6
        P.box('stone', (bx - .1, -2.9, 2.9), (.6, 1.2, 5.8), M, taper=.8); P.box('stone', (bx - .1, -2.7, 6.2), (.4, .6, 1.8), M, taper=.2)
        if i < 5:
            P.box('iron', (bx + 1.2, -2.52, 3.5), (1.25, .1, 3.7), M); P.box(glow, (bx + 1.2, -2.56, 3.2), (.95, .1, 3.0), M); P.tube(glow, [(.475, -.05), (.475, .05)], mx=M @ Matrix.Translation((bx + 1.2, -2.56, 4.7)) @ Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4(), n=12)
            P.box('stone', (bx + 1.2, -2.62, 3.4), (.08, .08, 3.4), M)
    for sd in (-1, 1):   # the roof, broken off half way
        L = 8.0 if sd < 0 else 6.0; a = .82
        P.box('slate', (-7.5 + L / 2, sd * 1.35, 7.9), (L, 3.9, .25), M @ Matrix.Translation((0, 0, 0)), tilt=0) if False else P.add(
            [(-7.6, sd * 2.8, 6.3), (-7.6 + L, sd * 2.8, 6.3), (-7.6 + L - 1.0, 0, 9.6), (-7.6, 0, 9.6), (-7.6, sd * 2.6, 6.1), (-7.6 + L, sd * 2.6, 6.1), (-7.6 + L - 1.0, 0, 9.35), (-7.6, 0, 9.35)],
            [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 2, 6, 7)], 'slate', M)
    P.add([(-7.5, -2.5, 6.4), (-7.5, 2.5, 6.4), (-7.5, 0, 9.4)], [(0, 1, 2)], 'stone', M)
    for bx in (1.2, 3.4, 5.6):
        P.pole('beam', (bx, -2.5, 6.4), (bx, 0, 9.2), .14, 5, mx=M); P.pole('beam', (bx, 2.5, 6.4), (bx, 0, 9.2), .14, 5, mx=M)
    # the tower
    T = M @ Matrix.Translation((9.2, 0, 0))
    P.box('stone', (0, 0, 7), (4.6, 4.6, 14), T, taper=.92)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.box('stone', (sx * 2.2, sy * 2.2, 7.2), (.9, .9, 14.4), T, taper=.85); P.box('stone', (sx * 1.95, sy * 1.95, 15.4), (.7, .7, 2.6), T, taper=.05)
    for zz, hh in ((3.6, 3.0), (11.2, 2.8)):
        P.box('iron', (0, -2.26, zz), (1.7, .2, hh + .4), T); P.box(glow if zz < 5 else 'lamp', (0, -2.32, zz), (1.25, .2, hh), T); P.box('stone', (0, -2.4, zz), (.14, .2, hh), T)
    P.box('stone', (0, 0, 14.1), (4.9, 4.9, .4), T); P.tube('slate', [(2.0, 14.3), (.9, 18.0), (.12, 21.0)], n=4, mx=T @ Euler((0, 0, math.pi / 4)).to_matrix().to_4x4())
    P.pole('iron', (0, 0, 20.8), (0, 0, 22.4), .07, 5, mx=T); P.box('iron', (0, 0, 21.8), (.9, .12, .12), T)


def far_town():
    P = Pile('town')
    # the harbour wall and its steps
    for i in range(24):
        x = -48 + i * 4.1
        P.box('stone', (x, 45.6 + rnd.uniform(-.1, .1), .9), (4.0, 3.0, 3.6 + rnd.uniform(-.1, .1)))
        if i % 3 == 1:
            P.box('iron', (x, 44.0, .8), (1.8, .3, 1.9)); P.box('beam', (x, 43.9, 1.85), (2.3, .5, .3))
    for k in range(7):
        P.box('stone', (-6, 43.6 - k * .45, 2.4 - k * .38), (5.0, .5, .4))
    for x in range(-44, 45, 8):
        P.tube('iron', [(.22, 0), (.18, .3), (.3, .5), (.26, .62)], (x + 1.5, 44.6, 2.7), 8)
    # the ground, in terraces
    for y0, z0, w in ((50, 2.4, 100), (58, 5.2, 84), (66, 8.6, 66), (75, 12.5, 44)):
        P.box('rock', (0, y0 + 14, z0 - 5), (w, 28, 10.0))
        for i in range(int(w / 5)):
            P.box('stone', (-w / 2 + i * 5 + 2.5, y0, z0 - 1.2), (4.9, .6, 2.5 + rnd.uniform(0, .5)))
    walls, roofs = ['plaster', 'plaster2', 'plaster3', 'plaster'], ['slate', 'slate', 'tile', 'teal']
    x = -43.0
    while x < 41:   # the front row, on the quay
        w = rnd.uniform(3.6, 5.2)
        if abs(x + w / 2 + 6) > 3.4:
            house(P, x + w / 2, 50.0 + rnd.uniform(-.5, .5), 2.5, w, 5, rnd.uniform(4.6, 7.6), rnd.uniform(-.09, .09), rnd.choice(roofs), rnd.choice(walls), .72, rnd.uniform(-.045, .045))
        x += w + rnd.uniform(.5, 1.5)
    x = -36.0
    while x < 35:
        w = rnd.uniform(3.4, 4.8); house(P, x + w / 2, 59 + rnd.uniform(-.6, .6), 5.2, w, 5, rnd.uniform(4.2, 6.8), rnd.uniform(-.12, .12), rnd.choice(roofs), rnd.choice(walls), .6, rnd.uniform(-.05, .05)); x += w + rnd.uniform(.6, 2.2)
    x = -28.0
    while x < 27:
        w = rnd.uniform(3.2, 4.4); house(P, x + w / 2, 68 + rnd.uniform(-.6, .6), 8.6, w, 5, rnd.uniform(4.0, 6.0), rnd.uniform(-.12, .12), rnd.choice(roofs), rnd.choice(walls), .5, rnd.uniform(-.05, .05)); x += w + rnd.uniform(1.0, 3.4)
    for x in (-38, -25, -13, 1, 14, 27, 39):
        lamppost(P, x, 45.0, 2.6, 3.0, 300, 1.3)
    for x, y, z in ((-20, 56.2, 5.2), (4, 56.2, 5.2), (22, 56.2, 5.2), (-9, 65, 8.6), (14, 65, 8.6)):
        lamppost(P, x, y, z, 2.6, 220, 1.2)
    # a crane on the quay
    P.box('wood', (-20.5, 45.4, 4.2), (1.6, 1.6, 3.2), taper=.7); P.pole('drift', (-20.5, 45.4, 5.4), (-15.6, 42.6, 9.6), .16, 7); P.pole('rope', (-15.6, 42.6, 9.5), (-15.6, 42.6, 5.4), .035, 5); P.box('drift', (-15.6, 42.6, 5.0), (1.1, 1.1, .9))
    # the crag, and the Abbey on it
    for i in range(60):
        a = rnd.uniform(0, math.tau); r = rnd.uniform(0, 1); s = rnd.uniform(5, 11)
        P.box('rock', (-14 + 24 * r * math.cos(a), 100 + 10 * r * math.sin(a), 8 + (1 - r) * 12), (s, s, s * 1.5), turn=rnd.uniform(0, 3), taper=.6)
    P.box('rock', (-14, 100, 18), (30, 14, 9), taper=.9)
    abbey(P, -16, 99, 22, 1.0)
    # the mole and the light
    for i in range(12):
        t = i / 11; rocks(P, 47 - t * 19, 47 - t * 11, .1, 2.6, 7, 'rock'); P.box('stone', (47 - t * 19, 47 - t * 11, 1.0), (3.4, 3.2, 1.7), turn=.5)
    rocks(P, 27, 35, .1, 5.0, 16); at = lighthouse(P, 27, 35.4, 1.2, 14.5)
    # boats at their moorings, and wrecks
    for a in ((-30, 39, .3, 6, True, 'red'), (-13, 37.5, -.25, 7, True, 'teal'), (6, 39.5, .15, 5.5, True, 'drift'), (15, 33, 2.8, 4.2, False, 'red')):
        P.sway = .2 + .2 * len(LAMPS) % .8 + .1; boat(P, *a); P.sway = 0.0
    for k in range(7):
        a = k / 6; P.pole('beam', (-41 + k * 1.3, 27 - k * .3, -.4), (-41.4 + k * 1.3, 26.2 - k * .3, 1.4 + 2.2 * math.sin(a * math.pi)), .16, 6, .1)
    P.pole('beam', (-42, 27.4, .2), (-33, 25.2, .5), .24, 6)
    for x, y in ((-24, 34), (-8, 32), (1, 34), (10, 36), (20, 38), (33, 44)):
        for k in range(3):
            P.pole('wood', (x + k * .5, y + (k % 2) * .4, -.6), (x + k * .42 + .1, y + (k % 2) * .3, 2.0 + rnd.uniform(-.3, .4)), .16, 7)
        P.pole('rope', (x - .1, y, 1.4), (x + 1.2, y + .4, 1.5), .06, 5)
    # the stair street up between the houses, a lamp at its head
    for k in range(12):
        P.box('stone', (-6 + rnd.uniform(-.04, .04), 51.2 + k * .56, 2.45 + k * .23), (4.6, .62, .5 + k * .1))
    for side in (-1, 1):
        for k in range(5):
            P.box('stone', (-6 + side * 2.6, 51.4 + k * 1.4, 3.0 + k * .56), (.5, 1.36, 1.5))
    for i in range(9):
        for j in range(3):
            P.box('stone', (-14 + i * 2 + (j % 2) * .9, 57.75, 2.8 + j * .82), (1.9, .5, .76), turn=rnd.uniform(-.02, .02))
    house(P, -6.2, 62.5, 5.2, 4.6, 5, 5.0, .04, 'tile', 'plaster2', .8, .02)
    lamppost(P, -8.9, 51.4, 2.5, 2.8, 260, 1.2); lamppost(P, -3.4, 57.9, 5.1, 2.6, 260, 1.2)
    return P.make(), at


def near_quay():
    """Where the party stands: a timber quay between two great lanterns."""
    P = Pile('quay')
    n = 34
    for i in range(n):
        x = -10.2 + i * .62; L = 6.6 + rnd.uniform(-.2, .3)
        P.box('plank' if rnd.random() < .7 else 'drift', (x, .3 + rnd.uniform(-.08, .08), 1.2 + rnd.uniform(-.02, .02)), (.57, L, .12), turn=rnd.uniform(-.008, .008))
    for y in (-2.4, .4, 3.2):
        P.box('beam', (0, y, 1.0), (21.4, .3, .32))
    P.box('drift', (0, 3.55, 1.34), (21.2, .3, .2))
    for x in (-9.6, -6.4, -3.2, 0, 3.2, 6.4, 9.6):
        for y in (-2.6, 3.4):
            P.pole('wood', (x, y, -1.0), (x, y, 1.12 if y < 0 or abs(x) < 6 else 2.0), .2, 9)
    for x in (-6.4, 6.4, -9.6, 9.6):   # mooring posts with rope round them
        P.tube('rope', [(.24, 1.55), (.28, 1.62), (.24, 1.69), (.28, 1.76), (.24, 1.83)], (x, 3.4, 0), 10); P.tube('iron', [(.23, 1.98), (.2, 2.08), (.05, 2.12)], (x, 3.4, 0), 10)
    for a, b in ((-9.6, -6.4), (6.4, 9.6)):
        q = [(a + (b - a) * t, 3.4, 1.7 - .45 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 9)]
        for u, v in zip(q, q[1:]):
            P.pole('rope', u, v, .055, 6)
    for s in (-1, 1):
        lamppost(P, s * 5.35, 2.9, 1.26, 3.1, 330, 1.7, -s * .9)
    # what lies about on a quay
    def crate(x, y, z, s, t):
        M = Matrix.Translation((x, y, z)) @ Euler((0, 0, t)).to_matrix().to_4x4(); P.box('drift', (0, 0, s / 2), (s, s, s), M)
        for a in (-1, 1):
            for b in (-1, 1):
                P.box('wood', (a * s / 2, b * s / 2, s / 2), (.1, .1, s + .04), M); P.box('wood', (0, b * s / 2, s / 2 + a * (s / 2 - .05)), (s + .04, .08, .1), M); P.box('wood', (b * s / 2, 0, s / 2 + a * (s / 2 - .05)), (.08, s + .04, .1), M)
    def barrel(x, y, s=1.0, m='plank', z=1.26):
        P.tube(m, [(.3 * s, 0), (.38 * s, .25 * s), (.41 * s, .5 * s), (.38 * s, .75 * s), (.3 * s, 1.0 * s)], (x, y, z), 14)
        for h, r in ((.16, .365), (.36, .405), (.64, .405), (.84, .365)):
            P.tube('iron', [(r * s, (h - .03) * s), (r * s + .015, h * s), (r * s, (h + .03) * s)], (x, y, z), 14)
    crate(-7.4, 1.9, 1.26, 1.1, .2); crate(-8.7, 2.3, 1.26, .9, -.3); crate(-7.6, 2.0, 2.36, .75, .55); barrel(-6.4, 1.4, 1.0); barrel(-9.1, .9, .95, 'drift')
    barrel(7.0, 2.2, 1.1); barrel(7.95, 1.8, 1.0, 'drift'); barrel(7.5, 1.0, .9); crate(9.0, 2.3, 1.26, 1.15, -.15)
    for k in range(5):   # a coil of rope
        P.tube('rope', [(.42 - k * .02, k * .1), (.5 - k * .02, k * .1 + .05), (.42 - k * .02, k * .1 + .1), (.3, k * .1 + .05)], (-5.0, 2.2, 1.26), 16)
    # crab pots
    for x, y, z in ((8.9, .7, 1.26), (9.5, 1.2, 1.26), (9.1, 1.0, 1.86)):
        for t in np.linspace(0, math.pi, 7):
            P.pole('drift', (x - .45, y + .34 * math.cos(t), z + .05 + .5 * math.sin(t)), (x + .45, y + .34 * math.cos(t), z + .05 + .5 * math.sin(t)), .022, 4)
        for e in (-.45, 0, .45):
            q = [(x + e, y + .36 * math.cos(t), z + .05 + .52 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]
            for u, v in zip(q, q[1:]):
                P.pole('wood', u, v, .03, 4)
    # an anchor leaning on the crates
    P.pole('iron', (-6.7, .7, 1.35), (-7.0, 1.3, 2.9), .07, 7); P.pole('iron', (-7.35, 1.15, 2.6), (-6.55, 1.25, 2.62), .05, 6)
    q = [(-6.72 + .62 * math.cos(t), .68 + .08 * abs(math.cos(t)), 1.72 + .42 * math.sin(t)) for t in np.linspace(math.pi * 1.05, math.pi * 1.95, 9)]
    for u, v in zip(q, q[1:]):
        P.pole('iron', u, v, .07, 6)
    o = P.make()
    return o


def lights():
    sc.cycles.sample_clamp_indirect = 3; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*rgb('2F6272'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .30
    d = bpy.data.lights.new('moon', 'SUN'); d.energy = 1.15; d.color = rgb('A8DCE8'); d.angle = .05
    o = bpy.data.objects.new('moon', d); o.rotation_euler = (math.radians(-52), math.radians(-30), 0); sc.collection.objects.link(o)
    # a cold wash on the faces the viewer sees
    d = bpy.data.lights.new('fill', 'SUN'); d.energy = .32; d.color = rgb('6FB4C4'); o = bpy.data.objects.new('fill', d); o.rotation_euler = (math.radians(58), 0, math.radians(18)); sc.collection.objects.link(o)


def camera(at, look, lens):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = lens; cam.location = at; cam.data.clip_end = 600
    cam.rotation_euler = (Vector(look) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(cam); sc.camera = cam


def sea(size=400, rough=.12):
    me = bpy.data.meshes.new('sea'); me.from_pydata([(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('sea', me); sc.collection.objects.link(o)
    m = bpy.data.materials.new('sea'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb('0A2A34'), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .8
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .55; no.inputs['Detail'].default_value = 5; mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 2.6, 1); tc = n.new('ShaderNodeTexCoord')
    l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], no.inputs[0]); bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .5; l.new(no.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    me.materials.append(m); return o


def shot(path, w, h, samples):
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.cycles.samples = samples; sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def bake(o, size, samples, name):
    """Works out all the light falling on a model and paints it into one picture."""
    import cv2
    from PIL import Image
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0016, area_weight=0.0); bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new(name, size, size)
    for m in o.data.materials:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m.node_tree.nodes.active = t
    sc.cycles.samples = samples; sc.render.bake.margin = 6
    bpy.ops.object.bake(type='COMBINED')
    a = np.array(img.pixels[:], dtype=np.float32).reshape(size, size, 4)[::-1, :, :3]
    a = np.clip(a, 0, 1)
    a = np.where(a > .0031308, 1.055 * a ** (1 / 2.4) - .055, a * 12.92).astype(np.float32)
    # smooth what little noise is left, as a brush would
    b = cv2.bilateralFilter(a, 5, .08, 2.2)
    Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(work, name + '.png'))
    for m in list(o.data.materials):
        pass
    plain = bpy.data.materials.new(name); o.data.materials.clear(); o.data.materials.append(plain)
    for p in o.data.polygons:
        p.material_index = 0
    o.select_set(False)


lights()
if mode in ('game', 'look'):
    town, beacon = far_town(); quay = near_quay()
    print('triangles', sum(len(p.vertices) - 2 for p in town.data.polygons), sum(len(p.vertices) - 2 for p in quay.data.polygons), 'beacon', tuple(beacon))
    if mode == 'look':
        sea(); camera((-1.5, -15, 5.2), (3, 40, 9.0), 40); shot(os.path.join(work, 'look.png'), 960, 540, 24)
        camera((0, -9.5, 3.2), (0, 6, 2.3), 38); shot(os.path.join(work, 'look2.png'), 960, 540, 24)
    else:
        bake(quay, 2048, 110, 'quay'); bake(town, 2048, 72, 'town')
        bpy.ops.object.select_all(action='DESELECT'); town.select_set(True); quay.select_set(True)
        for i, (x, y, z, k) in enumerate(LAMPS + [(*beacon, 4.0)]):   # where the lamps are, for the game to put a halo on each
            e = bpy.data.objects.new('lamp_%d' % i if i < len(LAMPS) else 'beacon', None); e.location = (x, y, z); e.scale = (k,) * 3; sc.collection.objects.link(e); e.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(work, 'harbour.glb'), use_selection=True, export_materials='PLACEHOLDER', export_normals=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_animations=False)


def paint(name, moon):
    """Finishes a card: a sky with a moon, mist lying on the water, and brush marks over it all."""
    import cv2
    from PIL import Image
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from icon_kit import kuwahara
    im = np.asarray(Image.open(os.path.join(work, name + '_raw.png')).convert('RGBA')).astype(np.float32) / 255
    h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); y /= h; xx = x / h
    r = np.random.default_rng(3)
    cloud = sum(cv2.resize(r.random((a, a * 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * k for a, k in ((3, .5), (7, .3), (17, .2)))
    low, high = np.array([.16, .38, .42]), np.array([.02, .07, .11])
    sky = high + (low - high) * np.clip(y / .75, 0, 1)[..., None] ** 1.3
    d = np.hypot(xx - moon[0], y - moon[1])
    sky += np.exp(-d * 4.5)[..., None] * np.array([.2, .34, .33]) + np.exp(-d * 13)[..., None] * np.array([.3, .36, .3])
    veil = np.clip((cloud - .46) * 4, 0, 1)
    sky = sky * (1 - .4 * veil[..., None]) + np.array([.12, .25, .28]) * (.4 * veil * (1 + 2 * np.exp(-d * 4)))[..., None]
    disc = np.clip((moon[2] - d) * h / 2, 0, 1)
    sky = sky * (1 - disc[..., None]) + np.array([.93, .95, .82]) * (disc * (1 - .35 * veil))[..., None]
    a = im[..., 3:]; c = sky * (1 - a) + np.clip((im[..., :3] - .5) * 1.1 + .55, 0, 1) * a
    mist = np.exp(-((y - moon[3]) / .1) ** 2) * (.25 + .6 * cloud)
    c = c * (1 - .5 * mist[..., None]) + np.array([.32, .55, .58]) * .5 * mist[..., None]
    hot = np.clip(c - .74, 0, 1) * 2; hot[..., 2] *= .6
    c = kuwahara(c.astype(np.float32), 4)
    c = c + cv2.GaussianBlur(hot, (0, 0), 8) * .5 + cv2.GaussianBlur(hot, (0, 0), 34) * .8
    g = np.array([1.02, 1.0, .97])
    Image.fromarray((np.clip(c * g, 0, 1) * 255).astype(np.uint8)).save(os.path.join(work, name + '.png'))


if mode == 'cards':
    sc.render.film_transparent = True
    if len(sys.argv) < 4 or 'tollhaven' in sys.argv:
        far_town(); sea()
        camera((13, 8.5, 3.4), (9.5, 45, 8.6), 36); shot(os.path.join(work, 'tollhaven_raw.png'), 1280, 720, 40); paint('tollhaven', (.5, .2, .075, .74))
        bpy.ops.object.select_all(action='SELECT'); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'MESH' or o.type == 'CAMERA' or (o.type == 'LIGHT' and o.data.type == 'POINT')]
    if len(sys.argv) < 4 or 'abbey' in sys.argv:
        rnd.seed(5)
        P = Pile('abbey')
        for i in range(70):
            a = rnd.uniform(0, math.tau); q = math.sqrt(rnd.random()); s = rnd.uniform(3, 7)
            P.box('rock', (17 * q * math.cos(a), 42 + 9 * q * math.sin(a), -1.5 + (1 - q) * 3.6), (s, s, s * 1.2), turn=rnd.uniform(0, 3), taper=.65)
        P.box('stone', (0, 42, 3.0), (27, 11, 2.4))
        abbey(P, -1.5, 42, 4.0, 1.0)
        # the gatehouse and the drowned causeway up to it, its lamps still burning
        for k in range(15):
            x, y = -9 + k * 1.05, 34.5 - k * 2.0
            P.box('stone', (x, y, .25 + .1 * math.sin(k)), (3.6, 2.5, .8), turn=-.48 + rnd.uniform(-.04, .04))
            if k % 3 == 1:
                lamppost(P, x + 1.7, y + .2, .6, 2.3, 170, 1.25)
        for sx in (-11.6, -7.4):
            P.box('stone', (sx, 36.2, 3.2), (1.8, 2.0, 6.0), taper=.92); P.tube('slate', [(1.5, 6.1), (.1, 9.2)], (sx, 36.2, 0), 4)
        P.box('stone', (-9.5, 36.2, 5.0), (3.2, 1.4, 1.2)); P.box('lamp', (-9.5, 35.5, 5.0), (.5, .2, .6)); point((-9.5, 34.6, 3.6), 260)
        # what the sea has left of the village
        for x, y, t in ((13, 31, .35), (18.5, 35, -.25), (-19, 33, .3)):
            house(P, x, y, -2.2, 4.4, 4.6, 6.2, t, 'slate', 'plaster2', .0, .16)
        for x, y in ((6, 24), (9.5, 27), (-14, 24), (-17.5, 28)):
            rocks(P, x, y, 0, 1.6, 5)
        boat(P, 4.2, 20.0, 2.7, 4.6, True, 'drift')
        P.make(); sea()
        for x in (-6, 1, 7):
            point((x, 36.5, 7.5), 420, '5FE3D0', .6)
        camera((4.6, -3.0, 3.4), (-.4, 42, 9.6), 32); shot(os.path.join(work, 'abbey_raw.png'), 1280, 720, 40); paint('abbey', (.42, .24, .09, .76))
