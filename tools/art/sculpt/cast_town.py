# cast_town.py: Tollhaven's drowned townsfolk, and Mother Hask's net.
import math

import numpy as np
from mathutils import Matrix

from body import *  # noqa: F401,F403
from build import LEFT, RIGHT, SHIELD, STAFF, Spec  # noqa: F401
from cast_bosses import BARN, BRASS, EYE, IRON, ROPE, WOOD, chain, drowned_skin, legs_longer
from paint import Mat, _mix, rgb
from sdf import Clay, V, box, cap, ell, fn, half, lathe, noise, plate, slab, smoothstep, torus, tube


def usual(**more):
    m = {"skin": drowned_skin(), "skin_dk": drowned_skin("#5b7f78"), "eye": Mat(**EYE), "mouth": Mat("#1d2b30"),
         "wood": Mat(**WOOD), "iron": Mat(**IRON), "rope": Mat(**ROPE), "brass": Mat(**BRASS),
         "boot": Mat("#33302f", lo="#121017", hi="#6f6862", edge=0.6), "boot_dk": Mat("#17151a"),
         "strap": Mat("#5a3828", lo="#1f1419", hi="#9a6844", edge=0.7),
         "barnacle": Mat(**BARN), "barnacle_dk": Mat("#39423f"), "weed": Mat("#4d7a4c", lo="#16352f", hi="#9cc277", edge=0.4)}
    m.update(more)
    return m


def ribbed(p, n, c):
    """Knitting, in ribs that run up to the crown."""
    a = np.arctan2(p[:, 1] - np.mean(p[:, 1]), p[:, 0])
    return c * (0.90 + 0.16 * np.sin(a * 40) * (1 - np.clip(n[:, 2], 0, 1) ** 4))[:, None]


def stripes(a, b, size, axis=2, soft=0.003):
    """Bands of colour b on the cloth's own."""
    b = rgb(b)

    def f(p, n, c):
        t = np.abs(((p[:, axis] + 0.006 * noise(p, 9, 3)) / size) % 1.0 - 0.5) * size
        k = smoothstep(size * a / 2 + soft, size * a / 2 - soft, t)
        return _mix(c, b * (0.72 + 0.40 * np.clip(n[:, 2] * 0.5 + 0.5, 0, 1))[:, None], k)
    return f


# ------------------------------------------------------------------ the Drowned Deckhand

