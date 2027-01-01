"""surface.py <name> <seed> : turn _work/surface_<name>/<seed>.png (1280 x 1280) into a seamless
1024 x 1024 tile, <seed>_tile.png, and its 2 x 2 check, <seed>_2x2.png.
Each pair of opposite edges is joined along the least visible cut through a 256 px overlap, then
broad light and dark patches are evened out."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

SIZE = 1024


def cut(cost):
    """cheapest top-to-bottom path, one column per row"""
    h, w = cost.shape
    acc = cost.copy()
    for y in range(1, h):
        acc[y] += ndimage.minimum_filter1d(acc[y - 1], 3, mode="nearest")
    path = np.zeros(h, int)
    path[-1] = acc[-1].argmin()
    for y in range(h - 2, -1, -1):
        lo = max(path[y + 1] - 1, 0)
        path[y] = lo + acc[y, lo:path[y + 1] + 2].argmin()
    return path


def join(a):
    """make `a` wrap left to right, trimming it to SIZE wide. The cut itself is wrapped top to
    bottom, so a second pass along the other axis keeps the first one seamless."""
    o = a.shape[1] - SIZE
    head, tail = a[:, :o], a[:, SIZE:]
    cost = ((head - tail) ** 2).sum(2)
    cost = ndimage.gaussian_filter(cost, 2)
    edge = 24  # keep the cut away from the sides of the overlap
    cost[:, :edge] += 1e3
    cost[:, -edge:] += 1e3
    h = len(cost)
    path = cut(np.vstack([cost] * 3))[h:2 * h]
    x = np.arange(o)[None, :]
    keep = np.clip((x - path[:, None]) / 12 + 0.5, 0, 1)[..., None]  # soft edge to the cut
    out = a[:, :SIZE].copy()
    # fine detail switches at the cut; broad tone fades over the whole overlap, so no bands show
    low_h, low_t = (ndimage.gaussian_filter(v, (48, 48, 0), mode="nearest") for v in (head, tail))
    ramp = (x / (o - 1))[..., None] * np.ones((h, 1, 1))
    ramp = ramp * ramp * (3 - 2 * ramp)
    out[:, :o] = ((head - low_h) * keep + (tail - low_t) * (1 - keep)
                  + low_h * ramp + low_t * (1 - ramp))
    return out


def even(a, strength=0.7):
    lum = (a * [0.299, 0.587, 0.114]).sum(2)
    low = ndimage.gaussian_filter(lum, 110, mode="wrap")
    gain = (lum.mean() / np.maximum(low, 1)) ** strength
    return a * gain[..., None]


name, seed = sys.argv[1], sys.argv[2]
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_work", "surface_" + name)
a = np.asarray(Image.open(os.path.join(d, seed + ".png")).convert("RGB"), float)
a = join(a)
a = join(a.transpose(1, 0, 2)).transpose(1, 0, 2)
tile = Image.fromarray(np.clip(even(a), 0, 255).astype(np.uint8))
tile.save(os.path.join(d, seed + "_tile.png"))
two = Image.new("RGB", (2 * SIZE, 2 * SIZE))
for i in range(4):
    two.paste(tile, ((i % 2) * SIZE, (i // 2) * SIZE))
two.save(os.path.join(d, seed + "_2x2.png"))
