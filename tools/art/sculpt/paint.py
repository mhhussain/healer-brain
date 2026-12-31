# paint.py: paints a figure's one texture from its sculpture. Every texel finds its place on the
# sculpture, takes its material there, and is shaded like a hand-painted miniature: warm light from
# above, cool dark in the creases, worn bright edges, blotches, grain, rust and weed.
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from sdf import noise, smoothstep


def rgb(h):
    if not isinstance(h, str):
        return np.array(h, np.float32)
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def _mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 1:
        t = t[:, None]
    return a + (b - a) * t


class Mat:
    """What a surface is made of.
    base: its colour. hi, lo: its colour in the light and in the shade (made from base if left out).
    alt, alt_amt, alt_freq: patches of another colour (rust, verdigris, weed). edge: how worn and
    bright its edges are, edge_col what shows there. blotch: how uneven it is. grain: (freq along
    X, Y, Z, strength) for wood, rope and weave. glow: colour it shines with. fn(p, n, rgb): any
    pattern of its own. damp: how far weed and wet climb up it from the ground. cavity: how dark its
    grooves are. bare: how far it ignores the shade of what is round it (the whites of eyes)."""

    def __init__(self, base, hi=None, lo=None, alt=None, alt_amt=0.35, alt_freq=9.0, edge=0.5, edge_col=None,
                 blotch=0.5, freq=7.0, grain=None, glow=None, glow_amt=1.0, fn=None, damp=0.0, shade=1.0, cavity=1.0, bare=0.0):
        self.base = rgb(base)
        b = self.base
        self.hi = rgb(hi) if hi is not None else np.clip(b * 1.32 + np.array([0.075, 0.062, 0.03]), 0, 1).astype(np.float32)
        self.lo = rgb(lo) if lo is not None else np.clip(b * 0.52 + np.array([0.0, 0.012, 0.035]), 0, 1).astype(np.float32)
        self.alt = None if alt is None else rgb(alt)
        self.alt_amt, self.alt_freq = alt_amt, alt_freq
        self.edge = edge
        self.edge_col = rgb(edge_col) if edge_col is not None else np.clip(self.hi * 1.18 + 0.05, 0, 1)
        self.blotch, self.freq, self.grain = blotch, freq, grain
        self.glow = None if glow is None else rgb(glow)
        self.glow_amt = glow_amt
        self.fn, self.damp, self.shade, self.cavity, self.bare = fn, damp, shade, cavity, bare


WEED = rgb("#3f5a45")
DARK = rgb("#152430")


def colours(p, n, ids, mats, ao, curve, height, seed=0):
    """The colour and the glow at each point. ids says which of mats each is; ao is 1 in the open
    and 0 in a crease; curve is above 0 on edges and below in grooves; height is 0 to 1 from the
    floor up, or None for a held thing."""
    out = np.zeros((len(p), 3), np.float32)
    glow = np.zeros((len(p), 3), np.float32)
    for i, m in enumerate(mats):
        at = np.nonzero(ids == i)[0]
        if not len(at):
            continue
        q, nn = p[at], n[at]
        s = 0.34 * nn[:, 2] + 0.04
        if height is not None:
            s = s + 0.42 * (height[at] - 0.55)
        big = noise(q, m.freq, seed + i * 7 + 1, 3)
        # brush marks: soft-edged steps rather than smooth clouds
        s = s + m.blotch * (0.30 * big + 0.16 * np.tanh(6 * noise(q, m.freq * 2.6, seed + i * 7 + 2, 2)))
        if m.grain:
            fx, fy, fz, amt = m.grain
            g = noise(q, (fx, fy, fz), seed + i * 7 + 3, 2)
            s = s + amt * np.tanh(3 * g)
        s = np.clip(s * m.shade, -1, 1)
        c = np.where((s < 0)[:, None], _mix(m.base, m.lo, -s), _mix(m.base, m.hi, s))
        if m.alt is not None:
            v = noise(q, m.alt_freq, seed + i * 7 + 4, 3) + 0.35 * (0.5 - ao[at]) + 0.15 * nn[:, 2]
            c = _mix(c, m.alt * (0.8 + 0.5 * (s[:, None] * 0.5 + 0.5)), 0.9 * smoothstep(0.62 - m.alt_amt, 0.74 - m.alt_amt, v))
        if m.fn:
            c = m.fn(q, nn, c)
        if m.damp and height is not None:
            v = height[at] + 0.10 * noise(q, 8, seed + 90, 2)
            c = _mix(c, WEED * (0.75 + 0.4 * (s[:, None] * 0.5 + 0.5)), 0.65 * smoothstep(m.damp, m.damp * 0.35, v))
        # worn edges, dark grooves
        k = curve[at]
        nz = 0.65 + 0.5 * noise(q, 22, seed + 91, 2)
        c = _mix(c, m.edge_col, np.clip(m.edge * smoothstep(0.10, 0.55, k) * nz, 0, 1))
        c = c * (1 - 0.55 * m.cavity * smoothstep(0.08, 0.6, -k))[:, None]
        a = ao[at] ** 1.15
        a = a + (1 - a) * m.bare
        c = c * _mix(DARK * 0.9 + 0.18, np.ones(3, np.float32), a)
        if m.glow is not None:
            g = m.glow * m.glow_amt
            glow[at] = g
            c = _mix(c, m.glow, 0.6)
        out[at] = c
    # figures are small on the screen: a little lighter and richer than life
    out = np.clip(out, 0, 1) ** 0.86
    grey = out.mean(1, keepdims=True)
    return np.clip(grey + (out - grey) * 1.12, 0, 1), np.clip(glow, 0, 1)


