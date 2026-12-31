"""A small modelling kit for the interface's icons: shapes, materials, light and a painter's finish.

Icons are little still lifes. Each is modelled from simple shapes in Blender (run as a Python
module), lit by one warm lamp and a cold sea light, and then finished as a painting: broken
into brush dabs, given a dark outline and set on a coloured ground.

Everything is modelled in the x-z plane, x to the right and z up, about two units tall round the
origin; -y is towards the viewer.
"""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Euler
import numpy as np

SIZE = 320          # what is rendered, twice what is kept
OUT = 160

# the shared palette (tollhaven/direction.md)
INK, DEEP, SLATE = '0B1A20', '12303A', '3A4F55'
BRASS, AMBER, EMBER, TEAL = 'C8963E', 'F2B24C', 'E2683C', '5FE3D0'


def rgb(h, k=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92) * k for v in c]


# ---------- the scene

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*rgb('5C7F8C'), 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.lens = 85
    cam.location = (0, -6.6, 0.35)
    cam.rotation_euler = Euler((math.radians(87), 0, 0))
    sc.collection.objects.link(cam)
    sc.camera = cam
    light('AREA', (-2.6, -3.6, 3.4), 'FFD9A0', 330, 1.6)    # the lamp
    light('AREA', (3.2, 1.2, 1.6), '66E0E0', 260, 1.2)      # the sea behind
    light('AREA', (1.5, -4.0, -2.6), '6B7FA8', 45, 2.5)     # a little from below
    root = bpy.data.objects.new('root', None)
    sc.collection.objects.link(root)
    return root


def light(kind, at, color, power, size):
    d = bpy.data.lights.new('l', kind)
    d.energy = power
    d.color = rgb(color)
    d.size = size
    o = bpy.data.objects.new('l', d)
    o.location = at
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------- materials

_mats = {}
KINDS = {  # base, light, metal, rough, bump
    'brass': ('8A5A1E', 'F0C060', 1.0, 0.33, 0.25), 'gold': ('B07818', 'FFDC78', 1.0, 0.24, 0.15),
    'iron': ('44525A', '9FB2BA', 0.85, 0.42, 0.5), 'steel': ('6C7C88', 'D5E2E8', 1.0, 0.27, 0.15),
    'wood': ('3A2214', '8A5A34', 0.0, 0.62, 0.6), 'drift': ('5E4A34', 'B49670', 0.0, 0.7, 0.6),
    'rope': ('7A5A32', 'D8B47A', 0.0, 0.85, 0.5), 'leather': ('3A2016', '8A5232', 0.0, 0.5, 0.4),
    'bone': ('A89C80', 'F2EAD2', 0.0, 0.5, 0.3), 'stone': ('4A5A5E', '93A4A4', 0.0, 0.8, 0.8),
    'shell': ('C08A74', 'FBE6D0', 0.05, 0.3, 0.25), 'kelp': ('1E5A34', '86CE5E', 0.0, 0.38, 0.3),
    'paper': ('B89C6A', 'F0DFB4', 0.0, 0.8, 0.3), 'tar': ('0E1114', '30363B', 0.0, 0.18, 0.4),
    'verdigris': ('2E6A5E', '7CC8AE', 0.5, 0.5, 0.6),
}


