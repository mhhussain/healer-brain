# cast_heroes.py: the Fourfold, the six who go down to the drowned places.
import math

import numpy as np

from body import *  # noqa: F401,F403
from build import LEFT, RIGHT, SHIELD, STAFF, Spec  # noqa: F401
from cast_bosses import BARN, BRASS, IRON, ROPE, WOOD, chain
from paint import Mat, _mix, rgb
from sdf import Clay, V, box, cap, ell, fn, half, lathe, noise, plate, slab, smoothstep, torus, tube


def living(base="#dba27e", **more):
    b = rgb(base)
    m = {"skin": Mat(base, lo=np.clip(b * V(0.62, 0.44, 0.42), 0, 1), hi=np.clip(b * 1.12 + V(0.06, 0.05, 0.03), 0, 1), blotch=0.30, edge=0.15, fn=blush, cavity=0.45),
         "skin_dk": Mat(np.clip(b * V(0.80, 0.64, 0.60), 0, 1), blotch=0.3, edge=0.1), "mouth": Mat("#7a3b38"),
         "white": Mat("#fbf6ea", lo="#d9d4c8", hi="#ffffff", blotch=0.05, edge=0, cavity=0.0, bare=0.8), "eye": Mat("#1b1f2b", hi="#2a3040", blotch=0.0, edge=0, cavity=0.0, bare=0.8),
         "wood": Mat(**WOOD), "iron": Mat(**{**IRON, "alt": None}), "rope": Mat(**ROPE), "brass": Mat(**{**BRASS, "alt_amt": 0.08}),
         "steel": Mat("#aab6c0", lo="#46566a", hi="#f2f8fb", blotch=0.4, edge=0.9, edge_col="#ffffff"),
         "boot": Mat("#5c3f2c", lo="#23171a", hi="#a0744d", edge=0.7, edge_col="#d3a070"), "boot_dk": Mat("#2b1e1c"),
         "strap": Mat("#6b4329", lo="#291a1b", hi="#b07a4c", edge=0.7, edge_col="#dba873"),
         "barnacle": Mat(**BARN), "barnacle_dk": Mat("#39423f"), "weed": Mat("#4d8a4c", lo="#16352f", hi="#a9d17c", edge=0.4),
         "flame": Mat("#fff2c0", glow="#ffb040")}
    m.update(more)
    return m


def blush(p, n, c):
    """Warmth in the cheeks and the nose of whoever faces the wind."""
    # the head is wherever the skin is highest; hands are left alone
    top = p[:, 2] > 1.25
    k = np.exp(-(((np.abs(p[:, 0]) - 0.085) / 0.05) ** 2 + ((p[:, 2] - 1.40) / 0.05) ** 2)) * (p[:, 1] < -0.08) * top
    k = k + 0.8 * np.exp(-((p[:, 0] / 0.045) ** 2 + ((p[:, 2] - 1.40) / 0.05) ** 2)) * (p[:, 1] < -0.18) * top
    return _mix(c, rgb("#e0705a"), 0.34 * np.clip(k, 0, 1))


def lantern(c, x, z, s=1.0, metal="brass", light="flame", bone=None, y=0.0, sides=4):
    """A storm lantern hanging from (x, y, z), about 0.36 tall."""
    Z = lambda h: z - (0.38 - h) * s  # noqa: E731
    c.add(torus(0, 0, 0, 0.034 * s, 0.009 * s).at(x, y, Z(0.355), rx=90), metal, bone)
    c.add(lathe([(Z(0.0), 0.080 * s), (Z(0.03), 0.098 * s), (Z(0.05), 0.076 * s)], x=x, y=y, r=0.004), metal, bone)
    c.add(lathe([(Z(0.05), 0.060 * s), (Z(0.13), 0.080 * s), (Z(0.21), 0.060 * s)], x=x, y=y), light, bone)
    for i in range(sides):
        t = 2 * math.pi * i / sides + 0.78
        c.add(cap((x + 0.086 * s * math.cos(t), y + 0.086 * s * math.sin(t), Z(0.03)), (x + 0.086 * s * math.cos(t), y + 0.086 * s * math.sin(t), Z(0.22)), 0.0095 * s), metal, bone)
    c.add(lathe([(Z(0.205), 0.080 * s), (Z(0.225), 0.112 * s), (Z(0.28), 0.066 * s), (Z(0.32), 0.028 * s), (Z(0.335), 0.018 * s)], x=x, y=y, r=0.004), metal, bone)


# ------------------------------------------------------------------ Hale Dunmarrow, the Gatewarden

