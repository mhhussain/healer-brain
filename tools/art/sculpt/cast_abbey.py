# cast_abbey.py: the drowned monks of the Abbey who also stand in Tollhaven.
import math

import numpy as np

from body import *  # noqa: F401,F403
from build import LEFT, RIGHT, SHIELD, STAFF, Spec  # noqa: F401
from cast_bosses import chain, drowned_skin, legs_longer
from cast_heroes import candle, lantern  # noqa: F401
from cast_town import script, usual
from paint import Mat, _mix, rgb
from sdf import Clay, V, box, cap, ell, fn, half, lathe, noise, plate, slab, smoothstep, torus, tube


def border(colour, zc, half_, zig=0.0):
    """A band of colour round a hem at height zc."""
    col = rgb(colour)

    def f(p, n, c):
        a = np.arctan2(p[:, 1], p[:, 0])
        z = p[:, 2] + zig * np.abs(((a * 12 / math.pi) % 1.0) - 0.5)
        return _mix(c, col * (0.86 + 0.16 * n[:, 2:3]), smoothstep(0.004, -0.004, np.abs(z - zc) - half_))
    return f


def habit(b, J, mat, waist=0.60, foot=0.03, r=(0.36, 0.20, 0.23), folds=(8, 0.028), seed=0, inner="inner", share=0.62, sy=0.88):
    """A monk's long robe: r is its width at the foot, the waist and the chest."""
    top = J["chest"][2]
    b.add(lathe([(foot, r[0]), (foot + 0.08, r[0] * 0.96), (max(waist * 0.5, foot + 0.12), r[0] * 0.62 + r[1] * 0.36), (waist, r[1]), (waist + 0.18, (r[1] + r[2]) / 2 + 0.01), (top + 0.03, r[2]),
                 (top + 0.14, r[2] * 0.84), (top + 0.24, 0.085)], sy=sy, folds=folds, r=0.012, seed=seed), mat, coat_pull(J, waist - 0.02, 0.05, share))
    if inner:
        b.sub(lathe([(foot - 0.12, r[0] * 0.93), (foot + 0.03, r[0] * 0.88), (foot + 0.15, 0.10)], sy=sy), inner)


def cowl(h, o, mat, inner="inner", s=1.0, open_=(0.185, 0.225), peak=0.10, drop=0.05, trim=None, deep=0.05):
    """A hood round the head at o, its face in shadow."""
    x, y, z = o
    out = ell(0, y + 0.035, z + 0.030, 0.268 * s, 0.272 * s, 0.280 * s)
    face = fn(lambda p: np.maximum(np.hypot(p[:, 0] / open_[0], (p[:, 2] - z + drop) / open_[1]) * open_[0] - open_[0], p[:, 1] - y + deep))
    h.add(out.cut(face).cut(half((0, 0, z - 0.235 * s), (0, 0, 1))), mat, "head", k=0.0)
    if peak:
        h.add(tube([(0, y + 0.13, z + 0.21 * s), (0, y + 0.27, z + 0.20 * s), (0, y + 0.30 + peak, z + 0.06)], [0.11, 0.065, 0.016]), mat, "head", k=0.06)
    h.wrap(fn(lambda p: np.abs(face.d(p) - 0.020) - 0.020).within(out.grow(0.03)), 0.010, trim or mat, r=0.006)
    return face


# ------------------------------------------------------------------ the Drowned Porter

