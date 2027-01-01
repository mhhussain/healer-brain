# textures.py: paints Tollhaven's surfaces, from nothing but noise and arithmetic.
#
#   python tools/art/town/textures.py game/assets/town
#
# Writes surfaces.png, a sheet of 4 x 4 tiles that Godot reads as a texture array;
# cutouts.png, one picture with holes in it: net, weed and the painted signs; and
# noise.png, four clouds for the shaders.
# Every tile repeats without a seam. They are painted round middle grey and coloured by the
# models' own vertex colours (twice the tile times the colour), so one plank does for every wood.
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 1024  # painted at this size, kept at half of it
OUT = 512
rng = np.random.default_rng(1926)

# The order is the layer number the shaders and the models use (forge.py has the same list).
LAYERS = ["paint", "planks", "wood", "cobble", "flags", "ashlar", "plaster", "shingle",
          "boards", "deck", "metal", "cloth", "crust", "silt", "brick", "rope"]

Y, X = np.mgrid[0:N, 0:N] / N


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(fx, fy=None, seed=0, u=None, v=None):
    """Value noise that repeats: fx by fy cells across the tile."""
    fy = fy or fx
    g = np.random.default_rng(seed * 7919 + fx * 31 + fy).random((fy, fx))
    u = (X if u is None else u) % 1.0 * fx
    v = (Y if v is None else v) % 1.0 * fy
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    i, j = i % fx, j % fy
    i1, j1 = (i + 1) % fx, (j + 1) % fy
    return lerp(lerp(g[j, i], g[j, i1], a), lerp(g[j1, i], g[j1, i1], a), b)


def fbm(fx, fy=None, seed=0, octaves=5, u=None, v=None):
    fy = fy or fx
    out, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        out = out + noise(fx * 2 ** o, fy * 2 ** o, seed + o * 17, u, v) * amp
        tot += amp
        amp *= 0.5
    return out / tot


def cells(cx, cy, seed=0, jitter=0.8, stagger=False, u=None, v=None):
    """Worley cells that repeat. Returns nearest distance, second nearest, id, offset to the middle."""
    r = np.random.default_rng(seed)
    ox, oy = r.random((cy, cx)), r.random((cy, cx))
    u = (X if u is None else u) * cx
    v = (Y if v is None else v) * cy
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    f1 = np.full(X.shape, 9.0)
    f2 = np.full(X.shape, 9.0)
    who = np.zeros(X.shape, int)
    dx1, dy1 = np.zeros(X.shape), np.zeros(X.shape)
    for dj in (-2, -1, 0, 1, 2):
        for di in (-2, -1, 0, 1, 2):
            a, b = i + di, j + dj
            aw, bw = a % cx, b % cy
            px = a + 0.5 + (ox[bw, aw] - 0.5) * jitter + (0.5 * (bw % 2) if stagger else 0)
            py = b + 0.5 + (oy[bw, aw] - 0.5) * jitter
            dx, dy = u - px, v - py
            # squarer than round, like dressed stones
            d = (np.abs(dx) ** 2.6 + np.abs(dy) ** 2.6) ** (1 / 2.6)
            near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d))
            who = np.where(near, bw * cx + aw, who)
            dx1, dy1 = np.where(near, dx, dx1), np.where(near, dy, dy1)
            f1 = np.where(near, d, f1)
    return f1, f2, who, dx1, dy1


def per(who, seed, lo=0.0, hi=1.0):
    return (np.random.default_rng(seed).random(who.max() + 1) * (hi - lo) + lo)[who]


def lit(h, strength=6.0, towards=(0.6, 0.8)):
    """Painted light on a height map, from the lower right as the moon falls."""
    gx = (np.roll(h, -2, 1) - np.roll(h, 2, 1)) * strength
    gy = (np.roll(h, -2, 0) - np.roll(h, 2, 0)) * strength
    return np.clip(-(gx * towards[0] + gy * towards[1]), -1, 1)


def brush(img, amount=0.06, seed=5, fx=6, fy=48):
    """Long soft strokes, so that nothing looks printed."""
    warp = fbm(4, 4, seed + 3, 3) * 0.12
    s = fbm(fx, fy, seed, 3, v=Y + warp) - 0.5
    t = fbm(fy, fx, seed + 9, 3, u=X + warp) - 0.5
    return img * (1 + (s + t)[..., None] * amount * 4)