def warden(rig):
    rig.reshape({"upperarm.*": {"by": (0.055, 0, 0.0)}, "lowerarm.*": (1.03, 1, 1), "head": {"by": (0, -0.02, 0)}})
    J = rig.J
    s = Spec("warden", 1.62, 1.68)
    s.tex = 768

    def gate(p, n, c):  # a tower and a wave on his tabard
        x, z = p[:, 0], p[:, 2] - 0.80
        tower = np.maximum(np.abs(x) - 0.052, np.abs(z - 0.075) - 0.075)
        crown = np.maximum(np.maximum(np.abs(x) - 0.070, np.abs(z - 0.165) - 0.025), -(np.minimum(np.abs(np.abs(x) - 0.024) - 0.012, 1) + 0.0 * z) * (z > 0.165) - 1.0 * (z <= 0.165))
        door = np.maximum(np.abs(x) - 0.020, np.abs(z - 0.035) - 0.035)
        wave = np.maximum(np.abs(z + 0.045 + 0.014 * np.sin(x * 46)) - 0.013, np.abs(x) - 0.12)
        d = np.minimum(np.maximum(np.minimum(tower, crown), -door), wave)
        k = smoothstep(0.004, -0.003, d) * (p[:, 1] < -0.12)
        return _mix(c, rgb("#efe3c2") * (0.85 + 0.15 * n[:, 2:3]), k)
    s.mats = living("#d9a07a",
        tabard=Mat("#3f6f9f", lo="#1a2d52", hi="#84b4d6", blotch=0.5, edge=0.35, fn=gate), trim=Mat("#e3d7b6", lo="#7f8386", hi="#fffbe8", edge=0.4),
        mail=Mat("#76838f", lo="#2b3745", hi="#c6d2d8", blotch=0.3, edge=0.6, fn=rings),
        trouser=Mat("#3d4352", lo="#181c2a", hi="#747c8c"), hair=Mat("#a8a093", lo="#4e4a4c", hi="#e6dfcf", grain=(50, 50, 10, 0.5)),
        glove=Mat("#6a4528", lo="#2a1a1a", hi="#ae7b4c", edge=0.6))
    s.clips = {"idle": "Idle", "attack": "1H_Melee_Attack_Chop", "cast": "Blocking", "hit": "Block_Hit", "fall": "Death_A"}
    s.lean = {"head": (-4, 0, 0)}
    s.lean_in = {"idle": {"chest": (3, 0, 0)}}

    b = Clay("body", 0.0088, 2700)
    legs(b, J, "trouser", (0.125, 0.092, 0.085))
    boots(b, J, s=1.08, top=0.235, cuff="strap", toe="steel")
    b.add(ell(J["lowerleg.l"][0], -0.075, J["lowerleg.l"][2] + 0.005, 0.070, 0.050, 0.075).sym(), "steel", "lowerleg.*", k=0.01)
    b.add(ell(0, 0, 0.50, 0.205, 0.170, 0.13), "mail", "hips", k=0.05)
    b.add(lathe([(0.50, 0.215), (0.66, 0.220), (0.86, 0.262), (1.02, 0.285), (1.13, 0.245), (1.21, 0.12)], sy=0.76), "mail", spine_pull(J), k=0.03)
    front = fn(lambda p: np.abs(p[:, 0]) - np.interp(p[:, 2], [0.5, 0.95, 1.15], [0.165, 0.200, 0.150]))
    b.wrap(front.within(slab((0, 0, 0.87), (0, 0, 1), 0.66)), 0.020, "tabard", r=0.008)
    sk = lathe([(0.24, 0.300), (0.40, 0.270), (0.56, 0.238), (0.62, 0.232)], sy=0.80, folds=(6, 0.020), seed=1)
    flap = fn(lambda p: np.abs(p[:, 0]) - 0.165)
    b.add(sk.shell(0.014).within(flap), "tabard", skirt(J, 0.58, 0.20, 0.8))
    b.wrap(slab((0, 0, 0.262), (0, 0, 1), 0.040).within(sk.grow(0.03)).within(flap), 0.006, "trim", r=0.003)
    b.wrap(slab((0, 0, 0.590), (0, 0, 1), 0.062), 0.018, "strap", r=0.006)
    b.add(box(0, -0.215, 0.590, 0.105, 0.03, 0.085, 0.012), "brass", "hips")
    b.sub(box(0, -0.236, 0.590, 0.055, 0.03, 0.040, 0.006), "strap")
    b.add(torus(0, 0.0, 1.195, 0.130, 0.046, sy=0.92), "mail", "chest", k=0.03)
    neck(b, J, 0.085)
    # a short cloak, thrown back
    ck = lathe([(0.40, 0.40), (0.70, 0.355), (1.00, 0.315), (1.14, 0.250), (1.22, 0.14)], sy=0.76, folds=(6, 0.030), seed=4)
    b.add(ck.shell(0.014).within(fn(lambda p: 0.045 - p[:, 1] + 0.10 * np.clip(p[:, 2] - 1.05, 0, 1))), "tabard", coat_pull(J, 0.60, 0.30, 0.35))
    b.wrap(slab((0, 0, 0.425), (0, 0, 1), 0.045).within(half((0, 0.05, 0), (0, -1, 0))).within(ck.grow(0.03)), 0.006, "trim", r=0.003)
    for m in (-1, 1):
        b.add(lathe([(-0.012, 0.040), (0.012, 0.034)], smooth=False, r=0.006).at(0.15 * m, -0.175, 1.125, rx=75), "brass", "chest")
    s.pieces.append(b)

    a = Clay("arms", 0.0085, 1500)
    sleeve(a, J, "mail", (0.098, 0.084, 0.086), to=0.55, folds=0.003)
    ua, la, w = J["upperarm.l"], J["lowerarm.l"], J["wrist.l"]
    for i, (dx, r) in enumerate(((0.025, 0.150), (0.085, 0.128))):  # two plates to a shoulder
        a.add(ell(ua[0] + dx, 0, ua[2] + 0.030 - 0.012 * i, r * 0.84, r, r * 0.80).within(half((0, 0, ua[2] - 0.010), (0.15, 0, -1))).sym(), "steel", "upperarm.*")
    a.add(ell(la[0], 0.0, la[2], 0.088, 0.092, 0.088).sym(), "steel", "lowerarm.*", k=0.01)
    a.add(cap((la[0] + 0.09, 0, la[2]), (w[0] - 0.01, 0, w[2]), 0.082, 0.092).within(slab((la[0] + 0.165, 0, 0), (1, 0, 0), 0.155)).sym(), "steel", "lowerarm.*")
    a.add(torus(0, 0, 0, 0.092, 0.013).at(w[0] - 0.012, 0, w[2], ry=90).sym(), "brass", "lowerarm.*")
    hand(a, J, "glove", 1.16)
    s.pieces.append(a)

    o = (0, J["head"][1] - 0.012, J["head"][2] + 0.200)
    h = Clay("head", 0.0072, 1900)
    head(h, o, 1.0, jaw=1.12, nose=1.15, brow=1.05, white="white", brow_mat="hair", tilt=-0.7, lift=0.010, eye_size=1.10, mouth=None)
    # a great grey moustache and a short beard
    for m in (-1, 1):
        h.add(tube([(0.008 * m, o[1] - 0.240, o[2] - 0.090), (0.075 * m, o[1] - 0.225, o[2] - 0.105), (0.135 * m, o[1] - 0.185, o[2] - 0.120), (0.165 * m, o[1] - 0.165, o[2] - 0.085)],
                   [0.032, 0.036, 0.024, 0.008]), "hair", "head", k=0.010)
    h.add(ell(0, o[1] - 0.100, o[2] - 0.175, 0.150, 0.130, 0.085), "hair", "head", k=0.02)
    h.add(ell(0, o[1] - 0.190, o[2] - 0.215, 0.070, 0.050, 0.050), "hair", "head", k=0.03)
    # a kettle helm with a ridge
    z = o[2] + 0.085
    M = dict(rx=-7)
    h.add(lathe([(-0.012, 0.292), (0.0, 0.305), (0.030, 0.245), (0.060, 0.226)], smooth=False, r=0.008).at(0, o[1] + 0.015, z, **M), "steel", "head")
    h.add(lathe([(0.02, 0.232), (0.09, 0.222), (0.16, 0.165), (0.20, 0.085), (0.212, 0.02)]).at(0, o[1] + 0.015, z, **M), "steel", "head", k=0.012)
    h.add(tube([(0, -0.225, 0.07), (0, -0.165, 0.175), (0, 0, 0.232), (0, 0.165, 0.175), (0, 0.225, 0.07)], 0.020).at(0, o[1] + 0.015, z, **M), "brass", "head", k=0.008)
    h.add(torus(0, 0, 0.045, 0.232, 0.012).at(0, o[1] + 0.015, z, **M), "brass", "head")
    h.dense = 1.7
    s.pieces.append(h)

    g = Clay("mace", 0.0072, 900, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(cap((0, 0, -0.14), (0, 0, 0.42), 0.025), "strap")
    g.add(ell(0, 0, -0.155, 0.042), "brass")
    g.add(torus(0, 0, 0.10, 0.034, 0.014), "brass")
    g.add(cap((0, 0, 0.12), (0, 0, 0.42), 0.026), "steel")
    g.add(ell(0, 0, 0.47, 0.068, 0.068, 0.090), "steel")
    for i in range(6):
        fin = plate([(0.03, -0.095), (0.085, -0.075), (0.140, 0.0), (0.105, 0.075), (0.03, 0.105)], 0.026, 0.006)
        g.add(fin.at(0, 0, 0.47, rz=60 * i), "steel")
    g.add(lathe([(0.555, 0.040), (0.60, 0.022), (0.635, 0.004)]), "brass", k=0.01)
    s.pieces.append(g)

    sh = Clay("shield", 0.0078, 1100, frame=("handslot.l", SHIELD), bone="handslot.l")

    def bossed(p):
        r = np.hypot(p[:, 0], p[:, 2])
        return np.maximum(np.abs(p[:, 1] - 0.42 * r * r) - 0.020, r - 0.345) * 0.92
    sh.add(fn(bossed, (-0.37, -0.05, -0.37), (0.37, 0.09, 0.37)), "crest")
    s.mats["crest"] = Mat("#3f6f9f", lo="#1a2d52", hi="#84b4d6", blotch=0.5, edge=0.5, edge_col="#c9dbe6", fn=crest)
    sh.add(torus(0, 0, 0, 0.345, 0.030).at(0, 0.050, 0, rx=90), "steel")
    for i in range(10):
        t = 2 * math.pi * i / 10
        sh.add(ell(0.345 * math.cos(t), 0.020, 0.345 * math.sin(t), 0.019), "brass")
    sh.add(ell(0, -0.012, 0, 0.082, 0.062, 0.082), "steel")
    sh.add(torus(0, 0, 0, 0.088, 0.013).at(0, -0.004, 0, rx=90), "brass")
    s.pieces.append(sh)
    return s


def rings(p, n, c):
    """Mail."""
    u = p[:, 2] / 0.021
    v = np.arctan2(p[:, 1], p[:, 0]) * 10 + np.where(np.abs(p[:, 0]) > 0.3, p[:, 0] * 45, 0) + 0.5 * (np.floor(u) % 2)
    k = np.abs((u % 1) - 0.5) + np.abs((v % 1) - 0.5)
    return c * (0.80 + 0.36 * smoothstep(0.55, 0.30, k))[:, None]


def crest(p, n, c):
    """Quarters of blue and bone, and waves across the foot."""
    x, z = p[:, 0], p[:, 2]
    tone = 0.86 + 0.12 * noise(p, 9, 3, 2)
    band = np.abs(z + 0.10 + 0.020 * np.sin(x * 26)) < 0.026
    band |= np.abs(z + 0.185 + 0.020 * np.sin(x * 26 + 1.2)) < 0.018
    ray = (np.abs(x) < 0.030) & (z > 0.05) | (np.abs(np.abs(x) - 0.62 * np.abs(z)) < 0.026) & (z > 0.06)
    k = (band | ray).astype(np.float32) * (p[:, 1] < 0.45 * (x * x + z * z) + 0.0)
    return _mix(c, rgb("#efe3c2") * tone[:, None], k)


# ------------------------------------------------------------------ Sister Wren, the Lamplighter

def lamplighter(rig):
    rig.reshape({"upperarm.*": {"by": (-0.015, 0, -0.005)}, "head": {"by": (0, -0.015, -0.005)}})
    J = rig.J
    s = Spec("lamplighter", 1.60, 1.67)
    s.tex = 768

    def hem(p, n, c):  # a teal border of little lamps
        z = p[:, 2]
        band = smoothstep(0.004, -0.004, np.abs(z - 0.135) - 0.030)
        a = np.arctan2(p[:, 1], p[:, 0]) * 9 / math.pi
        dot = np.hypot(((a % 1) - 0.5) * 0.115, z - 0.135) - 0.014
        c = _mix(c, rgb("#2f8f8a") * (0.9 + 0.1 * n[:, 2:3]), band)
        return _mix(c, rgb("#f2c45c"), smoothstep(0.003, -0.003, dot) * band)
    s.mats = living("#e6b592",
        robe=Mat("#e9e0c8", lo="#8a8f92", hi="#fffdf2", blotch=0.4, edge=0.3, fn=hem), mantle=Mat("#2f8f8a", lo="#123f4e", hi="#82d3bf", blotch=0.5, edge=0.4),
        inner=Mat("#1c4a55", lo="#0b2430", hi="#3b7a80"), hair=Mat("#a8542f", lo="#4b1e1e", hi="#eb9a56", grain=(50, 50, 9, 0.5)),
        sash=Mat("#e0a63e", lo="#7b4a25", hi="#ffe08a", edge=0.4))
    s.clips = {"idle": "Idle", "attack": "Spellcast_Shoot", "cast": "Spellcast_Raise", "fall": "Death_A"}
    s.lean = {"head": (-5, 0, 0)}
    pull = coat_pull(J, 0.60, 0.05, 0.62)
    b = Clay("body", 0.0088, 2300)
    b.add(lathe([(0.030, 0.345), (0.10, 0.330), (0.30, 0.262), (0.52, 0.190), (0.64, 0.168), (0.80, 0.190), (0.98, 0.205), (1.10, 0.170), (1.20, 0.075)], sy=0.88, folds=(8, 0.026), r=0.012, seed=2), "robe", pull)
    b.sub(lathe([(-0.10, 0.32), (0.05, 0.305), (0.16, 0.12)], sy=0.88), "inner")
    f = Clay("feet", 0.0088, 420)
    boots(f, J, s=0.66, top=0.16)
    s.pieces.append(f)
    b.wrap(slab((0, 0, 0.635), (0, 0, 1), 0.085), 0.014, "sash", r=0.006)
    b.add(ell(0.09, -0.170, 0.635, 0.036), "sash", "hips", k=0.01)
    for dx, l in ((0.02, 0.30), (0.06, 0.24)):
        b.add(tube([(0.09, -0.175, 0.63), (0.09 + dx, -0.215, 0.50), (0.08 + dx, -0.245, 0.63 - l)], [0.018, 0.030, 0.034], flat=((0, 1, 0), 2.2)), "sash", skirt(J, 0.60, 0.05, 0.6))
    # a satchel of oil and wicks
    b.add(tube([(-0.13, -0.10, 1.13), (-0.02, -0.205, 0.90), (0.13, -0.175, 0.72), (0.215, -0.05, 0.60)], 0.017, flat=((0, 1, 0), 1.6)), "strap", spine_pull(J))
    b.add(box(0.245, 0.0, 0.545, 0.085, 0.170, 0.150, 0.03), "strap", "hips")
    b.add(box(0.262, 0.0, 0.585, 0.075, 0.180, 0.070, 0.025), "boot", "hips")
    b.add(ell(0.302, 0.0, 0.560, 0.016), "brass", "hips")
    neck(b, J, 0.060)
    s.pieces.append(b)

    # her teal mantle, and its hood
    m = Clay("mantle", 0.0082, 1500)
    mt = lathe([(0.84, 0.335), (0.98, 0.290), (1.10, 0.225), (1.19, 0.135), (1.23, 0.10)], sy=0.82, folds=(7, 0.018), seed=6)
    lower = fn(lambda p: 0.885 - 0.10 * np.clip(np.sin(np.arctan2(p[:, 1], p[:, 0])), 0, 1) + 0.05 * np.clip(-p[:, 1] / 0.25, 0, 1) - p[:, 2])
    m.add(mt.shell(0.013).within(lower), "mantle", "chest")
    m.wrap(fn(lambda p: np.abs(lower.d(p) + 0.018) - 0.016), 0.006, "sash", r=0.003)
    m.add(ell(0, -0.205, 1.085, 0.040, 0.026, 0.044), "sash", "chest")
    s.pieces.append(m)

    a = Clay("arms", 0.0085, 1100)
    sleeve(a, J, "robe", (0.084, 0.078, 0.125), to=0.90, inside="inner", folds=0.006)
    w = J["wrist.l"]
    a.wrap(slab((w[0] - 0.040, 0, 0), (1, 0, 0), 0.036).sym(), 0.006, "mantle", r=0.003)
    a.add(cap((w[0] - 0.12, 0, w[2]), (w[0], 0, w[2]), 0.048, 0.044).sym(), "skin", "lowerarm.*")
    hand(a, J, "skin", 0.95)
    s.pieces.append(a)

    o = (0, J["head"][1] - 0.012, J["head"][2] + 0.200)
    h = Clay("head", 0.0072, 2000)
    head(h, o, 0.97, jaw=0.88, nose=0.72, brow=0.60, cheek=1.10, eye_size=1.28, white="white", brow_mat="hair", tilt=-0.9, lift=0.022, smile=1.0, ears=False)
    # auburn hair parted in the middle, a hood behind it
    h.add(ell(0, o[1] + 0.02, o[2] + 0.035, 0.216, 0.222, 0.215).cut(ell(0, o[1] - 0.225, o[2] - 0.075, 0.158, 0.165, 0.178)), "hair", "head", k=0.008)
    h.sub(tube([(0, o[1] - 0.22, o[2] + 0.12), (0, o[1] - 0.12, o[2] + 0.235), (0, o[1] + 0.05, o[2] + 0.26)], 0.010), None, k=0.015)
    for q in (-1, 1):
        h.add(tube([(0.175 * q, o[1] - 0.09, o[2] + 0.02), (0.195 * q, o[1] - 0.115, o[2] - 0.12), (0.150 * q, o[1] - 0.165, o[2] - 0.26), (0.130 * q, o[1] - 0.180, o[2] - 0.40)], [0.052, 0.046, 0.036, 0.010]).bump(
            lambda p: np.sin(p[:, 2] * 80), 0.006), "hair", "head", k=0.02)
    hood = ell(0, o[1] + 0.055, o[2] + 0.045, 0.282, 0.278, 0.290).shell(0.017)
    peak = tube([(0, o[1] + 0.16, o[2] + 0.23), (0, o[1] + 0.30, o[2] + 0.24), (0, o[1] + 0.40, o[2] + 0.12)], [0.11, 0.060, 0.018])
    face = fn(lambda p: np.maximum(np.hypot(p[:, 0] / 0.88, (p[:, 2] - o[2] + 0.045) / 1.12) - 0.248, p[:, 1] - o[1] + 0.045))
    h.add(hood.cut(face).cut(half((0, 0, o[2] - 0.225), (0, 0, 1))), "mantle", "head")
    h.add(peak, "mantle", "head", k=0.05)
    h.wrap(fn(lambda p: np.abs(face.d(p) - 0.016) - 0.016).within(ell(0, o[1] + 0.055, o[2] + 0.045, 0.32, 0.32, 0.33)).cut(ell(0, o[1] + 0.055, o[2] + 0.045, 0.262, 0.258, 0.270)), 0.006, "sash", r=0.003)
    h.dense = 1.7
    s.pieces.append(h)

    # her staff, a street lamplighter's, with the lamp alight on its crook
    g = Clay("staff", 0.0072, 1500, frame=("handslot.r", STAFF), bone="handslot.r")
    g.glow_reach = 0.10
    g.add(cap((0, 0, -0.60), (0, 0, 0.62), 0.024, 0.022), "wood")
    g.add(lathe([(-0.64, 0.014), (-0.60, 0.032), (-0.54, 0.028)]), "brass")
    for z in (-0.16, 0.16, 0.50):
        g.add(lathe([(z - 0.022, 0.028), (z, 0.036), (z + 0.022, 0.028)]), "brass")
    g.add(tube([(0, 0, 0.60), (0, 0.02, 0.78), (0, -0.03, 0.92), (0, -0.15, 0.93), (0, -0.21, 0.86)], [0.023, 0.022, 0.021, 0.019, 0.015]), "brass")
    g.add(tube([(0, 0.02, 0.74), (0, 0.085, 0.80), (0, 0.10, 0.88), (0, 0.05, 0.90)], [0.015, 0.014, 0.012, 0.006]), "brass")
    lantern(g, 0, 0.875, 1.12, y=-0.215, bone="handslot.r")
    s.pieces.append(g)
    return s


# ------------------------------------------------------------------ Old Maren, the Kelpwife

def kelpwife(rig):
    rig.reshape({"head": {"by": (0, -0.075, -0.040)}, "upperarm.*": {"by": (0.0, -0.01, -0.02)}})
    J = rig.J
    s = Spec("kelpwife", 1.54, 1.60)
    s.tex = 768
    s.mats = living("#c98e6b",
        dress=Mat("#5b6f3c", lo="#22331f", hi="#a4b765", blotch=0.6, edge=0.3, damp=0.10), shawl=Mat("#3f7d4e", lo="#143a34", hi="#94c96f", blotch=0.6, edge=0.4, grain=(26, 26, 7, 0.25)),
        kelp=Mat("#5d9a3f", lo="#1c4a33", hi="#c3e070", edge=0.5, blotch=0.5), inner=Mat("#26341f"),
        hair=Mat("#dcd9cc", lo="#7f8688", hi="#ffffff", grain=(50, 50, 9, 0.5)), shell=Mat("#f0c9a4", lo="#a3705f", hi="#fff2dc", edge=0.5),
        coral=Mat("#e8745a", lo="#8a2e3c", hi="#ffb48c", edge=0.6), tide=Mat("#a8fff0", glow="#5fe3d0", glow_amt=0.8), staff=Mat("#93866c", lo="#3d3a38", hi="#d6cba6", grain=(30, 30, 5, 0.5), edge=0.6))
    s.clips = {"idle": "Idle_B", "attack": "Spellcast_Shoot", "cast": "Spellcasting", "fall": "Death_B"}
    s.lean = {"spine": (7, 0, 0), "chest": (8, 0, 0), "head": (-15, 0, 0)}
    b = Clay("body", 0.0088, 2300)
    b.add(lathe([(0.035, 0.375), (0.10, 0.360), (0.30, 0.300), (0.50, 0.245), (0.64, 0.215), (0.82, 0.225), (1.00, 0.225), (1.12, 0.175), (1.20, 0.08)], sy=0.90, folds=(9, 0.026), r=0.012, seed=7), "dress", coat_pull(J, 0.58, 0.05, 0.62))
    b.sub(lathe([(-0.10, 0.35), (0.05, 0.335), (0.16, 0.12)], sy=0.90), "inner")
    f = Clay("feet", 0.0088, 420)
    boots(f, J, s=0.90, top=0.16)
    s.pieces.append(f)
    b.add(ell(0, 0.09, 1.06, 0.20, 0.14, 0.14), "dress", "chest", k=0.08)
    rope_ring(b, 0, 0, 0.625, 0.232, 0.022, "rope", "hips", sy=0.90, turns=2)
    rng = np.random.default_rng(2)
    for i, a in enumerate(range(-150, 210, 40)):  # a skirt of kelp over the dress
        t = math.radians(a)
        x, y = math.cos(t), 0.90 * math.sin(t)
        l = rng.uniform(0.26, 0.40)
        weed(b, [(0.230 * x, 0.230 * y, 0.62), (0.285 * x, 0.285 * y, 0.50), (0.315 * x + 0.02, 0.315 * y, 0.60 - l * 0.75), (0.345 * x, 0.345 * y, 0.60 - l)], skirt(J, 0.60, 0.05, 0.6), "kelp", 0.036, seed=i)
    for i, a in enumerate((-115, -80, -50)):  # shells on the belt
        t = math.radians(a)
        b.add(ell(0.262 * math.cos(t), 0.250 * math.sin(t), 0.575, 0.036, 0.024, 0.036).bump(lambda p: np.sin(np.arctan2(p[:, 2] - 0.545, p[:, 0] - 0.262 * math.cos(t)) * 9), 0.004), "shell", "hips")
    neck(b, J, 0.062, y=-0.06)
    s.pieces.append(b)

    m = Clay("shawl", 0.0082, 1300)
    mt = lathe([(0.72, 0.385), (0.88, 0.345), (1.02, 0.290), (1.13, 0.215), (1.21, 0.115)], sy=0.84, folds=(7, 0.020), seed=3).at(0, 0.01, 0)
    lower = fn(lambda p: 0.90 - 0.17 * np.clip(np.sin(np.arctan2(p[:, 1], p[:, 0])), 0, 1) ** 2 + 0.028 * np.abs(np.sin(np.arctan2(p[:, 1], p[:, 0]) * 9)) - p[:, 2])
    m.add(mt.shell(0.014).within(lower), "shawl", "chest")
    m.add(ell(0.0, -0.215, 1.045, 0.050, 0.028, 0.046).bump(lambda p: np.sin(np.arctan2(p[:, 2] - 1.0, p[:, 0]) * 11), 0.004), "shell", "chest")
    for q in (-1, 1):
        weed(m, [(0.03 * q, -0.225, 1.03), (0.055 * q, -0.250, 0.93), (0.045 * q, -0.258, 0.82)], "chest", "kelp", 0.026)
    s.pieces.append(m)

    a = Clay("arms", 0.0085, 1000)
    sleeve(a, J, "dress", (0.088, 0.078, 0.110), to=0.80, inside="inner", folds=0.007, trim="kelp")
    w = J["wrist.l"]
    a.add(cap((w[0] - 0.14, 0, w[2]), (w[0], 0, w[2]), 0.046, 0.044).sym(), "skin", "lowerarm.*")
    hand(a, J, "skin", 1.02)
    s.pieces.append(a)

    o = (0, J["head"][1] - 0.012, J["head"][2] + 0.195)
    h = Clay("head", 0.0072, 2500)
    head(h, o, 0.98, jaw=0.95, nose=1.35, brow=0.85, cheek=1.35, eye_size=1.08, white="white", brow_mat="hair", tilt=-0.8, lift=0.016, smile=1.2)
    h.add(ell(0, o[1] + 0.045, o[2] + 0.055, 0.218, 0.205, 0.205).cut(ell(0, o[1] - 0.215, o[2] - 0.03, 0.178, 0.165, 0.195)), "hair", "head", k=0.01)
    h.add(ell(0, o[1] + 0.225, o[2] + 0.075, 0.100).bump(lambda p: np.sin(p[:, 2] * 70 + p[:, 0] * 40), 0.007), "hair", "head", k=0.02)
    # a crown of kelp and coral: tall fronds, a little sea-light among them
    h.add(torus(0, 0, 0, 0.222, 0.027, sy=1.02).bump(lambda p: np.sin(np.arctan2(p[:, 1], p[:, 0]) * 22 + p[:, 2] * 60), 0.007).at(0, o[1] + 0.03, o[2] + 0.115, rx=-10), "kelp", "head")
    for i in range(9):
        t = math.radians(-90 + (i - 4) * 36)
        x, y = 0.215 * math.cos(t), o[1] + 0.03 + 0.215 * math.sin(t)
        l = 0.23 - 0.018 * abs(i - 4)
        zz = o[2] + 0.12 + (0.03 if i == 4 else 0) + 0.035 * math.sin(t) * -1
        h.add(tube([(x, y, zz), (x * 1.18, o[1] + 0.03 + (y - o[1] - 0.03) * 1.18, zz + l * 0.5), (x * 1.12, o[1] + 0.03 + (y - o[1] - 0.03) * 1.12, zz + l)],
                   [0.022, 0.034, 0.007], flat=((math.cos(t), math.sin(t), 0), 1.9)), "kelp" if i % 2 == 0 else "weed", "head", k=0.004)
    for t, k_ in ((-0.95, 1), (-2.2, -1)):
        x, y = 0.225 * math.cos(t), o[1] + 0.03 + 0.225 * math.sin(t)
        for d in ((0.03 * k_, -0.02, 0.10), (0.07 * k_, -0.02, 0.07), (0.0, -0.03, 0.06)):
            h.add(cap((x, y, o[2] + 0.125), (x + d[0], y + d[1], o[2] + 0.125 + d[2]), 0.019, 0.011), "coral", "head", k=0.012)
    h.add(ell(0, o[1] - 0.205, o[2] + 0.150, 0.036), "tide", "head")
    for q in (-1, 1):
        h.add(ell(0.215 * q, o[1] - 0.01, o[2] - 0.095, 0.020), "shell", "head")
    h.dense = 1.7
    s.pieces.append(h)

    # her crook: driftwood, curled like a wave, with the tide held in it
    g = Clay("crook", 0.0075, 1200, frame=("handslot.r", STAFF), bone="handslot.r")
    g.glow_reach = 0.09
    g.add(tube([(0, 0, -0.60), (0.012, 0.01, -0.38), (-0.008, -0.01, -0.12), (0.01, 0, 0.25), (0, 0.015, 0.55)], [0.024, 0.030, 0.027, 0.030, 0.032]).rough(0.005, 16), "staff")
    g.add(tube([(0, 0.015, 0.54), (0, 0.06, 0.72), (0, 0.01, 0.90), (0, -0.14, 0.93), (0, -0.215, 0.81), (0, -0.155, 0.70), (0, -0.075, 0.745)], [0.032, 0.034, 0.035, 0.033, 0.028, 0.022, 0.010], smooth=5).rough(0.004, 16), "staff", k=0.015)
    g.add(ell(0, -0.085, 0.815, 0.052), "tide")
    weed(g, [(0.03, 0.0, 0.52), (0.055, -0.01, 0.38), (0.045, 0.01, 0.24)], "handslot.r", "kelp", 0.026)
    weed(g, [(-0.02, 0.05, 0.66), (-0.05, 0.075, 0.50), (-0.035, 0.07, 0.36)], "handslot.r", "weed", 0.024)
    g.add(torus(0, 0, 0.555, 0.036, 0.014), "rope")
    g.add(torus(0, 0, 0.525, 0.036, 0.014), "rope")
    s.pieces.append(g)
    return s


# ------------------------------------------------------------------ Corvin Ashby, the Wrecker

def wrecker(rig):
    rig.reshape({"upperarm.*": {"by": (0.020, 0, 0)}, "lowerarm.*": (1.04, 1, 1), "head": {"by": (0, -0.02, 0)}})
    J = rig.J
    s = Spec("wrecker", 1.64, 1.67)
    s.tex = 768

    def spots(p, n, c):
        q = np.stack([np.arctan2(p[:, 1], p[:, 0]) * 3.2, p[:, 2] * 15], 1)
        q[:, 0] += 0.5 * (np.floor(q[:, 1]) % 2)
        d = np.hypot((q[:, 0] % 1) - 0.5, (q[:, 1] % 1) - 0.5)
        return _mix(c, rgb("#f3e6cf"), smoothstep(0.23, 0.17, d))
    s.mats = living("#c98a62",
        coat=Mat("#7a3560", lo="#2c1433", hi="#c77a9d", blotch=0.6, edge=0.5, edge_col="#e3a9bd"), lining=Mat("#d08a3a", lo="#6b3226", hi="#ffc874"),
        shirt=Mat("#ece1c6", lo="#8d8a88", hi="#fffdf0", edge=0.3), trouser=Mat("#3a3a4a", lo="#17182a", hi="#73758a"),
        bandana=Mat("#b8395a", lo="#54142f", hi="#f27f86", edge=0.3, fn=spots), hair=Mat("#33262c", lo="#120c14", hi="#76605f", grain=(50, 50, 9, 0.5)),
        patch=Mat("#1d1a22", hi="#4d4853"), sash=Mat("#d08a3a", lo="#6b3226", hi="#ffc874"))
    s.clips = {"idle": "Idle_Combat", "run": "Running_B", "attack": "Dualwield_Melee_Attack_Slice", "cast": "Spellcasting", "fall": "Death_B"}
    s.lean = {"head": (-6, 0, 0), "chest": (3, 0, 0)}
    b = Clay("body", 0.0088, 2200)
    legs(b, J, "trouser", (0.090, 0.076, 0.070), folds=0.004)
    boots(b, J, s=1.02, top=0.275, cuff="strap")
    b.add(ell(0, 0, 0.50, 0.185, 0.150, 0.12), "trouser", "hips", k=0.05)
    b.add(lathe([(0.52, 0.180), (0.66, 0.175), (0.86, 0.212), (1.02, 0.232), (1.13, 0.190), (1.20, 0.09)], sy=0.76).bump(lambda p: np.sin(p[:, 0] * 60 + 3 * noise(p, 6, 2)), 0.003), "shirt", spine_pull(J), k=0.02)
    b.wrap(slab((0, 0, 0.605), (0, 0.06, 1), 0.115), 0.018, "sash", r=0.008)
    b.add(ell(-0.150, -0.105, 0.605, 0.040), "sash", "hips", k=0.01)
    for dx, l in ((-0.02, 0.26), (-0.05, 0.20)):
        b.add(tube([(-0.150, -0.110, 0.60), (-0.165 + dx, -0.155, 0.47), (-0.155 + dx, -0.160, 0.60 - l)], [0.020, 0.032, 0.036], flat=((0, 1, 0), 2.0)), "sash", skirt(J, 0.60, 0.25, 0.7))
    b.add(tube([(0.15, -0.115, 1.13), (0.02, -0.205, 0.90), (-0.13, -0.165, 0.70)], 0.024, flat=((0, 1, 0), 1.8)), "strap", spine_pull(J))
    b.add(box(0.025, -0.212, 0.915, 0.065, 0.025, 0.070, 0.010), "brass", "chest")
    neck(b, J, 0.074)
    s.pieces.append(b)
    pull = coat_pull(J, 0.62, 0.34, 0.96)
    coat = lathe([(0.165, 0.375), (0.34, 0.325), (0.50, 0.275), (0.60, 0.228), (0.70, 0.218), (0.90, 0.250), (1.04, 0.262), (1.15, 0.208), (1.22, 0.12)], sy=0.84, folds=(6, 0.032), seed=8)
    gap = fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.095 - 0.26 * np.clip(0.85 - p[:, 2], 0, 1) - 0.05 * np.clip(p[:, 2] - 0.85, 0, 1), p[:, 1] + 0.01) * 0.9, (-0.6, -0.9, 0), (0.6, 0, 2))
    ragged = fn(lambda p: 0.215 + 0.028 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 9 + 1) + 0.018 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 21) - p[:, 2])
    cs = Clay("coat", 0.0088, 1700)
    cs.add(coat.shell(0.015).cut(gap).within(ragged), "coat", pull)
    cs.paint(coat.grow(-0.005), "lining")
    lap = gap.grow(0.055).cut(gap.grow(-0.01)).within(slab((0, 0, 0.98), (0, 0, 1), 0.34))
    cs.wrap(lap.within(fn(lambda p: -coat.d(p) - 0.004)), 0.012, "lining", r=0.006)
    col = lathe([(1.10, 0.185), (1.24, 0.205), (1.32, 0.250)], sy=0.92, y=0.005)
    cs.add(col.shell(0.014).cut(half((0, -0.06, 1.2), (0, 1, 0.35))), "coat", "chest", k=0.02)
    for z in (0.62, 0.74, 0.86):
        for q in (-1, 1):
            cs.add(ell(q * (0.155 + 0.0 * z), -0.168 - 0.02 * (z - 0.62), z, 0.018), "brass", spine_pull(J))
    s.pieces.append(cs)

    a = Clay("arms", 0.0085, 1200)
    sleeve(a, J, "coat", (0.092, 0.078, 0.086), to=0.72, inside="shirt", folds=0.006)
    w, e = J["wrist.l"], J["lowerarm.l"]
    cx = e[0] + (w[0] - e[0]) * 0.60
    a.add(cap((cx - 0.05, 0, w[2]), (cx + 0.05, 0, w[2]), 0.098, 0.112).within(slab((cx, 0, 0), (1, 0, 0), 0.105)).sym(), "lining", "lowerarm.*")
    a.add(cap((cx, 0, w[2]), (w[0], 0, w[2]), 0.060, 0.056).sym(), "shirt", "lowerarm.*")
    hand(a, J, "skin", 1.08)
    s.pieces.append(a)

    o = (0, J["head"][1] - 0.012, J["head"][2] + 0.200)
    h = Clay("head", 0.0072, 1900)
    head(h, o, 0.99, jaw=1.10, nose=1.10, brow=1.0, cheek=1.0, white="white", brow_mat="hair", tilt=0.2, lift=0.006, eye_size=1.10, smile=0.8)
    for i in range(5):  # stubble grown to a chin beard
        h.add(tube([((i - 2) * 0.034, o[1] - 0.185, o[2] - 0.175), ((i - 2) * 0.030, o[1] - 0.205, o[2] - 0.225), ((i - 2) * 0.018, o[1] - 0.195, o[2] - 0.275 + 0.012 * abs(i - 2))], [0.026, 0.024, 0.006]), "hair", "head", k=0.012)
    h.add(ell(-0.080, o[1] - 0.193, o[2] + 0.012, 0.060, 0.034, 0.050), "patch", "head", k=0.004)
    h.add(torus(0, 0, 0, 0.216, 0.010, sy=1.0).at(0, o[1] + 0.008, o[2] + 0.050, rx=8, ry=-14), "patch", "head")
    dome = ell(0, o[1] + 0.02, o[2] + 0.055, 0.224, 0.232, 0.205).within(half((0, o[1], o[2] + 0.095), (0, -0.34, -1)))
    h.add(dome.bump(lambda p: np.sin((p[:, 2] + p[:, 1] * 0.8) * 50 + 3 * noise(p, 6, 8)), 0.004), "bandana", "head", k=0.004)
    h.add(torus(0, 0, 0, 0.221, 0.022, sy=1.04).at(0, o[1] + 0.02, o[2] + 0.095, rx=-19), "bandana", "head", k=0.012)
    h.add(ell(0.03, o[1] + 0.250, o[2] + 0.005, 0.042), "bandana", "head", k=0.01)
    for q, l in ((-1, 0.19), (1, 0.25)):
        h.add(tube([(0.03, o[1] + 0.25, o[2]), (0.03 + 0.06 * q, o[1] + 0.32, o[2] - 0.07), (0.03 + 0.085 * q, o[1] + 0.31, o[2] - l)], [0.022, 0.040, 0.014], flat=((0, 1, 0), 1.9)), "bandana", "head")
    for t in (30, 70, 110, 150):
        x, y = 0.175 * math.cos(math.radians(t)), 0.175 * math.sin(math.radians(t))
        h.add(tube([(x, o[1] + 0.03 + y, o[2]), (x * 1.18, o[1] + 0.05 + y * 1.05, o[2] - 0.13), (x * 1.08, o[1] + 0.05 + y, o[2] - 0.25)], [0.050, 0.046, 0.012]), "hair", "head", k=0.02)
    h.add(torus(0, 0, 0, 0.026, 0.008).at(0.226, o[1] + 0.01, o[2] - 0.085, rz=90, rx=90), "brass", "head")
    h.dense = 1.7
    s.pieces.append(h)

    g = Clay("cutlass", 0.0068, 800, frame=("handslot.r", RIGHT), bone="handslot.r")
    blade = plate([(0.0, 0.075), (0.045, 0.075), (0.052, 0.28), (0.030, 0.50), (-0.040, 0.70), (-0.125, 0.80), (-0.100, 0.62), (-0.060, 0.42), (-0.045, 0.24), (-0.040, 0.075)], 0.028, 0.012)
    g.add(blade.at(rz=90), "steel")
    g.add(cap((0, 0, -0.07), (0, 0, 0.07), 0.027), "strap")
    g.add(ell(0, 0, -0.088, 0.038), "brass")
    g.add(box(0, 0, 0.075, 0.060, 0.135, 0.028, 0.010), "brass")
    g.add(tube([(0, -0.060, 0.07), (0, -0.115, 0.03), (0, -0.095, -0.05), (0, -0.02, -0.09)], [0.020, 0.030, 0.022, 0.016], flat=((1, 0, 0), 0.55)), "brass")
    s.pieces.append(g)
    k = Clay("hatchet", 0.0068, 600, frame=("handslot.l", LEFT), bone="handslot.l")  # a boarding axe
    k.add(cap((0, 0, -0.15), (0, 0, 0.36), 0.023, 0.021), "wood")
    k.add(plate([(-0.03, 0.27), (0.05, 0.28), (0.150, 0.205), (0.185, 0.300), (0.160, 0.420), (0.05, 0.355), (-0.03, 0.365), (-0.130, 0.325)], 0.034, 0.012).at(rz=-90), "steel")
    k.add(torus(0, 0, 0.24, 0.026, 0.011), "rope")
    k.add(torus(0, 0, 0.215, 0.026, 0.011), "rope")
    s.pieces.append(k)
    return s