def porter(rig):
    rig.reshape({"upperarm.*": {"by": (0.105, 0, 0.02)}, "lowerarm.*": (1.14, 1, 1), "wrist.*": (1.12, 1, 1), "head": {"by": (0, -0.120, -0.060)}, "upperleg.*": {"by": (0.02, 0, 0)}})
    J = rig.J
    s = Spec("porter", 2.15, 1.62)
    s.mats = usual(
        habit=Mat("#7d5534", lo="#2d1c1f", hi="#c08c58", blotch=0.7, edge=0.4, damp=0.25), hood=Mat("#5f3f2b", lo="#21161b", hi="#9a6d48", blotch=0.6, edge=0.4),
        chest=Mat("#8a5a34", lo="#331f1e", hi="#cf9a5e", grain=(5, 30, 30, 0.45), blotch=0.4, edge=0.8, edge_col="#e8bd84"), inner=Mat("#1c1719"),
        keyiron=Mat("#5b6468", lo="#1f2a33", hi="#aebcba", alt="#3f8f80", alt_amt=0.30, edge=0.9, blotch=0.5))
    s.lean = {"spine": (9, 0, 0), "chest": (13, 0, 0), "head": (-22, 0, 0)}
    s.clips = {"idle": "Idle_B", "run": "Running_C", "attack": "1H_Melee_Attack_Chop", "cast": ("1H_Melee_Attack_Chop", 0.33, 2.0), "fall": "Death_B"}
    b = Clay("body", 0.0095, 2700)
    legs(b, J, "skin", (0.140, 0.108, 0.092))
    bare_feet(b, J, "skin", 1.45)
    b.add(lathe([(0.27, 0.330), (0.42, 0.318), (0.58, 0.300), (0.78, 0.325), (0.98, 0.355), (1.12, 0.330), (1.22, 0.20), (1.27, 0.10)], sy=0.84, folds=(7, 0.022), seed=3).within(
        fn(lambda p: 0.315 + 0.035 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 7) + 0.018 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 17) - p[:, 2])), "habit", coat_pull(J, 0.58, 0.28, 0.8), k=0.0)
    b.add(ell(0.15, 0.08, 1.14, 0.19, 0.18, 0.15).sym(), "habit", "chest", k=0.08)
    b.add(torus(0, -0.045, 1.210, 0.165, 0.062, sy=0.95), "hood", "chest", k=0.03)
    b.add(ell(0, 0.10, 1.215, 0.17, 0.12, 0.09), "hood", "chest", k=0.06)
    sleeve(b, J, "habit", (0.165, 0.145, 0.155), to=0.12, inside="skin_dk", folds=0.008)
    arms(b, J, "skin", (0.128, 0.105, 0.100), k=0.0)
    w = J["wrist.l"]
    b.wrap(slab((w[0] - 0.055, 0, 0), (1, 0, 0), 0.085).sym().within(fn(lambda p: 0.45 - np.abs(p[:, 0]))), 0.012, "rope", r=0.005)
    rope_ring(b, 0, 0, 0.600, 0.308, 0.030, "rope", "hips", sy=0.86, turns=2)
    # a ring of the abbey's lesser keys
    b.add(torus(0, 0, 0, 0.055, 0.011).at(0.15, -0.300, 0.53, rx=80), "keyiron", "hips")
    for i in range(3):
        b.add(cap((0.12 + 0.03 * i, -0.315, 0.485), (0.105 + 0.045 * i, -0.330, 0.375), 0.013), "keyiron", "hips")
        b.add(box(0.125 + 0.045 * i, -0.332, 0.385, 0.036, 0.014, 0.034, 0.004), "keyiron", "hips")
    neck(b, J, 0.12, y=-0.09)
    s.pieces.append(b)
    hd = Clay("hands", 0.0080, 800)
    hand(hd, J, "skin", 1.45)
    s.pieces.append(hd)
    o = (0, J["head"][1] - 0.035, J["head"][2] + 0.190)
    h = Clay("head", 0.0076, 1500)
    head(h, o, 0.98, jaw=1.35, nose=1.35, brow=1.6, cheek=1.0, eye_size=0.95, tilt=-0.6)
    for a in range(-20, 210, 23):  # a tonsure of weed
        x, y = 0.190 * math.cos(math.radians(a)), 0.190 * math.sin(math.radians(a))
        h.add(tube([(x, o[1] + 0.02 + y, o[2] + 0.095), (x * 1.13, o[1] + 0.02 + y * 1.13, o[2] + 0.02), (x * 1.08, o[1] + 0.02 + y * 1.10, o[2] - 0.075)], [0.030, 0.034, 0.010]), "weed", "head", k=0.012)
    barnacles(h, [(0.09, o[1] - 0.05, o[2] + 0.21)], "head", size=0.026, seed=5)
    s.pieces.append(h)
    # somebody's sea-chest, that he has never been told to put down
    c = Clay("chest", 0.0095, 1500, solo=True, bone="chest")
    M = dict(y=0.42, z=1.04, rx=-10)
    c.add(box(0, 0, -0.05, 0.78, 0.34, 0.36, 0.016).at(**M), "chest")
    lid = cap((-0.39, 0, 0.130), (0.39, 0, 0.130), 0.172).within(box(0, 0, 0.25, 0.80, 0.36, 0.24, 0.01))
    c.add(lid.at(**M), "chest")
    c.sub(box(0, 0, 0.132, 1.0, 0.5, 0.012, 0.002).cut(box(0, 0, 0.132, 0.75, 0.31, 0.1, 0.002)).at(**M), None)
    for x in (-0.30, 0.0, 0.30):
        c.wrap(slab((x, 0, 0), (1, 0, 0), 0.055), 0.012, "keyiron", r=0.003)
    c.add(box(0, 0.180, 0.10, 0.11, 0.035, 0.13, 0.012).at(**M), "brass")
    c.sub(cap((0, 0.20, 0.105), (0, 0.20, 0.075), 0.012).at(**M), "inner")
    for m in (-1, 1):
        c.add(tube([(0.20 * m, 0.30, 1.30), (0.215 * m, 0.02, 1.345), (0.200 * m, -0.20, 1.19), (0.20 * m, -0.30, 1.00), (0.24 * m, -0.20, 0.82), (0.27 * m, 0.20, 0.80)], 0.027), "rope")
    barnacles(c, [(0.28, 0.50, 1.27), (-0.18, 0.62, 1.05), (-0.35, 0.40, 1.25)], "chest", size=0.036, seed=3)
    s.pieces.append(c)
    g = Clay("key", 0.0078, 900, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(cap((0, 0, -0.10), (0, 0, 0.80), 0.040, 0.038), "keyiron")
    for dx, dz in ((0, -0.30), (0.085, -0.19), (-0.085, -0.19)):
        g.add(torus(0, 0, 0, 0.078, 0.028).at(dx, 0, dz, rx=90), "keyiron", k=0.012)
    for z in (0.02, 0.30):
        g.add(lathe([(z - 0.03, 0.046), (z, 0.060), (z + 0.03, 0.046)]), "keyiron")
    g.add(plate([(0.02, 0.50), (0.27, 0.50), (0.27, 0.575), (0.17, 0.575), (0.17, 0.625), (0.27, 0.625), (0.27, 0.78), (0.19, 0.78), (0.19, 0.70), (0.12, 0.70), (0.12, 0.78), (0.02, 0.78)], 0.070, 0.008), "keyiron")
    s.pieces.append(g)
    return s


# ------------------------------------------------------------------ the Brine Cantor

def cantor(rig):
    rig.reshape({**legs_longer(0.06), "head": {"by": (0, -0.045, 0.0)}, "upperarm.*": {"by": (0.0, 0, 0)}})
    J = rig.J
    s = Spec("cantor", 2.0, 1.76)
    s.mats = usual(
        habit=Mat("#6f4a9c", lo="#241a45", hi="#b592d8", blotch=0.6, edge=0.4, damp=0.16, fn=border("#d8b45c", 0.150, 0.022)), hood=Mat("#583a86", lo="#1d1539", hi="#9c78c8", blotch=0.6, edge=0.4),
        inner=Mat("#150f22"), stole=Mat("#e2cf98", lo="#80705c", hi="#fff6d2", edge=0.4, fn=notes), cover=Mat("#5a2c3a", lo="#24121f", hi="#9c5a62", edge=0.7),
        page=Mat("#efe6c6", lo="#a3967a", hi="#fffdea", fn=leaves), song=Mat("#d9c4ff", glow="#a880ff", glow_amt=0.9))
    s.lean = {"chest": (3, 0, 0), "head": (-6, 0, 0)}
    s.clips = {"idle": "Idle", "run": "Walking_A", "attack": "Spellcast_Shoot", "cast": "Spellcast_Raise", "fall": "Death_A"}
    s.rates = {"run": 1.3}
    b = Clay("body", 0.0090, 2300)
    habit(b, J, "habit", waist=0.66, r=(0.345, 0.185, 0.215), seed=1)
    b.wrap(slab((0, 0, 0.675), (0, 0, 1), 0.050), 0.014, "rope", r=0.006)
    neck(b, J, 0.070, y=-0.03)
    for m in (-1, 1):  # a long stole of music
        st = lathe([(0.28, 0.300), (0.50, 0.240), (0.66, 0.212), (0.90, 0.235), (1.05, 0.232), (1.17, 0.175), (1.25, 0.10)], sy=0.90)
        b.add(st.shell(0.010).within(fn(lambda p, m=m: np.maximum(np.abs(p[:, 0] - 0.090 * m) - 0.050, p[:, 1]))), "stole", coat_pull(J, 0.64, 0.05, 0.62))
    cape = lathe([(0.93, 0.330), (1.05, 0.290), (1.16, 0.215), (1.25, 0.12)], sy=0.84, folds=(8, 0.016), seed=2)
    b.add(cape.shell(0.014).cut(fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.035 - 0.25 * np.clip(1.18 - p[:, 2], 0, 1), p[:, 1]))), "hood", "chest")
    s.pieces.append(b)
    a = Clay("arms", 0.0088, 1000)
    sleeve(a, J, "habit", (0.092, 0.092, 0.150), to=0.86, inside="inner", folds=0.007)
    w = J["wrist.l"]
    a.wrap(slab((w[0] - 0.055, 0, 0), (1, 0, 0), 0.030).sym(), 0.007, "stole", r=0.003)
    a.add(cap((w[0] - 0.14, 0, w[2]), (w[0], 0, w[2]), 0.046, 0.044).sym(), "skin", "lowerarm.*")
    hand(a, J, "skin", 1.02)
    s.pieces.append(a)
    o = (0, J["head"][1] - 0.015, J["head"][2] + 0.200)
    h = Clay("head", 0.0076, 1900)
    head(h, o, 0.93, jaw=0.90, nose=0.9, gaunt=1, eye_size=1.20, ears=False, mouth=None, tilt=0.6)
    h.sub(ell(0, o[1] - 0.200, o[2] - 0.130, 0.045, 0.060, 0.062), "mouth", k=0.012)
    cowl(h, o, "hood", trim="stole", peak=0.0)
    # the hood rises to a tall fold, like the pipe of an organ
    h.add(tube([(0, o[1] + 0.06, o[2] + 0.22), (0, o[1] + 0.10, o[2] + 0.38), (0, o[1] + 0.19, o[2] + 0.50), (0, o[1] + 0.31, o[2] + 0.52)], [0.170, 0.110, 0.066, 0.018]).bump(lambda p: np.sin(p[:, 2] * 60), 0.004), "hood", "head", k=0.08)
    s.pieces.append(h)
    # right hand: a staff ending in a great tuning fork, still humming
    g = Clay("fork", 0.0075, 900, frame=("handslot.r", STAFF), bone="handslot.r")
    g.glow_reach = 0.09
    g.add(cap((0, 0, -0.62), (0, 0, 0.50), 0.024, 0.024), "wood")
    g.add(lathe([(0.44, 0.028), (0.50, 0.046), (0.56, 0.032)]), "brass")
    for m in (-1, 1):
        g.add(tube([(0, 0, 0.55), (0.055 * m, 0, 0.62), (0.105 * m, 0, 0.70), (0.110 * m, 0, 0.86), (0.110 * m, 0, 1.10)], [0.030, 0.032, 0.030, 0.029, 0.030]), "brass", k=0.01)
        g.add(ell(0.110 * m, 0, 1.115, 0.040), "brass")
    g.add(ell(0, 0, 0.86, 0.056, 0.056, 0.105), "song")
    s.pieces.append(g)
    # left hand: the hymnal
    k = Clay("hymnal", 0.0075, 700, frame=("handslot.l", LEFT), bone="handslot.l")
    k.add(box(0.150, 0, 0, 0.300, 0.095, 0.390, 0.012), "page")
    for y in (-0.056, 0.056):
        k.add(box(0.155, y, 0, 0.330, 0.022, 0.425, 0.010), "cover")
        k.add(ell(0.155, y * 1.18, -0.055, 0.046, 0.014, 0.036), "brass")  # a note, in brass
        k.add(cap((0.195, y * 1.18, -0.050), (0.195, y * 1.18, 0.090), 0.011), "brass")
        k.add(cap((0.195, y * 1.18, 0.090), (0.245, y * 1.18, 0.045), 0.012), "brass")
        for zz in (-0.185, 0.185):
            k.add(ell(0.295, y * 1.05, zz, 0.034, 0.018, 0.034), "brass")
    k.add(cap((-0.008, 0, -0.195), (-0.008, 0, 0.195), 0.054).within(slab((0, 0, 0), (0, 0, 1), 0.425)), "cover", k=0.01)
    for zz in (-0.09, 0.09):
        k.add(box(0.312, 0, zz, 0.022, 0.120, 0.034, 0.006), "brass")
    s.pieces.append(k)
    return s