def tone(v, cool=(0.93, 1.0, 1.04), warm=(1.06, 1.0, 0.92)):
    """Grey to colour: shadows lean cool, lights lean warm, as a painter would have it."""
    v = np.clip(v, 0, 1)[..., None]
    return v * lerp(np.array(cool), np.array(warm), v)


def blur(a, r):
    big = np.tile(a, (3, 3))
    im = Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return (np.asarray(im) / 255.0)[N:2 * N, N:2 * N]


# ---------------------------------------------------------------- the tiles

def paint():
    v = 0.5 + (fbm(5, 5, 1, 5) - 0.5) * 0.34 + (fbm(24, 24, 2, 3) - 0.5) * 0.12
    return brush(tone(v), 0.05, 3)


def _board_grain(rows, seed, cut_every=1):
    """Boards along u: height, grain and a value for each board."""
    r = np.random.default_rng(seed)
    row = np.floor(Y * rows).astype(int) % rows
    f = Y * rows % 1.0
    shift = r.random(rows)[row]
    # each row of boards has butt joints of its own
    seg = (X * cut_every + shift) % 1.0
    which = (np.floor(X * cut_every + shift).astype(int) % cut_every) + row * cut_every
    val = r.random(rows * cut_every)[which]
    off = r.random(rows * cut_every)[which]
    u, v = X, (Y * rows - np.floor(Y * rows)) / rows + off
    warp = fbm(3, 5, seed + 2, 3, u=u + off, v=v * 1.0) * 0.05
    grain = fbm(3, 90, seed + 4, 3, u=u + off, v=v + warp)
    fine = fbm(5, 220, seed + 5, 2, u=u + off, v=v + warp)
    # knots
    k1, _, kid, kx, ky = cells(5, rows, seed + 6, 0.7)
    knot = smooth(0.22, 0.0, np.sqrt((kx * 0.9) ** 2 + (ky * 1.4) ** 2)) * (per(kid, seed + 7) > 0.72)
    ring = np.sin(np.sqrt((kx * 0.7) ** 2 + (ky * 1.5) ** 2) * 60) * smooth(0.5, 0.05, k1) * (per(kid, seed + 7) > 0.72)
    return f, seg, which, val, grain, fine, knot, ring


def _boards(rows, seed, gap, cut_every, nails, contrast=1.0, worn=0.0):
    f, seg, which, val, grain, fine, knot, ring = _board_grain(rows, seed, cut_every)
    wob = (fbm(10, rows * 2, seed + 21, 2) - 0.5) * gap * 1.4
    edge = np.minimum(f + wob, 1 - f + wob)
    # the butt joints, in the same units
    seg_e = np.minimum(seg, 1 - seg) / cut_every * rows
    edge = np.minimum(edge, seg_e * 1.1 + 0.02) if cut_every > 0 else edge
    solid = smooth(gap * 0.5, gap * 1.2, edge)
    round_ = smooth(gap, gap + 0.16, edge)
    v = 0.40 + (val - 0.5) * 0.17 * contrast + (grain - 0.5) * 0.34 + (fine - 0.5) * 0.12 + ring * 0.035 - knot * 0.16
    v += lit(solid * 0.05 + round_ * 0.03, 5.0) * 0.30
    v += (1 - round_) * solid * 0.06  # a lighter worn edge
    # cracks along the grain
    crack = smooth(0.70, 0.78, fbm(4, 70, seed + 30, 2)) * smooth(0.5, 0.65, fbm(5, 6, seed + 31, 2))
    v -= crack * 0.13
    if worn:
        v = lerp(v, 0.52 + (fbm(9, 30, seed + 40, 4) - 0.5) * 0.25, smooth(0.45, 0.75, fbm(3, 3, seed + 41, 4)) * worn)
    v = v * lerp(0.18, 1.0, solid)
    if nails:
        nx = np.minimum(np.abs(seg - 0.035), np.abs(seg - 0.965)) / cut_every
        for at in (0.25, 0.75):
            d = np.sqrt(nx ** 2 + ((f - at) / rows) ** 2)
            v = lerp(v, 0.14, smooth(0.0055, 0.0035, d))
            v = lerp(v, v * 0.75, smooth(0.02, 0.004, d) * 0.6)
    img = tone(v, (0.96, 1.0, 1.02), (1.07, 1.0, 0.9))
    # some boards lean green, some lean red
    img *= 1 + (np.stack([val, 1 - val, val * 0], -1) - np.array([0.5, 0.5, 0])) * 0.05
    return brush(img, 0.03, seed + 50, 3, 60)


def planks():
    return _boards(5, 11, 0.045, 1, True)