def spill(p, n, out, glow, reach=0.05, amt=0.55):
    """Light from the glowing parts falls on what is near them."""
    lit = np.nonzero(glow.sum(1) > 0.05)[0]
    if not len(lit) or reach <= 0:
        return out
    src = lit if len(lit) < 6000 else lit[:: len(lit) // 6000 + 1]
    dist, j = cKDTree(p[src]).query(p, distance_upper_bound=reach * 3)
    ok = np.isfinite(dist) & (glow.sum(1) < 0.05)
    k = np.zeros(len(p), np.float32)
    k[ok] = np.exp(-dist[ok] / reach * 1.6) * amt
    g = np.zeros_like(out)
    g[ok] = glow[src[j[ok]]]
    return np.clip(out * (1 - 0.25 * k[:, None]) + g * k[:, None] * (0.35 + 0.65 * out), 0, 1)


# ------------------------------------------------------------------ from triangles to texels

def raster(uv, faces, size):
    """Which triangle covers each texel, and where in it. uv in texels."""
    tri = np.full((size, size), -1, np.int32)
    bary = np.zeros((size, size, 3), np.float32)
    best = np.full((size, size), -9.0, np.float32)
    for f, (a, b, c) in enumerate(uv[faces]):
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - 1).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + 1).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size), min(y1, size)
        if x1 <= x0 or y1 <= y0:
            continue
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        l0 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / det
        l1 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / det
        l2 = 1 - l0 - l1
        m = np.minimum(np.minimum(l0, l1), l2)
        # texels a little outside still count, so that seams are covered; the best inside wins
        span = 1.0 / max(np.sqrt(abs(det)), 1.0)
        win = (m > -0.75 * span) & (m > best[y0:y1, x0:x1])
        best[y0:y1, x0:x1][win] = np.where(m >= 0, 9.0, m)[win]
        tri[y0:y1, x0:x1][win] = f
        bary[y0:y1, x0:x1][win] = np.stack([l0, l1, l2], -1)[win]
    return tri, bary


def fill(img, known):
    """Carries the colour at the edge of each patch out over the empty texels round it."""
    idx = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
    return img[idx[0], idx[1]]


def clean(img):
    """Takes out lone dark specks, a few texels across, that small bad triangles leave."""
    lum = img.mean(2)
    mid = ndimage.median_filter(lum, 9)
    bad, n = ndimage.label(lum < mid * 0.62)
    if not n:
        return img
    size = ndimage.sum(np.ones_like(lum), bad, np.arange(n + 1))
    small = (size[bad] <= 14 * (img.shape[0] / 512) ** 2) & (bad > 0)
    small = ndimage.binary_dilation(small)
    return fill(img, ~small)