def mat(kind, light_=None, rough=None):
    """'brass', or 'cloth:3F6FA8', 'wax:B8423A', 'glow:FFC060*6', 'water:3FA8B8', 'glass:88DDCC'."""
    key = (kind, light_)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    name, _, arg = kind.partition(':')
    if name == 'glow':
        color, _, k = arg.partition('*')
        b.inputs['Base Color'].default_value = (*rgb(color), 1)
        b.inputs['Emission Color'].default_value = (*rgb(color), 1)
        b.inputs['Emission Strength'].default_value = 0.8 + 0.09 * float(k or 4)   # 1 to 9: how near white it burns
        _mats[key] = m
        return m
    if name in KINDS:
        dark, lite, metal, ro, bump = KINDS[name]
        dark, lite = rgb(dark), rgb(lite)
    else:
        c = rgb(arg)
        dark, lite = [v * 0.38 for v in c], [min(1, v * 1.35 + 0.02) for v in c]
        metal, ro, bump = {'cloth': (0, 0.85, 0.45), 'wax': (0, 0.3, 0.2), 'water': (0, 0.08, 0.15), 'glass': (0, 0.06, 0.0), 'paint': (0.3, 0.42, 0.35)}[name]
    if rough is not None:
        ro = rough
    noise = n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 3.2; noise.inputs['Detail'].default_value = 6
    coord = n.new('ShaderNodeTexCoord'); l.new(coord.outputs['Object'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.68
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*lite, 1)
    l.new(noise.outputs['Fac'], ramp.inputs[0])
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.35; ao.samples = 6
    l.new(ramp.outputs[0], ao.inputs['Color'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 0.8
    l.new(ao.outputs['Color'], mix.inputs[6]); l.new(ao.outputs['AO'], mix.inputs[7])
    l.new(mix.outputs[2], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = ro
    if name == 'wax':
        b.inputs['Subsurface Weight'].default_value = 0.35
        b.inputs['Subsurface Radius'].default_value = (0.3, 0.12, 0.08)
        b.inputs['Coat Weight'].default_value = 0.5
    if name in ('glass', 'water'):
        b.inputs['Transmission Weight'].default_value = 0.55 if name == 'glass' else 0.25
        b.inputs['Coat Weight'].default_value = 0.6
    fine = n.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 14; fine.inputs['Detail'].default_value = 5
    l.new(coord.outputs['Object'], fine.inputs['Vector'])
    bev = n.new('ShaderNodeBevel'); bev.samples = 4; bev.inputs['Radius'].default_value = 0.035
    bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = bump * 0.5; bm.inputs['Distance'].default_value = 0.06
    l.new(fine.outputs['Fac'], bm.inputs['Height']); l.new(bev.outputs[0], bm.inputs['Normal'])
    l.new(bm.outputs[0], b.inputs['Normal'])
    _mats[key] = m
    return m


# ---------- shapes

_group = []


class Group:
    """Shapes made inside `with Group(at, turn, size):` are placed together. Turns are in degrees."""
    def __init__(self, at=(0, 0, 0), turn=(0, 0, 0), size=1.0):
        self.o = bpy.data.objects.new('g', None)
        bpy.context.scene.collection.objects.link(self.o)
        self.o.location = at
        self.o.rotation_euler = Euler([math.radians(v) for v in turn])
        self.o.scale = (size,) * 3 if not hasattr(size, '__len__') else size

    def __enter__(self):
        self.o.parent = _group[-1] if _group else bpy.data.objects['root']
        _group.append(self.o)
        return self

    def __exit__(self, *a):
        _group.pop()


def _put(data, m, at=(0, 0, 0), turn=(0, 0, 0), size=1.0, smooth=True):
    o = bpy.data.objects.new('s', data)
    bpy.context.scene.collection.objects.link(o)
    o.location = at
    o.rotation_euler = Euler([math.radians(v) for v in turn])
    o.scale = (size,) * 3 if not hasattr(size, '__len__') else size
    o.parent = _group[-1] if _group else bpy.data.objects['root']
    data.materials.append(mat(m))
    if isinstance(data, bpy.types.Mesh) and smooth:
        for p in data.polygons:
            p.use_smooth = True
    return o


def ball(m, at=(0, 0, 0), size=1.0, turn=(0, 0, 0)):
    me = bpy.data.meshes.new('b'); b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=20, radius=1.0); b.to_mesh(me); b.free()
    return _put(me, m, at, turn, size)


def box(m, at=(0, 0, 0), size=(1, 1, 1), turn=(0, 0, 0), bevel=0.04):
    me = bpy.data.meshes.new('b'); b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0)
    for v in b.verts:
        v.co = Vector(v.co[i] * size[i] for i in range(3))
    bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bevel, min(size) * 0.45), segments=3, affect='EDGES', profile=0.6)
    b.to_mesh(me); b.free()
    return _put(me, m, at, turn, 1.0, False)