def wood():
    warp = fbm(3, 3, 60, 3) * 0.10
    g = fbm(2, 40, 61, 4, v=Y + warp)
    v = 0.48 + (g - 0.5) * 0.5 + (fbm(4, 160, 62, 2, v=Y + warp) - 0.5) * 0.14
    crack = smooth(0.66, 0.74, fbm(3, 34, 63, 2, v=Y + warp)) * smooth(0.45, 0.62, fbm(4, 4, 64, 2))
    v -= crack * 0.2
    return brush(tone(v, (0.97, 1, 1.01), (1.07, 1, 0.9)), 0.03, 65, 3, 50)


def cobble():
    wu = X + (fbm(4, 4, 70, 3) - 0.5) * 0.05
    wv = Y + (fbm(4, 4, 71, 3) - 0.5) * 0.05
    f1, f2, who, dx, dy = cells(8, 8, 72, 0.62, True, wu, wv)
    gap = f2 - f1
    stone = smooth(0.05, 0.17, gap)
    dome = smooth(0.0, 0.62, gap) * 0.9
    val = per(who, 73)
    v = 0.44 + (val - 0.5) * 0.20 + (fbm(18, 18, 74, 4) - 0.5) * 0.20
    v += lit(blur(dome * 0.5 + stone * 0.25, 5), 5.0) * 0.36
    v += smooth(0.35, 0.75, gap) * 0.06
    # chips and pits
    v -= smooth(0.68, 0.8, fbm(40, 40, 75, 2)) * 0.10
    ground = 0.13 + fbm(30, 30, 76, 3) * 0.12
    v = lerp(ground, v, stone)
    img = tone(v)
    hue = per(who, 77)[..., None]
    img *= 1 + (hue - 0.5) * np.array([0.10, 0.02, -0.12])
    moss = (1 - smooth(0.05, 0.30, gap)) * smooth(0.48, 0.62, fbm(5, 5, 78, 4))
    img = lerp(img, np.stack([v * 0.74, v * 0.90 + 0.02, v * 0.64], -1), moss[..., None] * 0.8)
    return brush(img, 0.03, 79, 10, 30)


def _slabs(rects, seed, gap, bump):
    """Stones given as rectangles (u, v, w, h) in tile units; painted with chipped edges."""
    who = np.zeros(X.shape, int)
    edge = np.zeros(X.shape)
    wu = X + (fbm(14, 14, seed + 1, 3) - 0.5) * 0.010
    wv = Y + (fbm(14, 14, seed + 2, 3) - 0.5) * 0.010
    for i, (a, b, w, h) in enumerate(rects):
        lx, ly = (wu - a) % 1.0, (wv - b) % 1.0
        inside = (lx < w) & (ly < h)
        e = np.minimum(np.minimum(lx, w - lx), np.minimum(ly, h - ly))
        # rounded corners
        cx, cy = np.minimum(lx, w - lx), np.minimum(ly, h - ly)
        r = 0.025
        corner = (cx < r) & (cy < r)
        e = np.where(corner, r - np.sqrt((r - cx) ** 2 + (r - cy) ** 2), e)
        who = np.where(inside, i, who)
        edge = np.where(inside, e, edge)
    val = per(who, seed + 3)
    chip = (fbm(22, 22, seed + 4, 3) - 0.5) * 0.016
    solid = smooth(gap * 0.6, gap * 1.5, edge + chip)
    round_ = smooth(gap, gap * 5, edge + chip)
    v = 0.45 + (val - 0.5) * 0.18 + (fbm(9, 9, seed + 5, 5) - 0.5) * 0.24
    v += lit(blur(solid * 0.6 + round_ * 0.4, 3), bump) * 0.34
    v += (1 - round_) * 0.07
    crack = smooth(0.012, 0.003, np.abs(fbm(5, 5, seed + 6, 4) - 0.5)) * (per(who, seed + 7) > 0.66)
    v -= crack * 0.17
    v -= smooth(0.7, 0.82, fbm(36, 36, seed + 8, 2)) * 0.09
    v = lerp(0.12 + fbm(30, 30, seed + 9, 2) * 0.10, v, solid)
    return v, who, solid, round_


