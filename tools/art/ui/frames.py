"""Makes the interface's frames, buttons, bars and dials: tarnished brass, slate, leather and chart
paper, worked as relief and lit from the upper left. Run from the repo root:

    python tools/art/ui/frames.py game/assets/ui/frames

Everything is drawn four times over and kept at twice its size on the screen, so that it stays
sharp on a fine display. Sizes here are in the game's own units (a 1440 by 810 screen). Frames are
stretched by the game between their margins; the grain in the part that repeats is made to meet
itself.
"""
import os, sys
import numpy as np
import cv2
from PIL import Image

SS, KEEP = 4, 2
out = sys.argv[1] if len(sys.argv) > 1 else 'game/assets/ui/frames'


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


INK, DEEP, SLATE, BONE = rgb('0B1A20'), rgb('12303A'), rgb('3A4F55'), rgb('DED5BF')
BRASS, AMBER, VERD, PAPER = rgb('96794C'), rgb('F2B24C'), rgb('4E9A87'), rgb('D9C79A')


def grid(w, h):
    y, x = np.mgrid[0:h * SS, 0:w * SS].astype(np.float32)
    return (x + .5) / SS, (y + .5) / SS


def noise(w, h, m=None, scale=4.0, seed=0):
    """Soft grain, 0 to 1. With a margin it repeats with the length of the middle part."""
    rnd = np.random.default_rng(seed)
    pw, ph = ((w - 2 * m) * SS, (h - 2 * m) * SS) if m else (w * SS, h * SS)
    pw, ph = max(pw, 8), max(ph, 8)
    f = np.fft.fft2(rnd.standard_normal((ph, pw)))
    fy, fx = np.fft.fftfreq(ph)[:, None], np.fft.fftfreq(pw)[None]
    k = np.hypot(fx, fy) * SS * scale
    a = np.real(np.fft.ifft2(f * np.exp(-k * k * 6)))
    a = (a - a.min()) / (np.ptp(a) + 1e-9)
    if m:
        y = (np.arange(h * SS) - m * SS) % ph; x = (np.arange(w * SS) - m * SS) % pw
        a = a[y][:, x]
    return a


def grain(w, h, m=None, seed=0):
    return .5 * noise(w, h, m, 9, seed) + .3 * noise(w, h, m, 3, seed + 1) + .2 * noise(w, h, m, 1.1, seed + 2)


# ---------- shapes: how far each spot is inside an outline, in units

def rect(x, y, w, h, inset=0.0, r=3.0):
    qx, qy = np.abs(x - w / 2) - (w / 2 - inset - r), np.abs(y - h / 2) - (h / 2 - inset - r)
    return r - (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0))


def plaque(x, y, w, h, inset=0.0, bite=6.0):
    """A ship's nameplate: square, with a quarter circle bitten out of each corner."""
    d = rect(x, y, w, h, inset, .6)
    cx, cy = np.minimum(x - inset, w - inset - x), np.minimum(y - inset, h - inset - y)
    return np.minimum(d, np.hypot(np.maximum(cx, -9), np.maximum(cy, -9)) - bite)


def disc(x, y, cx, cy, r):
    return r - np.hypot(x - cx, y - cy)