def deckhand(rig):
    rig.reshape({"head": {"by": (0, -0.05, -0.01)}, "lowerarm.*": (1.08, 1, 1), "wrist.*": (1.10, 1, 1)})
    J = rig.J
    s = Spec("deckhand", 1.80, 1.66)

    def jersey(p, n, c):  # stripes run round the arms as well as the body
        x = np.abs(p[:, 0])
        on_arm = x > 0.27
        t = np.where(on_arm, x * 1.0, p[:, 2]) + 0.006 * noise(p, 9, 3)
        k = np.abs((t / 0.105) % 1.0 - 0.5) * 0.105
        return _mix(c, rgb("#2b4f78") * (0.70 + 0.45 * np.clip(n[:, 2] * 0.5 + 0.5, 0, 1))[:, None], smoothstep(0.029, 0.023, k))
    s.mats = usual(
        jersey=Mat("#dcd8c4", lo="#6d8488", hi="#fffbea", blotch=0.5, edge=0.3, fn=jersey),
        trouser=Mat("#7b6a55", lo="#2f2a30", hi="#b8a27c", blotch=0.6, damp=0.30, edge=0.4),
        cap=Mat("#2b5a86", lo="#122640", hi="#6fa0c4", blotch=0.4, edge=0.4, fn=ribbed),
        kerchief=Mat("#c04a3a", lo="#5a1c28", hi="#f08a62", edge=0.4))
    s.lean = {"spine": (6, 0, 0), "chest": (8, 0, 0), "head": (-14, 0, 0)}
    s.clips = {"idle": "Idle_Combat", "run": "Running_B", "attack": "1H_Melee_Attack_Slice_Diagonal", "cast": "Spellcasting", "fall": "Death_B"}

    b = Clay("body", 0.0090, 2300)
    legs(b, J, "skin", (0.090, 0.066, 0.058))
    b.add(ell(0, 0.01, 0.50, 0.195, 0.160, 0.13), "trouser", "hips", k=0.05)
    kn = J["lowerleg.l"][2]
    b.wrap(fn(lambda p: kn - 0.03 + 0.022 * np.sin(np.arctan2(p[:, 1], np.abs(p[:, 0]) - 0.17) * 5) - p[:, 2]), 0.024, "trouser", r=0.006)
    bare_feet(b, J, "skin", 1.12)
    b.add(lathe([(0.52, 0.185), (0.66, 0.180), (0.86, 0.215), (1.02, 0.235), (1.14, 0.19), (1.21, 0.09)], sy=0.78).bump(
        lambda p: np.sin(p[:, 2] * 45 + 4 * noise(p, 6, 2)), 0.004), "jersey", spine_pull(J), k=0.02)
    b.add(ell(0, 0.09, 1.08, 0.20, 0.13, 0.13), "jersey", "chest", k=0.06)
    sleeve(b, J, "jersey", (0.092, 0.080, 0.085), to=0.42, inside="skin_dk", folds=0.005)
    arms(b, J, "skin", (0.066, 0.056, 0.054), k=0.0)
    rope_ring(b, 0, 0, 0.575, 0.205, 0.022, "rope", "hips", sy=0.82, turns=2)
    b.add(tube([(0.07, -0.180, 0.56), (0.10, -0.215, 0.48), (0.09, -0.205, 0.38)], [0.018, 0.017, 0.022]), "rope", "hips")
    neck(b, J, 0.066, y=-0.03)
    b.add(torus(0, -0.025, 1.205, 0.115, 0.040, sy=0.92, tall=0.8), "kerchief", "chest", k=0.01)
    b.add(ell(0.03, -0.165, 1.165, 0.034), "kerchief", "chest", k=0.01)
    b.add(tube([(0.03, -0.17, 1.16), (0.075, -0.215, 1.08), (0.06, -0.225, 0.99)], [0.022, 0.032, 0.010], flat=((0, 1, 0), 1.8)), "kerchief", "chest")
    b.add(tube([(0.03, -0.17, 1.16), (0.00, -0.215, 1.09), (-0.03, -0.225, 1.03)], [0.022, 0.028, 0.010], flat=((0, 1, 0), 1.8)), "kerchief", "chest")
    barnacles(b, [(0.18, 0.16, 1.05)], "chest", size=0.026, seed=1)
    s.pieces.append(b)

    o = (0, J["head"][1] - 0.02, J["head"][2] + 0.195)
    h = Clay("head", 0.0075, 1500)
    head(h, o, 0.98, jaw=0.92, nose=1.25, gaunt=1, eye_size=1.22, brow=1.0, mouth="mouth", tilt=0.5)
    # a knitted cap, rolled at the brim, slumped to one side
    h.add(ell(0, o[1] + 0.035, o[2] + 0.085, 0.222, 0.228, 0.190).within(half((0, o[1], o[2] + 0.085), (0, -0.25, -1))), "cap", "head", k=0.01)
    h.add(ell(0.07, o[1] + 0.10, o[2] + 0.255, 0.115, 0.115, 0.085), "cap", "head", k=0.08)
    h.add(torus(0, 0, 0, 0.215, 0.034, sy=1.04).bump(lambda p: np.sin(np.arctan2(p[:, 1], p[:, 0]) * 34), 0.004).at(0, o[1] + 0.03, o[2] + 0.095, rx=-14), "cap", "head", k=0.01)
    for i, a in enumerate((150, 185, 60, 20, 100)):  # weed for hair
        x, y = 0.19 * math.cos(math.radians(a)), 0.19 * math.sin(math.radians(a))
        h.add(tube([(x, o[1] + 0.03 + y, o[2] + 0.06), (x * 1.18, o[1] + 0.05 + y * 1.1, o[2] - 0.06), (x * 1.12, o[1] + 0.05 + y * 1.15, o[2] - 0.17 - 0.03 * (i % 3))], [0.034, 0.030, 0.008]), "weed", "head", k=0.012)
    s.pieces.append(h)

    hd = Clay("hands", 0.0080, 700)
    hand(hd, J, "skin", 1.10)
    s.pieces.append(hd)

    g = Clay("pin", 0.0075, 450, frame=("handslot.r", RIGHT), bone="handslot.r")  # a belaying pin the size of a club
    g.add(lathe([(-0.20, 0.030), (-0.16, 0.036), (0.02, 0.027), (0.12, 0.030), (0.16, 0.056), (0.20, 0.050), (0.42, 0.062), (0.56, 0.056), (0.62, 0.030)], r=0.004), "wood")
    g.add(torus(0, 0, 0.47, 0.060, 0.012), "iron")
    g.add(torus(0, 0, 0.27, 0.053, 0.011), "iron")
    s.pieces.append(g)
    return s


# ------------------------------------------------------------------ the Tide Crier