def flags():
    rects = []
    r = np.random.default_rng(81)
    rows = [0.0, 0.27, 0.5, 0.77, 1.0]
    for j in range(4):
        cuts = np.sort((np.arange(3) + 0.5 + (r.random(3) - 0.5) * 0.45) / 3 + j * 0.13)
        for k in range(3):
            a = cuts[k]
            b = cuts[(k + 1) % 3] + (1 if k == 2 else 0)
            rects.append((a % 1.0, rows[j], b - a, rows[j + 1] - rows[j]))
    v, who, solid, _ = _slabs(rects, 82, 0.005, 4.0)
    img = tone(v)
    img *= 1 + (per(who, 88)[..., None] - 0.5) * np.array([0.10, 0.0, -0.10])
    return brush(img, 0.035, 89, 8, 26)


def ashlar():
    rects = []
    r = np.random.default_rng(91)
    for j in range(5):
        n = 3
        start = (0.5 if j % 2 else 0.0) / n
        cuts = start + (np.arange(n) + (r.random(n) - 0.5) * 0.35) / n
        for k in range(n):
            b = cuts[(k + 1) % n] + (1 if k == n - 1 else 0)
            rects.append((cuts[k] % 1.0, j / 5, b - cuts[k], 1 / 5))
    v, who, solid, _ = _slabs(rects, 92, 0.006, 4.5)
    img = tone(v)
    img *= 1 + (per(who, 98)[..., None] - 0.5) * np.array([0.10, 0.0, -0.08])
    return brush(img, 0.035, 99, 8, 26)


def brick():
    rects = []
    for j in range(8):
        for k in range(4):
            rects.append(((k + (0.5 if j % 2 else 0)) / 4 % 1.0, j / 8, 1 / 4, 1 / 8))
    v, who, solid, _ = _slabs(rects, 102, 0.005, 3.5)
    img = tone(v)
    img *= 1 + (per(who, 108)[..., None] - 0.5) * np.array([0.22, 0.0, -0.10])
    return brush(img, 0.03, 109, 8, 26)


def plaster():
    v = 0.55 + (fbm(4, 4, 111, 6) - 0.5) * 0.30
    # runs of damp from above
    v -= smooth(0.52, 0.75, fbm(14, 2, 112, 4)) * 0.12
    gone = smooth(0.60, 0.63, fbm(4, 4, 113, 5))
    rim = smooth(0.565, 0.60, fbm(4, 4, 113, 5)) * (1 - gone)
    f = X * 5 % 1.0  # the laths behind
    lath = 0.28 + smooth(0.08, 0.2, np.minimum(Y * 14 % 1.0, 1 - Y * 14 % 1.0)) * 0.13 + (fbm(4, 60, 114, 3) - 0.5) * 0.14
    v = v + rim * 0.07 + lit(blur(1 - gone, 2), 3.0) * 0.2
    v = lerp(v, lath, gone)
    crack = smooth(0.010, 0.002, np.abs(fbm(4, 4, 115, 4) - 0.47))
    v -= crack * 0.15 * (1 - gone)
    img = tone(v)
    return brush(img, 0.05, 116, 9, 16)


def shingle():
    rows = 7
    n = 7
    img_v = np.zeros(X.shape)
    row = np.floor(Y * rows).astype(int)
    f = Y * rows % 1.0  # 0 at the top of a row, 1 at its lower edge
    r = np.random.default_rng(121)
    shift = np.where(row % 2 == 1, 0.5, 0.0) + r.random(rows)[row % rows] * 0.25
    u = X * n + shift
    k = np.floor(u).astype(int) % n
    fu = u % 1.0
    who = (row % rows) * n + k
    val = per(who, 122)
    drop = per(who, 123, -0.10, 0.10)
    ff = f + drop * f
    e = np.minimum(fu, 1 - fu)
    corner = smooth(0.0, 0.2, e) * 0.10
    lower = smooth(1.0, 0.93, ff + 0.10 - corner)
    side = smooth(0.015, 0.05, e)
    grain = fbm(50, 4, 124, 3)
    v = 0.36 + (val - 0.5) * 0.22 + (grain - 0.5) * 0.20 + ff * 0.16 + (fbm(8, 8, 125, 4) - 0.5) * 0.16
    v *= lerp(0.35, 1, side) * lerp(0.30, 1, lower)
    v += smooth(0.80, 0.90, ff) * smooth(1.0, 0.93, ff) * 0.05
    v *= smooth(-0.05, 0.22, f) * 0.45 + 0.55  # the shadow of the row above
    img = tone(v)
    moss = smooth(0.55, 0.70, fbm(5, 5, 126, 5))
    img = lerp(img, np.stack([v * 0.78, v * 0.93, v * 0.70], -1), moss[..., None] * 0.7)
    return brush(img, 0.03, 127, 30, 10)