def ramp(d, a, b):
    t = np.clip((d - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bar(d, a, b, round_=1.0):
    """The height of a rounded moulding between two depths inside an outline."""
    t = np.clip((d - a) / (b - a), 0, 1)
    return np.sqrt(np.maximum(1 - (2 * t - 1) ** 2, 0)) ** round_


def cover(d):
    return np.clip(d * SS + .5, 0, 1)


# ---------- light

def lit(h, base, metal=0.0, gloss=0.4, relief=1.0, amb=.42):
    """Colours a height map. `metal` 0 to 1 bends the light as a polished thing does."""
    h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), .7)
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=1 / 8) * SS * relief, cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=1 / 8) * SS * relief
    n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-.5, -.68, .54]); L = L / np.linalg.norm(L)
    dif = np.clip(n @ L, 0, 1)
    H = L + np.array([0, 0, 1]); H = H / np.linalg.norm(H)
    spec = np.clip(n @ H, 0, 1) ** (10 + 60 * gloss)
    # what a polished surface mirrors: lamplight above, the sea below
    up = -n[..., 1] * .8 - n[..., 0] * .45
    env = np.clip(.5 + up * .75, 0, 1)
    warm = np.dstack([.24 + .98 * env, .28 + .86 * env, .36 + .62 * env])
    metal = np.asarray(metal)[..., None] if np.ndim(metal) else metal
    flat = base * (amb + (1 - amb) * 1.35 * dif[..., None])
    shine = base * warm * 1.12 + spec[..., None] * np.array([1, .9, .7]) * (.2 + .4 * gloss)
    col = flat * (1 - metal) + shine * metal + spec[..., None] * (1 - metal) * .12
    rim = np.clip(-(n @ np.array([-.5, -.6, 0.])), 0, 1) ** 2
    return col + rim[..., None] * np.array([.05, .16, .17]) * metal


def cavity(h, r=2.0):
    return np.clip((cv2.GaussianBlur(h.astype(np.float32), (0, 0), r * SS) - h) * 1.4, 0, 1)


def brass(h, g, tone=BRASS, age=1.0, relief=1.0):
    """Old brass: dark in its hollows, green where the salt has sat, bright where hands have rubbed."""
    c = cavity(h)
    base = tone * (.72 + .5 * g[..., None])
    base = base * (1 - .62 * np.clip(c * 1.5, 0, 1)[..., None])
    v = np.clip((g - .5) * 5, 0, 1) * np.clip(c * 3 + .3, 0, 1) * age
    base = base * (1 - .75 * v[..., None]) + VERD * .8 * .75 * v[..., None]
    return lit(h + (g - .5) * .16, base, 1 - .55 * v, .45, relief)


def rivet(x, y, spots, r):
    h = np.zeros_like(x)
    for cx, cy in spots:
        h = np.maximum(h, np.sqrt(np.maximum(1 - ((x - cx) ** 2 + (y - cy) ** 2) / r ** 2, 0)))
    return h


def over(under, a_under, top, a_top):
    a = a_top + a_under * (1 - a_top)
    c = (top * a_top[..., None] + under * (a_under * (1 - a_top))[..., None]) / np.maximum(a, 1e-4)[..., None]
    return c, a