def lathe(m, profile, at=(0, 0, 0), turn=(0, 0, 0), size=1.0, steps=40, smooth=True):
    """A profile of (radius, height) turned about z."""
    me = bpy.data.meshes.new('l'); b = bmesh.new()
    rings = []
    for r, z in profile:
        rings.append([b.verts.new((max(r, 1e-4) * math.cos(a), max(r, 1e-4) * math.sin(a), z)) for a in (k / steps * math.tau for k in range(steps))])
    for a, c in zip(rings, rings[1:]):
        for k in range(steps):
            b.faces.new((a[k], a[(k + 1) % steps], c[(k + 1) % steps], c[k]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    b.to_mesh(me); b.free()
    return _put(me, m, at, turn, size, smooth)


def plate(m, outline, depth=0.12, bevel=0.03, at=(0, 0, 0), turn=(0, 0, 0), size=1.0, holes=()):
    """A flat shape cut from (x, z) points, facing the viewer, with rounded edges."""
    cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth / 2; cu.bevel_depth = bevel; cu.bevel_resolution = 3
    for pts in (outline, *holes):
        s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, pts):
            p.co = (q[0], q[1], 0, 1)
    with Group(at, turn, size):
        return _put(cu, m, (0, 0, 0), (90, 0, 0))


def curve(pts, n=24, closed=False):
    """Points along a smooth line through the ones given (2 or 3 numbers each)."""
    pts = [np.array(p if len(p) == 3 else (p[0], 0, p[1]), float) for p in pts]
    k = len(pts); out = []
    for i in range(k if closed else k - 1):
        p0, p1, p2, p3 = (pts[(i + j) % k] if closed else pts[min(max(i + j, 0), k - 1)] for j in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(pts[-1])
    return [tuple(p) for p in out]


def smooth2(pts, n=8, closed=True):
    return [(p[0], p[2]) for p in curve(pts, n, closed)]


def tube(m, pts, r=0.06, taper=None, closed=False, at=(0, 0, 0), turn=(0, 0, 0), size=1.0):
    """A round bar along points. `taper` gives its thickness at each end, or a function of 0 to 1."""
    pts = [p if len(p) == 3 else (p[0], 0, p[1]) for p in pts]
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for i, (p, q) in enumerate(zip(s.points, pts)):
        p.co = (*q, 1)
        t = i / max(1, len(pts) - 1)
        if taper:
            p.radius = taper(t) if callable(taper) else taper[0] + (taper[1] - taper[0]) * t
    return _put(cu, m, at, turn, size)


def rope(pts, r=0.08, m='rope', closed=False, twist=None, at=(0, 0, 0), turn=(0, 0, 0)):
    """Three strands laid round each other along a line."""
    P = [np.array(p if len(p) == 3 else (p[0], 0, p[1]), float) for p in pts]
    d = [0.0]
    for a, b in zip(P, P[1:]):
        d.append(d[-1] + np.linalg.norm(b - a))
    turns = twist or max(2, round(d[-1] / (r * 5.5)))
    for k in range(3):
        out = []
        for i, p in enumerate(P):
            t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
            if closed and i in (0, len(P) - 1):
                t = P[1] - P[-2]
            t = t / (np.linalg.norm(t) + 1e-9)
            u = np.cross(t, (0, 1, 0)); u = u / (np.linalg.norm(u) + 1e-9); v = np.cross(t, u)
            a = d[i] / d[-1] * turns * math.tau + k * math.tau / 3
            out.append(p + (u * math.cos(a) + v * math.sin(a)) * r * 0.52)
        tube(m, out, r * 0.6, closed=closed, at=at, turn=turn)


def ring(m, R=0.8, r=0.08, at=(0, 0, 0), turn=(0, 0, 0), size=1.0, part=1.0, taper=None, start=0.0):
    """A hoop facing the viewer; `part` of it from the angle `start`."""
    n = max(8, int(64 * part))
    pts = [(R * math.cos(a), 0, R * math.sin(a)) for a in (math.radians(start) + k / n * math.tau * part for k in range(n + (part < 1)))]
    return tube(m, pts, r, taper, part >= 1, at, turn, size)


def star(n, R, r, turn=0.0):
    return [((R if k % 2 == 0 else r) * math.cos(a), (R if k % 2 == 0 else r) * math.sin(a)) for k in range(2 * n) for a in (math.radians(turn + 90) + k * math.pi / n,)]


def circle(R, n=40, at=(0, 0)):
    return [(at[0] + R * math.cos(k / n * math.tau), at[1] + R * math.sin(k / n * math.tau)) for k in range(n)]


def lamp_at(at, color='FFC060', power=60, size=0.2):
    """A light inside the picture, for things that burn."""
    d = bpy.data.lights.new('p', 'POINT'); d.energy = power; d.color = rgb(color); d.shadow_soft_size = size
    o = bpy.data.objects.new('p', d); o.location = at
    bpy.context.scene.collection.objects.link(o)
    o.parent = _group[-1] if _group else bpy.data.objects['root']


# ---------- finishing

def shoot(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def kuwahara(img, r=3):
    """Brush dabs: each spot takes the mean of whichever quarter round it is calmest."""
    import cv2
    img = img.astype(np.float32)
    lum = img[..., :3].mean(-1)
    k = r + 1
    best = None
    for ax, ay in ((0, 0), (r, 0), (0, r), (r, r)):
        f = lambda a: cv2.boxFilter(a, -1, (k, k), anchor=(ax, ay), borderType=cv2.BORDER_REFLECT)
        mean, var = f(img), f(lum * lum) - f(lum) ** 2
        w = 1.0 / (1e-5 + np.maximum(var, 0)) ** 2
        if best is None:
            best, tot = mean * w[..., None], w
        else:
            best, tot = best + mean * w[..., None], tot + w
    return best / tot[..., None]


def bloom(rgbimg, k=0.55):
    import cv2
    hot = np.clip(rgbimg - 0.72, 0, 1) * 2.2
    return cv2.GaussianBlur(hot, (0, 0), 7) * k + cv2.GaussianBlur(hot, (0, 0), 22) * k


def ground(color, seed=0, focus=(0.5, 0.45)):
    """The painted ground behind an ability: bright in the middle, falling off into ink."""
    import cv2
    rnd = np.random.default_rng(seed)
    y, x = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    d = np.hypot(x - focus[0], y - focus[1])
    c = np.array([int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    ink = np.array([0.03, 0.075, 0.095])
    t = np.clip(1 - d / 0.72, 0, 1) ** 1.35
    n = sum(cv2.resize(rnd.random((s, s)).astype(np.float32), (SIZE, SIZE), interpolation=cv2.INTER_CUBIC) * a for s, a in ((5, .5), (11, .3), (27, .2)))
    # strokes that sweep round the middle
    ang = np.arctan2(y - focus[1], x - focus[0])
    s = np.sin(ang * 3 + d * 14 + n * 5) * 0.5 + 0.5
    t = np.clip(t * (0.85 + 0.6 * n) + 0.2 * s * t, 0, 1.15)
    return ink + (c - ink) * t[..., None]


def finish(png, out, color=None, seed=0):
    """Paints the render. With a colour it is set on a ground and fills its square; without one it
    keeps its own outline and nothing behind."""
    import cv2
    from PIL import Image
    im = np.asarray(Image.open(png).convert('RGBA')).astype(np.float32) / 255
    c, a = im[..., :3], im[..., 3]
    c = np.clip((c - 0.5) * 1.12 + 0.53, 0, 1)
    c = c ** np.array([0.96, 0.98, 1.02])
    dark = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    dark = cv2.GaussianBlur(dark, (0, 0), 1.2)
    ink = np.array([0.025, 0.05, 0.065])
    if color:
        g = ground(color, seed)
        shadow = cv2.GaussianBlur(np.roll(a, (12, 8), (0, 1)), (0, 0), 11)
        g = g * (1 - 0.6 * shadow[..., None])
        g = g * (1 - 0.92 * dark[..., None]) + ink * 0.92 * dark[..., None]
        full = g * (1 - a[..., None]) + c * a[..., None]
        full = kuwahara(full, 4)
        full = full + bloom(c * a[..., None])
        y, x = np.mgrid[0:SIZE, 0:SIZE] / SIZE - 0.5
        full *= (1 - 0.55 * np.clip(np.maximum(abs(x), abs(y)) * 2 - 0.72, 0, 1))[..., None]
        res = np.clip(full, 0, 1)
        img = Image.fromarray((res * 255).astype(np.uint8)).resize((OUT, OUT), Image.LANCZOS)
    else:
        pre = kuwahara(np.dstack([c * a[..., None], a]), 4)
        col = pre[..., :3] + ink * np.clip(dark - pre[..., 3], 0, 1)[..., None] * 0.95
        al = np.clip(np.maximum(pre[..., 3], dark * 0.95), 0, 1)
        glow = bloom(c * a[..., None])
        col = col + glow
        al = np.clip(np.maximum(al, glow.max(-1) * 1.4), 0, 1)
        res = np.dstack([np.clip(col / np.maximum(al, 1e-3)[..., None], 0, 1), al])
        img = Image.fromarray((res * 255).astype(np.uint8), 'RGBA').resize((OUT, OUT), Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
