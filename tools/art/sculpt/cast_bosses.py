# cast_bosses.py: Tollhaven's four bosses.
import math

import numpy as np

from body import *  # noqa: F401,F403
from build import LEFT, RIGHT, STAFF, Spec, _wave  # noqa: F401
from paint import Mat, _mix, rgb
from sdf import Clay, V, box, cap, ell, euler, fn, half, lathe, noise, plate, slab, smoothstep, torus, tube


def drowned_skin(base="#86a894", **k):
    return Mat(base, lo="#35565a", hi="#c3d9c0", alt="#5f8f86", alt_amt=0.16, alt_freq=7, blotch=0.6, edge=0.35, **k)


def netted(cord, size, line=0.17, wrapr=0.3, about=(0, 0), amt=1.0):
    """A pattern for Mat.fn: a net laid over the cloth, with its shadow."""
    cord = rgb(cord)

    def f(p, n, c):
        k = net_lines(p, size, line, about, wrapr)
        sh = net_lines(p + V(0, 0, 0.014), size, line * 1.3, about, wrapr)
        c = c * (1 - 0.45 * sh)[:, None]
        tone = 0.75 + 0.35 * noise(p, 30, 4)[:, None] + 0.2 * n[:, 2:3]
        return _mix(c, cord * tone, k * amt)
    return f


def lattice(u, v, size, r):
    """Distance to the cords of a net lying in a sheet with coordinates u and v."""
    a = np.abs(((u + v) / size) % 1.0 - 0.5) * size * 0.707
    b = np.abs(((u - v) / size) % 1.0 - 0.5) * size * 0.707
    return np.minimum(a, b) - r


def legs_longer(dz):
    """Moves for Rig.reshape that lift the body dz by lengthening the legs."""
    k = (0.374 + dz) / 0.374
    return {"hips": {"by": (0, 0, dz)}, "lowerleg.*": (1, 1, k), "foot.*": (1, 1, k)}


IRON = dict(base="#5c666b", lo="#22303a", hi="#a9b8b8", alt="#9a5733", alt_amt=0.3, edge=0.8, blotch=0.5)
BRASS = dict(base="#b98a3c", lo="#4f3a2a", hi="#f3cf78", alt="#4e9a87", alt_amt=0.22, alt_freq=10, edge=0.9, edge_col="#ffeab0", blotch=0.5)
ROPE = dict(base="#c2a36b", lo="#5f4a35", hi="#f0dba6", blotch=0.4, edge=0.4)
WOOD = dict(base="#8a6a4a", lo="#3a2a26", hi="#c9a878", grain=(30, 30, 5, 0.5), edge=0.6)
BARN = dict(base="#d9d2bd", lo="#7c8078", hi="#fffbe8", edge=0.5)
EYE = dict(base="#dffff6", glow="#5fe3d0")


def chain(c, a, b, n, r, mat, bone, sag=0.0):
    """Links from a to b."""
    a, b = V(*a), V(*b)
    for i in range(n):
        t = (i + 0.5) / n
        p = a + (b - a) * t - V(0, 0, sag * 4 * t * (1 - t))
        way = (b - a) + V(0, 0, -sag * 4 * (1 - 2 * t))
        from sdf import Placed
        ln = np.linalg.norm(b - a) / n
        link = torus(0, 0, 0, r * 2.0, r, sx=1.0, sy=1.0).at(rx=90, rz=90 * (i % 2))
        link = fn(lambda q, L=link, s=r * 2.9 / max(ln, 1e-4): L.d(q * V(1, 1, min(s, 1))), (-r * 4, -r * 4, -ln), (r * 4, r * 4, ln))
        c.add(Placed(link, aim(way), p.astype(np.float32), 1.0), mat, bone)


# ------------------------------------------------------------------ Mother Hask, the Netwife