def notes(p, n, c):
    k = np.abs((p[:, 2] / 0.085) % 1.0 - 0.5) * 0.085
    x = np.abs(p[:, 0]) - 0.090
    d = np.hypot(x * 1.0, k) - 0.017
    bar = np.maximum(np.abs(k - 0.018) - 0.018, np.abs(x - 0.013) - 0.004)
    return _mix(c, rgb("#5a3a86"), smoothstep(0.003, -0.003, np.minimum(d, bar)))


def leaves(p, n, c):
    row = np.abs((p[:, 2] / 0.036) % 1.0 - 0.5) * 0.036
    word = noise(np.stack([p[:, 0], np.zeros(len(p)), np.floor(p[:, 2] / 0.036)], 1).astype(np.float32), (38, 1, 7.7), 2)
    k = smoothstep(0.008, 0.004, row) * smoothstep(-0.2, 0.0, word) * (np.abs(p[:, 2]) < 0.135) * (np.abs(np.abs(p[:, 0]) - 0.145) < 0.105) * (n[:, 1] < -0.5)
    return _mix(c, rgb("#4a3344"), 0.85 * k)


# ------------------------------------------------------------------ the Tide Almoner

def almoner(rig):
    rig.reshape({**legs_longer(0.02), "head": {"by": (0, -0.050, -0.01)}, "upperarm.*": {"by": (0.02, 0, 0)}})
    J = rig.J
    s = Spec("almoner", 2.0, 1.71)
    s.mats = usual(
        habit=Mat("#d6d2bc", lo="#5f7476", hi="#fbf8e4", blotch=0.6, edge=0.3, damp=0.20), scapular=Mat("#2f7a52", lo="#0f3436", hi="#7fc98c", blotch=0.6, edge=0.4, fn=cross),
        hat=Mat("#2f7a52", lo="#0f3436", hi="#7fc98c", blotch=0.6, edge=0.6, edge_col="#b9e6b0"), inner=Mat("#20302f"),
        alms=Mat("#c9ffd9", glow="#6dff9e", glow_amt=0.95), coin=Mat("#e9bd55", lo="#7b4d2a", hi="#ffeaa0", edge=0.8))
    s.lean = {"spine": (4, 0, 0), "chest": (5, 0, 0), "head": (-8, 0, 0)}
    s.clips = {"idle": "Idle", "run": "Walking_A", "attack": "Spellcast_Shoot", "cast": "Spellcast_Long", "fall": "Death_A"}
    s.rates = {"run": 1.3}
    b = Clay("body", 0.0090, 2300)
    habit(b, J, "habit", waist=0.62, r=(0.375, 0.250, 0.245), seed=5)
    sc = lathe([(0.14, 0.375), (0.36, 0.320), (0.62, 0.268), (0.86, 0.268), (1.02, 0.262), (1.13, 0.205), (1.21, 0.11)], sy=0.90, folds=(8, 0.018), seed=5)
    b.add(sc.shell(0.013).within(fn(lambda p: np.abs(p[:, 0]) - 0.130)), "scapular", coat_pull(J, 0.60, 0.05, 0.62))
    rope_ring(b, 0, 0, 0.625, 0.272, 0.020, "rope", "hips", sy=0.92, turns=2)
    for i, a in enumerate((-35, -145, 20, 160)):  # purses
        x, y = 0.300 * math.cos(math.radians(a)), 0.276 * math.sin(math.radians(a))
        b.add(lathe([(-0.10, 0.03), (-0.07, 0.062), (0.0, 0.052), (0.035, 0.022), (0.055, 0.036)], folds=(6, 0.006), even=True).at(x, y, 0.565), "strap", "hips")
    b.add(torus(0, -0.03, 1.200, 0.125, 0.045, sy=0.95), "habit", "chest", k=0.02)
    neck(b, J, 0.075, y=-0.03)
    s.pieces.append(b)
    a = Clay("arms", 0.0088, 1000)
    sleeve(a, J, "habit", (0.100, 0.096, 0.140), to=0.84, inside="inner", folds=0.007, trim="scapular")
    w = J["wrist.l"]
    a.add(cap((w[0] - 0.14, 0, w[2]), (w[0], 0, w[2]), 0.050, 0.047).sym(), "skin", "lowerarm.*")
    hand(a, J, "skin", 1.10)
    s.pieces.append(a)
    o = (0, J["head"][1] - 0.015, J["head"][2] + 0.200)
    h = Clay("head", 0.0076, 1700)
    head(h, o, 1.0, jaw=1.10, nose=1.15, cheek=1.45, eye_size=1.05, tilt=-1.0, brow=0.8)
    for a_ in range(-10, 200, 21):
        x, y = 0.195 * math.cos(math.radians(a_)), 0.195 * math.sin(math.radians(a_))
        h.add(tube([(x, o[1] + 0.02 + y, o[2] + 0.06), (x * 1.12, o[1] + 0.02 + y * 1.12, o[2] - 0.02), (x * 1.06, o[1] + 0.02 + y * 1.08, o[2] - 0.12)], [0.032, 0.034, 0.010]), "weed", "head", k=0.012)
    # a pilgrim's hat, broad and round, a shell at the front
    z = o[2] + 0.110
    M = dict(x=0, y=o[1] + 0.02, z=z, rx=-9)
    h.add(brim_disc(0.440, 0.018, 0.022, 4).at(**M), "hat", "head")
    h.add(lathe([(-0.02, 0.225), (0.06, 0.215), (0.115, 0.165), (0.14, 0.07), (0.145, 0.01)]).at(**M), "hat", "head", k=0.02)
    h.add(torus(0, 0, 0.022, 0.224, 0.014).at(**M), "rope", "head")
    h.add(ell(0, -0.235, 0.060, 0.056, 0.026, 0.052).bump(lambda p: np.abs(np.sin(np.arctan2(p[:, 2] - 0.015, p[:, 0]) * 6)), 0.006).at(**M), "barnacle", "head")
    s.pieces.append(h)
    # left hand: the alms bowl, full of light
    gx, gz = J["handslot.l"][0], J["handslot.l"][2]
    s.extra.append(dict(name="bowl", parent="hand.l", head=(gx, 0, gz + 0.02), tail=(gx, 0, gz - 0.36), stiff=2.0, damp=3.0, weight=18.0, limit=120))
    n = Clay("bowl", 0.0078, 1000, solo=True, bone="bowl")
    n.glow_reach = 0.11
    zz = gz - 0.36
    n.add(lathe([(zz - 0.10, 0.06), (zz - 0.085, 0.105), (zz - 0.02, 0.170), (zz + 0.045, 0.192), (zz + 0.06, 0.190)], x=gx, r=0.006), "brass")
    n.sub(ell(gx, 0, zz + 0.075, 0.170, 0.170, 0.10), "brass")
    n.add(ell(gx, 0, zz + 0.015, 0.155, 0.155, 0.050).rough(0.010, 22, 2), "alms")
    for i in range(5):
        t = i * 1.3
        n.add(lathe([(-0.008, 0.030), (0.008, 0.030)], smooth=False, r=0.004).at(gx + 0.085 * math.cos(t), 0.085 * math.sin(t), zz + 0.062, rx=22 * math.sin(i * 2.0), ry=18), "coin")
    for i in range(3):
        t = i * 2.094 + 0.5
        n.add(cap((gx + 0.185 * math.cos(t), 0.185 * math.sin(t), zz + 0.05), (gx, 0, gz + 0.01), 0.0085), "brass")
    s.pieces.append(n)
    # right hand: a pilgrim's staff with a collecting box
    g = Clay("staff", 0.0075, 800, frame=("handslot.r", STAFF), bone="handslot.r")
    g.add(cap((0, 0, -0.62), (0, 0, 0.78), 0.025, 0.023).rough(0.003, 14), "wood")
    g.add(box(0, 0, 0.66, 0.175, 0.150, 0.190, 0.014), "wood")
    g.add(box(0, 0, 0.770, 0.200, 0.175, 0.035, 0.010), "brass")
    g.sub(box(0, 0, 0.79, 0.075, 0.016, 0.06, 0.003), "inner")
    g.add(box(0, -0.080, 0.655, 0.055, 0.020, 0.065, 0.008), "brass")
    g.add(torus(0, 0, 0, 0.040, 0.012).at(0, 0, 0.835, rx=90), "brass")
    s.pieces.append(g)
    return s