def boards():
    return _boards(7, 131, 0.03, 2, True, 0.8, 0.55)


def deck():
    img = _boards(6, 141, 0.085, 1, True, 1.2)
    wet = smooth(0.5, 0.7, fbm(4, 4, 148, 4))
    return img * (1 - wet[..., None] * 0.22)


def metal():
    v = 0.46 + (fbm(6, 6, 151, 5) - 0.5) * 0.30 + (fbm(3, 120, 152, 2) - 0.5) * 0.10
    pit = smooth(0.64, 0.74, fbm(26, 26, 153, 3))
    v -= pit * 0.14
    d1, d2, who, _, _ = cells(5, 5, 154, 0.9)
    v += smooth(0.03, 0.0, np.abs(d2 - d1)) * 0.05
    rust = smooth(0.54, 0.68, fbm(5, 5, 155, 5))
    img = tone(v)
    img = lerp(img, np.stack([v * 1.08, v * 0.84, v * 0.66], -1), rust[..., None] * 0.65)
    return brush(img, 0.04, 156)


def cloth():
    warp = np.sin(X * np.pi * 2 * 64) * np.sin(Y * np.pi * 2 * 64)
    v = 0.52 + (fbm(5, 5, 161, 5) - 0.5) * 0.26 + warp * 0.03
    v += np.sin((X + fbm(3, 3, 162, 3) * 0.2) * np.pi * 2 * 4) * 0.05
    stain = smooth(0.55, 0.72, fbm(4, 4, 163, 4))
    v -= stain * 0.12
    return brush(tone(v), 0.05, 164, 6, 20)


def crust():
    f1, f2, who, dx, dy = cells(15, 15, 171, 0.95)
    val = per(who, 172)
    size = per(who, 173, 0.25, 0.52)
    d = np.sqrt(dx ** 2 + dy ** 2) / size
    shell = smooth(1.0, 0.85, d)
    hole = smooth(0.42, 0.30, d)
    ridge = np.sin(np.arctan2(dy, dx) * 9 + val * 6) * 0.06
    v = 0.26 + (fbm(20, 20, 174, 4) - 0.5) * 0.22
    here = shell * (val > 0.35)
    v = lerp(v, 0.56 + ridge + (1 - d) * 0.06 + lit(blur(here, 3), 2.0) * 0.3, here)
    v = lerp(v, 0.10, hole * here)
    img = tone(v)
    weed = (1 - here) * smooth(0.40, 0.60, fbm(7, 7, 175, 4))
    return lerp(img, np.stack([v * 0.78, v * 1.0, v * 0.78], -1), weed[..., None])


def silt():
    w = fbm(4, 4, 181, 4) * 0.22
    rip = np.sin((Y * 11 + X * 2 + w * 9) * np.pi * 2) * 0.5 + 0.5
    v = 0.40 + (rip ** 1.5 - 0.4) * 0.13 * smooth(0.35, 0.6, fbm(3, 3, 182, 3)) + (fbm(9, 9, 183, 5) - 0.5) * 0.24
    f1, f2, who, dx, dy = cells(13, 13, 184, 1.0)
    peb = smooth(0.16, 0.10, f1) * (per(who, 185) > 0.72)
    v = lerp(v, 0.55 + lit(blur(peb, 3), 2.0) * 0.4, peb)
    v -= smooth(0.66, 0.78, fbm(34, 34, 186, 2)) * 0.08
    return brush(tone(v), 0.04, 187, 8, 24)


def rope():
    # strands that wind: diagonal lobes, repeating both ways
    p = (X * 8 + Y * 4) % 1.0
    lobe = np.sin(p * np.pi)
    fib = fbm(12, 40, 191, 3, u=X + Y * 0.5, v=Y - X)
    v = 0.16 + lobe ** 0.7 * 0.42 + (fib - 0.5) * 0.24
    return brush(tone(v, (0.96, 1, 1), (1.05, 1, 0.9)), 0.03, 192)


# ---------------------------------------------------------------- the sheet with holes in it