def hask(rig):
    rig.reshape({"upperarm.*": {"by": (0.075, 0, 0.03)}, "lowerarm.*": (1.12, 1, 1), "wrist.*": (1.12, 1, 1),
                 "head": {"by": (0, -0.075, -0.015)}})
    J = rig.J
    s = Spec("hask", 3.4, 1.70)
    s.tex = 768
    s.mats = {
        "skin": drowned_skin("#8fb39a"), "skin_dk": drowned_skin("#5d8478"),
        "eye": Mat("#dffff6", glow="#5fe3d0"), "mouth": Mat("#1d2b30"),
        "dress": Mat("#2f4650", lo="#111f2b", hi="#5d7d80", blotch=0.6, damp=0.28, edge=0.25, fn=netted("#b59a66", 0.135, 0.15, 0.44)),
        "bodice": Mat("#4b3a48", lo="#1f1a2a", hi="#7d6470", blotch=0.6, edge=0.4),
        "scarf": Mat("#a93f38", lo="#4d1c2b", hi="#e07a55", blotch=0.55, edge=0.3),
        "shawl": Mat("#6d7f78", lo="#26393f", hi="#b3bfa8", blotch=0.6, edge=0.4, alt="#4c6b55", alt_amt=0.2,
                     fn=netted("#d2b67e", 0.10, 0.17, 0.30)),
        "hair": Mat("#3e6b52", lo="#12302f", hi="#7fae72", blotch=0.4, grain=(40, 40, 6, 0.4), edge=0.3),
        "rope": Mat("#c2a36b", lo="#5f4a35", hi="#f0dba6", blotch=0.4, edge=0.4),
        "wood": Mat("#8a6a4a", lo="#3a2a26", hi="#c9a878", grain=(30, 30, 5, 0.5), edge=0.6),
        "iron": Mat("#5c666b", lo="#22303a", hi="#a9b8b8", alt="#9a5733", alt_amt=0.3, edge=0.8, blotch=0.5),
        "float": Mat("#d8792f", lo="#7a3320", hi="#ffc06a", blotch=0.4, edge=0.6, edge_col="#ffe2ae"),
        "lead": Mat("#4b5560", lo="#1d2833", hi="#8b99a0", edge=0.7),
        "barnacle": Mat("#d9d2bd", lo="#7c8078", hi="#fffbe8", edge=0.5), "barnacle_dk": Mat("#39423f"),
        "tooth": Mat("#e4dcc0"),
    }
    s.lean = {"spine": (9, 0, 0), "chest": (10, 0, 0), "head": (-14, 0, 0)}
    s.lean_in = {"run": {"spine": (-12, 0, 0), "chest": (-8, 0, 0), "head": (0, 0, 0)}}  # the clip stoops far enough by itself
    s.clips = {"idle": "Idle_B", "run": "Walking_D_Skeletons", "attack": "2H_Melee_Attack_Slice", "cast": "Spellcast_Raise", "fall": "Death_B"}

    # the body: a great bell of a skirt, a laced bodice, heavy shoulders
    b = Clay("body", 0.0095, 3300)
    b.add(lathe([(0.02, 0.60), (0.10, 0.57), (0.30, 0.475), (0.50, 0.375), (0.66, 0.30), (0.74, 0.27)], sy=0.90, folds=(9, 0.040), r=0.02, seed=2),
          "dress", skirt(J, 0.66, 0.05, 0.6))
    b.sub(lathe([(-0.10, 0.56), (0.05, 0.52), (0.16, 0.44), (0.24, 0.10)], sy=0.90), "bodice")
    b.add(lathe([(0.58, 0.275), (0.70, 0.265), (0.85, 0.315), (1.00, 0.35), (1.12, 0.30), (1.20, 0.18), (1.24, 0.10)], sy=0.82),
          "bodice", spine_pull(J), k=0.03)
    b.add(ell(0.115, -0.185, 0.93, 0.150, 0.130, 0.135).sym(), "bodice", "chest", k=0.06)
    b.add(ell(0, 0.13, 1.09, 0.27, 0.17, 0.17), "bodice", "chest", k=0.10)
    for z in (0.66, 0.74, 0.82):  # lacing
        b.add(tube([(-0.055, -0.262 - (z - .66) * .3, z), (0.055, -0.262 - (z - .66) * .3, z + 0.055)], 0.011), "rope", "spine")
        b.add(tube([(0.055, -0.266 - (z - .66) * .3, z), (-0.055, -0.266 - (z - .66) * .3, z + 0.055)], 0.011), "rope", "spine")
    sleeve(b, J, "bodice", (0.150, 0.130, 0.125), to=0.25, inside="skin_dk", trim="rope", folds=0.008)
    arms(b, J, "skin", (0.110, 0.088, 0.085), k=0.0)
    rope_ring(b, 0, 0, 0.645, 0.315, 0.034, "rope", "hips", sy=0.86, turns=2)
    # floats and leads on the belt
    for i, a in enumerate((-62, -20, 22, 200, 160, 118)):
        x, y = 0.40 * math.cos(math.radians(a)), 0.35 * math.sin(math.radians(a))
        b.add(tube([(x * .86, y * .86, 0.63), (x, y, 0.56)], 0.012), "rope", "hips")
        b.add(ell(x * 1.03, y * 1.03, 0.50, 0.052, 0.052, 0.064), "float", "hips")
        b.sub(torus(x * 1.03, y * 1.03, 0.50, 0.056, 0.008), None)
    # the hem, weighted with leads
    for i in range(13):
        a = 2 * math.pi * i / 13 + 0.2
        b.add(ell(0.605 * math.cos(a), 0.545 * math.sin(a), 0.05, 0.036, 0.036, 0.042), "lead", skirt(J, 0.66, 0.05, 0.6))
    neck(b, J, 0.10, y=-0.06)
    barnacles(b, [(0.42, 0.22, 0.30), (-0.45, 0.12, 0.22), (0.30, -0.40, 0.18)], skirt(J, 0.66, 0.05, 0.6), size=0.038, seed=3)
    s.pieces.append(b)

    # a shawl of net over the shoulders, coming to a point behind
    sh = Clay("shawl", 0.0085, 1100)

    def hem(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        low = 0.985 - 0.20 * np.clip(np.sin(a), 0, 1) ** 2 + 0.02 * np.sin(a * 11)
        return low - p[:, 2]
    cape = lathe([(0.70, 0.60), (0.85, 0.52), (1.00, 0.455), (1.12, 0.38), (1.20, 0.27), (1.26, 0.17)], sy=0.70, folds=(8, 0.022), seed=1).at(0, 0.005, 0)
    sh.add(cape.shell(0.013).within(fn(hem)), "shawl", "chest")
    sh.wrap(fn(lambda p: np.abs(hem(p) + 0.018) - 0.018), 0.010, "rope", r=0.006)
    s.pieces.append(sh)

    # the head, in a knotted red scarf, with hair of kelp
    o = (0, J["head"][1] - 0.02, 1.455)
    h = Clay("head", 0.0075, 2000)
    head(h, o, 1.02, jaw=1.18, nose=1.45, brow=1.3, cheek=1.15, eye_size=1.05, brow_mat="hair", tilt=-0.7)
    for x, z in ((-0.035, -0.112), (0.03, -0.110)):
        h.add(box(x, o[1] - 0.198, o[2] + z, 0.026, 0.02, 0.036, 0.006), "tooth", "head")
    h.add(ell(0.075, o[1] - 0.185, o[2] - 0.165, 0.020), "skin_dk", "head", k=0.01)
    scarf = ell(0, o[1] + 0.03, o[2] + 0.055, 0.243, 0.245, 0.215).within(half((0, o[1] - 0.12, o[2] + 0.085), (0, -0.62, -0.5)))
    h.add(scarf.bump(lambda p: np.sin((p[:, 2] * 0.8 - p[:, 1]) * 60 + 3 * noise(p, 6, 8)), 0.005), "scarf", "head")
    h.add(torus(0, 0, 0, 0.222, 0.026, sy=1.05).at(0, o[1] + 0.015, o[2] + 0.075, rx=-38), "scarf", "head", k=0.02)
    # its knot on the crown, two ears of cloth
    h.add(ell(0, o[1] - 0.10, o[2] + 0.265, 0.050, 0.045, 0.045), "scarf", "head", k=0.02)
    for sx in (-1, 1):
        h.add(tube([(0.03 * sx, o[1] - 0.10, o[2] + 0.27), (0.11 * sx, o[1] - 0.12, o[2] + 0.34), (0.17 * sx, o[1] - 0.10, o[2] + 0.31)],
                   [0.028, 0.044, 0.016], flat=((0, 1, 0), 1.7)), "scarf", "head", k=0.015)
    # kelp hair falling from under the scarf
    rng = np.random.default_rng(5)
    for i in range(11):
        a = math.radians(-20 + i * 22)
        x, y = 0.205 * math.cos(a), o[1] + 0.03 + 0.205 * math.sin(a)
        ln = rng.uniform(0.20, 0.34)
        h.add(tube([(x, y, o[2] + 0.02), (x * 1.22, y + 0.045 * math.sin(a), o[2] - 0.08), (x * 1.18 + rng.uniform(-.03, .03), y + 0.06 * math.sin(a), o[2] - ln)],
                   [0.046, 0.040, 0.010]), "hair", "head", k=0.02)
    barnacles(h, [(0.17, o[1] - 0.10, o[2] - 0.03)], "head", size=0.022, seed=1)
    s.pieces.append(h)

    # her hands: huge
    hd = Clay("hands", 0.0075, 1300)
    hand(hd, J, "skin", 1.42)
    s.pieces.append(hd)

    # on her back, the frame of a great lave net: two bent poles with the net hung between them
    fr = Clay("frame", 0.0085, 2100, solo=True)
    top = [(0.80, 0.30, 1.98), (0.62, 0.30, 1.72), (0.36, 0.29, 1.36), (0.10, 0.27, 0.98), (0.02, 0.26, 0.74)]
    for m in (1, -1):
        fr.add(tube([(x * m, y + (0.03 if m > 0 else 0), z) for x, y, z in top], [0.026, 0.034, 0.040, 0.042, 0.036]).rough(0.004, 14), "wood", "chest")
        fr.add(ell(0.80 * m, 0.30, 1.99, 0.045), "iron", "chest")
    line = [(-0.80, 0.30, 1.97), (-0.42, 0.33, 1.80), (0.0, 0.345, 1.74), (0.42, 0.33, 1.80), (0.80, 0.30, 1.97)]
    fr.add(tube(line, 0.018), "rope", "chest")
    for x, z in ((-0.60, 1.875), (-0.30, 1.765), (0.0, 1.735), (0.30, 1.765), (0.60, 1.875)):
        fr.add(ell(x, 0.335, z + 0.01, 0.066, 0.058, 0.058), "float", "chest")

    def web(p):
        x, z = p[:, 0], p[:, 2]
        ax = np.abs(x)
        up = np.interp(ax, [0, 0.3, 0.6, 0.8], [1.735, 1.765, 1.875, 1.97])
        side = np.interp(z, [0.74, 0.98, 1.36, 1.72, 1.98], [0.02, 0.10, 0.36, 0.62, 0.80])
        y = 0.30 + 0.10 * np.sin(np.clip((up - z) / 0.9, 0, 1) * math.pi) * np.clip(1 - (ax / np.maximum(side, .05)) ** 2, 0, 1)
        sheet = np.abs(p[:, 1] - y) - 0.013
        edge = np.maximum(z - up, (ax - side) * 0.8)
        return np.maximum(np.maximum(sheet, edge), lattice(x, z, 0.155, 0.0135))
    fr.add(fn(web, (-0.82, 0.24, 0.72), (0.82, 0.46, 2.0)), "rope", "chest")
    rope_ring(fr, 0, 0.27, 0.92, 0.075, 0.018, "rope", "chest", turns=3)
    weed(fr, [(0.45, 0.36, 1.80), (0.47, 0.39, 1.62), (0.43, 0.40, 1.42), (0.46, 0.38, 1.28)], "chest", "hair", 0.030)
    weed(fr, [(-0.22, 0.38, 1.74), (-0.25, 0.42, 1.55), (-0.20, 0.42, 1.38)], "chest", "hair", 0.026)
    s.pieces.append(fr)

    # right hand: a hauling hook on a long shaft
    g = Clay("hook", 0.007, 1000, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(cap((0, 0, -0.42), (0, 0, 0.78), 0.034, 0.030).rough(0.004, 14), "wood")
    g.add(ell(0, 0, -0.44, 0.05), "iron")
    g.add(lathe([(0.66, 0.052), (0.72, 0.056), (0.90, 0.044)]), "iron")
    g.add(tube([(0, 0, 0.86), (0, -0.01, 1.02), (0, -0.10, 1.16), (0, -0.25, 1.16), (0, -0.33, 1.02), (0, -0.27, 0.90)],
               [0.040, 0.044, 0.046, 0.042, 0.032, 0.006], smooth=5), "iron", k=0.02)
    g.add(cap((0, 0, 1.03), (0, 0.10, 1.12), 0.030, 0.006), "iron", k=0.03)
    rope_ring(g, 0, 0, 0.60, 0.036, 0.016, "rope", "handslot.r", turns=3)
    s.pieces.append(g)

    # left hand: a cast net gathered up, its leads swinging
    s.extra.append(dict(name="netbag", parent="hand.l", head=(J["handslot.l"][0], 0, 1.03), tail=(J["handslot.l"][0], 0, 0.55),
                        stiff=5.0, damp=3.0, weight=14.0, limit=100))
    n = Clay("castnet", 0.0085, 1100, solo=True)
    gx = J["handslot.l"][0]
    n.add(lathe([(0.50, 0.17), (0.56, 0.20), (0.70, 0.16), (0.86, 0.085), (0.98, 0.045), (1.08, 0.055), (1.16, 0.10)], x=gx, folds=(6, 0.022), seed=4, r=0.01), "shawl", "netbag")
    for i in range(7):
        a = 2 * math.pi * i / 7
        n.add(ell(gx + 0.185 * math.cos(a), 0.185 * math.sin(a), 0.50 + 0.02 * math.sin(i * 2.3), 0.036, 0.036, 0.044), "lead" if i % 3 else "float", "netbag")
    s.pieces.append(n)
    return s



# ------------------------------------------------------------------ Exciseman Corrow

def tricorn(ri, z0, H, t, y=0.0, flare=0.35):
    """The upturned brim of a three-cornered hat, a corner to the front."""
    ns = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (90, -30, 210)]

    def T(p):
        k = 17.0
        e = sum(np.exp(k * (p[:, 0] * nx + (p[:, 1] - y) * ny)) for nx, ny in ns)
        return np.log(e) / k - ri

    def d(p):
        q = T(p)
        w = np.maximum(p[:, 2] - z0, 0)
        # the sides stand up, highest in the middle of each and falling to the corners
        r = np.hypot(p[:, 0], p[:, 1] - y)
        top = z0 + H * (1.18 - 0.42 * np.clip((r - ri) / ri, 0, 1))
        wall = np.maximum(np.abs(q - flare * w) * 0.92 - t, np.maximum(p[:, 2] - top, z0 - t - p[:, 2]))
        base = np.maximum(np.abs(p[:, 2] - z0) - t, q)
        return np.minimum(wall, base).astype(np.float32)
    m = ri * 2 + H * flare * 2 + 0.03
    return fn(d, (-m, y - m, z0 - t), (m, y + m, z0 + H * 1.25)), T


def corrow(rig):
    rig.reshape({**legs_longer(0.17), "upperleg.*": {"by": (-0.045, 0, 0)}, "upperarm.*": {"by": (0.045, 0, 0.02)}, "lowerarm.*": (1.15, 1, 1), "wrist.*": (1.15, 1, 1),
                 "chest": (1, 1, 1.08), "head": {"by": (0, -0.035, 0.03)}})
    J = rig.J
    s = Spec("corrow", 3.45, 1.90)
    s.tex = 768
    braid = rgb("#e9bf62")

    def coat_fn(p, n, c):
        # a chalk stripe of wear, and brass braid down the open edges
        a = np.arctan2(p[:, 1], p[:, 0])
        return c * (1 + 0.10 * np.sin(a * 60))[:, None]
    s.mats = {
        "skin": drowned_skin("#a9bba6"), "skin_dk": drowned_skin("#6f8a86"), "eye": Mat(**EYE), "mouth": Mat("#1d2b30"),
        "coat": Mat("#3b3f6e", lo="#161a3a", hi="#7480ab", blotch=0.6, edge=0.35, damp=0.20, fn=coat_fn),
        "lining": Mat("#8e3b3c", lo="#3e1828", hi="#cf6a55", blotch=0.5, edge=0.3),
        "vest": Mat("#b9a77c", lo="#5e5140", hi="#efe2b6", blotch=0.5, edge=0.4, grain=(60, 6, 6, 0.15)),
        "stock": Mat("#d8d2bd", lo="#7d8a88", hi="#fbf6e2", blotch=0.4, damp=0.13),
        "wig": Mat("#d5d8cc", lo="#76868a", hi="#ffffff", blotch=0.35, grain=(12, 12, 60, 0.35), alt="#8fae98", alt_amt=0.12, edge=0.3),
        "hat": Mat("#262b45", lo="#0e1226", hi="#59648a", blotch=0.6, edge=0.4),
        "brass": Mat(**BRASS), "iron": Mat(**IRON), "wood": Mat("#5f3b2c", lo="#25151c", hi="#a06a46", grain=(30, 30, 5, 0.5), edge=0.6),
        "wax": Mat("#c23a33", lo="#5b1526", hi="#ff7a5c", blotch=0.4, edge=0.7, edge_col="#ffb39a"),
        "leather": Mat("#6d3f2b", lo="#2b1a1e", hi="#b0714a", blotch=0.6, edge=0.8, edge_col="#d9a26f"),
        "page": Mat("#e6dbb8", lo="#9a8b6b", hi="#fffbe4", blotch=0.3, grain=(4, 4, 140, 0.35)),
        "shoe": Mat("#23242c", lo="#0c0e16", hi="#5b6270", edge=0.6), "shoe_dk": Mat("#15161c"),
        "barnacle": Mat(**BARN), "barnacle_dk": Mat("#39423f"),
    }
    s.lean = {"spine": (-4, 0, 0), "chest": (2, 0, 0), "head": (-9, 0, 0)}
    s.clips = {"idle": "Unarmed_Idle", "run": "Walking_A", "attack": "2H_Melee_Attack_Chop", "cast": ("2H_Melee_Attack_Chop", 0.36, 3.0), "fall": "Death_A"}
    hz = J["hips"][2]

    b = Clay("body", 0.0090, 2400)
    legs(b, J, "stock", (0.080, 0.072, 0.062))
    b.wrap(half((0, 0, J["lowerleg.l"][2] + 0.02), (0, 0, -1)), 0.016, "coat", r=0.01)
    f, t = J["foot.l"], J["toes.l"]
    b.add(ell(f[0], t[1] + 0.04, 0.062, 0.078, 0.150, 0.066).cut(half((0, 0, 0.01), (0, 0, 1))).sym(), "shoe", "foot.*", k=0.02)
    b.add(ell(f[0], t[1] - 0.06, 0.050, 0.074, 0.090, 0.052).cut(half((0, 0, 0.01), (0, 0, 1))).sym(), "shoe", "toes.*", k=0.02)
    b.add(box(f[0], t[1] - 0.02, 0.112, 0.085, 0.03, 0.075, 0.01).at(0, 0, 0).sym(), "brass", "foot.*")
    # waistcoat
    b.add(lathe([(hz - 0.02, 0.185), (hz + 0.12, 0.175), (hz + 0.30, 0.185), (hz + 0.52, 0.225), (hz + 0.66, 0.200), (hz + 0.76, 0.10)], sy=0.80),
          "vest", spine_pull(J), k=0.03)
    for i in range(6):
        z = hz + 0.10 + i * 0.075
        b.add(ell(0, -0.148 - 0.02 * math.sin(i * 0.55), z, 0.020, 0.014, 0.020), "brass", spine_pull(J))
    # the long coat, open in front and flaring to the knee
    top = hz + 0.16
    pull = coat_pull(J, top, 0.20, 0.7)
    coat = lathe([(0.20, 0.46), (0.40, 0.375), (0.60, 0.275), (hz + 0.18, 0.215), (hz + 0.40, 0.245), (hz + 0.56, 0.275), (hz + 0.68, 0.215), (hz + 0.74, 0.14)],
                 sy=0.86, folds=(7, 0.034), seed=3)
    gap = fn(lambda p: np.maximum(np.abs(p[:, 0]) - (0.052 + 0.30 * np.clip(hz + 0.30 - p[:, 2], 0, 1)), p[:, 1] + 0.02) * 0.9, (-0.6, -0.9, 0), (0.6, 0.0, 2))
    cs = Clay("coat", 0.0090, 2600)
    cs.add(coat.shell(0.017).cut(gap), "coat", pull)
    cs.paint(coat.grow(-0.006), "lining")
    edge = gap.grow(0.026)
    cs.wrap(edge.within(coat.grow(0.05)).within(fn(lambda p: 0.0 - coat.d(p) - 0.0 * p[:, 0] - 0.004)), 0.008, "brass", r=0.004)
    cs.wrap(slab((0, 0, 0.225), (0, 0, 1), 0.030).within(fn(lambda p: -coat.d(p) - 0.004)), 0.008, "brass", r=0.004)
    # two shoulder capes
    for i, (rr, zz) in enumerate(((1.0, 0.0), (0.80, 0.055))):
        cp = lathe([(hz + 0.40, 0.44), (hz + 0.52, 0.415), (hz + 0.64, 0.345), (hz + 0.73, 0.215), (hz + 0.78, 0.12)], sy=0.74, folds=(9, 0.014), seed=i, even=False)
        cp = cp.at(0, 0.0, (hz + 0.78) * (1 - rr) + zz * 0.6, s=rr)
        cs.add(cp.shell(0.014).cut(fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.075 - 0.25 * np.clip(hz + 0.74 - p[:, 2], 0, 1), p[:, 1]), (-0.6, -0.9, 0), (0.6, 0, 3))), "coat", "chest")
        low = hz + 0.78 - (0.38 * rr) + zz * 0.6
        cs.wrap(slab((0, 0, low + 0.012), (0, 0, 1), 0.030), 0.006, "brass", r=0.004)
    # stand-up collar
    col = lathe([(hz + 0.70, 0.150), (hz + 0.90, 0.215)], sy=0.92, y=-0.01, smooth=False)
    cs.add(col.shell(0.015).cut(half((0, -0.075, hz + 0.8), (0, 1, 0.25))), "coat", "chest", k=0.02)
    cs.paint(col, "lining")
    s.pieces += [b, cs]

    a = Clay("arms", 0.0085, 1500)
    sleeve(a, J, "coat", (0.115, 0.088, 0.105), to=0.80, inside="stock", folds=0.007)
    e, w = J["lowerarm.l"], J["wrist.l"]
    cx = e[0] + (w[0] - e[0]) * 0.70
    a.add(cap((cx - 0.055, 0, w[2]), (cx + 0.055, 0, w[2]), 0.125, 0.138).within(slab((cx, 0, 0), (1, 0, 0), 0.115)).sym(), "lining", "lowerarm.*")
    a.wrap(slab((cx - 0.052, 0, 0), (1, 0, 0), 0.024).sym(), 0.007, "brass", r=0.004)
    a.sub(cap((cx + 0.02, 0, w[2]), (cx + 0.2, 0, w[2]), 0.095, 0.11).sym(), "stock")
    a.add(cap((cx - 0.05, 0, w[2]), (w[0], 0, w[2]), 0.062, 0.058).sym(), "stock", "lowerarm.*")
    a.add(torus(0, 0, 0, 0.062, 0.030).at(w[0] - 0.035, 0, w[2], ry=90).bump(lambda p: np.sin(np.arctan2(p[:, 1], p[:, 2] - w[2]) * 9), 0.010).sym(), "stock", "lowerarm.*")
    hand(a, J, "skin", 1.16)
    s.pieces.append(a)

    # a long sour face under a great wig
    oz = J["head"][2] + 0.205
    oy = J["head"][1] - 0.015
    h = Clay("head", 0.0072, 2300)
    neck(h, J, 0.072)
    head(h, (0, oy, oz), 0.96, jaw=0.86, nose=1.35, brow=1.25, cheek=1.1, gaunt=1, eye_size=0.95, tilt=-0.9, brow_mat="wig", ears=False)
    h.add(cap((0, oy - 0.225, oz - 0.02), (0, oy - 0.300, oz - 0.075), 0.026, 0.026), "skin", "head", k=0.03)
    curl = lambda p: np.sin(np.hypot(p[:, 1] * 1.0, p[:, 2]) * 170)  # noqa: E731
    h.add(ell(0, oy + 0.045, oz + 0.075, 0.232, 0.222, 0.215).cut(ell(0, oy - 0.20, oz - 0.05, 0.158, 0.165, 0.205)), "wig", "head", k=0.01)
    for m in (-1, 1):
        for i, (dy, dz, r) in enumerate(((-0.03, 0.045, 0.062), (0.015, -0.055, 0.064), (0.055, -0.155, 0.060))):
            roll = cap((0.200 * m, oy + dy - 0.075, oz + dz), (0.200 * m, oy + dy + 0.075, oz + dz), r, r)
            h.add(roll.bump(lambda p, c=(0.2 * m, oz + dz): np.sin(np.arctan2(p[:, 2] - c[1], p[:, 0] - c[0]) * 1 + np.hypot(p[:, 0] - c[0], p[:, 2] - c[1]) * 190), 0.004), "wig", "head")
    # a queue behind, tied with a red bow
    h.add(tube([(0, oy + 0.22, oz + 0.02), (0, oy + 0.285, oz - 0.12), (0, oy + 0.270, oz - 0.30), (0, oy + 0.285, oz - 0.44)], [0.075, 0.058, 0.050, 0.012]).bump(lambda p: np.sin(p[:, 2] * 90), 0.005), "wig", "head", k=0.03)
    for m in (-1, 1):
        h.add(ell(0.065 * m, oy + 0.300, oz - 0.10, 0.062, 0.022, 0.044).at(0, 0, 0), "wax", "head")
    # lace at the throat
    for i in range(3):
        h.add(ell(0, oy - 0.10 - 0.012 * i, oz - 0.255 - 0.062 * i, 0.075 - 0.008 * i, 0.034, 0.048).bump(lambda p: np.sin(p[:, 0] * 95), 0.008), "stock", "chest")
    s.pieces.append(h)

    # the three-cornered hat, wide as his shoulders
    ht = Clay("hat", 0.0085, 1300, bone="head")
    hz0 = oz + 0.170
    brim, T = tricorn(0.268, 0, 0.150, 0.016)
    ht.add(brim.at(0, oy + 0.02, hz0, rx=-9), "hat")
    from sdf import Placed
    top_ = fn(lambda p: np.maximum(0.120 - p[:, 2], brim.d(p) - 0.03), brim.lo, brim.hi)
    ht.add(lathe([(-0.03, 0.235), (0.06, 0.232), (0.14, 0.205), (0.19, 0.10), (0.20, 0.02)]).at(0, oy + 0.03, hz0, rx=-9), "hat", k=0.02)
    # braid along the top edge of the brim
    def rim(p):
        q = p.copy()
        r = np.hypot(q[:, 0], q[:, 1])
        tz = 0.150 * (1.18 - 0.42 * np.clip((r - 0.268) / 0.268, 0, 1))
        return np.maximum(np.abs(q[:, 2] - tz + 0.004) - 0.020, np.abs(T(q) - 0.35 * np.maximum(q[:, 2], 0)) - 0.05)
    ht.wrap(fn(rim, brim.lo - 0.02, brim.hi + 0.02).at(0, oy + 0.02, hz0, rx=-9), 0.009, "brass", r=0.005)
    # a wax seal for a cockade, with ribbons
    ht.add(lathe([(-0.016, 0.082), (0.016, 0.076)], smooth=False, folds=(8, 0.006), even=True, r=0.01).at(0.165, oy - 0.095, hz0 + 0.125, rx=100, rz=58), "wax")
    ht.add(torus(0, 0, 0, 0.046, 0.009).at(0.172, oy - 0.100, hz0 + 0.127, rx=100, rz=58), "wax", k=0.006)
    for k_, (dx, dz) in enumerate(((0.19, 0.03), (0.215, 0.05))):
        ht.add(tube([(0.17, oy - 0.10, hz0 + 0.11), (dx + 0.02, oy - 0.14 - 0.02 * k_, hz0 + 0.02), (dx, oy - 0.135, hz0 - 0.08 + dz)], [0.022, 0.024, 0.016], flat=((0.8, -0.6, 0), 3.0)), "lining")
    barnacles(ht, [(-0.18, oy + 0.10, hz0 + 0.17), (-0.05, oy + 0.21, hz0 + 0.18)], "head", size=0.026, seed=2)
    s.pieces.append(ht)

    # wax seals on ribbons down his chest, and a chain of office
    m_ = Clay("seals", 0.0075, 600, solo=True)
    for i, (x, z) in enumerate(((0.135, hz + 0.50), (0.165, hz + 0.38), (-0.15, hz + 0.44))):
        y = -0.215 + 0.03 * (i == 2)
        m_.add(box(x, y + 0.01, z + 0.055, 0.045, 0.012, 0.10, 0.004), "lining", "chest")
        m_.add(lathe([(-0.013, 0.056), (0.013, 0.050)], smooth=False, folds=(7, 0.006), even=True, r=0.008).at(x, y - 0.012, z, rx=92), "wax", "chest")
        m_.sub(torus(0, 0, 0, 0.026, 0.006).at(x, y - 0.028, z, rx=92), None)
    s.pieces.append(m_)
    # the King's Beam: brass scales on a post at his back, a pan swinging at each side
    m_ = Clay("scales", 0.0085, 1700, solo=True)
    y, zt = 0.285, oz + 0.40
    m_.add(cap((0, y, hz + 0.30), (0, y, zt), 0.026, 0.022), "wood", "chest")
    m_.add(lathe([(zt - 0.05, 0.034), (zt, 0.046), (zt + 0.05, 0.030), (zt + 0.12, 0.010)], y=y), "brass", "chest")
    beam = [(-0.62, y, zt - 0.035), (-0.50, y, zt + 0.005), (-0.25, y, zt + 0.035), (0, y, zt + 0.005), (0.25, y, zt + 0.035), (0.50, y, zt + 0.005), (0.62, y, zt - 0.035)]
    m_.add(tube(beam, [0.017, 0.019, 0.026, 0.034, 0.026, 0.019, 0.017]), "brass", "chest")
    for z in (hz + 0.42, hz + 0.60):
        m_.add(box(0, y - 0.02, z, 0.13, 0.07, 0.045, 0.012), "brass", "chest")
    for m, nm in ((1, "pan.a"), (-1, "pan.b")):
        x, z1 = 0.62 * m, zt - 0.045
        lz = z1 - 0.40 - 0.05 * m
        s.extra.append(dict(name=nm, parent="chest", head=(x, y, z1), tail=(x, y, lz), stiff=4, damp=2.0, weight=16, limit=70))
        m_.add(torus(0, 0, 0, 0.026, 0.009).at(x, y, z1, rx=90), "brass", nm)
        for j in range(3):
            an = j * 2.094 + 0.4
            m_.add(cap((x, y, z1 - 0.02), (x + 0.128 * math.cos(an), y + 0.128 * math.sin(an), lz), 0.0085), "brass", nm)
        m_.add(lathe([(-0.055, 0.02), (-0.045, 0.080), (0.0, 0.145), (0.014, 0.150)], smooth=False).shell(0.009).at(x, y, lz), "brass", nm)
        m_.add(ell(x, y, lz - 0.004, 0.112, 0.112, 0.045), "brass" if m > 0 else "wax", nm)
        for j in range(4 if m > 0 else 0):
            m_.add(lathe([(-0.010, 0.034), (0.010, 0.034)], smooth=False, r=0.005).at(x + 0.05 * math.cos(j * 1.7), y + 0.05 * math.sin(j * 1.7), lz + 0.045 + 0.012 * j, rx=12 * (j % 3 - 1)), "vest", nm)
    s.pieces.append(m_)

    # right hand: his great stamp, a hammer that seals what it strikes
    g = Clay("stamp", 0.0075, 1000, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(cap((0, 0, -0.34), (0, 0, 0.62), 0.030, 0.027), "wood")
    g.add(ell(0, 0, -0.36, 0.045), "brass")
    for z in (0.14, 0.52):
        g.add(torus(0, 0, z, 0.030, 0.014), "brass")
    head_ = lathe([(-0.26, 0.120), (-0.20, 0.128), (-0.17, 0.085), (-0.08, 0.070), (0.08, 0.070), (0.17, 0.085), (0.19, 0.135), (0.245, 0.142)], smooth=False, r=0.008)
    g.add(head_.at(0, 0, 0.70, rx=90), "brass")
    g.add(box(0, 0, 0.70, 0.15, 0.15, 0.15, 0.02), "brass", k=0.01)
    g.add(lathe([(-0.03, 0.128), (0.02, 0.118), (0.03, 0.10)], smooth=False, folds=(9, 0.010), even=True, r=0.012).at(0, -0.262, 0.70, rx=90), "wax")
    g.sub(torus(0, 0, 0, 0.075, 0.009).at(0, -0.295, 0.70, rx=90), None)
    g.sub(plate([(-0.012, -0.05), (0.012, -0.05), (0.012, 0.05), (-0.012, 0.05)], 0.05).at(0, -0.300, 0.70), None)
    g.sub(plate([(-0.05, -0.012), (0.05, -0.012), (0.05, 0.012), (-0.05, 0.012)], 0.05).at(0, -0.300, 0.70), None)
    s.pieces.append(g)

    # left hand: the ledger, chained
    k = Clay("ledger", 0.0075, 700, frame=("handslot.l", LEFT), bone="handslot.l")
    B = dict(x=0.0, y=0.10, z=0.02)
    k.add(box(0.0, 0.0, 0.0, 0.36, 0.115, 0.46, 0.012), "page")
    for yy in (-0.066, 0.066):
        k.add(box(0.0, yy, 0.0, 0.40, 0.022, 0.50, 0.010), "leather")
        for xx in (-0.17, 0.17):
            for zz in (-0.22, 0.22):
                k.add(ell(xx, yy * 1.05, zz, 0.040, 0.018, 0.040), "brass")
        k.add(lathe([(-0.012, 0.072), (0.012, 0.068)], smooth=False, folds=(8, 0.006), even=True, r=0.008).at(0, yy * 1.22, 0.02, rx=90), "wax")
    k.add(cap((-0.195, 0, -0.24), (-0.195, 0, 0.24), 0.062).within(slab((0, 0, 0), (0, 0, 1), 0.50)), "leather", k=0.01)
    for z in (-0.15, 0.0, 0.15):
        k.add(torus(-0.195, 0, z, 0.060, 0.010), "brass")
    from sdf import Placed as PP
    k.steps = [(op, PP(sh_, np.eye(3, dtype=np.float32), V(0.16, 0.0, 0.0), 1.0), *r) for op, sh_, *r in k.steps]
    s.pieces.append(k)
    return s



# ------------------------------------------------------------------ Old Garrow, the Shipwright

def garrow(rig):
    rig.reshape({"upperarm.*": {"by": (0.125, 0, 0.015)}, "lowerarm.*": (1.16, 1, 1), "wrist.*": (1.14, 1, 1),
                 "head": {"by": (0, -0.130, -0.055)}, "upperleg.*": {"by": (0.03, 0, 0)}})
    J = rig.J
    s = Spec("garrow", 3.5, 1.66)
    s.tex = 768
    tar = rgb("#1b1a20")

    def tarred(p, n, c):  # hands and forearms black with pitch
        x = np.abs(p[:, 0]) + 0.05 * noise(p, 14, 3, 2)
        e = J["lowerarm.l"][0]
        w = J["wrist.l"][0]
        t = smoothstep(e + (w - e) * 0.35, e + (w - e) * 0.75, x)
        shine = np.clip(n[:, 2], 0, 1) ** 3
        return _mix(c, tar + 0.16 * shine[:, None], 0.92 * t)

    def hullpaint(p, n, c):  # red below the waterline, a pale strake above it, the paint flaking
        k = noise(p, 15, 8, 3)
        y = p[:, 1]
        red = smoothstep(0.30, 0.34, y + 0.015 * k)
        band = smoothstep(0.235, 0.25, y + 0.01 * k) * (1 - red)
        flake = smoothstep(0.10, 0.22, k + 0.1)
        tone = (0.78 + 0.35 * np.clip(n[:, 2] * 0.5 + 0.5, 0, 1))[:, None]
        c = _mix(c, rgb("#a8402f") * tone, red * (1 - 0.8 * flake))
        return _mix(c, rgb("#d9cfb0") * tone, band * (1 - 0.8 * flake))
    s.mats = {
        "skin": drowned_skin("#93a68c", fn=tarred), "skin_dk": drowned_skin("#5f7c70"), "eye": Mat(**EYE), "mouth": Mat("#1d2b30"),
        "cloth": Mat("#54616a", lo="#1d2a38", hi="#93a5a4", blotch=0.6, edge=0.35), "trouser": Mat("#3b3230", lo="#15131b", hi="#75655a", blotch=0.6, damp=0.22),
        "apron": Mat("#7a4a2c", lo="#2b1a1e", hi="#c48852", blotch=0.8, edge=0.8, edge_col="#e0ab74", alt="#1f1c22", alt_amt=0.26, alt_freq=6),
        "strap": Mat("#4c2f24", lo="#1c1218", hi="#8c5d3e", edge=0.7),
        "beard": Mat("#c6cbb9", lo="#5d7372", hi="#fbfbe9", blotch=0.4, grain=(45, 45, 7, 0.55), edge=0.3),
        "hull": Mat("#7d6044", lo="#332724", hi="#bd9a6c", grain=(8, 8, 40, 0.3), edge=0.7, fn=hullpaint, blotch=0.5),
        "hull_in": Mat("#4a392e", lo="#1b1619", hi="#7d654c", grain=(8, 8, 40, 0.3)),
        "wood": Mat(**WOOD), "iron": Mat(**IRON), "rope": Mat(**ROPE), "brass": Mat(**BRASS),
        "tar": Mat("#1e1d24", lo="#08080e", hi="#7b8296", blotch=0.7, edge=0.7, edge_col="#8d95a8"),
        "ember": Mat("#ffb14a", glow="#ff7a2a"), "boot": Mat("#2f2a2c", lo="#100e14", hi="#6b6362", edge=0.6), "boot_dk": Mat("#17151a"),
        "barnacle": Mat(**BARN), "barnacle_dk": Mat("#39423f"),
    }
    s.lean = {"spine": (8, 0, 0), "chest": (12, 0, 0), "head": (-20, 0, 0)}
    s.clips = {"idle": "Idle_B", "run": "Running_C", "attack": "1H_Melee_Attack_Chop", "cast": ("1H_Melee_Attack_Chop", 0.33, 3.2), "fall": "Death_B"}

    b = Clay("body", 0.0095, 3600)
    legs(b, J, "trouser", (0.165, 0.125, 0.110), folds=0.007)
    boots(b, J, s=1.22, top=0.21, cuff="strap")
    b.add(ell(0, 0.01, 0.50, 0.285, 0.235, 0.17), "trouser", "hips", k=0.08)
    b.add(lathe([(0.46, 0.27), (0.60, 0.335), (0.76, 0.345), (0.95, 0.375), (1.10, 0.36), (1.20, 0.24), (1.25, 0.12)], sy=0.82).bump(
        lambda p: np.sin(p[:, 2] * 40 + 3 * noise(p, 5, 2)), 0.004), "cloth", spine_pull(J), k=0.05)
    b.add(ell(0.17, 0.05, 1.14, 0.19, 0.19, 0.15).sym(), "cloth", "chest", k=0.08)
    sleeve(b, J, "cloth", (0.175, 0.145, 0.145), to=0.10, inside="skin_dk", folds=0.008)
    arms(b, J, "skin", (0.140, 0.112, 0.108), k=0.0)
    # the apron, from chest to knee, black with pitch
    ap = fn(lambda p: np.maximum(np.abs(p[:, 0]) - np.interp(p[:, 2], [0.45, 0.75, 1.08], [0.30, 0.265, 0.16]), p[:, 1] + 0.05), (-0.5, -0.9, 0.5), (0.5, 0.0, 1.09))
    b.wrap(ap.within(slab((0, 0, 0.79), (0, 0, 1), 0.58)), 0.022, "apron", r=0.010)
    skirt_ = lathe([(0.20, 0.375), (0.36, 0.350), (0.55, 0.325), (0.62, 0.325)], sy=0.84, folds=(6, 0.022), seed=2)
    b.add(skirt_.shell(0.014).within(fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.255 - 0.02 * np.sin(p[:, 2] * 30), p[:, 1] + 0.12), (-0.4, -0.6, 0.1), (0.4, -0.05, 0.7))), "apron", skirt(J, 0.60, 0.15, 0.8))
    b.wrap(slab((0, 0, 0.575), (0, 0.05, 1), 0.062), 0.022, "strap", r=0.008)
    b.add(box(0, -0.305, 0.575, 0.12, 0.03, 0.10, 0.012), "brass", "hips")
    b.sub(box(0, -0.325, 0.575, 0.062, 0.03, 0.045, 0.006), "strap")
    for m in (-1, 1):
        b.wrap(slab((0.145 * m, 0, 1.0), (1, 0, 0.12 * m), 0.058).within(half((0, 0, 1.00), (0, 0, -1))), 0.016, "strap", r=0.008)
    # tools in the apron's pocket
    b.add(box(0.06, -0.325, 0.80, 0.22, 0.045, 0.12, 0.012), "apron", "spine", k=0.01)
    for i, x in enumerate((0.0, 0.055, 0.11)):
        b.add(cap((x, -0.330, 0.84), (x + 0.008, -0.338, 0.93 + 0.018 * i), 0.013), "wood" if i % 2 else "iron", "spine")
        b.add(ell(x + 0.009, -0.339, 0.94 + 0.018 * i, 0.021), "wood" if i % 2 else "iron", "spine")
    neck(b, J, 0.125, y=-0.10)
    s.pieces.append(b)

    hd = Clay("hands", 0.0078, 1200)
    hand(hd, J, "skin", 1.55)
    s.pieces.append(hd)

    # head: bald, heavy-browed, a beard like a burst rope
    o = (0, J["head"][1] - 0.035, J["head"][2] + 0.195)
    h = Clay("head", 0.0076, 2300)
    head(h, o, 1.04, jaw=1.3, nose=1.5, brow=1.6, cheek=1.2, eye_size=0.92, tilt=-0.6, brow_mat="beard", mouth=None)
    rng = np.random.default_rng(4)
    for i in range(15):
        a = math.radians(-90 + (i - 7) * 14.5)
        x, y = 0.175 * math.cos(a), o[1] + 0.19 * math.sin(a) + 0.02
        ln = 0.40 - 0.022 * abs(i - 7) + rng.uniform(-0.03, 0.03)
        h.add(tube([(x, y, o[2] - 0.075), (x * 1.22, y - 0.045, o[2] - 0.18), (x * 1.10, y - 0.075, o[2] - 0.18 - ln * 0.45), (x * 0.90 + rng.uniform(-.03, .03), y - 0.05, o[2] - 0.12 - ln)],
                   [0.050, 0.062, 0.050, 0.012]), "beard", "head", k=0.018)
    for m in (-1, 1):
        h.add(tube([(0.01 * m, o[1] - 0.245, o[2] - 0.085), (0.09 * m, o[1] - 0.225, o[2] - 0.105), (0.17 * m, o[1] - 0.19, o[2] - 0.075), (0.215 * m, o[1] - 0.18, o[2] - 0.03)],
                   [0.040, 0.044, 0.030, 0.008]), "beard", "head", k=0.012)
    # a leather cap, and a pipe with a coal in it
    h.add(ell(0, o[1] + 0.03, o[2] + 0.050, 0.232, 0.240, 0.205).within(half((0, o[1], o[2] + 0.095), (0, -0.30, -1))), "apron", "head", k=0.006)
    h.wrap(slab((0, o[1], o[2] + 0.108), (0, -0.30, -1), 0.040).within(ell(0, o[1] + 0.03, o[2] + 0.05, 0.27, 0.28, 0.24)), 0.012, "strap", r=0.006)
    h.add(tube([(0.045, o[1] - 0.215, o[2] - 0.135), (0.085, o[1] - 0.30, o[2] - 0.160), (0.105, o[1] - 0.345, o[2] - 0.150)], 0.013), "strap", "head")
    h.add(lathe([(-0.045, 0.028), (0.0, 0.040), (0.045, 0.036)]).at(0.108, o[1] - 0.355, o[2] - 0.115), "wood", "head")
    h.add(ell(0.108, o[1] - 0.355, o[2] - 0.072, 0.027, 0.027, 0.014), "ember", "head")
    s.pieces.append(h)

    # on his back, bottom outwards like a turtle's shell, the bow half of a boat
    z0, z1 = 0.42, 1.98
    zs = np.linspace(z0, z1, 9)
    ws = np.array([0.40, 0.455, 0.485, 0.490, 0.465, 0.405, 0.300, 0.160, 0.012])
    ds = np.array([0.25, 0.285, 0.300, 0.300, 0.290, 0.265, 0.215, 0.135, 0.020])
    from scipy.interpolate import PchipInterpolator
    wi, di = PchipInterpolator(zs, ws), PchipInterpolator(zs, ds)
    yb = 0.215

    def hull(p):
        z = np.clip(p[:, 2], z0, z1)
        w, dp = wi(z).astype(np.float32), di(z).astype(np.float32)
        y = p[:, 1] - yb - 0.05 * np.clip((z - 1.5) / 0.5, 0, 1) * -1.0
        a = np.arctan2(np.maximum(y, 0) / dp, np.abs(p[:, 0]) / w) / (math.pi / 2)  # 0 at the gunwale, 1 at the keel
        step = (a * 6.0) % 1.0
        r = np.sqrt((p[:, 0] / w) ** 2 + (y / dp) ** 2)
        d = (r - 1) * np.minimum(w, dp) * 0.9 - 0.022 * (1 - step) + 0.010
        return np.maximum(np.maximum(np.abs(d) - 0.017, -y), np.maximum(z0 - p[:, 2], p[:, 2] - z1)).astype(np.float32)
    bt = Clay("boat", 0.0095, 2700, solo=True, bone="chest")
    bt.add(fn(hull, (-0.54, 0.17, z0), (0.54, 0.62, z1)), "hull")
    keel = [(0, yb + float(di(z)) + 0.012 + 0.05 * max((z - 1.5) / 0.5, 0), z) for z in np.linspace(z0, z1 - 0.03, 8)]
    bt.add(tube(keel + [(0, yb + 0.06, z1 + 0.06), (0, yb - 0.02, z1 + 0.13), (0, yb - 0.09, z1 + 0.10)], [0.030] * 8 + [0.036, 0.034, 0.026]), "wood", k=0.012)
    for m in (-1, 1):
        bt.add(tube([(m * float(wi(z)), yb + 0.05 * max((z - 1.5) / 0.5, 0), z) for z in np.linspace(z0, z1, 9)], 0.028), "wood")
    bt.add(box(0, yb + 0.10, z0 + 0.012, 0.76, 0.24, 0.045, 0.01).within(fn(lambda p: np.hypot(p[:, 0] / 0.41, (p[:, 1] - yb) / 0.27) - 1, (-0.5, 0, 0), (0.5, 0.6, 1))), "wood")
    for z in (0.70, 1.02, 1.32):  # thwarts and ribs, seen from the front
        bt.add(box(0, yb + 0.035, z, 2 * float(wi(z)) - 0.02, 0.05, 0.075, 0.010), "wood")
    # stove in: a hole with broken edges
    bt.sub(ell(0.30, yb + 0.23, 0.80, 0.095, 0.15, 0.115).rough(0.035, 16, 2), "hull_in")
    barnacles(bt, [(-0.25, yb + 0.25, 0.62), (-0.12, yb + 0.30, 0.95), (0.33, yb + 0.18, 1.20)], "chest", size=0.042, seed=6)
    for m in (-1, 1):  # ropes that hold it on
        bt.add(tube([(0.36 * m, yb - 0.01, 1.28), (0.27 * m, 0.02, 1.335), (0.20 * m, -0.20, 1.20), (0.185 * m, -0.30, 1.04)], 0.026), "rope")
    s.pieces.append(bt)

    # right hand: the adze
    g = Clay("adze", 0.0075, 900, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(tube([(0, 0.02, -0.40), (0, 0, -0.15), (0, 0.01, 0.20), (0, -0.01, 0.55), (0, 0.0, 0.80)], [0.036, 0.030, 0.032, 0.034, 0.038]), "wood")
    g.add(box(0, 0.02, 0.76, 0.095, 0.19, 0.13, 0.018), "iron")
    blade = plate([(-0.055, 0.02), (0.055, 0.02), (0.085, -0.16), (0.155, -0.36), (0.0, -0.395), (-0.155, -0.36), (-0.085, -0.16)], 0.040, 0.010)
    g.add(blade.at(0, -0.05, 0.78, rx=-72), "iron", k=0.02)
    g.add(cap((0, 0.10, 0.76), (0, 0.19, 0.74), 0.050, 0.044), "iron", k=0.01)
    rope_ring(g, 0, 0, 0.60, 0.040, 0.014, "rope", "handslot.r", turns=4)
    s.pieces.append(g)

    # left hand: a pot of pitch, alight
    gx = J["handslot.l"][0]
    s.extra.append(dict(name="pot", parent="hand.l", head=(gx, 0, 1.03), tail=(gx, 0, 0.60), stiff=4.0, damp=2.5, weight=16.0, limit=100))
    n = Clay("pitchpot", 0.0080, 1100, solo=True, bone="pot")
    n.glow_reach = 0.09
    n.add(lathe([(0.50, 0.10), (0.53, 0.155), (0.62, 0.195), (0.72, 0.185), (0.78, 0.150), (0.81, 0.170), (0.825, 0.172)], x=gx, r=0.008), "tar")
    n.sub(ell(gx, 0, 0.84, 0.145, 0.145, 0.07), "ember")
    n.add(ell(gx, 0, 0.785, 0.140, 0.140, 0.022).rough(0.012, 20, 3), "ember")
    n.add(tube([(gx - 0.17, 0, 0.80), (gx - 0.15, 0, 0.93), (gx, 0, 1.035), (gx + 0.15, 0, 0.93), (gx + 0.17, 0, 0.80)], 0.014), "iron")
    for i, a in enumerate((20, 95, 160, 250, 310)):  # pitch run down its sides
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        n.add(tube([(gx + 0.165 * x, 0.165 * y, 0.82), (gx + 0.190 * x, 0.190 * y, 0.74), (gx + 0.200 * x, 0.200 * y, 0.70 - 0.05 * (i % 3))], [0.022, 0.018, 0.026]), "tar", k=0.012)
    s.pieces.append(n)
    return s


# ------------------------------------------------------------------ the Keeper of the Light

def keeper(rig):
    rig.reshape({**legs_longer(0.10), "chest": (1, 1, 1.10), "upperarm.*": {"by": (0.035, 0, 0.0)}, "lowerarm.*": (1.16, 1, 1), "wrist.*": (1.16, 1, 1),
                 "head": {"by": (0, 0.0, 0.02)}})
    J = rig.J
    s = Spec("keeper", 3.75, 2.06)
    s.tex = 768
    hz = J["hips"][2]

    def bands(p, n, c):  # a lighthouse's red bands, over courses of stone
        z = p[:, 2] + 0.012 * noise(p, 9, 5, 2)
        red = smoothstep(0.0, 0.012, 0.085 - np.abs(((z - 0.17) % 0.36) - 0.18))
        flake = smoothstep(0.12, 0.28, noise(p, 12, 6, 3))
        tone = (0.70 + 0.42 * np.clip(n[:, 2] * 0.4 + 0.6, 0, 1))[:, None]
        c = _mix(c, rgb("#b8423a") * tone, red * (1 - 0.6 * flake))
        a = np.arctan2(p[:, 1], p[:, 0])
        row = np.floor(p[:, 2] / 0.072)
        joint = np.minimum(np.abs(p[:, 2] / 0.072 - row - 0.5) * -1 + 0.5, 1) * 0.072
        br = ((a / (2 * math.pi) * 18 + 0.5 * (row % 2)) % 1.0)
        side = np.minimum(br, 1 - br) * 0.12
        line = 1 - smoothstep(0.002, 0.007, np.minimum(joint, side))
        return c * (1 - 0.30 * line)[:, None]

    def glass(p, n, c):
        z = (p[:, 2] - (J["head"][2] + 0.21)) / 0.17
        core = np.exp(-(z * 1.2) ** 2)
        ring = 0.5 + 0.5 * np.cos(z * 24)
        return np.clip(rgb("#8ff5df") * (0.55 + 0.35 * core + 0.16 * ring)[:, None] + 0.38 * core[:, None], 0, 1)
    s.mats = {
        "robe": Mat("#c9c6b2", lo="#5b6c70", hi="#f7f2dc", blotch=0.55, edge=0.4, damp=0.16, fn=bands, alt="#7f9a86", alt_amt=0.14),
        "oilskin": Mat("#25404a", lo="#0c1a26", hi="#6a959a", blotch=0.7, edge=0.6, edge_col="#9cc4c0"),
        "inner": Mat("#16252f"),
        "skin": drowned_skin("#9cb8a8"), "skin_dk": drowned_skin("#66867f"),
        "glass": Mat("#a8ffe9", glow="#a5ffe6", glow_amt=0.85, fn=glass), "flame": Mat("#ffffff", glow="#e8fff6"),
        "copper": Mat("#4f9a86", lo="#1c4550", hi="#a4e0c2", alt="#a8673c", alt_amt=0.24, alt_freq=8, edge=0.8, edge_col="#e2a56c"),
        "brass": Mat(**BRASS), "iron": Mat(**IRON), "wood": Mat(**WOOD), "rope": Mat(**ROPE),
        "beard": Mat("#d3dace", lo="#5c7a7c", hi="#ffffff", grain=(45, 45, 7, 0.55), blotch=0.4, edge=0.3),
        "barnacle": Mat(**BARN), "barnacle_dk": Mat("#39423f"), "weed": Mat("#3e6b52", lo="#12302f", hi="#7fae72"),
    }
    s.lean = {"head": (3, 0, 0)}
    s.clips = {"idle": "Idle", "run": "Walking_A", "attack": "2H_Melee_Attack_Chop", "cast": ("Spellcast_Raise", 0.42, 5.5), "fall": "Death_A"}
    s.turn_in = {"attack": -90}
    # through his long casts the lamp turns, as a lighthouse's does, and the pole climbs
    s.strain = {
        "spine": lambda t, k: (-4 * k + 3.5 * _wave(t, 2.2), 4.5 * _wave(t, 4.4), 0),
        "chest": lambda t, k: (-5 * k + 1.0 * k * _wave(t, 0.2), 0, 7 * _wave(t, 4.4, 0.1)),
        "head": lambda t, k: (0, 0, 28 * _wave(t, 2.6)),
        "upperarm.r": lambda t, k: (-14 * k + 7 * _wave(t, 1.1), 0, 0),
        "upperarm.l": lambda t, k: (-12 * k, 0, 10 * _wave(t, 2.2)),
    }

    # the robe: a lighthouse in cloth
    pull = coat_pull(J, hz + 0.05, 0.05, 0.6)
    b = Clay("body", 0.0100, 3000)
    b.add(lathe([(0.015, 0.47), (0.12, 0.435), (0.35, 0.360), (0.60, 0.295), (0.85, 0.262), (1.05, 0.268), (1.20, 0.245), (1.30, 0.17), (1.36, 0.10)], sy=0.92, folds=(8, 0.030), r=0.015, seed=3), "robe", pull)
    b.sub(lathe([(-0.10, 0.43), (0.05, 0.39), (0.20, 0.20)], sy=0.92), "inner")
    rope_ring(b, 0, 0, hz + 0.10, 0.300, 0.030, "rope", "hips", sy=0.92, turns=2)
    for i, x in enumerate((0.06, 0.10)):
        b.add(tube([(x, -0.300, hz + 0.08), (x + 0.03, -0.335, hz - 0.05), (x + 0.02 + 0.03 * i, -0.36, hz - 0.20 - 0.05 * i)], [0.024, 0.022, 0.026]), "rope", skirt(J, hz + 0.05, 0.05, 0.6))
    # a ring of keys
    b.add(torus(0, 0, 0, 0.058, 0.010).at(-0.17, -0.305, hz + 0.02, rx=80), "iron", "hips")
    for i in range(3):
        b.add(cap((-0.21 + 0.04 * i, -0.318, hz - 0.03), (-0.22 + 0.05 * i, -0.33, hz - 0.15), 0.012), "brass" if i == 1 else "iron", "hips")
        b.add(box(-0.205 + 0.05 * i, -0.332, hz - 0.14, 0.040, 0.014, 0.030, 0.004), "brass" if i == 1 else "iron", "hips")
    barnacles(b, [(0.42, 0.10, 0.10), (-0.30, -0.33, 0.12), (-0.38, 0.22, 0.20), (0.15, 0.42, 0.14)], skirt(J, hz + 0.05, 0.05, 0.6), size=0.038, seed=9)
    s.pieces.append(b)

    # an oilskin cape, wet and black, open in front
    c = Clay("cape", 0.0095, 1500)
    cp = lathe([(0.70, 0.475), (0.90, 0.430), (1.08, 0.385), (1.22, 0.315), (1.31, 0.205), (1.37, 0.13)], sy=0.80, folds=(7, 0.026), seed=5)
    opening = fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.03 - 0.42 * np.clip(1.28 - p[:, 2], 0, 1), p[:, 1]), (-0.6, -0.9, 0), (0.6, 0, 2))
    cut_ = fn(lambda p: 0.72 + 0.16 * np.clip(-p[:, 1] / 0.3, 0, 1) + 0.016 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 14) - p[:, 2])
    c.add(cp.shell(0.015).cut(opening).within(cut_), "oilskin", "chest")
    c.add(ell(0, -0.235, 1.265, 0.045, 0.030, 0.045), "brass", "chest")
    s.pieces.append(c)

    a = Clay("arms", 0.0088, 1500)
    sleeve(a, J, "oilskin", (0.120, 0.110, 0.165), to=0.94, inside="inner", folds=0.008)
    w = J["wrist.l"]
    a.add(cap((w[0] - 0.14, 0, w[2]), (w[0], 0, w[2]), 0.062, 0.058).sym(), "skin", "lowerarm.*")
    hand(a, J, "skin", 1.32)
    s.pieces.append(a)

    # his head: the lantern room of a lighthouse
    z = J["head"][2] - 0.02
    h = Clay("head", 0.0074, 3400, bone="head")
    h.glow_reach = 0.13
    h.add(lathe([(z - 0.12, 0.10), (z - 0.05, 0.17), (z + 0.02, 0.235), (z + 0.045, 0.315), (z + 0.070, 0.318)], r=0.006), "iron", "chest", wk=0.01)
    h.add(lathe([(z + 0.02, 0.235), (z + 0.045, 0.315), (z + 0.072, 0.318)], smooth=False, r=0.006), "iron")
    for i in range(12):  # the gallery rail
        t = 2 * math.pi * i / 12
        x, y = 0.292 * math.cos(t), 0.292 * math.sin(t)
        h.add(cap((x, y, z + 0.06), (x, y, z + 0.150), 0.0095), "brass")
    for dz in (0.105, 0.155):
        h.add(torus(0, 0, z + dz, 0.292, 0.0110), "brass")
    h.add(lathe([(z + 0.06, 0.215), (z + 0.105, 0.210), (z + 0.115, 0.195)], smooth=False, r=0.006), "brass")
    h.add(lathe([(z + 0.10, 0.180), (z + 0.23, 0.188), (z + 0.36, 0.180)]), "glass")
    for i in range(8):
        t = 2 * math.pi * (i + 0.5) / 8
        x, y = 0.190 * math.cos(t), 0.190 * math.sin(t)
        h.add(cap((x, y, z + 0.10), (x, y, z + 0.36), 0.0145), "brass")
    h.add(lathe([(z + 0.35, 0.215), (z + 0.375, 0.262), (z + 0.395, 0.258), (z + 0.45, 0.215), (z + 0.52, 0.140), (z + 0.565, 0.070), (z + 0.58, 0.05)], r=0.004), "copper")
    for i in range(8):  # ribs of the dome
        t = 2 * math.pi * (i + 0.5) / 8
        h.add(tube([(r * math.cos(t), r * math.sin(t), zz) for r, zz in ((0.262, z + 0.385), (0.220, z + 0.450), (0.145, z + 0.522), (0.06, z + 0.575))], [0.013, 0.012, 0.011, 0.010]), "copper", k=0.006)
        h.add(ell(0.268 * math.cos(t), 0.268 * math.sin(t), z + 0.372, 0.022), "brass")
    h.add(ell(0, 0, z + 0.610, 0.055), "brass")
    h.add(lathe([(z + 0.64, 0.024), (z + 0.76, 0.003)]), "brass")
    # a keeper's long beard, still hanging from under the gallery
    rng = np.random.default_rng(8)
    for i in range(11):
        x = (i - 5) * 0.036
        ln = 0.50 - 0.045 * abs(i - 5) + rng.uniform(-0.03, 0.03)
        y0 = -math.sqrt(max(0.235 ** 2 - x * x, 0))
        h.add(tube([(x, y0, z + 0.03), (x * 1.35, y0 - 0.075, z - 0.10), (x * 1.25, y0 - 0.095, z - 0.10 - ln * 0.5), (x * 0.9 + rng.uniform(-.02, .02), y0 - 0.075, z - 0.08 - ln)],
                   [0.040, 0.050, 0.040, 0.008]), "beard", "head", k=0.016)
    s.pieces.append(h)

    # right hand: the great snuffer on its pole, that puts the lights out
    g = Clay("snuffer", 0.0080, 1300, frame=("handslot.r", STAFF), bone="handslot.r")
    g.add(cap((0, 0, -0.62), (0, 0, 1.02), 0.028, 0.026), "wood")
    g.add(lathe([(-0.68, 0.018), (-0.62, 0.040), (-0.56, 0.034)]), "iron")
    for zz in (0.22, 0.80):
        g.add(lathe([(zz - 0.03, 0.034), (zz, 0.042), (zz + 0.03, 0.034)]), "brass")
    g.add(tube([(0, 0, 0.98), (0, -0.02, 1.12), (0, -0.15, 1.20), (0, -0.28, 1.13), (0, -0.30, 1.05)], [0.028, 0.027, 0.025, 0.022, 0.018]), "brass")
    g.add(lathe([(0.66, 0.165), (0.675, 0.178), (0.70, 0.168), (0.82, 0.112), (0.94, 0.060), (1.02, 0.028), (1.05, 0.022)], y=-0.30, r=0.005), "brass")
    g.sub(lathe([(0.60, 0.150), (0.70, 0.140), (0.82, 0.085), (0.90, 0.03)], y=-0.30), "inner")
    g.add(torus(0, -0.30, 1.055, 0.022, 0.010), "brass")
    s.pieces.append(g)

    # left hand: a storm lantern on a ring
    gx = J["handslot.l"][0]
    s.extra.append(dict(name="lamp", parent="hand.l", head=(gx, 0, 1.12), tail=(gx, 0, 0.72), stiff=3.0, damp=2.0, weight=16.0, limit=110))
    n = Clay("lamp", 0.0075, 1100, solo=True, bone="lamp")
    zz = J["handslot.l"][2] - 0.42
    n.add(torus(0, 0, 0, 0.055, 0.012).at(gx, 0, zz + 0.40, rx=90), "iron")
    n.add(lathe([(zz, 0.085), (zz + 0.03, 0.105), (zz + 0.05, 0.080)], x=gx, r=0.005), "brass")
    n.add(lathe([(zz + 0.05, 0.066), (zz + 0.13, 0.088), (zz + 0.21, 0.066)], x=gx), "flame")
    for i in range(4):
        t = math.pi / 2 * i + 0.4
        n.add(cap((gx + 0.094 * math.cos(t), 0.094 * math.sin(t), zz + 0.03), (gx + 0.094 * math.cos(t), 0.094 * math.sin(t), zz + 0.23), 0.010), "brass")
    n.add(lathe([(zz + 0.21, 0.080), (zz + 0.23, 0.115), (zz + 0.28, 0.080), (zz + 0.33, 0.030), (zz + 0.36, 0.020)], x=gx, r=0.004), "brass")
    s.pieces.append(n)
    return s


CAST = {"hask": hask, "corrow": corrow, "garrow": garrow, "keeper": keeper}