def cross(p, n, c):
    x, z = p[:, 0], p[:, 2]
    d = np.minimum(np.maximum(np.abs(x) - 0.017, np.abs(z - 0.86) - 0.090), np.maximum(np.abs(x) - 0.060, np.abs(z - 0.885) - 0.017))
    hemline = np.abs(z - 0.185) - 0.014
    return _mix(c, rgb("#efe4bf"), smoothstep(0.004, -0.003, np.minimum(d, hemline)))


# ------------------------------------------------------------------ the Net-Brother

def net_brother(rig):
    from cast_bosses import netted
    rig.reshape({**legs_longer(0.02), "head": {"by": (0, -0.050, 0.0)}, "lowerarm.*": (1.04, 1, 1)})
    J = rig.J
    s = Spec("net_brother", 2.0, 1.72)
    s.mats = usual(
        habit=Mat("#3f68a0", lo="#15264d", hi="#86b2db", blotch=0.6, edge=0.4, damp=0.20), hood=Mat("#2f5088", lo="#111f42", hi="#6f9bcb", blotch=0.6, edge=0.4), inner=Mat("#0f1626"),
        net=Mat("#4c5a5c", lo="#1b2a33", hi="#93a69e", blotch=0.5, edge=0.4, fn=netted("#e0c78c", 0.105, 0.19, 0.27)), float=Mat("#d8792f", lo="#7a3320", hi="#ffc06a", edge=0.6),
        wrap=Mat("#cfc5a6", lo="#6c6d68", hi="#fbf5d9", grain=(6, 6, 60, 0.3)))
    s.lean = {"spine": (4, 0, 0), "chest": (5, 0, 0), "head": (-9, 0, 0)}
    s.clips = {"idle": "Idle", "run": "Running_A", "attack": "1H_Ranged_Shoot", "cast": "1H_Ranged_Aiming", "fall": "Death_B"}
    b = Clay("body", 0.0090, 2300)
    legs(b, J, "wrap", (0.095, 0.074, 0.066))
    bare_feet(b, J, "skin", 1.15)
    habit(b, J, "habit", waist=0.62, foot=0.23, r=(0.300, 0.195, 0.225), seed=8, inner=None, share=0.8)
    b.sub(lathe([(0.10, 0.275), (0.25, 0.262), (0.40, 0.10)], sy=0.88), "inner")
    legs(b, J, "wrap", (0.085, 0.074, 0.066), k=0.0)
    b.wrap(slab((0, 0, 0.640), (0, 0, 1), 0.060), 0.016, "strap", r=0.006)
    for i, a in enumerate((-60, -95, -125)):  # spare hooks
        x, y = 0.222 * math.cos(math.radians(a)), 0.200 * math.sin(math.radians(a))
        b.add(tube([(x, y, 0.63), (x * 1.08, y * 1.08, 0.52), (x * 1.20 + 0.02, y * 1.20, 0.48), (x * 1.20 + 0.05, y * 1.2, 0.53)], [0.012, 0.012, 0.012, 0.004]), "iron", "hips")
    neck(b, J, 0.070, y=-0.03)
    s.pieces.append(b)
    # a net worn like a cloak over one shoulder, floats along its edge
    m = Clay("net", 0.0088, 1200)
    mt = lathe([(0.62, 0.345), (0.82, 0.315), (1.00, 0.285), (1.13, 0.225), (1.22, 0.12)], sy=0.90, folds=(7, 0.022), seed=2)
    low = fn(lambda p: 0.80 - 0.38 * p[:, 0] + 0.10 * np.clip(-p[:, 1] / 0.3, 0, 1) + 0.016 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 11) - p[:, 2])
    m.add(mt.shell(0.014).within(low), "net", "chest")
    m.wrap(fn(lambda p: np.abs(low.d(p) + 0.016) - 0.016), 0.009, "rope", r=0.004)
    for t in (-100, -60, -20, 25, 70, 115):
        c_, q_ = math.cos(math.radians(t)), math.sin(math.radians(t))
        x = 0.315 * c_
        zf = 0.80 - 0.38 * x + 0.10 * max(-0.28 * q_ / 0.3, 0)
        R = float(np.interp(zf, mt.z, mt.rad)) + 0.02
        m.add(ell(R * c_, R * q_ * 0.90, zf + 0.012, 0.042, 0.042, 0.036), "float", "chest")
    s.pieces.append(m)
    a = Clay("arms", 0.0088, 1000)
    sleeve(a, J, "habit", (0.092, 0.084, 0.100), to=0.55, inside="inner", folds=0.007)
    arms(a, J, "wrap", (0.062, 0.056, 0.052), k=0.0)
    hand(a, J, "skin", 1.10)
    s.pieces.append(a)
    o = (0, J["head"][1] - 0.015, J["head"][2] + 0.200)
    h = Clay("head", 0.0076, 1700)
    head(h, o, 0.94, jaw=0.95, nose=1.0, gaunt=1, eye_size=1.15, ears=False, mouth=None, tilt=0.3)
    h.wrap(slab((0, o[1], o[2] - 0.135), (0, 0.10, 1), 0.120).within(half((0, o[1] + 0.05, 0), (0, 1, 0))), 0.016, "wrap", r=0.008)  # a muffler
    cowl(h, o, "hood", peak=0.10, trim="rope")
    weed(h, [(0.12, o[1] + 0.16, o[2] + 0.24), (0.20, o[1] + 0.20, o[2] + 0.10), (0.23, o[1] + 0.16, o[2] - 0.06), (0.21, o[1] + 0.17, o[2] - 0.19)], "head", "weed", 0.030)
    s.pieces.append(h)
    # right hand: a harpoon-bow, a barbed hook on the string
    g = Clay("bow", 0.0075, 1100, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(box(0, 0.055, 0.14, 0.060, 0.080, 0.62, 0.016), "wood")
    g.add(cap((0, 0.02, 0), (0, -0.05, -0.02), 0.028), "wood")
    g.add(box(0, 0.045, -0.20, 0.070, 0.13, 0.14, 0.03), "wood", k=0.02)
    arc = [(-0.34, 0.075, 0.24), (-0.25, 0.075, 0.36), (-0.12, 0.075, 0.425), (0, 0.075, 0.44), (0.12, 0.075, 0.425), (0.25, 0.075, 0.36), (0.34, 0.075, 0.24)]
    g.add(tube(arc, [0.016, 0.024, 0.030, 0.034, 0.030, 0.024, 0.016]), "iron")
    for q in (-1, 1):
        g.add(cap((0.335 * q, 0.075, 0.245), (0, 0.075, 0.02), 0.0075), "wrap")
    g.add(cap((0, 0.112, 0.0), (0, 0.112, 0.60), 0.013), "iron")
    g.add(plate([(0, 0.74), (0.032, 0.65), (0.075, 0.54), (0.060, 0.525), (0.014, 0.60), (-0.014, 0.60), (-0.060, 0.525), (-0.075, 0.54), (-0.032, 0.65)], 0.026, 0.008).at(0, 0.112, 0), "iron")
    rope_ring(g, 0, 0.055, 0.30, 0.055, 0.012, "rope", "handslot.r", turns=3)
    s.pieces.append(g)
    return s


# ------------------------------------------------------------------ the Penitent

def penitent(rig):
    rig.reshape({"upperarm.*": {"by": (0.060, 0, 0.015)}, "lowerarm.*": (1.12, 1, 1), "wrist.*": (1.10, 1, 1), "head": {"by": (0, -0.075, -0.02)}})
    J = rig.J
    s = Spec("penitent", 2.15, 1.66)

    def scars(p, n, c):  # the marks of the lash
        k = np.abs(np.sin((p[:, 0] * 0.8 + p[:, 2]) * 26 + 2.5 * noise(p, 5, 3))) < 0.10
        k = k & (noise(p, 7, 5, 2) > 0.02) & (p[:, 2] > 0.6) & (p[:, 2] < 1.2) & (np.abs(p[:, 0]) < 0.34)
        return _mix(c, rgb("#a34a48"), 0.7 * k.astype(np.float32))
    s.mats = usual(
        skin=drowned_skin("#a3bda6", fn=scars), sack=Mat("#a88f66", lo="#46392f", hi="#e3cb97", blotch=0.6, edge=0.4, grain=(70, 70, 70, 0.18), damp=0.25),
        band=Mat("#b8423a", lo="#4f1826", hi="#ee7f62", edge=0.4, grain=(6, 6, 60, 0.25)), yoke=Mat("#77573c", lo="#2c1f20", hi="#bd9465", grain=(4, 30, 30, 0.5), edge=0.8, edge_col="#dcb98a"))
    s.lean = {"spine": (8, 0, 0), "chest": (10, 0, 0), "head": (-16, 0, 0)}
    s.clips = {"idle": "Idle_Combat", "run": "Running_B", "attack": "Dualwield_Melee_Attack_Slice", "cast": "Spellcasting", "fall": "Death_B"}
    b = Clay("body", 0.0092, 2700)
    legs(b, J, "skin", (0.108, 0.080, 0.068))
    bare_feet(b, J, "skin", 1.25)
    b.add(lathe([(0.50, 0.200), (0.64, 0.180), (0.80, 0.205), (0.98, 0.262), (1.10, 0.262), (1.19, 0.17), (1.24, 0.085)], sy=0.74), "skin", spine_pull(J), k=0.05)
    b.add(ell(0.115, -0.120, 1.02, 0.115, 0.075, 0.085).sym(), "skin", "chest", k=0.05)
    b.add(ell(0.15, 0.03, 1.145, 0.14, 0.13, 0.10).sym(), "skin", "chest", k=0.08)
    for i in range(4):  # ribs
        z = 0.90 - 0.050 * i
        b.sub(tube([(0.045, -0.185 + 0.012 * i, z), (0.125, -0.165 + 0.012 * i, z + 0.018), (0.195, -0.085, z + 0.035)], 0.011).sym(), None, k=0.022)
    arms(b, J, "skin", (0.112, 0.090, 0.076), k=0.06)
    w = J["wrist.l"]
    b.wrap(slab((w[0] - 0.09, 0, 0), (1, 0, 0), 0.170).sym().within(fn(lambda p: 0.40 - np.abs(p[:, 0]))), 0.013, "band", r=0.005)
    kilt = lathe([(0.25, 0.300), (0.40, 0.268), (0.55, 0.225), (0.64, 0.200)], sy=0.84, folds=(7, 0.028), seed=6)
    b.add(kilt.shell(0.015).within(fn(lambda p: 0.290 + 0.040 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 5) + 0.020 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 19) - p[:, 2])), "sack", skirt(J, 0.60, 0.26, 0.85))
    b.add(lathe([(0.52, 0.225), (0.64, 0.202)], sy=0.84), "sack", "hips")
    rope_ring(b, 0, 0, 0.625, 0.205, 0.024, "rope", "hips", sy=0.86, turns=2)
    f = J["foot.l"]
    b.add(torus(f[0], f[1], 0.155, 0.074, 0.021).sym(), "iron", "lowerleg.*")
    neck(b, J, 0.095, y=-0.05)
    s.pieces.append(b)
    hd = Clay("hands", 0.0080, 800)
    hand(hd, J, "skin", 1.28)
    s.pieces.append(hd)
    o = (0, J["head"][1] - 0.02, J["head"][2] + 0.195)
    h = Clay("head", 0.0076, 1500)
    head(h, o, 0.98, jaw=1.10, nose=1.0, brow=1.2, gaunt=1, eye_size=1.0, tilt=0.8, mouth=None)
    h.sub(ell(0, o[1] - 0.195, o[2] - 0.128, 0.072, 0.050, 0.030), "mouth", k=0.01)
    for i in range(5):
        h.add(box((i - 2) * 0.025, o[1] - 0.190, o[2] - 0.112, 0.019, 0.02, 0.022, 0.005), "barnacle", "head")
        h.add(box((i - 2) * 0.025, o[1] - 0.188, o[2] - 0.146, 0.018, 0.02, 0.018, 0.005), "barnacle", "head")
    # a red bandage round his brow, its ends flying
    h.wrap(slab((0, o[1], o[2] + 0.125), (0.08, -0.16, 1), 0.085), 0.016, "band", r=0.007)
    for q, l in ((0.0, 0.26), (0.06, 0.34)):
        h.add(tube([(0.05, o[1] + 0.22, o[2] + 0.09), (0.09 + q, o[1] + 0.31, o[2] + 0.02), (0.10 + q * 1.5, o[1] + 0.34, o[2] + 0.09 - l)], [0.022, 0.036, 0.024], flat=((0, 1, 0), 2.2)), "band", "head")
    barnacles(h, [(-0.10, o[1] + 0.03, o[2] + 0.19)], "head", size=0.028, seed=2)
    s.pieces.append(h)
    # the yoke he will not take off, and its chains, snapped
    y = Clay("yoke", 0.0088, 1100, solo=True, bone="chest")
    M = dict(y=0.0, z=1.250, rx=8)
    y.add(box(0, 0.03, 0, 1.06, 0.34, 0.085, 0.022).at(**M).cut(lathe([(1.0, 0.150), (1.5, 0.150)], y=-0.035, smooth=False)), "yoke")
    y.sub(box(0, 0.03, 0.0, 0.012, 0.5, 0.3, 0.002).at(**M), None)
    for x in (-0.40, -0.22, 0.22, 0.40):
        y.wrap(slab((x, 0, 0), (1, 0, 0), 0.040), 0.010, "iron", r=0.003)
    for q in (-1, 1):
        y.add(torus(0, 0, 0, 0.045, 0.016).at(0.47 * q, -0.10, 1.19, rx=90), "iron")
        chain(y, (0.47 * q, -0.10, 1.15), (0.485 * q, -0.115, 0.93 + 0.05 * q), 4, 0.0105, "iron", "chest")
    s.pieces.append(y)
    for nm, slot, grip in (("sickle.r", "handslot.r", RIGHT), ("sickle.l", "handslot.l", LEFT)):
        g = Clay(nm, 0.0072, 550, frame=(slot, grip), bone=slot)
        g.add(cap((0, 0, -0.15), (0, 0, 0.20), 0.027, 0.025), "wood")
        g.add(torus(0, 0, 0.19, 0.028, 0.012), "iron")
        g.add(tube([(0, 0, 0.20), (0, 0.03, 0.34), (0, -0.02, 0.52), (0, -0.17, 0.60), (0, -0.32, 0.53), (0, -0.38, 0.40)], [0.028, 0.050, 0.058, 0.052, 0.036, 0.004], flat=((1, 0, 0), 2.6), smooth=5), "iron")
        g.wrap(slab((0, 0, 0.05), (0, 0, 1), 0.16), 0.007, "band", r=0.003)
        s.pieces.append(g)
    return s