# ------------------------------------------------------------------ Isolde Fenn, the Harpooner

def harpooner(rig):
    rig.reshape({"head": {"by": (0, -0.02, 0)}})
    J = rig.J
    s = Spec("harpooner", 1.62, 1.67)
    s.tex = 768
    s.mats = living("#8f5a3f",
        oil=Mat("#efb42f", lo="#8f4d22", hi="#fff08a", blotch=0.45, edge=0.6, edge_col="#fff6bf"), knit=Mat("#2f5870", lo="#122638", hi="#739fb0", blotch=0.4, grain=(60, 60, 8, 0.2)),
        trouser=Mat("#4b4f58", lo="#1e212d", hi="#868c94"), hair=Mat("#2a2028", lo="#0f0a12", hi="#6b5454", grain=(50, 50, 9, 0.5)),
        rubber=Mat("#2f4a4a", lo="#111f28", hi="#7fa69c", edge=0.6), quiver=Mat("#7b5233", lo="#2e1c1c", hi="#bd8a58", edge=0.7), feather=Mat("#e9e2d0", lo="#8f959a", hi="#ffffff"))
    s.clips = {"idle": "Idle_Combat", "run": "Running_A", "attack": "Throw", "cast": ("Throw", 0.42, 2.0), "fall": "Death_A"}
    s.rates = {"attack": 1.15}
    s.lean = {"head": (-9, 0, 0)}
    b = Clay("body", 0.0088, 2200)
    legs(b, J, "trouser", (0.090, 0.077, 0.073), folds=0.004)
    boots(b, J, "rubber", "boot_dk", s=1.06, top=0.285, cuff="rubber")
    b.add(ell(0, 0, 0.50, 0.185, 0.155, 0.12), "trouser", "hips", k=0.05)
    b.add(lathe([(0.56, 0.165), (0.80, 0.180), (1.02, 0.200), (1.13, 0.165), (1.19, 0.10)], sy=0.80), "knit", spine_pull(J))
    b.add(torus(0, 0, 1.190, 0.098, 0.044, tall=1.3).bump(lambda p: np.sin(np.arctan2(p[:, 1], p[:, 0]) * 26), 0.004), "knit", "chest", k=0.02)
    neck(b, J, 0.066)
    s.pieces.append(b)
    pull = coat_pull(J, 0.62, 0.36, 0.96)
    coat = lathe([(0.29, 0.350), (0.42, 0.318), (0.52, 0.278), (0.61, 0.232), (0.70, 0.205), (0.88, 0.228), (1.04, 0.238), (1.14, 0.195), (1.21, 0.11)], sy=0.86, folds=(6, 0.022), seed=4)
    gap = fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.004 - 0.30 * np.clip(p[:, 2] - 0.92, 0, 1) - 0.25 * np.clip(0.52 - p[:, 2], 0, 1), p[:, 1]) * 0.9, (-0.6, -0.9, 0), (0.6, 0, 2))
    cs = Clay("coat", 0.0085, 1700)
    cs.add(coat.shell(0.015).cut(gap), "oil", pull)
    cs.wrap(slab((0, 0, 0.312), (0, 0, 1), 0.030), 0.006, "oil", r=0.003)
    for z in (0.60, 0.72, 0.84, 0.95):  # toggles
        y = -float(np.interp(z, coat.z, coat.rad)) * 0.86 - 0.012
        cs.add(cap((-0.045, y, z), (0.045, y, z), 0.012), "wood", spine_pull(J))
    cs.wrap(slab((0, 0, 0.655), (0, 0, 1), 0.052), 0.014, "strap", r=0.005)
    cs.add(box(0.0, -0.198, 0.655, 0.075, 0.025, 0.070, 0.010), "brass", "hips")
    # a coil of line on her hip
    for i in range(3):
        cs.add(torus(0, 0, 0, 0.098 - 0.006 * i, 0.021).at(-0.262 - 0.02 * i, 0.0, 0.515, rz=6, ry=80), "rope", "hips")
    col = lathe([(1.10, 0.180), (1.20, 0.190), (1.25, 0.225)], sy=0.92)
    cs.add(col.shell(0.014).cut(half((0, -0.09, 1.2), (0, 1, 0.3))), "oil", "chest", k=0.02)
    # three harpoons in a case on her back
    cs.add(lathe([(-0.26, 0.055), (-0.24, 0.075), (0.18, 0.088), (0.20, 0.094)], r=0.01).at(0.02, 0.255, 0.92, ry=24), "quiver", "chest")
    cs.add(torus(0, 0, 0.17, 0.088, 0.014).at(0.02, 0.255, 0.92, ry=24), "brass", "chest")
    for i, (dx, l) in enumerate(((-0.035, 0.52), (0.03, 0.60), (0.0, 0.46))):
        cs.add(cap((dx, 0.02 * (i - 1), 0.1), (dx * 1.6, 0.025 * (i - 1), l - 0.10), 0.013).at(0.02, 0.255, 0.92, ry=24), "wood", "chest")
        cs.add(plate([(0, 0.10), (0.038, -0.02), (0.012, -0.005), (0.012, -0.05), (-0.012, -0.05), (-0.012, -0.005), (-0.038, -0.02)], 0.022, 0.006).at(dx * 1.6, 0.025 * (i - 1), l - 0.06).at(0.02, 0.255, 0.92, ry=24), "steel", "chest")
    cs.add(tube([(0.17, -0.06, 1.13), (0.04, -0.215, 0.93), (-0.10, -0.205, 0.75), (-0.19, -0.05, 0.66)], 0.018, flat=((0, 1, 0), 1.7)), "strap", spine_pull(J))
    s.pieces.append(cs)

    a = Clay("arms", 0.0085, 1100)
    sleeve(a, J, "oil", (0.092, 0.080, 0.090), to=0.80, inside="knit", folds=0.007)
    w = J["wrist.l"]
    a.wrap(slab((w[0] - 0.075, 0, 0), (1, 0, 0), 0.030).sym(), 0.007, "oil", r=0.003)
    a.add(cap((w[0] - 0.09, 0, w[2]), (w[0], 0, w[2]), 0.056, 0.054).sym(), "knit", "lowerarm.*")
    hand(a, J, "skin", 1.04)
    s.pieces.append(a)

    o = (0, J["head"][1] - 0.012, J["head"][2] + 0.200)
    h = Clay("head", 0.0072, 2000)
    head(h, o, 0.97, jaw=0.94, nose=0.86, brow=0.68, cheek=1.08, eye_size=1.22, white="white", brow_mat="hair", tilt=-0.3, lift=0.018, smile=0.6)
    h.add(ell(0, o[1] + 0.035, o[2] + 0.030, 0.212, 0.212, 0.205).cut(ell(0, o[1] - 0.215, o[2] - 0.065, 0.162, 0.170, 0.180)), "hair", "head", k=0.008)
    # one thick plait over the shoulder
    pl = [(0.10, o[1] + 0.19, o[2] - 0.10), (0.17, o[1] + 0.15, o[2] - 0.22), (0.20, o[1] + 0.02, o[2] - 0.32), (0.175, o[1] - 0.14, o[2] - 0.42), (0.155, o[1] - 0.19, o[2] - 0.56)]
    h.add(tube(pl, [0.052, 0.050, 0.046, 0.040, 0.030], smooth=5).bump(lambda p: np.abs(np.sin((p[:, 2] - p[:, 1] * 0.5) * 55)) * 2 - 1, 0.009), "hair", "chest", k=0.0)
    h.add(torus(0, 0, 0, 0.032, 0.013).at(0.155, o[1] - 0.19, o[2] - 0.555), "oil", "chest")
    h.add(ell(0.155, o[1] - 0.195, o[2] - 0.60, 0.032, 0.028, 0.045), "hair", "chest", k=0.01)
    # the sou'wester: short in front, long behind
    z = o[2] + 0.100

    def brim(p):
        x, y = p[:, 0], p[:, 1]
        t = np.arctan2(y, x)
        back = np.clip(np.sin(t), 0, 1)
        front = np.clip(-np.sin(t), 0, 1)
        r = np.hypot(x, y)
        R = 0.325 + 0.135 * back ** 1.5 - 0.035 * front
        drop = -np.clip(r - 0.21, 0, 1) * (0.42 + 0.62 * back - 0.50 * front)
        return np.maximum(np.abs(p[:, 2] - drop) * 0.82 - 0.015, r - R)
    h.add(fn(brim, (-0.36, -0.36, -0.32), (0.36, 0.50, 0.06)).at(0, o[1] + 0.015, z, rx=-6), "oil", "head")
    h.add(lathe([(-0.02, 0.228), (0.06, 0.224), (0.14, 0.180), (0.19, 0.10), (0.205, 0.02)]).at(0, o[1] + 0.015, z, rx=-6), "oil", "head", k=0.03)
    for i in range(6):
        t = math.pi / 3 * i
        h.add(tube([(0.226 * math.cos(t), 0.226 * math.sin(t), 0.05), (0.180 * math.cos(t), 0.180 * math.sin(t), 0.145), (0.09 * math.cos(t), 0.09 * math.sin(t), 0.197), (0, 0, 0.21)], 0.0085).at(0, o[1] + 0.015, z, rx=-6), "oil", "head", k=0.010)
    h.add(torus(0, 0, 0.012, 0.232, 0.013).at(0, o[1] + 0.015, z, rx=-6), "strap", "head")
    h.dense = 1.7
    s.pieces.append(h)

    g = Clay("harpoon", 0.0070, 900, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(cap((0, 0, -0.62), (0, 0, 0.60), 0.021, 0.021), "wood")
    g.add(lathe([(0.52, 0.024), (0.58, 0.034), (0.70, 0.018)]), "steel")
    g.add(cap((0, 0, 0.66), (0, 0, 0.86), 0.015), "steel")
    g.add(plate([(0, 1.06), (0.030, 0.96), (0.085, 0.83), (0.075, 0.80), (0.020, 0.88), (0.014, 0.80), (-0.014, 0.80), (-0.020, 0.88), (-0.075, 0.80), (-0.085, 0.83), (-0.030, 0.96)], 0.030, 0.010), "steel")
    rope_ring(g, 0, 0, 0.44, 0.026, 0.013, "rope", "handslot.r", turns=4)
    rope_ring(g, 0, 0, -0.52, 0.026, 0.013, "rope", "handslot.r", turns=3)
    s.pieces.append(g)
    return s


# ------------------------------------------------------------------ Tobias Wick, the Chandler

def candle(c, x, y, z, h, r, bone, wax="wax", flame="flame", drips=3, seed=0):
    """A lit candle standing at (x, y, z)."""
    c.add(lathe([(z - 0.01, r * 1.25), (z + h * 0.25, r * 1.02), (z + h, r)], x=x, y=y, r=r * 0.25), wax, bone, k=0.004)
    rng = np.random.default_rng(seed)
    for i in range(drips):
        t = 2 * math.pi * (i + rng.uniform(0, 0.6)) / drips
        l = h * rng.uniform(0.3, 0.8)
        c.add(cap((x + r * math.cos(t), y + r * math.sin(t), z + h - r * 0.4), (x + r * 1.12 * math.cos(t), y + r * 1.12 * math.sin(t), z + h - l), r * 0.26, r * 0.36), wax, bone, k=r * 0.3)
    f = r * 0.95
    c.add(tube([(x, y, z + h + f * 0.2), (x, y, z + h + f * 1.1), (x, y, z + h + f * 2.9)], [f * 0.45, f * 0.85, f * 0.10]), flame, bone)


def chandler(rig):
    rig.reshape({"upperarm.*": {"by": (0.02, 0, 0)}, "head": {"by": (0, -0.02, 0)}})
    J = rig.J
    s = Spec("chandler", 1.60, 1.67)
    s.tex = 768
    s.mats = living("#e2ab86",
        coat=Mat("#8a4a28", lo="#38191c", hi="#d99357", blotch=0.6, edge=0.4), vest=Mat("#b5762f", lo="#57301f", hi="#f0b95f", edge=0.4, fn=quilt),
        shirt=Mat("#ece1c6", lo="#8d8a88", hi="#fffdf0", edge=0.3), trouser=Mat("#4a3b36", lo="#1d1619", hi="#8a7264"),
        hat=Mat("#6b3a22", lo="#2a1417", hi="#b97643", blotch=0.6, edge=0.7, edge_col="#e0a064"), wax=Mat("#f3e6c0", lo="#c08a52", hi="#fffdf0", blotch=0.3, edge=0.4),
        hair=Mat("#8a4f2b", lo="#3a1c18", hi="#d9935a", grain=(50, 50, 9, 0.5)), apron=Mat("#d8c79e", lo="#7d6a52", hi="#fff6d6", blotch=0.6, edge=0.5, alt="#a5743f", alt_amt=0.14))
    s.clips = {"idle": "Idle", "attack": "Spellcast_Shoot", "cast": "Spellcast_Raise", "fall": "Death_B"}
    s.lean = {"head": (-7, 0, 0), "chest": (-2, 0, 0)}
    b = Clay("body", 0.0088, 2600)
    legs(b, J, "trouser", (0.112, 0.082, 0.074))
    boots(b, J, s=1.0, top=0.215, cuff="strap")
    b.add(ell(0, 0, 0.50, 0.200, 0.170, 0.12), "trouser", "hips", k=0.05)
    b.add(lathe([(0.48, 0.205), (0.60, 0.240), (0.74, 0.250), (0.92, 0.232), (1.06, 0.215), (1.14, 0.170), (1.20, 0.09)], sy=0.90, y=-0.01), "vest", spine_pull(J), k=0.02)
    ap = lathe([(0.24, 0.310), (0.40, 0.295), (0.60, 0.268), (0.74, 0.270)], sy=0.90, y=-0.01, folds=(5, 0.016), seed=2)
    b.add(ap.shell(0.013).within(fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.205, p[:, 1] + 0.05))), "apron", coat_pull(J, 0.58, 0.2, 0.75))
    b.wrap(slab((0, 0, 0.700), (0, 0, 1), 0.050), 0.018, "strap", r=0.006)
    for i, x in enumerate((-0.155, -0.105, -0.055, 0.075, 0.130)):  # candles by the bunch at his belt
        y = -math.sqrt(max(0.262 ** 2 - x * x, 0)) * 0.90 - 0.028
        b.add(cap((x, y, 0.69), (x * 1.02, y - 0.012, 0.55 - 0.02 * (i % 2)), 0.021), "wax", "hips")
    neck(b, J, 0.070)
    s.pieces.append(b)
    pull = coat_pull(J, 0.62, 0.22, 0.72)
    coat = lathe([(0.23, 0.365), (0.40, 0.330), (0.58, 0.285), (0.76, 0.282), (0.94, 0.265), (1.06, 0.250), (1.15, 0.200), (1.22, 0.11)], sy=0.88, folds=(7, 0.026), seed=5)
    gap = fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.135 - 0.18 * np.clip(0.80 - p[:, 2], 0, 1), p[:, 1] + 0.01) * 0.9, (-0.6, -0.9, 0), (0.6, 0, 2))
    cs = Clay("coat", 0.0088, 1600)
    cs.add(coat.shell(0.015).cut(gap), "coat", pull)
    cs.wrap(gap.grow(0.030).within(fn(lambda p: -coat.d(p) - 0.004)), 0.009, "vest", r=0.004)
    col = lathe([(1.10, 0.180), (1.20, 0.205), (1.23, 0.250)], sy=0.92)
    cs.add(col.shell(0.014).cut(half((0, -0.07, 1.2), (0, 1, 0.3))), "vest", "chest", k=0.02)
    # a box of tapers on his back
    cs.add(box(0, 0.300, 0.88, 0.30, 0.150, 0.30, 0.020), "hat", "chest")
    for i in range(5):
        cs.add(cap((-0.10 + 0.05 * i, 0.30 + 0.02 * (i % 2), 0.98), (-0.105 + 0.052 * i, 0.30 + 0.02 * (i % 2), 1.10 + 0.03 * ((i * 2) % 3)), 0.020), "wax", "chest")
    for z in (0.80, 0.96):
        cs.wrap(slab((0, 0, z), (0, 0, 1), 0.026).within(half((0, 0.232, 0), (0, -1, 0))), 0.008, "brass", r=0.003)
    s.pieces.append(cs)

    a = Clay("arms", 0.0085, 1100)
    sleeve(a, J, "coat", (0.096, 0.082, 0.096), to=0.74, inside="shirt", folds=0.006)
    w = J["wrist.l"]
    a.wrap(slab((w[0] - 0.090, 0, 0), (1, 0, 0), 0.050).sym(), 0.010, "vest", r=0.004)
    a.add(cap((w[0] - 0.11, 0, w[2]), (w[0], 0, w[2]), 0.062, 0.056).sym(), "shirt", "lowerarm.*")
    hand(a, J, "skin", 1.04)
    s.pieces.append(a)

    o = (0, J["head"][1] - 0.012, J["head"][2] + 0.200)
    h = Clay("head", 0.0072, 2600)
    h.glow_reach = 0.075
    head(h, o, 0.99, jaw=1.05, nose=1.30, brow=0.90, cheek=1.35, eye_size=1.12, white="white", brow_mat="hair", tilt=-0.6, lift=0.016, mouth=None)
    for m in (-1, 1):  # a waxed moustache, turned up at the ends
        h.add(tube([(0.008 * m, o[1] - 0.240, o[2] - 0.092), (0.080 * m, o[1] - 0.222, o[2] - 0.112), (0.155 * m, o[1] - 0.185, o[2] - 0.080), (0.180 * m, o[1] - 0.185, o[2] - 0.020), (0.155 * m, o[1] - 0.195, o[2] - 0.005)],
                   [0.028, 0.032, 0.022, 0.013, 0.006]), "hair", "head", k=0.008)
        h.add(ell(0.195 * m, o[1] + 0.02, o[2] - 0.02, 0.040, 0.075, 0.110), "hair", "head", k=0.02)
    h.add(ell(0, o[1] - 0.195, o[2] - 0.205, 0.034, 0.030, 0.050), "hair", "head", k=0.02)
    h.add(ell(0, o[1] + 0.085, o[2] + 0.0, 0.195, 0.150, 0.175), "hair", "head", k=0.02)
    # his hat: a wide leather brim, wax run over it, five candles burning on the crown
    z = o[2] + 0.120
    y = o[1] + 0.015
    M = dict(rx=-6)
    h.add(brim_disc(0.390, 0.018, 0.030).at(0, y, z, **M), "hat", "head")
    h.add(lathe([(0.0, 0.232), (0.07, 0.226), (0.14, 0.205), (0.155, 0.17)], r=0.012).at(0, y, z, **M), "hat", "head", k=0.02)
    h.add(lathe([(0.018, 0.240), (0.052, 0.236)], smooth=False, r=0.006).at(0, y, z, **M), "vest", "head")
    pool = lathe([(0.128, 0.200), (0.150, 0.195), (0.170, 0.10)])
    h.add(pool.at(0, y, z, **M), "wax", "head", k=0.02)
    for i in range(9):  # runs of wax down the crown
        t = 2 * math.pi * i / 9 + 0.3
        l = 0.05 + 0.06 * ((i * 5) % 4) / 3
        h.add(cap((0.198 * math.cos(t), 0.198 * math.sin(t), 0.145), (0.232 * math.cos(t), 0.232 * math.sin(t), 0.145 - l), 0.019, 0.023).at(0, y, z, **M), "wax", "head", k=0.012)
    for i, (cx, cy, hh, r) in enumerate(((0, 0.0, 0.200, 0.050), (0.115, -0.045, 0.115, 0.038), (-0.110, -0.060, 0.145, 0.040), (0.050, 0.110, 0.130, 0.038), (-0.075, 0.100, 0.090, 0.036))):
        candle(h, cx, y + cy, z + 0.145 + cy * 0.10, hh, r, "head", seed=i)
    candle(h, 0.290, y - 0.07, z + 0.005, 0.070, 0.032, "head", seed=8)
    candle(h, -0.275, y + 0.12, z + 0.020, 0.090, 0.034, "head", seed=9)
    h.dense = 1.7
    s.pieces.append(h)

    # his staff: a great candle in an iron cage
    g = Clay("staff", 0.0072, 1400, frame=("handslot.r", STAFF), bone="handslot.r")
    g.glow_reach = 0.11
    g.add(cap((0, 0, -0.58), (0, 0, 0.56), 0.025, 0.023), "wood")
    g.add(lathe([(-0.62, 0.014), (-0.58, 0.034), (-0.52, 0.028)]), "iron")
    for zz in (-0.16, 0.16):
        g.add(lathe([(zz - 0.02, 0.028), (zz, 0.036), (zz + 0.02, 0.028)]), "brass")
    g.add(lathe([(0.52, 0.028), (0.57, 0.050), (0.60, 0.115), (0.620, 0.128), (0.635, 0.122)], r=0.005), "brass")
    candle(g, 0, 0, 0.62, 0.22, 0.072, "handslot.r", drips=6, seed=3)
    for i in range(4):
        t = math.pi / 2 * i + 0.78
        c_, q_ = math.cos(t), math.sin(t)
        g.add(tube([(0.115 * c_, 0.115 * q_, 0.62), (0.150 * c_, 0.150 * q_, 0.76), (0.125 * c_, 0.125 * q_, 0.94), (0.0, 0.0, 1.10)], [0.012, 0.012, 0.012, 0.014]), "iron")
    g.add(ell(0, 0, 1.115, 0.030), "brass")
    s.pieces.append(g)
    return s


def quilt(p, n, c):
    """Stitched in diamonds."""
    a = np.arctan2(p[:, 1], p[:, 0]) * 0.25
    u, v = (a + p[:, 2]) / 0.062, (a - p[:, 2]) / 0.062
    k = np.minimum(np.abs((u % 1) - 0.5), np.abs((v % 1) - 0.5))
    return c * (0.72 + 0.28 * smoothstep(0.0, 0.07, k))[:, None]


CAST = {"warden": warden, "lamplighter": lamplighter, "kelpwife": kelpwife, "wrecker": wrecker, "harpooner": harpooner, "chandler": chandler}