def keep(name, col, a, w, h):
    im = np.dstack([np.clip(col, 0, 1) * a[..., None], a]).astype(np.float32)
    im = cv2.resize(im, (w * KEEP, h * KEEP), interpolation=cv2.INTER_AREA)
    al = np.clip(im[..., 3:], 0, 1)
    im = np.dstack([np.clip(im[..., :3] / np.maximum(al, 1e-3), 0, 1), al])
    os.makedirs(out, exist_ok=True)
    Image.fromarray((im * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(out, name + '.png'))


def shadow(d, r=5.0, k=.6, dy=1.5):
    """A soft shadow round an outline whose depth is d."""
    return np.clip(1 + d / r, 0, 1) ** 2 * k


# ---------- frames

def corner_marks(x, y, w, h, at):
    return [(at, at), (w - at, at), (at, h - at), (w - at, h - at)]


def panel(name, w=128, h=128, m=36, fill=(DEEP * .62, INK * .95), rim=8.0, bite=11.0, pad=6, plates=True, fill_a=.97, seed=1):
    x, y = grid(w, h); g = grain(w, h, m, seed)
    d = plaque(x, y, w, h, pad, bite)
    # the ground: slate or leather, a little lighter towards the top
    t = np.clip((y - pad) / (h - 2 * pad), 0, 1)[..., None]
    ground = fill[0] * (1 - t) + fill[1] * t
    ground = lit((g - .5) * .5, ground * (.82 + .36 * g[..., None]), 0, .1, 1, .6)
    ground = ground * (1 - .5 * np.exp(-np.maximum(d - rim, 0) / 5)[..., None])
    a = cover(d - 1) * fill_a
    # the moulding: a fat outer bead, a groove, a fine inner bead
    hgt = bar(d, 0, rim * .62) * 2.6 + bar(d, rim * .7, rim) * 1.3
    col = brass(hgt, g)
    col, a = over(ground, a, col, cover(d) * cover(rim - d))
    if plates:
        # a riveted plate over each corner
        cx, cy = np.minimum(x, w - x) - pad, np.minimum(y, h - y) - pad
        L = m - pad - 5
        dp = np.minimum(np.minimum(d + .8, L - np.maximum(cx, cy)), np.minimum((L * 1.16 - (cx + cy)), 99))
        hp = np.clip(dp / 1.6, 0, 1) * 2.2 + 2.0
        sp = rivet(x, y, corner_marks(x, y, w, h, pad + bite * .72 + 6.2), 2.5) * 2.4
        line = bar(dp, 2.4, 3.6) * -1.0
        cp = brass(hp + sp + line, g, BRASS * 1.08)
        drop = cover(dp + 1.5) * .5 * cover(d)
        col, a = over(col, a, np.zeros_like(col), drop)
        col, a = over(col, a, cp, cover(dp))
    sh = shadow(d, pad + 1, .7)
    col, a = over(np.zeros_like(col) + INK * .2, sh, col, a)
    keep(name, col, a, w, h)


def thin(name, w=64, h=64, m=16, fill=INK, tone=BRASS, rim=2.6, bite=4.0, pad=3, fill_a=.9, glow=None, inset=False, seed=3, age=1.0, light=1.0):
    x, y = grid(w, h); g = grain(w, h, m, seed)
    d = plaque(x, y, w, h, pad, bite)
    t = np.clip((y - pad) / (h - 2 * pad), 0, 1)[..., None]
    if inset:
        t = 1 - t
    ground = fill * (1.28 - .5 * t) * light * (.86 + .28 * g[..., None])
    ground = ground * (1 - .45 * np.exp(-np.maximum(d - rim, 0) / 3)[..., None])
    if glow is not None:
        ground = ground + glow * (np.exp(-np.maximum(d - rim, 0) / 7) * .55)[..., None]
    a = cover(d - .5) * fill_a   # nothing inside, for a rim to lay over a picture, when it is 0
    col = brass(bar(d, 0, rim) * 1.7, g, tone, age)
    if glow is not None:
        col = col + glow * .25
    col, a = over(ground, a, col, cover(d) * cover(rim - d))
    sh = shadow(d, pad + .5, .5) * ((d < 0) | (fill_a > 0))
    if glow is not None:
        halo = np.clip(1 + d / (pad + .5), 0, 1) ** 1.5 * .85 * ((d < 0) | (fill_a > 0))
        col, a = over(np.zeros_like(col) + glow, halo, col, a)
    else:
        col, a = over(np.zeros_like(col), sh, col, a)
    keep(name, col, a, w, h)


def button(name, fill, tone, glow=0.0, down=False, w=72, h=48, m=18, pad=4, bite=6.0, rim=3.4, age=1.0, dim=1.0, a_=1.0, seed=5):
    """A plate that stands proud of the table; pressed, it sinks."""
    x, y = grid(w, h); g = grain(w, h, m, seed)
    d = plaque(x, y, w, h, pad, bite)
    face = np.clip((d - rim) / 3.0, 0, 1)
    hgt = bar(d, 0, rim) * 2.2 + (face * 1.5 if not down else (1 - face) * 1.2)
    t = np.clip((y - pad) / (h - 2 * pad), 0, 1)[..., None]
    t = 1 - t if down else t
    base = fill * (1.3 - .55 * t) * (.84 + .32 * g[..., None])
    ground = lit(hgt + (g - .5) * .3, base, 0, .35, .8, .55)
    ground = ground + AMBER * glow * (np.exp(-np.maximum(d - rim, 0) / 8) * .5 + .08)[..., None]
    col = brass(hgt, g, tone, age) + AMBER * glow * .22
    a = cover(d)
    col, a = over(ground, a, col, cover(d) * cover(rim - d))
    line = cover(d - rim) * cover(rim + .9 - d) * .65
    col, a = over(col, a, np.zeros_like(col), line)
    under = np.clip(1 + d / (pad + .5), 0, 1) ** 1.6 * (.85 if glow else .45)
    tint = AMBER * .9 if glow > .5 else np.zeros(3)
    col, a = over(np.zeros_like(col) + tint, under, col * dim, a)
    keep(name, col, a * a_, w, h)


def focus():
    w = h = 48; x, y = grid(w, h); d = plaque(x, y, w, h, 3, 6)
    line = cover(d) * cover(1.8 - d); halo = np.exp(-np.abs(d - .8) / 1.7) * .6
    keep('focus', np.zeros((h * SS, w * SS, 3)) + rgb('FFE2A0'), np.clip(line + halo, 0, 1), w, h)


def slot(name, tone, w=64, h=64, m=14, rim=5.0, pad=2, age=1.0, r=5.0, grey=False):
    """The rim of a picture: metal, with nothing in the middle."""
    x, y = grid(w, h); g = grain(w, h, m, 8)
    d = rect(x, y, w, h, pad, r)
    hgt = bar(d, 0, rim * .72) * 2.4 + bar(d, rim * .74, rim) * 1.0
    col = brass(hgt, g, tone, age)
    if grey:
        l = col.mean(-1, keepdims=True); col = np.repeat(np.clip(l * 1.15, 0, 1), 3, 2)
    a = cover(d) * cover(rim - d)
    inner = np.exp(-np.maximum(d - rim, 0) / 2.2) * .75 * cover(d - rim)
    col, a = over(np.zeros_like(col), inner, col, a)
    col, a = over(np.zeros_like(col), np.clip(1 + d / (pad + .4), 0, 1) ** 2 * .6 * (d < 0), col, a)
    keep(name, col, a, w, h)


def hoop(name, w=80, rim=6.0, tone=BRASS, grey=False, ticks=0, face=None):
    x, y = grid(w, w); g = grain(w, w, None, 12); c = w / 2
    d = disc(x, y, c, c, c - 3)
    hgt = bar(d, 0, rim * .7) * 2.6 + bar(d, rim * .74, rim) * 1.2
    col = brass(hgt, g, tone, 0 if grey else 1)
    if grey:
        col = np.repeat(np.clip(col.mean(-1, keepdims=True) * 1.15, 0, 1), 3, 2)
    a = cover(d) * cover(rim - d)
    under, ua = np.zeros_like(col), np.exp(-np.maximum(d - rim, 0) / 3) * .7 * cover(d - rim)
    if face is not None:
        t = np.clip(np.hypot(x - c * .8, y - c * .7) / w, 0, 1)[..., None]
        under = face * (1.25 - .8 * t) * (.88 + .24 * g[..., None]); ua = cover(d - 1)
        for k in range(ticks):
            an = k / ticks * 2 * np.pi; big = k % 5 == 0
            px, py = (x - c) * np.sin(an) - (y - c) * np.cos(an), (x - c) * np.cos(an) + (y - c) * np.sin(an)
            R = c - 3 - rim - 1.5
            mark = cover(np.minimum((1.0 if big else .55) - np.abs(py), np.minimum(px - (R - (6 if big else 3)), R - px)))
            under = under * (1 - mark[..., None]) + BONE * .85 * mark[..., None]
        under = under * (1 - .5 * np.exp(-np.maximum(d - rim, 0) / 3)[..., None])
    col, a = over(under, ua, col, a)
    col, a = over(np.zeros_like(col), np.clip(1 + d / 3, 0, 1) ** 2 * .6 * (d < 0), col, a)
    keep(name, col, a, w, w)


def bars():
    # the trough a bar lies in
    w, h, m = 40, 20, 9
    x, y = grid(w, h); g = grain(w, h, None, 4); d = rect(x, y, w, h, 1, 4)
    hgt = bar(d, 0, 2.4) * 1.6
    ground = INK * .55 * (.7 + .5 * (y / h))[..., None]
    col, a = over(ground, cover(d) * .94, brass(hgt, g * 0 + .45, BRASS * .8), cover(d) * cover(2.4 - d))
    keep('trough', col, a, w, h)
    # the colour in it: white here, washed by the game; rounded like a glass tube
    w, h = 16, 16; x, y = grid(w, h); t = y / h
    v = .62 + .5 * np.exp(-((t - .28) / .16) ** 2) - .26 * np.clip(t - .55, 0, 1) * 2 + .16 * np.exp(-((t - .94) / .08) ** 2)
    keep('fill', np.repeat(np.clip(v, 0, 1)[..., None], 3, 2), np.ones_like(v), w, h)
    # slim ones, for nameplates
    w, h = 24, 12; x, y = grid(w, h); d = rect(x, y, w, h, 0, 2.5)
    keep('trough_slim', np.zeros((h * SS, w * SS, 3)) + INK * .35, cover(d) * .92, w, h)


def paper(name, w=160, h=160, m=36, seed=6, tone=PAPER, pad=7.0, torn=5.0, burnt=5.5):
    """Chart paper: foxed, creased, its edge torn soft."""
    x, y = grid(w, h); g = grain(w, h, m, seed); big = noise(w, h, m, 14, seed + 5)
    d = rect(x, y, w, h, pad, 2) + (noise(w, h, m, 1.6, seed + 9) - .5) * torn
    base = tone * (.86 + .2 * g[..., None]) * (.93 + .14 * big[..., None])
    stain = np.clip((big - .62) * 4, 0, 1)
    base = base * (1 - .16 * stain[..., None] * np.array([.6, 1, 1.5]))
    burn = np.exp(-np.maximum(d, 0) / burnt)
    base = base * (1 - .62 * burn[..., None] * np.array([.7, .95, 1.15]))
    col = lit((g - .5) * .7 + np.clip(d, 0, 1.5) * .5, base, 0, .05, 1, .62)
    a = cover(d)
    col, a = over(np.zeros_like(col), shadow(d, pad - .5, .65), col, a)
    keep(name, col, a, w, h)


def small():
    # a box to tick
    for name, on in (('check_off', 0), ('check_on', 1)):
        w = h = 24; x, y = grid(w, h); g = grain(w, h, None, 3); d = rect(x, y, w, h, 2, 3.5)
        col, a = over(INK * .7 + 0 * x[..., None], cover(d), brass(bar(d, 0, 2.6) * 1.8, g), cover(d) * cover(2.6 - d))
        if on:
            f = np.minimum(disc(x, y, 12, 12.5, 5.6), 99); hot = np.clip(f / 5.6, 0, 1)[..., None]
            col, a = over(col, a, rgb('E8862C') * (1 - hot) + rgb('FFF0B8') * hot, cover(f))
            col = col + AMBER * (np.exp(-np.maximum(-f, 0) / 3.5) * .45)[..., None] * cover(d - 2.6)[..., None]
        keep(name, col, a, w, h)
    # a knob to slide
    w = h = 26; x, y = grid(w, h); g = grain(w, h, None, 9); d = disc(x, y, 13, 13, 11)
    for name, k in (('knob', 0), ('knob_on', .5)):
        col = brass(np.sqrt(np.clip(1 - ((11 - d) / 11) ** 2, 0, 1)) * 5 + bar(d, 4, 6) * -1, g, BRASS * 1.1, .4) + AMBER * k * .5
        col, a = over(np.zeros_like(col) + AMBER * k, np.clip(1 + d / 2, 0, 1) ** 2 * .6, col, cover(d)); keep(name, col, a, w, h)
    # the groove it slides in, and its lit part
    w, h = 24, 12; x, y = grid(w, h); d = rect(x, y, w, h, 2, 3)
    keep('groove', INK * .5 * (.6 + .9 * (y / h))[..., None], cover(d), w, h)
    keep('groove_on', rgb('D98A2E') * (1.3 - .7 * (y / h))[..., None], cover(d - .8), w, h)
    # scroll bars
    w, h = 12, 40; x, y = grid(w, h); g = grain(w, h, None, 9); d = rect(x, y, w, h, 2, 3.5)
    keep('scroll', brass(np.clip(d, 0, 2.5) * 1.1, g * .3 + .3, BRASS * .85), cover(d), w, h)
    keep('scroll_on', brass(np.clip(d, 0, 2.5) * 1.1, g * .3 + .3, BRASS * 1.2) + AMBER * .12, cover(d), w, h)
    d = rect(x, y, w, h, 3, 3); keep('scroll_track', INK * .45 + 0 * x[..., None], cover(d) * .7, w, h)
    # the little arrow of a list that opens
    w = h = 16; x, y = grid(w, h); d = np.minimum(y - 5, (11.5 - y) - np.abs(x - 8) * 1.05 + 0) * .7
    keep('arrow', AMBER + 0 * x[..., None], cover(d), w, h)
    # a key's cap
    w, h, m = 28, 24, 9; x, y = grid(w, h); d = rect(x, y, w, h, 1, 4.5); top = rect(x, y + 1.6, w, h, 3.2, 3.2)
    col = lit(np.clip(top, 0, 2) * .7, rgb('D8CFB8') * (1.0 - .22 * (y / h))[..., None], 0, .3, 1, .55)
    side = rgb('6E6754') * (1 - .4 * (y / h))[..., None]
    col, a = over(side + 0 * x[..., None], cover(d), col, cover(top)); keep('keycap', col, a, w, h)
    # a line with a lozenge, to part one thing from the next
    w, h = 256, 16; x, y = grid(w, h); g = grain(w, h, None, 3); c = np.abs(x - w / 2)
    f = np.clip(1 - c / (w / 2), 0, 1) ** .7
    line = 1.0 * f + .15 - np.abs(y - 8); loz = 5.2 - (c * .8 + np.abs(y - 8)); loz2 = 2.6 - (np.abs(c - 12) + np.abs(y - 8))
    d = np.maximum(np.maximum(np.where(c < 7, -9, line), loz), loz2)
    col = brass(np.clip(d, 0, 3) * 1.3, g * .4 + .3, BRASS * 1.15, .3); keep('divider', col, cover(d) * np.clip(f * 2.2, 0, 1), w, h)
    # the strip a banner is written on
    w, h = 512, 72; x, y = grid(w, h); c = np.abs(x / w - .5) * 2; f = np.clip((1 - c) * 1.9, 0, 1) ** 1.3
    a = f * .84 * np.clip(np.minimum(y - 6, h - 6 - y) / 2, 0, 1); col = np.zeros((h * SS, w * SS, 3)) + INK * .6
    for yy, th in ((6, 1.3), (h - 6, 1.3)):
        ln = cover(th - np.abs(y - yy)) * f; col, a = over(col, a, BRASS * 1.35 + 0 * col, ln)
    keep('banner', col, a, w, h)
    # soft round light, and the dark (or red) that gathers at the edges of the screen
    w = h = 96; x, y = grid(w, h); r = np.hypot(x - 48, y - 48) / 48
    keep('glow', np.ones((h * SS, w * SS, 3)), np.clip(1 - r, 0, 1) ** 2.1, w, h)
    w, h = 240, 136; x, y = grid(w, h); r = np.maximum(np.abs(x / w - .5), np.abs(y / h - .5)) * 2; r2 = np.hypot(x / w - .5, y / h - .5) * 1.42
    keep('edge', np.ones((h * SS, w * SS, 3)), np.clip((.55 * r + .55 * r2 - .52) / .52, 0, 1) ** 1.8, w, h)


def coin(name, tone, glow=0.0, dim=1.0, a_=1.0):
    """The round counters a level is chosen with."""
    w = 52; x, y = grid(w, w); g = grain(w, w, None, 21); d = disc(x, y, 26, 26, 21.5)
    hgt = bar(d, 0, 4) * 2.2 + np.clip((d - 4) / 2, 0, 1) * -.4
    face = lit(hgt + (g - .5) * .5, (tone * .5 + INK * .35) * (.8 + .4 * g[..., None]), .25, .3) + AMBER * glow * np.clip(d / 21, 0, 1)[..., None] * .35
    col, a = over(face, cover(d), brass(hgt, g, tone) + AMBER * glow * .3, cover(d) * cover(4.4 - d))
    halo = np.clip(1 + d / 4.4, 0, 1) ** 1.8 * (.9 if glow else .5)
    col, a = over(np.zeros_like(col) + (AMBER if glow else 0), halo, col * dim, a); keep(name, col, a * a_, w, w)


def main():
    panel('panel')
    panel('panel_leather', fill=(rgb('33231C'), rgb('1C130F')), seed=2)
    thin('inset', fill=INK * .8, tone=BRASS * .55, rim=1.6, inset=True, fill_a=.82)
    thin('plate', fill=DEEP * .8, tone=BRASS * .9, rim=2.4, fill_a=.93)
    thin('plate_tint', fill=DEEP * .7, tone=np.array([.72, .72, .72]), rim=2.4, fill_a=.0, age=0)
    thin('card', fill=DEEP * .75, tone=BRASS * .8, rim=3, bite=6)
    thin('card_hover', fill=DEEP * 1.1, tone=BRASS * 1.2, rim=3, bite=6)
    thin('card_on', fill=rgb('3A2A16') * .9, tone=AMBER, rim=3, bite=6, glow=AMBER * .8, age=.2)
    thin('card_rim', tone=BRASS * .8, rim=3, bite=6, fill_a=0)
    thin('card_on_rim', tone=AMBER, rim=3, bite=6, fill_a=0, glow=AMBER * .8, age=.2)
    thin('tooltip', fill=rgb('14100E') * 1.1, tone=BRASS, rim=2.4, bite=5, fill_a=.97)
    thin('field', fill=INK * .62, tone=BRASS * .7, rim=2, bite=3, inset=True, fill_a=.95)
    slate = rgb('1C3A44')
    button('button', slate, BRASS)
    button('button_hover', slate * 1.35, BRASS * 1.25, glow=.55)
    button('button_down', slate * .75, BRASS * 1.1, glow=.3, down=True)
    button('button_off', rgb('1A2529'), rgb('6A6A60'), dim=.62, age=.2)
    button('button_on', rgb('5A3A14'), AMBER, glow=.75, age=.2)
    kw = dict(w=96, h=64, m=24, bite=8.0, rim=4.4)
    button('primary', rgb('C9781E'), rgb('E0A850'), age=.35, **kw)
    button('primary_hover', rgb('F09A2C'), rgb('FFD07A'), glow=.95, age=.1, **kw)
    button('primary_down', rgb('9A5614'), rgb('D0943C'), glow=.4, down=True, age=.2, **kw)
    button('primary_off', rgb('3A3630'), rgb('7A7264'), dim=.7, age=.2, **kw)
    focus()
    slot('slot', BRASS)
    slot('slot_tint', np.array([.74, .74, .74]), grey=True, age=0)
    hoop('hoop', 80); hoop('hoop_tint', 80, tone=np.array([.74, .74, .74]), grey=True)
    hoop('dial', 96, 7.0, ticks=30, face=DEEP * .8)
    bars(); small()
    paper('paper'); paper('scrap', 56, 56, 14, 9, pad=3.5, torn=2.0, burnt=2.4)
    coin('counter', BRASS); coin('counter_hover', BRASS * 1.2, .35); coin('counter_on', AMBER, .9); coin('counter_off', rgb('5A6466'), dim=.55)


main()