# ------------------------------------------------------------------ the Prior

def prior(rig):
    rig.reshape({**legs_longer(0.08), "upperarm.*": {"by": (0.070, 0, 0.015)}, "lowerarm.*": (1.08, 1, 1), "wrist.*": (1.08, 1, 1), "head": {"by": (0, -0.040, 0.0)}})
    J = rig.J
    s = Spec("prior", 2.60, 1.78)
    s.tex = 768

    def orphrey(p, n, c):  # gold bands down the front of the cope and round its hem
        z = p[:, 2]
        return _mix(c, rgb("#e6bb55") * (0.85 + 0.2 * n[:, 2:3]), smoothstep(0.004, -0.004, np.abs(z - 0.150) - 0.026))
    s.mats = usual(
        habit=Mat("#d5cdb2", lo="#6b7271", hi="#fdf8e2", blotch=0.5, edge=0.3, damp=0.15), cope=Mat("#23434a", lo="#0c1b27", hi="#5f938f", blotch=0.6, edge=0.4, fn=orphrey),
        gold=Mat("#d9a63f", lo="#6b3f26", hi="#ffe690", alt="#4e9a87", alt_amt=0.14, edge=0.9, edge_col="#fff3bd", blotch=0.4), inner=Mat("#7a5a2a"),
        cloth=Mat("#23434a", lo="#0c1b27", hi="#67a09a", blotch=0.5, edge=0.4, fn=bell), beard=Mat("#9fb0a4", lo="#41595d", hi="#dfe8d8", grain=(45, 45, 7, 0.5), edge=0.3))
    s.lean = {"chest": (3, 0, 0), "head": (-5, 0, 0)}
    s.clips = {"idle": "Idle", "run": "Walking_A", "attack": "2H_Melee_Attack_Stab", "cast": "Spellcast_Raise", "fall": "Death_A"}
    s.rates = {"run": 1.25}
    s.turn_in = {"attack": -90}
    b = Clay("body", 0.0095, 2600)
    habit(b, J, "habit", waist=0.68, r=(0.360, 0.255, 0.285), seed=3)
    b.wrap(slab((0, 0, 0.700), (0, 0, 1), 0.070), 0.018, "gold", r=0.006)
    b.add(torus(0, -0.02, 1.27, 0.130, 0.044, sy=0.95), "gold", "chest", k=0.01)
    neck(b, J, 0.095, y=-0.03)
    # chain of office, with a bell for a badge
    for i in range(13):
        t = math.pi * (i + 0.0) / 12
        x, z = -0.20 * math.cos(t), 1.20 - 0.25 * math.sin(t)
        b.add(ell(x, -0.245 - 0.03 * math.sin(t), z, 0.022), "gold", "chest")
    b.add(lathe([(-0.055, 0.062), (-0.04, 0.052), (0.02, 0.034), (0.045, 0.012)]).at(0, -0.300, 0.910), "gold", "chest")
    s.pieces.append(b)
    c = Clay("cope", 0.0095, 1700)
    cp = lathe([(0.115, 0.475), (0.35, 0.420), (0.70, 0.362), (0.98, 0.375), (1.14, 0.345), (1.24, 0.235), (1.32, 0.14)], sy=0.84, folds=(8, 0.034), seed=5)
    gap = fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.075 - 0.20 * np.clip(1.18 - p[:, 2], 0, 1), p[:, 1] + 0.01) * 0.95, (-0.7, -0.9, 0), (0.7, 0, 2))
    c.add(cp.shell(0.017).cut(gap), "cope", coat_pull(J, 0.66, 0.05, 0.5))
    c.paint(cp.grow(-0.006), "inner")
    c.wrap(gap.grow(0.050).within(fn(lambda p: -cp.d(p) - 0.004)), 0.010, "gold", r=0.005)
    # the hood of the cope, a shield of gold cloth behind
    c.add(plate([(-0.20, 0.16), (0.20, 0.16), (0.21, -0.02), (0.12, -0.17), (0, -0.23), (-0.12, -0.17), (-0.21, -0.02)], 0.030, 0.012).at(0, 0.335, 1.07, rx=-8), "gold", "chest", k=0.01)
    c.add(box(0, -0.300, 1.140, 0.17, 0.035, 0.075, 0.014), "gold", "chest")
    s.pieces.append(c)
    a = Clay("arms", 0.0092, 1000)
    sleeve(a, J, "habit", (0.118, 0.112, 0.160), to=0.82, inside="inner", folds=0.008, trim="gold")
    w = J["wrist.l"]
    a.add(cap((w[0] - 0.16, 0, w[2]), (w[0], 0, w[2]), 0.064, 0.060).sym(), "skin", "lowerarm.*")
    hand(a, J, "skin", 1.26)
    s.pieces.append(a)
    o = (0, J["head"][1] - 0.015, J["head"][2] + 0.200)
    h = Clay("head", 0.0078, 2000)
    head(h, o, 1.0, jaw=1.10, nose=1.35, brow=1.4, cheek=1.0, eye_size=1.0, tilt=-0.7, brow_mat="beard", gaunt=1)
    for i in range(11):
        x = (i - 5) * 0.034
        l = 0.30 - 0.026 * abs(i - 5)
        y0 = o[1] - 0.15 + 1.6 * x * x
        h.add(tube([(x, y0, o[2] - 0.14), (x * 1.25, y0 - 0.055, o[2] - 0.22), (x * 1.0, y0 - 0.065, o[2] - 0.16 - l)], [0.036, 0.044, 0.008]), "beard", "head", k=0.014)
    for m in (-1, 1):
        h.add(tube([(0.006 * m, o[1] - 0.24, o[2] - 0.088), (0.08 * m, o[1] - 0.225, o[2] - 0.115), (0.135 * m, o[1] - 0.19, o[2] - 0.185)], [0.030, 0.034, 0.010]), "beard", "head", k=0.01)
    # a mitre, split like a fish's tail
    z = o[2] + 0.085
    M = dict(x=0, y=o[1] + 0.02, z=z, rx=-7)
    h.add(lathe([(-0.02, 0.232), (0.055, 0.236)], smooth=False, r=0.008).at(**M), "gold", "head")
    horn = plate([(-0.232, 0.02), (0.232, 0.02), (0.268, 0.17), (0.20, 0.30), (0.10, 0.385), (0.0, 0.46), (-0.10, 0.385), (-0.20, 0.30), (-0.268, 0.17)], 0.050, 0.02)
    for q in (-1, 1):
        shp = fn(lambda p, q=q: horn.d(np.stack([p[:, 0], p[:, 1] - q * (0.175 - 0.30 * np.clip(p[:, 2] - 0.02, 0, 1) - 1.6 * p[:, 0] ** 2), p[:, 2]], 1)) * 0.80, (-0.28, -0.26, 0), (0.28, 0.26, 0.48))
        h.add(shp.at(**M), "cope", "head", k=0.0)
        h.add(tube([(0, q * 0.205, 0.04), (0, q * 0.155, 0.22), (0, q * 0.075, 0.44)], 0.019).at(**M), "gold", "head", k=0.004)
    h.add(ell(0, -0.185, 0.175, 0.040).at(**M), "eye", "head")
    s.pieces.append(h)
    # right hand: the abbey's banner
    g = Clay("pole", 0.0080, 800, frame=("handslot.r", STAFF), bone="handslot.r")
    g.add(cap((0, 0, -0.66), (0, 0, 1.18), 0.027, 0.025), "wood")
    g.add(cap((-0.02, -0.34, 1.02), (-0.02, 0.30, 1.02), 0.020), "gold")
    for y_ in (-0.35, 0.31):
        g.add(ell(-0.02, y_, 1.02, 0.036), "gold")
    g.add(lathe([(1.16, 0.034), (1.20, 0.055), (1.25, 0.030)]), "gold")
    g.add(plate([(0, 1.50), (0.055, 1.38), (0.030, 1.24), (-0.030, 1.24), (-0.055, 1.38)], 0.036, 0.010).at(rz=90), "gold")
    s.pieces.append(g)
    f = Clay("banner", 0.0085, 700, frame=("handslot.r", STAFF), bone="handslot.r")

    def flag(p):
        y_, z_ = p[:, 1] + 0.02, p[:, 2]
        wave = 0.026 * np.sin(y_ * 13 + 0.6) * np.clip((1.02 - z_) / 0.3, 0, 1) + 0.03 * np.clip(1.0 - z_, 0, 1)
        low = 0.40 + 0.115 * np.abs(((y_ / 0.29) % 1.0) - 0.5) * 2
        return np.maximum(np.maximum(np.abs(p[:, 0] + 0.045 - wave) - 0.011, np.abs(y_) - 0.29), np.maximum(z_ - 1.015, low - z_)) * 0.9
    f.add(fn(flag, (-0.12, -0.33, 0.38), (0.06, 0.29, 1.03)), "cloth")
    s.pieces.append(f)
    return s


def bell(p, n, c):
    """The abbey's bell, in gold, with a gold edge."""
    y, z = p[:, 1] + 0.02, p[:, 2] - 0.76
    r = np.interp(z, [-0.115, -0.09, -0.02, 0.06, 0.105, 0.12], [0.125, 0.105, 0.070, 0.058, 0.035, 0.0])
    d = np.maximum(np.abs(y) - r, np.abs(z) - 0.118)
    d = np.minimum(d, np.hypot(y, z + 0.135) - 0.026)
    d = np.minimum(d, 0.262 - np.abs(y))
    return _mix(c, rgb("#efc661") * (0.9 + 0.1 * noise(p, 14, 3))[:, None], smoothstep(0.004, -0.003, d))


CAST = {"porter": porter, "cantor": cantor, "almoner": almoner, "net_brother": net_brother, "penitent": penitent, "prior": prior}
