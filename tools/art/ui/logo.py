"""Casts the game's name in old brass, with a lit lamp for one of its letters.

    python tools/art/ui/logo.py /tmp/logo game/assets/ui/art/logo.png
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icon_kit as k
from icon_kit import *
import cv2
from PIL import Image

work, out = sys.argv[1], sys.argv[2]
os.makedirs(work, exist_ok=True)
W, H = 1240, 420
reset()
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.cycles.samples = 64
sc.camera.data.type = 'ORTHO'; sc.camera.data.ortho_scale = 8.5
sc.camera.location = (0, -10, .12); sc.camera.rotation_euler = (math.radians(90), 0, 0)
face = bpy.data.fonts.load(os.path.abspath('game/assets/ui/fonts/Almendra-Bold.ttf'))


def word(s, x):
    cu = bpy.data.curves.new('w', 'FONT'); cu.body = s; cu.font = face; cu.size = 2.0; cu.extrude = .13; cu.bevel_depth = .035; cu.bevel_resolution = 3
    o = bpy.data.objects.new('w', cu); sc.collection.objects.link(o); cu.materials.append(mat('brass'))
    o.rotation_euler = (math.radians(90), 0, 0); o.location = (x, 0, -.55)
    bpy.context.view_layer.update()
    xs = [(o.matrix_world @ Vector(c)).x for c in o.bound_box]
    return o, min(xs), max(xs)


a, x0, x1 = word('Fourf', 0)
r = .47
ring_x = x1 + r * .82
b, y0, y1 = word('ld', ring_x + r + .1)
mid = (x0 + y1) / 2
a.location.x -= mid; b.location.x -= mid; ring_x -= mid
with Group((ring_x, 0, -.06)):
    ring('brass', r, .13, size=(1, 1.3, 1.02))
    for s, c, q, y in ((.4, 'E8581C', 2, .05), (.29, 'FFB23E', 4, -.06), (.16, 'FFF6D0', 9, -.16)):
        plate('glow:%s*%s' % (c, q), smooth2([(0, 1.0), (.2, .55), (.46, .1), (.42, -.42), (.0, -.7), (-.42, -.42), (-.46, .02), (-.18, .4)], 8), .1, .05, at=(0, y, -.04 - (.4 - s) * .5), size=s)
    lamp_at((0, -.5, 0), 'FFB24A', 45)
    tube('brass', [(0, .0, r + .05), (0, 0, r + .32)], .045); ring('brass', .12, .04, (0, 0, r + .42))
# a rope under it, made fast at both ends
L = (y1 - x0) / 2
rope(curve([(-L + .1, .05, -.98), (-L * .5, .05, -1.06), (0, .05, -1.08), (L * .5, .05, -1.06), (L - .1, .05, -.98)], 24), .062)
for s in (-1, 1):
    ring('brass', .11, .045, (s * L, 0, -.96))
png = os.path.join(work, 'logo.png')
shoot(png)
im = np.asarray(Image.open(png).convert('RGBA')).astype(np.float32) / 255
c, al = im[..., :3], im[..., 3]
c = np.clip((c - .5) * 1.1 + .6, 0, 1) ** .85
pre = kuwahara(np.dstack([c * al[..., None], al]), 3)
d = cv2.GaussianBlur(cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))), (0, 0), 2)
soft = cv2.GaussianBlur(cv2.dilate(al, np.ones((9, 9))), (0, 0), 14) * .7
ink = np.array([.02, .045, .06])
A = np.clip(np.maximum(np.maximum(pre[..., 3], d), soft), 0, 1)
col = pre[..., :3] + ink * np.clip(A - pre[..., 3], 0, 1)[..., None]
hot = np.clip(c * al[..., None] - .74, 0, 1) * 2
gl = cv2.GaussianBlur(hot, (0, 0), 10) * .5 + cv2.GaussianBlur(hot, (0, 0), 34) * .9
col = col + gl * np.array([1, .8, .5]); A = np.clip(np.maximum(A, gl.max(-1) * 1.5), 0, 1)
os.makedirs(os.path.dirname(out), exist_ok=True)
Image.fromarray((np.dstack([np.clip(col / np.maximum(A, 1e-3)[..., None], 0, 1), A]) * 255).astype(np.uint8), 'RGBA').save(out)