def crier(rig):
    rig.reshape({**legs_longer(0.05), "upperarm.*": {"by": (0.03, 0, 0)}, "head": {"by": (0, -0.02, 0.01)}})
    J = rig.J
    s = Spec("crier", 2.0, 1.74)
    hz = J["hips"][2]
    s.mats = usual(
        coat=Mat("#c8922c", lo="#5b3426", hi="#ffd36e", blotch=0.6, edge=0.4, damp=0.20),
        lining=Mat("#7c2f33", lo="#341424", hi="#b9574a", edge=0.3), vest=Mat("#efe6cb", lo="#86908a", hi="#fffdf0", edge=0.3),
        hat=Mat("#2a2f3d", lo="#0f121e", hi="#667083", edge=0.5, blotch=0.5), trouser=Mat("#40444f", lo="#181b28", hi="#7f8790", damp=0.2),
        plume=Mat("#c04a3a", lo="#5a1c28", hi="#ff9a72", grain=(9, 9, 50, 0.4)), page=Mat("#e9dfbd", lo="#9a8b6b", hi="#fffbe4", fn=script),
        hair=Mat("#ccd2c4", lo="#6d8386", hi="#ffffff", grain=(14, 14, 50, 0.35)))
    s.lean = {"chest": (-7, 0, 0), "head": (-6, 0, 0)}
    s.clips = {"idle": "Idle", "run": "Running_A", "attack": "Spellcast_Shoot", "cast": "Cheer", "fall": "Death_A"}

    b = Clay("body", 0.0090, 2700)
    legs(b, J, "trouser", (0.110, 0.080, 0.072))
    boots(b, J, s=1.0, top=0.25, cuff="strap")
    b.add(lathe([(hz + 0.02, 0.21), (hz + 0.14, 0.275), (hz + 0.28, 0.285), (hz + 0.44, 0.245), (hz + 0.58, 0.205), (hz + 0.68, 0.10)], sy=0.92, y=-0.02), "vest", spine_pull(J), k=0.03)
    for i in range(5):
        b.add(ell(0, -0.262 + 0.004 * (i - 1.5) ** 2 * 2.2, hz + 0.12 + 0.082 * i, 0.021, 0.014, 0.021), "brass", spine_pull(J))
    pull = coat_pull(J, hz + 0.10, 0.16, 0.7)
    coat = lathe([(0.20, 0.385), (0.36, 0.345), (hz + 0.08, 0.300), (hz + 0.28, 0.318), (hz + 0.46, 0.290), (hz + 0.60, 0.245), (hz + 0.69, 0.13)], sy=0.92, folds=(6, 0.030), seed=1)
    gap = fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.10 - 0.22 * np.clip(hz + 0.40 - p[:, 2], 0, 1) - 0.10 * np.clip(p[:, 2] - hz - 0.40, 0, 1), p[:, 1] + 0.02) * 0.9, (-0.6, -0.9, 0), (0.6, 0, 2))
    cs = Clay("coat", 0.0092, 1700)
    cs.add(coat.shell(0.016).cut(gap), "coat", pull)
    cs.paint(coat.grow(-0.006), "lining")
    cs.wrap(gap.grow(0.028).within(fn(lambda p: -coat.d(p) - 0.004)), 0.009, "brass", r=0.004)
    cs.wrap(slab((0, 0, 0.228), (0, 0, 1), 0.032).within(fn(lambda p: -coat.d(p) - 0.004)), 0.009, "brass", r=0.004)
    cp = lathe([(hz + 0.42, 0.375), (hz + 0.54, 0.345), (hz + 0.64, 0.255), (hz + 0.71, 0.14)], sy=0.80, folds=(8, 0.012))
    cs.add(cp.shell(0.015).cut(fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.09, p[:, 1]), (-0.6, -0.9, 0), (0.6, 0, 3))), "coat", "chest")
    cs.wrap(slab((0, 0, hz + 0.434), (0, 0, 1), 0.034), 0.008, "brass", r=0.004)
    s.pieces += [b, cs]

    a = Clay("arms", 0.0088, 1200)
    sleeve(a, J, "coat", (0.105, 0.088, 0.100), to=0.80, inside="vest", folds=0.006)
    w = J["wrist.l"]
    a.add(cap((w[0] - 0.115, 0, w[2]), (w[0] - 0.03, 0, w[2]), 0.112, 0.122).within(slab((w[0] - 0.07, 0, 0), (1, 0, 0), 0.10)).sym(), "lining", "lowerarm.*")
    a.wrap(slab((w[0] - 0.112, 0, 0), (1, 0, 0), 0.024).sym(), 0.008, "brass", r=0.004)
    a.add(cap((w[0] - 0.05, 0, w[2]), (w[0] + 0.01, 0, w[2]), 0.070, 0.056).sym(), "vest", "lowerarm.*")
    hand(a, J, "skin", 1.12)
    s.pieces.append(a)

    # his mouth is wide open: he has been shouting for a hundred years
    o = (0, J["head"][1] - 0.015, J["head"][2] + 0.205)
    h = Clay("head", 0.0075, 1900)
    neck(h, J, 0.085)
    head(h, o, 1.0, jaw=1.15, nose=1.35, cheek=1.5, eye_size=1.0, brow_mat="hair", mouth=None, ears=False, tilt=0.8)
    h.add(ell(0, o[1] - 0.10, o[2] - 0.20, 0.120, 0.115, 0.085), "skin", "head", k=0.05)
    h.sub(ell(0, o[1] - 0.215, o[2] - 0.150, 0.074, 0.085, 0.070), "mouth", k=0.015)
    h.add(box(0, o[1] - 0.190, o[2] - 0.102, 0.075, 0.03, 0.022, 0.006), "vest", "head")
    for m in (-1, 1):  # side curls and whiskers
        for dz, r in ((0.02, 0.060), (-0.085, 0.056)):
            h.add(cap((0.195 * m, o[1] - 0.045, o[2] + dz), (0.195 * m, o[1] + 0.10, o[2] + dz), r), "hair", "head")
    h.add(ell(0, o[1] + 0.075, o[2] + 0.03, 0.210, 0.185, 0.20), "hair", "head", k=0.01)
    # lace at the throat
    for i in range(3):
        h.add(ell(0, o[1] - 0.13 - 0.030 * i, o[2] - 0.275 - 0.055 * i, 0.085 - 0.006 * i, 0.034, 0.045).bump(lambda p: np.sin(p[:, 0] * 90), 0.008), "vest", "chest")
    # a tall hat, brim and all, with a red plume
    z = o[2] + 0.130
    hatM = dict(rx=-10)
    h.add(lathe([(-0.018, 0.330), (0.0, 0.345), (0.018, 0.335)], sy=1.0, smooth=False, r=0.012).at(0, o[1] + 0.03, z, **hatM), "hat", "head")
    h.add(lathe([(0.0, 0.215), (0.10, 0.200), (0.24, 0.215), (0.30, 0.235), (0.31, 0.225)], r=0.012).at(0, o[1] + 0.03, z, **hatM), "hat", "head", k=0.02)
    h.add(lathe([(0.02, 0.222), (0.08, 0.215)], smooth=False, r=0.006).at(0, o[1] + 0.03, z, **hatM), "brass", "head")
    h.wrap(lathe([(-0.03, 0.40), (0.03, 0.40)], smooth=False).cut(lathe([(-0.05, 0.318), (0.05, 0.318)], smooth=False)).at(0, o[1] + 0.03, z, **hatM), 0.008, "brass", r=0.004)
    h.add(tube([(0.21, o[1] + 0.03, z + 0.07), (0.265, o[1] + 0.07, z + 0.22), (0.26, o[1] + 0.16, z + 0.36), (0.20, o[1] + 0.29, z + 0.40)], [0.022, 0.050, 0.060, 0.012], flat=((1, 0, 0), 1.6)).bump(
        lambda p: np.sin((p[:, 2] + p[:, 1]) * 70), 0.007), "plume", "head")
    s.pieces.append(h)

    # right hand: the bell
    g = Clay("bell", 0.0080, 1000, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(lathe([(-0.13, 0.034), (-0.10, 0.042), (0.05, 0.026), (0.16, 0.034), (0.20, 0.028)]), "wood")
    bell = lathe([(0.20, 0.075), (0.25, 0.125), (0.36, 0.150), (0.48, 0.185), (0.55, 0.245), (0.575, 0.255)], r=0.010)
    g.add(bell, "brass", k=0.01)
    g.add(torus(0, 0, 0.42, 0.166, 0.011), "brass", k=0.006)
    g.sub(lathe([(0.32, 0.03), (0.40, 0.125), (0.50, 0.170), (0.62, 0.245)]), "iron")
    g.add(cap((0, 0, 0.38), (0.03, 0, 0.56), 0.016), "iron")
    g.add(ell(0.032, 0, 0.585, 0.046), "iron")
    s.pieces.append(g)

    # left hand: the hours, on a scroll that trails
    gx = J["handslot.l"][0]
    gz = J["handslot.l"][2]
    s.extra.append(dict(name="scroll", parent="hand.l", head=(gx, 0, gz - 0.03), tail=(gx, 0, gz - 0.42), stiff=8.0, damp=4.0, weight=9.0, limit=100))
    n = Clay("scroll", 0.0075, 700, solo=True, bone="scroll")
    n.add(cap((gx, -0.19, gz), (gx, 0.19, gz), 0.040), "page", "hand.l")
    for m in (-1, 1):
        n.add(cap((gx, 0.19 * m, gz), (gx, 0.235 * m, gz), 0.020), "wood", "hand.l")
        n.add(ell(gx, 0.245 * m, gz, 0.030), "brass", "hand.l")
    n.add(fn(lambda p: np.maximum(np.maximum(np.abs(p[:, 0] - gx - 0.042 - 0.025 * np.sin((gz - p[:, 2]) * 13)) * 0.94 - 0.009, np.abs(p[:, 1]) - 0.165 - 0.006 * np.sin(p[:, 2] * 60)),
                                     np.maximum(p[:, 2] - gz, gz - 0.45 - p[:, 2])), (gx - 0.05, -0.18, gz - 0.46), (gx + 0.10, 0.18, gz + 0.01)), "page",
          lambda p: {"hand.l": smoothstep(gz - 0.10, gz, p[:, 2]), "scroll": 1 - smoothstep(gz - 0.10, gz, p[:, 2])})
    n.add(lathe([(-0.010, 0.050), (0.010, 0.046)], smooth=False, folds=(7, 0.006), even=True, r=0.006).at(gx + 0.048, 0.05, gz - 0.40, ry=90), "plume")
    s.pieces.append(n)
    return s


def script(p, n, c):
    """Lines of writing."""
    row = np.abs((p[:, 2] / 0.052) % 1.0 - 0.5) * 0.052
    word = noise(np.stack([np.zeros(len(p)), p[:, 1], np.floor(p[:, 2] / 0.052)], 1).astype(np.float32), (1, 34, 7.7), 2)
    k = smoothstep(0.010, 0.006, row) * smoothstep(-0.15, 0.05, word) * smoothstep(0.140, 0.125, np.abs(p[:, 1]))
    return _mix(c, rgb("#4a3a34"), 0.8 * k)


# ------------------------------------------------------------------ the Shipwright's Mate

def mate(rig):
    rig.reshape({"upperarm.*": {"by": (0.085, 0, 0.01)}, "lowerarm.*": (1.08, 1, 1), "wrist.*": (1.08, 1, 1), "head": {"by": (0, -0.085, -0.03)}, "upperleg.*": {"by": (0.015, 0, 0)}})
    J = rig.J
    s = Spec("mate", 2.34, 1.65)
    tar = rgb("#191820")

    def tarred(p, n, c):
        x = np.abs(p[:, 0]) + 0.05 * noise(p, 14, 3, 2)
        e, w = J["lowerarm.l"][0], J["wrist.l"][0]
        return _mix(c, tar + 0.16 * (np.clip(n[:, 2], 0, 1) ** 3)[:, None], 0.92 * smoothstep(e, w - 0.05, x))

    def mark(p, n, c):  # a shipyard's mark, daubed on the tarred boards in white
        x, z = p[:, 0], p[:, 2] - 0.02
        r = np.hypot(x, z)
        ring = np.abs(r - 0.235) - 0.026
        bars = np.minimum(np.abs(x + z) * 0.707, np.abs(x - z) * 0.707) - 0.024
        d = np.minimum(ring, np.maximum(bars, r - 0.235)) + 0.012 * noise(p, 18, 4, 2)
        k = smoothstep(0.004, -0.004, d) * smoothstep(-0.45, 0.0, noise(p, 24, 7, 2) + 0.25)
        return _mix(c, rgb("#e6dcc0") * (0.85 + 0.2 * noise(p, 10, 8))[:, None], k * (p[:, 1] < 0.02))
    s.mats = usual(
        skin=drowned_skin("#8ba390", fn=tarred),
        shirt=Mat("#6b5a4a", lo="#29232a", hi="#a99276", blotch=0.6, edge=0.4), trouser=Mat("#393338", lo="#15131b", hi="#716a6a", blotch=0.6, damp=0.22),
        apron=Mat("#54362a", lo="#1d1219", hi="#96623f", blotch=0.8, edge=0.8, edge_col="#c99263", alt="#1b191f", alt_amt=0.36, alt_freq=6),
        scarf=Mat("#e0732c", lo="#6e2a22", hi="#ffb765", blotch=0.4, edge=0.3),
        tar=Mat("#302c31", lo="#0f0d14", hi="#6b6f7a", blotch=0.4, edge=0.7, edge_col="#8a8580", grain=(26, 26, 3, 0.25), fn=mark),
        log=Mat("#8a6a4a", lo="#3a2a26", hi="#c9a878", grain=(30, 4, 30, 0.35), blotch=0.3, edge=0.6))
    s.lean = {"spine": (6, 0, 0), "chest": (9, 0, 0), "head": (-15, 0, 0)}
    s.clips = {"idle": "Blocking", "run": "Running_C", "attack": "1H_Melee_Attack_Chop", "cast": ("1H_Melee_Attack_Chop", 0.33, 2.0), "hit": "Block_Hit", "fall": "Death_B"}

    b = Clay("body", 0.0095, 2600)
    legs(b, J, "trouser", (0.150, 0.112, 0.100), folds=0.006)
    boots(b, J, s=1.15, top=0.21, cuff="strap")
    b.add(ell(0, 0.01, 0.50, 0.255, 0.210, 0.16), "trouser", "hips", k=0.08)
    b.add(lathe([(0.47, 0.25), (0.60, 0.295), (0.76, 0.300), (0.95, 0.325), (1.10, 0.32), (1.20, 0.21), (1.25, 0.11)], sy=0.82).bump(
        lambda p: np.sin(p[:, 2] * 40 + 3 * noise(p, 5, 2)), 0.004), "shirt", spine_pull(J), k=0.05)
    b.add(ell(0.13, 0.06, 1.13, 0.17, 0.17, 0.14).sym(), "shirt", "chest", k=0.08)
    sleeve(b, J, "shirt", (0.150, 0.130, 0.128), to=0.05, inside="skin_dk", folds=0.007)
    arms(b, J, "skin", (0.120, 0.098, 0.094), k=0.0)
    ap = fn(lambda p: np.maximum(np.abs(p[:, 0]) - np.interp(p[:, 2], [0.45, 0.75, 1.08], [0.27, 0.235, 0.15]), p[:, 1] + 0.05), (-0.5, -0.9, 0.5), (0.5, 0.0, 1.09))
    b.wrap(ap.within(slab((0, 0, 0.79), (0, 0, 1), 0.58)), 0.022, "apron", r=0.010)
    sk = lathe([(0.20, 0.33), (0.36, 0.31), (0.55, 0.285), (0.62, 0.285)], sy=0.84, folds=(6, 0.018), seed=4)
    b.add(sk.shell(0.014).within(fn(lambda p: np.maximum(np.abs(p[:, 0]) - 0.225, p[:, 1] + 0.10), (-0.4, -0.6, 0.1), (0.4, -0.05, 0.7))), "apron", skirt(J, 0.60, 0.15, 0.8))
    b.wrap(slab((0, 0, 0.575), (0, 0.05, 1), 0.060), 0.020, "strap", r=0.008)
    b.add(box(0, -0.272, 0.575, 0.10, 0.03, 0.09, 0.012), "brass", "hips")
    neck(b, J, 0.11, y=-0.07)
    # hanks of oakum at his belt
    for i, a in enumerate((25, 155, 200)):
        x, y = 0.30 * math.cos(math.radians(a)), 0.25 * math.sin(math.radians(a))
        b.add(tube([(x, y, 0.57), (x * 1.13, y * 1.13, 0.47), (x * 1.10, y * 1.1, 0.33)], [0.035, 0.058, 0.022]).bump(lambda p: np.sin(p[:, 0] * 120) * np.sin(p[:, 1] * 120), 0.008), "rope", "hips")
    s.pieces.append(b)
    hd = Clay("hands", 0.0080, 800)
    hand(hd, J, "skin", 1.36)
    s.pieces.append(hd)

    o = (0, J["head"][1] - 0.03, J["head"][2] + 0.195)
    h = Clay("head", 0.0076, 1500)
    head(h, o, 1.0, jaw=1.35, nose=1.3, brow=1.7, cheek=1.0, eye_size=0.95, tilt=-0.8)
    for m in (-1, 1):
        h.add(cap((0.055 * m, o[1] - 0.185, o[2] - 0.145), (0.060 * m, o[1] - 0.200, o[2] - 0.095), 0.016, 0.006), "barnacle", "head")
    scarf = ell(0, o[1] + 0.02, o[2] + 0.055, 0.232, 0.240, 0.205).within(half((0, o[1], o[2] + 0.095), (0, -0.28, -1)))
    h.add(scarf.bump(lambda p: np.sin((p[:, 2] + p[:, 1]) * 55 + 3 * noise(p, 6, 8)), 0.004), "scarf", "head", k=0.006)
    h.add(torus(0, 0, 0, 0.228, 0.022, sy=1.05).at(0, o[1] + 0.02, o[2] + 0.095, rx=-16), "scarf", "head", k=0.012)
    h.add(ell(0.03, o[1] + 0.255, o[2] + 0.02, 0.045), "scarf", "head", k=0.01)
    for m, l in ((-1, 0.16), (1, 0.22)):
        h.add(tube([(0.03, o[1] + 0.26, o[2] + 0.02), (0.03 + 0.06 * m, o[1] + 0.32, o[2] - 0.05), (0.03 + 0.07 * m, o[1] + 0.32, o[2] - l)], [0.022, 0.040, 0.012], flat=((0, 1, 0), 1.8)), "scarf", "head")
    s.pieces.append(h)

    # left arm: half a deck, tarred black
    sh = Clay("shield", 0.0085, 1500, frame=("handslot.l", SHIELD), bone="handslot.l")
    def dome(p):  # noqa: E306
        return p[:, 1] - 0.30 * (p[:, 0] ** 2) - 0.12 * p[:, 2] ** 2
    outline = plate([(-0.36, -0.52), (0.36, -0.55), (0.40, 0.10), (0.37, 0.50), (0.12, 0.60), (-0.16, 0.56), (-0.39, 0.52), (-0.40, 0.0)], 2.0, 0.02)
    def boards(p):  # noqa: E306
        g = np.abs((p[:, 0] / 0.155 + 0.5) % 1.0 - 0.5) * 0.155
        return np.maximum(np.abs(dome(p)) - 0.030 + 0.016 * smoothstep(0.012, 0.0, g), outline.d(p)) * 0.9
    sh.add(fn(boards, (-0.42, -0.06, -0.58), (0.42, 0.16, 0.63)), "tar")
    for z in (-0.36, 0.40):  # iron straps across, and their bolts
        sh.wrap(box(0, 0, z, 0.90, 0.5, 0.085, 0.01).within(half((0, 0.03, 0), (0, 1, 0))), 0.016, "iron", r=0.004)
        for x in (-0.31, -0.155, 0.0, 0.155, 0.31):
            sh.add(ell(x, 0.30 * x * x + 0.12 * z * z - 0.046, z, 0.024, 0.018, 0.024), "iron")
    sh.steps = [(op, sh_.at(0, -0.02, 0.0), *r) for op, sh_, *r in sh.steps]
    s.pieces.append(sh)

    g = Clay("maul", 0.0080, 700, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(cap((0, 0, -0.26), (0, 0, 0.60), 0.032, 0.030), "wood")
    g.add(lathe([(-0.25, 0.125), (-0.23, 0.135), (0.0, 0.118), (0.23, 0.135), (0.25, 0.125)], r=0.012).at(0, 0, 0.58, rx=90), "log")
    for y in (-0.185, 0.185):
        g.add(lathe([(-0.028, 0.140), (0.028, 0.140)], smooth=False, r=0.008).at(0, y, 0.58, rx=90), "iron")
    rope_ring(g, 0, 0, 0.36, 0.035, 0.014, "rope", "handslot.r", turns=3)
    s.pieces.append(g)
    return s


# ------------------------------------------------------------------ the Dredger

def dredger(rig):
    rig.reshape({**legs_longer(0.03), "upperarm.*": {"by": (0.055, 0, 0.01)}, "lowerarm.*": (1.12, 1, 1), "wrist.*": (1.12, 1, 1), "head": {"by": (0, -0.03, -0.01)}})
    J = rig.J
    s = Spec("dredger", 2.25, 1.72)
    hz = J["hips"][2]
    s.mats = usual(
        suit=Mat("#5e7b4f", lo="#1f3532", hi="#a9c07d", blotch=0.7, edge=0.6, edge_col="#d2d79d", damp=0.25, alt="#3b5a3f", alt_amt=0.2),
        copper=Mat("#a9653c", lo="#46262b", hi="#eeb077", alt="#58a48f", alt_amt=0.34, alt_freq=8, edge=1.0, edge_col="#ffd9a3", blotch=0.5),
        glass=Mat("#6df0dc", glow="#5fe3d0", glow_amt=0.9), canvas=Mat("#8f8260", lo="#3c3a37", hi="#c9bb8c", blotch=0.6, edge=0.4),
        glove=Mat("#4a3a33", lo="#191519", hi="#87705c", edge=0.6))
    s.lean = {"spine": (5, 0, 0), "chest": (7, 0, 0), "head": (-10, 0, 0)}
    s.clips = {"idle": "Idle_Combat", "run": "Running_C", "attack": "1H_Melee_Attack_Slice_Horizontal", "cast": "Throw", "fall": "Death_A"}

    b = Clay("body", 0.0092, 2100)
    legs(b, J, "suit", (0.140, 0.110, 0.105), folds=0.009)
    boots(b, J, "glove", s=1.22, top=0.20, cuff="strap", toe="iron")
    b.add(ell(0, 0.0, hz + 0.09, 0.225, 0.185, 0.15), "suit", "hips", k=0.08)
    b.add(lathe([(hz + 0.05, 0.215), (hz + 0.20, 0.245), (hz + 0.40, 0.265), (hz + 0.58, 0.270), (hz + 0.70, 0.19), (hz + 0.76, 0.11)], sy=0.84).bump(
        lambda p: np.sin(p[:, 2] * 46 + 3 * noise(p, 5, 2)), 0.007), "suit", spine_pull(J), k=0.05)
    sleeve(b, J, "suit", (0.125, 0.108, 0.100), to=0.90, folds=0.010, trim="strap")
    b.wrap(slab((0, 0, hz + 0.135), (0, 0, 1), 0.075), 0.020, "strap", r=0.008)
    for a in (-90, -50, -130, -10, 190):  # lead weights on the belt
        x, y = 0.262 * math.cos(math.radians(a)), 0.225 * math.sin(math.radians(a))
        b.add(box(0, 0, 0, 0.085, 0.045, 0.105, 0.012).at(x, y, hz + 0.135, rz=a + 90), "iron", "hips")
    # the copper collar, bolted
    b.add(lathe([(hz + 0.56, 0.315), (hz + 0.60, 0.318), (hz + 0.70, 0.250), (hz + 0.76, 0.190), (hz + 0.82, 0.185)], sy=0.88, r=0.008), "copper", "chest")
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        b.add(ell(0.300 * math.cos(a), 0.264 * math.sin(a), hz + 0.625, 0.025), "copper", "chest")
    # a creel of shells on his back
    k = Clay("creel", 0.0092, 800)
    k.add(lathe([(-0.19, 0.125), (-0.16, 0.165), (0.05, 0.185), (0.19, 0.170), (0.21, 0.185)], sy=0.80, r=0.01).bump(
        lambda p: np.sign(np.sin(p[:, 2] * 95)) * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 16) * 0.9, 0.009).at(0, 0.30, hz + 0.42), "canvas", "chest")
    rng = np.random.default_rng(3)
    for i in range(7):
        k.add(ell(rng.uniform(-0.10, 0.10), 0.30 + rng.uniform(-0.07, 0.07), hz + 0.65, 0.058, 0.050, 0.030).at(0, 0, 0.0), "barnacle" if i % 2 else "iron", "chest")
    weed(k, [(0.14, 0.40, hz + 0.63), (0.19, 0.47, hz + 0.50), (0.17, 0.47, hz + 0.33), (0.20, 0.46, hz + 0.20)], "chest", "weed", 0.034)
    weed(k, [(-0.12, 0.43, hz + 0.63), (-0.15, 0.49, hz + 0.46), (-0.11, 0.48, hz + 0.28)], "chest", "weed", 0.030)
    weed(b, [(-0.20, -0.17, hz + 0.68), (-0.215, -0.265, hz + 0.54), (-0.18, -0.255, hz + 0.38), (-0.20, -0.25, hz + 0.27)], "chest", "weed", 0.030)
    s.pieces.append(k)
    barnacles(b, [(0.22, -0.20, hz + 0.66)], "chest", size=0.028, seed=4)
    s.pieces.append(b)
    hd = Clay("hands", 0.0080, 800)
    hand(hd, J, "glove", 1.30)
    s.pieces.append(hd)

    # the helmet
    o = (0, J["head"][1] - 0.01, J["head"][2] + 0.200)
    h = Clay("head", 0.0076, 1700, bone="head")
    h.glow_reach = 0.07
    h.add(ell(0, o[1], o[2] + 0.01, 0.262, 0.262, 0.250), "copper")
    h.add(lathe([(-0.24, 0.215), (-0.20, 0.225), (-0.15, 0.20)], smooth=False, r=0.01).at(0, o[1], o[2]), "copper", k=0.01)
    for rx, rz, r, m in ((90, 0, 0.128, "f"), (90, 78, 0.082, "s"), (90, -78, 0.082, "s"), (35, 0, 0.075, "t")):
        # each window: a rim, a pane, bars
        ring = torus(0, 0, 0, r, 0.028).at(0, 0, 0.247)
        pane = ell(0, 0, 0.232, r, r, 0.030)
        h.add(ring.at(0, o[1], o[2] + 0.005, rx=rx, rz=rz), "copper", k=0.008)
        h.add(pane.at(0, o[1], o[2] + 0.005, rx=rx, rz=rz), "glass")
        if m == "f":
            for q in (0, 60, 120):
                h.add(cap((-r, 0, 0.272), (r, 0, 0.272), 0.0115).at(rz=q).at(0, o[1], o[2] + 0.005, rx=rx, rz=rz), "copper")
            for q in range(6):
                h.add(ell(r * math.cos(q * 1.047), r * math.sin(q * 1.047), 0.276, 0.017).at(0, o[1], o[2] + 0.005, rx=rx, rz=rz), "copper")
    h.add(tube([(0.10, o[1] + 0.20, o[2] + 0.12), (0.17, o[1] + 0.31, o[2] + 0.13), (0.22, o[1] + 0.36, o[2] - 0.02), (0.16, o[1] + 0.33, o[2] - 0.24)], 0.030).bump(lambda p: np.sin((p[:, 2] - p[:, 0]) * 150), 0.006), "strap")
    h.add(torus(0, 0, 0, 0.05, 0.016).at(0, o[1] + 0.03, o[2] + 0.285, rx=90), "copper")
    barnacles(h, [(-0.17, o[1] + 0.06, o[2] + 0.19)], "head", size=0.030, seed=2)
    s.pieces.append(h)

    # right hand: a grapple with four flukes, on its chain
    g = Clay("grapple", 0.0078, 1100, frame=("handslot.r", RIGHT), bone="handslot.r")
    g.add(cap((0, 0, -0.14), (0, 0, 0.56), 0.034, 0.030), "iron")
    for i in range(4):
        a = math.pi / 2 * i + 0.785
        c, q = math.cos(a), math.sin(a)
        g.add(tube([(0, 0, 0.54), (0.09 * c, 0.09 * q, 0.62), (0.20 * c, 0.20 * q, 0.56), (0.245 * c, 0.245 * q, 0.42), (0.225 * c, 0.225 * q, 0.34)], [0.036, 0.036, 0.034, 0.028, 0.005]), "iron", k=0.015)
    g.add(ell(0, 0, 0.56, 0.058), "iron", k=0.02)
    g.add(torus(0, 0, 0, 0.045, 0.014).at(0, 0, -0.18, rx=90), "iron")
    s.pieces.append(g)

    # its chain, looped from the left hand
    gx, gz = J["handslot.l"][0], J["handslot.l"][2]
    s.extra.append(dict(name="chain", parent="hand.l", head=(gx, 0, gz), tail=(gx, 0, gz - 0.42), stiff=3.0, damp=2.5, weight=14.0, limit=110))
    n = Clay("chain", 0.0075, 900, solo=True, bone="chain")
    for k_ in range(2):
        N = 11
        for i in range(N):
            t = 2 * math.pi * i / N
            x, z = gx + (0.105 - 0.02 * k_) * math.sin(t), gz - 0.19 - 0.02 * k_ + (0.20 - 0.02 * k_) * math.cos(t)
            way = (0.105 * math.cos(t), 0.0, -0.20 * math.sin(t))
            from sdf import Placed as PP
            link = torus(0, 0, 0, 0.026, 0.0115).at(rx=90, rz=90 * (i % 2))
            n.add(PP(link, aim(way) if abs(way[0]) + abs(way[2]) > 1e-6 else np.eye(3, dtype=np.float32), V(x, -0.035 + 0.07 * k_, z), 1.25), "iron")
    s.pieces.append(n)
    return s


# ------------------------------------------------------------------ Mother Hask's net

def net(rig):
    s = Spec("net", 1.95, 1.95)
    s.mats = usual(cord=Mat("#c9ab72", lo="#5f4a35", hi="#ffe9b4", blotch=0.4, edge=0.4), lead=Mat("#4b5560", lo="#1d2833", hi="#8b99a0", edge=0.7),
                   float=Mat("#d8792f", lo="#7a3320", hi="#ffc06a", blotch=0.4, edge=0.6, edge_col="#ffe2ae"))
    prof = lathe([(-0.30, 0.74), (0.03, 0.70), (0.25, 0.655), (0.70, 0.575), (1.15, 0.475), (1.50, 0.330), (1.72, 0.16), (1.80, 0.05)], folds=(6, 0.035), seed=2)

    def web(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        z = p[:, 2]
        R = np.interp(z, prof.z, prof.rad)
        # as many meshes round at every height, so that they narrow towards the top
        n = 9
        u = a / (2 * math.pi) * n
        v = np.interp(z, [0.0, 0.7, 1.2, 1.5, 1.8], [0.0, 1.75, 3.2, 4.3, 5.8])
        w = np.maximum(2 * math.pi * R / n, 0.02) * 0.62
        d = np.minimum(np.abs((u + v) % 1.0 - 0.5), np.abs((u - v) % 1.0 - 0.5)) * w - 0.0165
        return np.maximum(np.maximum(np.abs(prof.d(p)) - 0.017, d) * 0.85, 0.03 - z)
    n = Clay("net", 0.0100, 3000, solo=True, bone="root")
    n.add(fn(web, V(-0.8, -0.8, 0.0), prof.hi + 0.02), "cord")
    n.add(ell(0, 0, 1.79, 0.075, 0.075, 0.065), "cord", k=0.02)
    n.add(tube([(0, 0, 1.80), (0.03, 0, 1.92), (0.10, 0.02, 1.98), (0.18, 0.02, 1.93)], [0.028, 0.026, 0.024, 0.030]), "cord", k=0.01)
    pts = [((0.70 + 0.035 * math.sin(6 * t)) * math.cos(t), (0.70 + 0.035 * math.sin(6 * t)) * math.sin(t), 0.045) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    n.add(tube(pts, 0.027, closed=True, smooth=3), "cord")
    for i in range(12):
        x, y, z = pts[i * 2]
        n.add(ell(x * 1.03, y * 1.03, 0.060, 0.062, 0.062, 0.058 if i % 3 else 0.070), "lead" if i % 3 else "float")
    for i, t in enumerate((0.5, 2.4, 4.6)):
        n.add(ell(0.56 * math.cos(t), 0.56 * math.sin(t), 0.78 + 0.1 * i, 0.072, 0.072, 0.062), "float")
    s.pieces.append(n)

    def pose(sx, sz, tilt=0.0, turn=0.0):
        # the root bone's own Y runs up the figure
        return Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Diagonal((sx, sz, sx, 1))
    w = lambda t, k=1: math.sin(2 * math.pi * k * t)  # noqa: E731
    s.own = {
        "idle": (48, {"root": lambda t: pose(1 - 0.035 * max(w(t), 0) ** 2 - 0.02 * max(w(t, 2), 0), 1 + 0.02 * w(t), 2.0 * w(t), 1.5 * w(t, 2))}),
        "run": (24, {"root": lambda t: pose(1 - 0.03 * w(t, 2), 1 + 0.03 * w(t, 2), 5 * w(t))}),
        "cast": (24, {"root": lambda t: pose(1 - 0.06 * abs(w(t)), 1 + 0.04 * abs(w(t)))}),
        "attack": (14, {"root": lambda t: pose(1 - 0.14 * math.sin(math.pi * t), 1 + 0.06 * math.sin(math.pi * t))}),
        "hit": (12, {"root": lambda t: pose(1 + 0.10 * math.sin(math.pi * t), 1 - 0.10 * math.sin(math.pi * t), 9 * math.sin(2 * math.pi * t) * (1 - t))}),
        "fall": (16, {"root": lambda t: pose(1 + 0.22 * min(t * 1.6, 1), 1 - 0.90 * min(t * 1.6, 1) ** 2, 0, 25 * t)}),
    }
    return s


CAST = {"deckhand": deckhand, "crier": crier, "mate": mate, "dredger": dredger, "net": net}
