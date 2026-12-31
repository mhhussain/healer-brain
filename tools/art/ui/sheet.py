"""Makes the sheet of paper the route's chart lies on: foxed, folded in eight, wet once at a corner.

    python tools/art/ui/sheet.py game/assets/ui/art
"""
import os, sys
import cv2
import numpy as np
from PIL import Image

W, H, M = 1400, 1160, 14
r = np.random.default_rng(12)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)


def noise(cells, octaves=4):
    out, k, t = np.zeros((H, W), np.float32), 1.0, 0.0
    for i in range(octaves):
        n = int(cells * 2 ** i)
        out += cv2.resize(r.random((n, int(n * W / H) + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * k; t += k; k *= .5
    return np.clip(out / t, 0, 1)


edge = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)) - M + (noise(26, 4) - .5) * 24
fibre = cv2.GaussianBlur(r.random((H, W)).astype(np.float32), (0, 0), 1.1); fibre = (fibre - fibre.mean()) / fibre.std()
broad, mid = noise(3, 5), noise(9, 4)
c = np.array([.86, .775, .585]) * (.90 + .13 * broad + .06 * mid + .012 * fibre)[..., None]
# foxing: a few brown blooms, no two alike
for _ in range(16):
    cx, cy, s = r.uniform(0, W), r.uniform(0, H), r.uniform(18, 80)
    d = np.hypot(x - cx, (y - cy) * r.uniform(.8, 1.3)) / s + (mid - .5) * 1.3
    c *= 1 - (np.exp(-np.maximum(d, 0) ** 2 * 1.6) * r.uniform(.05, .13))[..., None] * np.array([.5, 1, 1.7])
# where a wet mug stood, and the tide of a spill at the lower corner
d = np.hypot(x - W * .86, y - H * .13); c *= 1 - (np.exp(-((d - 88 - (mid - .5) * 9) / 5) ** 2) * (.10 + .14 * broad))[..., None] * np.array([.6, 1, 1.5])
d = np.hypot(x - W * .02, y - H * 1.04) + (broad - .5) * 190 + (mid - .5) * 60
c *= 1 - (np.exp(-((d - 390) / 9) ** 2) * .16 + np.clip((390 - d) / 260, 0, 1) * .07)[..., None] * np.array([.6, 1, 1.5])
# its folds: a lit side and a dark one
for at, axis in ((.25, 1), (.5, 1), (.75, 1), (.5, 0)):
    t = (x - W * at if axis else y - H * at) + (noise(5, 2) - .5) * 7
    c *= 1 + (np.exp(-((t + 3) / 3.2) ** 2) * .07 - np.exp(-((t - 2) / 3) ** 2) * .15)[..., None]
    c *= 1 + (np.tanh(t / 60) * np.exp(-np.abs(t) / 170) * .035)[..., None]
burn = np.exp(-np.maximum(edge, 0) / 15) * .62 + np.exp(-np.maximum(edge, 0) / 110) * .20
c *= 1 - burn[..., None] * np.array([.68, .95, 1.12])
a = np.clip(edge / 1.6, 0, 1); s = cv2.GaussianBlur(a, (0, 0), 6) * .7
al = np.maximum(a, s); c = c * a[..., None]
c = np.where(al[..., None] > 0, c / np.maximum(al[..., None], 1e-3), 0)
Image.fromarray((np.clip(np.dstack([c, al]), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(sys.argv[1], 'sheet.png'))