def cutouts(size=1024):
    """Left half: net above, weed below. Right half: sixteen 128 px pictures."""
    S = size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # -- a net, 256 px and repeating: 4 by 4 diamonds of doubled cord with knots
    k = 4
    n = 512
    net = Image.new("RGBA", (n * k, n * k), (150, 135, 110, 0))
    d = ImageDraw.Draw(net)
    cell = n * k // 4
    jig = np.random.default_rng(3)
    for i in range(-1, 6):
        for j in range(-1, 6):
            x, y = i * cell, j * cell
            for (ax, ay, bx, by) in ((x + cell / 2, y, x + cell, y + cell / 2), (x + cell, y + cell / 2, x + cell / 2, y + cell),
                                     (x + cell / 2, y + cell, x, y + cell / 2), (x, y + cell / 2, x + cell / 2, y)):
                d.line([(ax, ay), (bx, by)], fill=(168, 150, 120, 255), width=int(cell * 0.085))
    for i in range(-1, 6):
        for j in range(-1, 6):
            for (x, y) in ((i * cell + cell / 2, j * cell), (i * cell, j * cell + cell / 2)):
                r = cell * 0.085
                d.ellipse([x - r, y - r, x + r, y + r], fill=(205, 186, 150, 255))
    net = net.resize((512, 512), Image.LANCZOS)
    im.paste(net, (0, 0))
    # -- weed: fronds hanging from the top edge
    weed = Image.new("RGBA", (1024, 1024), (70, 92, 62, 0))
    d = ImageDraw.Draw(weed)
    r = np.random.default_rng(8)
    for s in range(64):
        x = (s + r.random()) / 64 * 1024
        ln = 380 + r.random() * 600
        w = 14 + r.random() * 20
        g = 0.55 + r.random() * 0.6
        col = tuple(int(c * g) for c in (110, 138, 86)) + (255,)
        a = r.random() * 6
        pts = []
        for t in np.linspace(0, 1, 14):
            xx = x + np.sin(t * 5 + a) * 26 * t + (r.random() - 0.5) * 6
            pts.append((xx, t * ln, w * (1 - t) ** 0.6 * (1 + 0.35 * np.sin(t * 24 + a))))
        for off in (-1024, 0, 1024):
            poly = [(p[0] - p[2] + off, p[1]) for p in pts] + [(p[0] + p[2] + off, p[1]) for p in reversed(pts)]
            d.polygon(poly, fill=col)
            d.line([(p[0] + off, p[1]) for p in pts], fill=tuple(int(c * 1.25) for c in col[:3]) + (255,), width=4)
    im.paste(weed.resize((512, 512), Image.LANCZOS), (0, 512))
    # -- the small pictures
    for i, name in enumerate(PICTURES):
        q = 4
        t = Image.new("RGBA", (128 * q, 128 * q), (0, 0, 0, 0))
        _picture(name, ImageDraw.Draw(t), 128 * q, t)
        x, y = 512 + (i % 4) * 128, (i // 4) * 128
        im.paste(t.resize((128, 128), Image.LANCZOS), (x, y))
    # clear pixels take the colour of their neighbours, so edges do not go dark when made smaller
    a = np.asarray(im).astype(float)
    rgb, al = a[..., :3], a[..., 3:]
    b = np.asarray(Image.fromarray((np.concatenate([rgb * al / 255, al], -1)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(float)
    fill = b[..., :3] / np.maximum(b[..., 3:] / 255, 0.02)
    rgb = np.where(al > 40, rgb, np.clip(fill, 0, 255))
    return Image.fromarray(np.concatenate([rgb, al], -1).astype(np.uint8))


# four to a row, from the top left; forge.py finds them by name
PICTURES = ["fish", "anchor", "candle", "coin", "key", "hook", "saw", "rope_sign",
            "barrel_sign", "scales", "crown", "bell", "compass", "ledger", "chalk", "gull"]


def _picture(name, d, s, im):
    def P(*pts):
        return [(x * s, y * s) for x, y in pts]
    bone, amber, teal, red, dark = (222, 213, 191, 255), (226, 170, 78, 255), (84, 170, 150, 255), (176, 66, 58, 255), (26, 34, 38, 255)
    L = lambda pts, c, w: d.line(P(*pts), fill=c, width=int(w * s), joint="curve")
    C = lambda x, y, r, c=None, o=None, w=0.05: d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=c, outline=o, width=int(w * s))
    if name == "fish":
        t = np.linspace(0, np.pi, 24)
        d.polygon(P(*[(0.12 + 0.56 * i / 23, 0.5 - np.sin(a) * 0.19) for i, a in enumerate(t)], *[(0.68 - 0.56 * i / 23, 0.5 + np.sin(a) * 0.19) for i, a in enumerate(t)]), fill=bone)
        d.polygon(P((0.62, 0.5), (0.9, 0.3), (0.83, 0.5), (0.9, 0.7)), fill=bone)
        C(0.26, 0.46, 0.03, dark)
        for k in range(4):
            d.arc([(0.30 + k * 0.08) * s, 0.38 * s, (0.40 + k * 0.08) * s, 0.62 * s], -70, 70, fill=(120, 130, 125, 255), width=int(0.02 * s))
    elif name == "anchor":
        L([(0.5, 0.26), (0.5, 0.84)], bone, 0.08); C(0.5, 0.19, 0.08, None, bone, 0.05)
        L([(0.32, 0.36), (0.68, 0.36)], bone, 0.07)
        d.arc([0.18 * s, 0.30 * s, 0.82 * s, 0.88 * s], 15, 165, fill=bone, width=int(0.08 * s))
        d.polygon(P((0.10, 0.66), (0.17, 0.52), (0.30, 0.66)), fill=bone); d.polygon(P((0.90, 0.66), (0.83, 0.52), (0.70, 0.66)), fill=bone)
    elif name == "candle":
        d.rectangle([0.4 * s, 0.42 * s, 0.6 * s, 0.82 * s], fill=bone); d.rectangle([0.28 * s, 0.80 * s, 0.72 * s, 0.88 * s], fill=amber)
        d.polygon(P((0.5, 0.08), (0.61, 0.28), (0.5, 0.39), (0.39, 0.28)), fill=amber)
    elif name == "coin":
        C(0.5, 0.5, 0.36, amber); C(0.5, 0.5, 0.29, None, (150, 104, 40, 255), 0.03)
        L([(0.5, 0.32), (0.5, 0.68)], (150, 104, 40, 255), 0.06); L([(0.36, 0.44), (0.64, 0.44)], (150, 104, 40, 255), 0.05)
    elif name == "key":
        C(0.5, 0.26, 0.15, None, amber, 0.07); L([(0.5, 0.4), (0.5, 0.88)], amber, 0.08); L([(0.5, 0.84), (0.68, 0.84)], amber, 0.07); L([(0.5, 0.70), (0.64, 0.70)], amber, 0.06)
    elif name == "hook":
        L([(0.58, 0.10), (0.58, 0.58)], bone, 0.09); d.arc([0.24 * s, 0.40 * s, 0.62 * s, 0.88 * s], 0, 190, fill=bone, width=int(0.09 * s))
        d.polygon(P((0.16, 0.66), (0.28, 0.44), (0.38, 0.66)), fill=bone)
    elif name == "saw":
        teeth = [(0.10, 0.40)]
        for k in range(9):
            teeth += [(0.14 + k * 0.063, 0.62), (0.17 + k * 0.063, 0.54)]
        d.polygon(P(*teeth, (0.72, 0.62), (0.72, 0.32)), fill=bone); d.polygon(P((0.70, 0.28), (0.92, 0.32), (0.90, 0.66), (0.70, 0.64)), fill=(150, 96, 56, 255))
    elif name == "rope_sign":
        for k in range(4):
            C(0.5, 0.5, 0.36 - k * 0.085, None, (196, 164, 108, 255), 0.055)
    elif name == "barrel_sign":
        d.polygon(P((0.32, 0.12), (0.68, 0.12), (0.76, 0.5), (0.68, 0.88), (0.32, 0.88), (0.24, 0.5)), fill=(150, 104, 62, 255))
        for y in (0.24, 0.5, 0.76):
            L([(0.25, y), (0.75, y)], dark, 0.05)
    elif name == "scales":
        L([(0.5, 0.14), (0.5, 0.84)], amber, 0.05); L([(0.18, 0.26), (0.82, 0.26)], amber, 0.05); L([(0.32, 0.86), (0.68, 0.86)], amber, 0.07)
        for x in (0.2, 0.8):
            L([(x, 0.26), (x - 0.11, 0.54)], amber, 0.018); L([(x, 0.26), (x + 0.11, 0.54)], amber, 0.018)
            d.pieslice([(x - 0.13) * s, 0.42 * s, (x + 0.13) * s, 0.66 * s], 0, 180, fill=amber)
    elif name == "crown":
        d.polygon(P((0.16, 0.72), (0.12, 0.30), (0.32, 0.50), (0.5, 0.20), (0.68, 0.50), (0.88, 0.30), (0.84, 0.72)), fill=amber); d.rectangle([0.16 * s, 0.74 * s, 0.84 * s, 0.84 * s], fill=amber)
    elif name == "bell":
        d.pieslice([0.28 * s, 0.16 * s, 0.72 * s, 0.70 * s], 180, 360, fill=amber); d.polygon(P((0.28, 0.42), (0.72, 0.42), (0.82, 0.74), (0.18, 0.74)), fill=amber); C(0.5, 0.80, 0.07, amber)
    elif name == "compass":
        C(0.5, 0.5, 0.45, None, bone, 0.025); C(0.5, 0.5, 0.34, None, bone, 0.012)
        for k in range(16):
            a = k * np.pi / 8
            r = 0.44 if k % 4 == 0 else 0.33 if k % 2 == 0 else 0.22
            c, si = np.cos(a), np.sin(a)
            w = 0.075 if k % 4 == 0 else 0.055
            d.polygon(P((0.5, 0.5), (0.5 + c * r * 0.3 - si * w, 0.5 + si * r * 0.3 + c * w), (0.5 + c * r, 0.5 + si * r)), fill=amber if k % 4 == 0 else bone)
            d.polygon(P((0.5, 0.5), (0.5 + c * r * 0.3 + si * w, 0.5 + si * r * 0.3 - c * w), (0.5 + c * r, 0.5 + si * r)), fill=(150, 106, 46, 255) if k % 4 == 0 else (128, 128, 118, 255))
    elif name == "ledger":
        d.rectangle([0.06 * s, 0.10 * s, 0.94 * s, 0.90 * s], fill=(214, 201, 170, 255)); L([(0.5, 0.10), (0.5, 0.90)], (140, 122, 92, 255), 0.02)
        r = np.random.default_rng(4)
        for k in range(9):
            y = 0.19 + k * 0.075
            for x0 in (0.11, 0.55):
                L([(x0, y), (x0 + 0.2 + r.random() * 0.13, y)], (70, 62, 58, 255), 0.014)
    elif name == "chalk":
        r = np.random.default_rng(6)
        for row in range(3):
            for k in range(5):
                x = 0.12 + k * 0.15; y = 0.16 + row * 0.28
                L([(x, y), (x + 0.02, y + 0.17)], (214, 216, 206, 210), 0.02)
            L([(0.08, y + 0.15), (0.74, y + 0.02)], (214, 216, 206, 210), 0.02)
    elif name == "gull":
        d.polygon(P((0.04, 0.34), (0.28, 0.28), (0.46, 0.46), (0.54, 0.46), (0.72, 0.28), (0.96, 0.34), (0.74, 0.40), (0.58, 0.60), (0.5, 0.74), (0.42, 0.60), (0.26, 0.40)), fill=(226, 228, 222, 255))
        d.polygon(P((0.04, 0.34), (0.20, 0.31), (0.16, 0.37)), fill=dark); d.polygon(P((0.96, 0.34), (0.80, 0.31), (0.84, 0.37)), fill=dark)


def noises():
    """Four kinds of cloud in one small picture, for the shaders: broad, fine, a net of light as on
    a harbour floor, and long waves."""
    broad = fbm(4, 4, 201, 5)
    fine = fbm(14, 14, 202, 4)
    f1, f2, _, _, _ = cells(7, 7, 203, 1.0, u=X + (broad - 0.5) * 0.08, v=Y + (fine - 0.5) * 0.05)
    light = np.clip(1 - (f2 - f1) * 2.2, 0, 1) ** 2
    waves = fbm(5, 13, 204, 4)
    n = lambda a: (np.clip((a - a.min()) / (a.max() - a.min()), 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(np.stack([n(broad), n(fine), n(light), n(waves)], -1)).resize((256, 256), Image.LANCZOS)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    sheet = Image.new("RGB", (OUT * 4, OUT * 4))
    for i, name in enumerate(LAYERS):
        # a tile from painted/ (see studio.py) goes in place of the one worked out here
        ready = os.path.join(os.path.dirname(os.path.abspath(__file__)), "painted", name + ".png")
        if os.path.exists(ready):
            a = np.asarray(Image.open(ready).convert("RGB")) / 255.0
        else:
            a = np.clip(globals()[name](), 0, 1)
        # every tile averages the same, so that a colour means the same on each
        a = np.clip(a * (0.46 / a.mean()), 0, 1)
        t = Image.fromarray((a * 255).astype(np.uint8)).resize((OUT, OUT), Image.LANCZOS)
        sheet.paste(t, (i % 4 * OUT, i // 4 * OUT))
    sheet.save(os.path.join(out, "surfaces.png"))
    cutouts().save(os.path.join(out, "cutouts.png"))
    noises().save(os.path.join(out, "noise.png"))


if __name__ == "__main__":
    main()
