# yards.py: the yards: the Ropewalk, Keel Street, the Timber Yard, the Sawpit and the Dry Dock.
import math

import numpy as np

import common
from common import (W, THICK, SEA, _behind, _hull, barrel_, chain, crate_, door, framing, lantern_, plinth, roof, sack_, window)

PIECES = []
common.PIECES, _keep = PIECES, common.PIECES
piece = common.piece


def log_(p, a, b, r=0.22, col="drift_dk", end="sawdust", seg=9):
    """A felled trunk, bark on, its ends sawn clean."""
    a, b = np.array(a, float), np.array(b, float)
    p.bar(a, b, r, r * 0.93, seg=seg, col=col, tex="wood", cap=False)
    d = (b - a) / np.linalg.norm(b - a)
    x = np.cross(d, [0, 1, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(x, d)
    for c, s, rr in ((a - d * 0.004, -1, r), (b + d * 0.004, 1, r * 0.93)):
        for k, cc in ((1.0, end), (0.62, "drift_lt"), (0.3, end)):
            q = [c + d * s * (1 - k) * 0.01 + (x * math.cos(t) + y * math.sin(t)) * rr * k for t in np.linspace(0, 2 * math.pi, seg + 1)[:-1]]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            p.face(q if np.dot(n, d) * s > 0 else q[::-1], cc, "paint")


# ---------------------------------------------------------------- the Ropewalk

@piece()
def rope_shed(p):
    """A length of the ropewalk: an open shed, three strands running through it from end to end."""
    p.panel(W, 3.3, at=(0, 0, -1.9), col="tar", tex="planks")
    for x in (-2.0, 0.0):
        p.box(0.22, 3.1, 0.22, at=(x + 0.11, 0, -0.12), col="drift_dk", bevel=0.03)
        p.bar([x + 0.11, 2.3, -0.12], [x + 0.75, 3.0, -0.12], 0.06, col="drift_dk", square=True)
        p.box(0.14, 0.12, 1.7, at=(x + 0.11, 1.35, -1.0), col="drift", along="z")
        for k in range(3):
            p.bar([x + 0.11, 1.42, -0.5 - k * 0.45], [x + 0.11, 1.72, -0.5 - k * 0.45], 0.028, col="iron", tex="metal", seg=4)
    for k, (c, r) in enumerate((("rope", 0.06), ("rope", 0.075), ("drift_lt", 0.05))):
        p.tube([[-2 + 4 * t, 1.52 - 0.10 * math.sin(math.pi * ((t * 2) % 1.0)), -0.45 - k * 0.45] for t in np.linspace(0, 1, 9)], r, 6, c)
    p.box(W, 0.22, 0.24, at=(0, 3.05, -0.12), col="drift_dk", bevel=0.02)
    # a lean-to roof, its slates patched
    n = 5
    for i in range(n):
        for j in range(3):
            f = lambda a, b: np.array([(a / n - 0.5) * W, 3.25 + (1 - b / 3) * 0.95 , 0.3 - (1 - b / 3) * 2.3])
            q = [f(i, j), f(i, j + 1), f(i + 1, j + 1), f(i + 1, j)]
            p.face(q, p.shade("roof_green" if (i + j) % 4 else "roof", 0.05), "shingle", [[v[0] / 2.1, -v[2] / 2.0] for v in q])
    p.box(W, 0.07, 0.06, at=(0, 3.19, 0.29), col="drift")


@piece()
def rope_line(p):
    """New rope laid along the floor of the walk, 4 m of it."""
    for k, (z, c) in enumerate(((-0.24, "rope"), (0.0, "drift_lt"), (0.22, "rope"))):
        q = [[-2 + 4 * t, 0.016, z + 0.03 * math.sin(t * 2 * math.pi + k)] for t in np.linspace(0, 1, 7)]
        for a, b in zip(q, q[1:]):
            a, b = np.array(a), np.array(b)
            s = np.array([0, 0, 0.045])
            p.face([a + s, b + s, b - s, a - s], c, "rope", uv=[[a[0] / 0.42, 0], [b[0] / 0.42, 0], [b[0] / 0.42, 0.22], [a[0] / 0.42, 0.22]])
    for x in (-1.0, 1.0):
        p.box(0.10, 0.012, 0.9, at=(x, 0, 0), col="drift_dk", bevel=0.003, along="z")


@piece()
def rope_spinner(p):
    """The great wheel that twisted the strands."""
    for s in (-1, 1):
        p.bar([s * 0.55, 0, 0.12], [0, 1.45, 0.0], 0.07, col="tar", square=True)
    p.box(1.4, 0.12, 0.36, col="tar")
    with p.at(0, 1.45, 0.08, rx=90):
        p.tube([[math.sin(a) * 1.05, 0, math.cos(a) * 1.05] for a in np.linspace(0, 2 * math.pi, 23)[:-1]], 0.075, 6, "drift", "wood", closed=True)
        for k in range(8):
            a = k * math.pi / 4
            p.bar([0, 0, 0], [math.sin(a) * 1.05, 0, math.cos(a) * 1.05], 0.04, col="drift_lt", seg=5)
        p.cyl(0.16, 0.24, at=(0, -0.06, 0), seg=9, col="iron_dk", tex="metal")
        p.tube([[math.sin(a) * 1.1, 0.05, math.cos(a) * 1.1] for a in np.linspace(0, 2 * math.pi, 23)[:-1]], 0.028, closed=True)


@piece()
def hemp(p):
    """Bales of hemp, tied."""
    for x, y, r, s in ((-0.6, 0, 4, 1.0), (0.5, 0, -6, 1.0), (-0.05, 0.56, 12, 0.9)):
        with p.at(x, y, 0, ry=r, s=s):
            p.box(1.0, 0.56, 0.52, col="sawdust", tex="rope", bevel=0.09, along="x", m=0.9)
            for k in (-0.28, 0.28):
                p.box(0.06, 0.58, 0.545, at=(k, 0, 0), col="drift_dk", tex="rope", bevel=0.03)


# ---------------------------------------------------------------- Keel Street

@piece()
def shed_boat(p):
    """A boat-builder's shed, a dinghy half planked inside."""
    p.panel(W, 3.3, at=(0, 0, -2.4), col="tar", tex="planks")
    for s in (-1, 1):
        p.box(0.26, 3.3, 0.26, at=(s * 1.87, 0, -0.13), col="drift_dk", bevel=0.03)
        q = [[s * 1.85, 0, -0.1], [s * 1.85, 0, -2.4], [s * 1.85, 3.3, -2.4], [s * 1.85, 3.3, -0.1]]
        p.face(q if s > 0 else q[::-1], "tar", "planks", both=True)
        p.bar([s * 1.85, 2.4, -0.13], [s * 1.2, 3.1, -0.13], 0.07, col="drift_dk", square=True)
    p.box(W, 0.28, 0.28, at=(0, 3.05, -0.13), col="drift_dk", bevel=0.03)
    with p.at(0.1, 0.55, -1.15):
        _hull(p, 3.2, 1.35, 0.75, "drift_lt", "drift", "drift", n=8, broken=lambda t, s: s > 0 and 0.3 < t < 0.62)
        for i in range(6):
            x = -1.0 + i * 0.36
            p.tube([[x, 0.75, 0.6 * (1 - abs(x) / 2.2)], [x, 0.2, 0.4], [x, 0.02, 0]], 0.03, 4, "drift_lt", "wood")
    for x in (-0.9, 0.9):
        p.box(0.2, 0.56, 1.0, at=(x, 0, -1.15), col="tar")
    roof(p, W, 3.3, 2.7, 1.4, col="roof_red")
    lantern_(p, -1.1, 2.95, -0.4, 1.25)
    p.picture("saw", 0.8, 0.8, at=(0, 3.62, 0.40), r=(-40, 0, 0)) if False else None


@piece()
def shed_forge(p):
    """The shipsmith's: a brick hearth, still red, and anchors against the wall."""
    p.panel(W, 3.4, at=(0, 0, -1.8), col="brick_dk", tex="brick")
    for s in (-1, 1):
        p.box(0.4, 3.4, 1.8, at=(s * 1.8, 0, -0.95), col="brick", tex="brick", bevel=0.03, cut=1.1, along="y")
    p.box(W, 0.3, 0.4, at=(0, 3.1, -0.2), col="tar", bevel=0.03)
    p.box(1.5, 0.85, 0.9, at=(-0.6, 0, -1.3), col="brick", tex="brick", bevel=0.04)
    p.box(1.2, 0.05, 0.7, at=(-0.6, 0.84, -1.3), col="ember", glow=1.0, bevel=0)
    for i in range(6):
        p.rock(0.11, at=(-1.0 + i * 0.16, 0.88, -1.3 + 0.18 * (-1) ** i), col="tar_dk", sub=0)
    p.box(1.7, 1.3, 0.9, at=(-0.6, 2.0, -1.3), col="brick_dk", tex="brick", bevel=0.04, taper=(0.5, 0.7))
    p.box(0.3, 0.5, 0.3, at=(0.75, 0, -0.6), col="tar")
    p.box(0.75, 0.22, 0.26, at=(0.78, 0.5, -0.6), col="iron", tex="metal", bevel=0.05)
    p.bar([0.4, 0.61, -0.6], [0.2, 0.61, -0.6], 0.09, 0.02, col="iron", tex="metal")
    anchor(p, 1.25, 0.05, -0.15, 1.5, -8)
    roof(p, W, 3.35, 2.4, 1.2, col="roof")
    p.box(0.8, 1.6, 0.8, at=(-0.6, 4.0, -1.3), col="brick_dk", tex="brick", bevel=0.05)


def anchor(p, x, y, z, h, tilt=0):
    with p.at(x, y, z, rx=tilt):
        p.box(0.11, h, 0.09, at=(0, 0.08, 0), col="iron", tex="metal", bevel=0.02)
        p.tube([[-0.42 * h, 0.40 * h, 0], [-0.32 * h, 0.14 * h, 0], [0, 0.05, 0], [0.32 * h, 0.14 * h, 0], [0.42 * h, 0.40 * h, 0]], [0.03, 0.06, 0.08, 0.06, 0.03], 6, "iron", "metal")
        p.box(0.66 * h, 0.09, 0.09, at=(0, 0.84 * h, 0), col="drift_dk", bevel=0.02)
        p.tube([[math.sin(a) * 0.11, h + 0.14 + math.cos(a) * 0.11, 0] for a in np.linspace(0, 2 * math.pi, 10)[:-1]], 0.025, 5, "iron", "metal", closed=True)


@piece()
def anchors(p):
    """Anchors, waiting for ships."""
    anchor(p, -0.45, 0, -0.02, 1.9, -9)
    anchor(p, 0.55, 0, 0.08, 1.5, -13)
    p.coil(0.12, 0.3, 3, 0.05, at=(0.05, 0, 0.18))


@piece()
def tar_pot(p):
    """A pitch kettle over a fire that has not gone out."""
    for k in range(3):
        a = 2 * math.pi * k / 3
        p.bar([math.sin(a) * 0.44, 0, math.cos(a) * 0.44], [math.sin(a) * 0.06, 1.35, math.cos(a) * 0.06], 0.035, col="iron", tex="metal")
    p.tube([[0, 1.32, 0], [0, 0.95, 0]], 0.015, 4, "iron", "metal")
    p.lathe([(0.12, 0.38), (0.3, 0.46), (0.36, 0.66), (0.31, 0.84), (0.34, 0.88), (0.29, 0.88), (0.28, 0.80), (0, 0.80)], 11, col="iron_dk", tex="metal", cap=False)
    for i in range(6):
        a = i * 1.05
        p.bar([math.sin(a) * 0.36, 0.03, math.cos(a) * 0.3], [math.sin(a) * 0.05, 0.17, math.cos(a) * 0.05], 0.045, col="tar_dk", seg=5)
    p.lathe([(0.19, 0.03), (0.1, 0.18), (0, 0.32)], 6, col="ember", glow=1.0, cap=False)
    p.lathe([(0.09, 0.05), (0.05, 0.22), (0, 0.36)], 5, col="amber", glow=1.0, cap=False)
    p.bar([0.18, 0.8, 0.05], [0.42, 1.3, 0.22], 0.022, col="drift_lt")


@piece()
def pillar_keel(p):
    """A capstan on a stone bed, its bars shipped, with a cable round it as thick as a leg."""
    p.lathe([(1.02, 0), (1.02, 0.26), (0.95, 0.32)], 10, col="stone_dk", tex="ashlar", smooth=False)
    p.lathe([(0.62, 0.3), (0.56, 0.5), (0.5, 1.4), (0.6, 1.7), (0.74, 1.8), (0.74, 2.15), (0.6, 2.25)], 12, col="drift_dk", tex="planks", smooth=False)
    p.tube([[math.sin(a) * (0.66 + 0.02 * math.sin(a * 2)), 0.5 + a * 0.034, math.cos(a) * (0.66 + 0.02 * math.sin(a * 2))] for a in np.linspace(0, 25, 52)], 0.095, 6)
    for k in range(4):
        with p.at(0, 1.98, 0, ry=45 * k + 12):
            p.bar([-1.0, 0, 0], [1.0, 0, 0], 0.055, col="drift_lt")
    p.lathe([(0.62, 2.25), (0.5, 2.4), (0.16, 2.5), (0.1, 2.9), (0, 2.95)], 10, col="iron", tex="metal", cap=False)
    for k in range(5):
        with p.at(0, 0, 0, ry=72 * k):
            p.bar([0, 0.32, 0.9], [0, 1.2, 0.62], 0.07, col="tar", square=True)


@piece()
def keel_track(p):
    """Where keels are laid: one long tarred baulk let flush into the street, 4 m of it, on broad
    blocks worn pale by a hundred hulls."""
    for i in range(2):
        p.box(1.15, 0.012, 1.9, at=(-1.0 + i * 2.0, 0, 0), col="drift", tex="planks", bevel=0, along="z", vary=0.16)
        p.box(0.10, 0.013, 1.9, at=(-1.0 + i * 2.0 + 0.5, 0, 0), col="tar", bevel=0, along="z")
        p.box(0.10, 0.013, 1.9, at=(-1.0 + i * 2.0 - 0.5, 0, 0), col="tar", bevel=0, along="z")
    p.box(4.0, 0.017, 0.62, at=(0, 0, 0), col="drift_dk", tex="planks", bevel=0, along="x")
    p.box(4.0, 0.0185, 0.12, at=(0, 0, 0), col="iron_dk", tex="metal", bevel=0, along="x")


@piece()
def shavings(p):
    """Curls of planed wood, flat on the floor."""
    for i in range(22):
        with p.at(p.rng.normal(0, 0.42), 0.004 + 0.0006 * i, p.rng.normal(0, 0.32), ry=p.rng.uniform(0, 360)):
            w, l = p.rng.uniform(0.03, 0.05), p.rng.uniform(0.1, 0.3)
            p.face([[-l, 0, -w], [-l * 0.9, 0, w], [l * 0.9, 0, w * 1.2], [l, 0, -w * 0.6]], "sawdust" if i % 3 else "bone", "wood")


# ---------------------------------------------------------------- the Timber Yard

@piece()
def wall_logs(p):
    """Trunks stacked three metres high between stakes, their sawn ends to the yard."""
    y = 0.0
    for j in range(6):
        n = 8 if j % 2 == 0 else 7
        for i in range(n):
            r = 0.262 + p.rng.uniform(-0.03, 0.01)
            x = (i - (n - 1) / 2) * 0.5
            z = p.rng.uniform(-0.16, 0.04)
            log_(p, [x, 0.27 + j * 0.45, z], [x, 0.27 + j * 0.45, -1.9 + z], r, col="drift_dk" if (i + j) % 3 else "tar", seg=8)
    for x in (-1.98, 1.98):
        p.box(0.2, 3.3, 0.2, at=(x, 0, 0.02), r=(0, 0, 0), col="drift", bevel=0.03)
    p.tube([[-1.98, 3.0, 0.1], [0, 2.86, 0.14], [1.98, 3.0, 0.1]], 0.05)


@piece()
def wall_planks(p):
    """Sawn boards in stick, under a tin of shingles."""
    p.box(W, 0.3, 1.7, at=(0, 0, -0.95), col="tar", bevel=0.03, along="x")
    for j in range(10):
        y = 0.32 + j * 0.24
        for k in range(4):
            p.box(W - 0.15 - p.rng.uniform(0, 0.2), 0.15, 0.36, at=(p.rng.uniform(-0.05, 0.05), y, -0.28 - k * 0.42), col=("sawdust", "drift_lt", "drift")[p.rng.integers(3)], bevel=0.012, along="x", vary=0.12, skip="bk" if k else "b")
        for x in (-1.6, 0, 1.6):
            p.box(0.1, 0.07, 1.6, at=(x, y + 0.16, -0.95), col="drift_dk", bevel=0, along="z", skip="kb")
    for x in (-1.9, 1.9):
        p.box(0.16, 3.2, 0.16, at=(x, 0, -0.02), col="tar", bevel=0.02)
    for i in range(3):
        p.box(W / 3 + 0.08, 0.06, 2.3, at=(-1.33 + i * 1.33, 3.15 + 0.03 * (i % 2), -0.9), r=(8, 0, 0), col="roof", tex="shingle", bevel=0.01, along="x")


@piece()
def planks_lean(p):
    """Boards stood against a wall."""
    for i in range(7):
        h = p.rng.uniform(2.2, 3.1)
        p.box(0.3, h, 0.07, at=(-0.95 + i * 0.31, 0, 0.16), r=(-7 - p.rng.uniform(0, 2), 0, p.rng.uniform(-4, 4)), col=("sawdust", "drift_lt", "drift")[i % 3], bevel=0.012, vary=0.12)


@piece()
def log_low(p):
    """Two trunks lying along a wall."""
    log_(p, [-1.7, 0.26, -0.02], [1.6, 0.26, 0.02], 0.26)
    log_(p, [-1.1, 0.66, -0.06], [1.3, 0.62, -0.03], 0.2, "tar")
    for x in (-1.2, 1.2):
        p.box(0.16, 0.2, 0.3, at=(x, 0, 0.16), r=(0, 0, 20), col="drift")
    p.bar([0.4, 0.75, 0.1], [0.75, 1.35, -0.1], 0.025, col="drift_lt")
    p.slab([(0, 0), (0.24, -0.05), (0.26, 0.16), (0, 0.10)], 0.05, at=(0.30, 0.74, 0.12), col="iron", tex="metal")


@piece()
def pillar_timber(p):
    """Baulks stacked crosswise and chained: a tower of seasoned oak."""
    p.box(1.86, 0.18, 1.86, col="tar", tex="planks", bevel=0.03)
    for j in range(8):
        for k in range(3):
            o = (k - 1) * 0.58
            c = ("drift", "drift_lt", "sawdust", "drift_dk")[(j + k * 2) % 4]
            if j % 2:
                p.box(0.5, 0.36, 1.78, at=(o, 0.18 + j * 0.37, 0), col=c, bevel=0.035, along="z", vary=0.12)
            else:
                p.box(1.78, 0.36, 0.5, at=(0, 0.18 + j * 0.37, o), col=c, bevel=0.035, along="x", vary=0.12)
    for s in (-1, 1):
        chain(p, [s * 0.35, 3.18, 0.92], [s * 0.42, 0.25, 0.95], 13, 0.0, 0.045)
        chain(p, [-0.92, 3.18, s * 0.35], [-0.95, 0.25, s * 0.42], 13, 0.0, 0.045)
    p.box(1.2, 0.1, 1.1, at=(0.1, 3.14, 0), r=(0, 14, 0), col="canvas", tex="cloth", bevel=0.03)


@piece()
def sawdust(p):
    """A drift of sawdust, thin as a stain."""
    n = 16
    for i in range(70):
        a, r = p.rng.uniform(0, 6.3), abs(p.rng.normal(0, 0.9))
        k = p.rng.uniform(0.02, 0.07)
        c = np.array([math.cos(a) * r * 1.2, 0.004, math.sin(a) * r * 0.8])
        p.face([c + [-k, 0, k * 0.6], c + [k, 0, k], c + [k * 0.7, 0, -k], c + [-k, 0, -k * 0.7]], "drift", "paint")
    for r, c, y in ((0.85, "drift", 0.005), (0.5, "drift_lt", 0.008)):
        q = [[math.cos(a) * r * (1 + 0.22 * math.sin(a * 3 + r) + 0.1 * math.sin(a * 7)), y, -math.sin(a) * r * 0.7 * (1 + 0.2 * math.sin(a * 4))] for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        for i in range(n):
            p.face([[0, y, 0], q[i], q[(i + 1) % n]], c, "silt")


@piece(ground=False)
def derrick(p):
    """The yard's crane, out over the water, a trunk still on its hook."""
    p.box(1.8, 2.6, 1.8, at=(0, -2.0, 0), col="stone_dk", tex="ashlar", bevel=0.05)
    p.cyl(0.24, 6.4, at=(0, 0.5, 0), r1=0.17, seg=8, col="tar")
    for a in range(4):
        with p.at(0, 0.6, 0, ry=90 * a):
            p.bar([0.75, 0, 0], [0.1, 1.9, 0], 0.08, col="drift_dk", square=True)
    tip = np.array([3.6, 6.3, 0.0])
    p.bar([0.1, 2.6, 0], tip, 0.14, 0.08, col="drift", seg=7)
    p.tube([[0, 6.8, 0], tip], 0.03)
    p.tube([[0, 6.8, 0], [-1.2, 0.6, 0]], 0.03)
    p.tube([tip, tip - [0, 2.8, 0]], 0.028)
    q = tip - [0, 3.4, 0]
    log_(p, q + [-0.3, 0.05, -1.3], q + [0.3, -0.05, 1.3], 0.26)
    p.tube([q + [0, 0.6, 0], q + [-0.16, 0.0, -0.8]], 0.022)
    p.tube([q + [0, 0.6, 0], q + [0.16, 0.0, 0.8]], 0.022)
    lantern_(p, 0.45, 2.6, 0.2, 1.2)


# ---------------------------------------------------------------- the Sawpit

@piece()
def wall_saws(p):
    """The sawyers' shed: pit-saws as long as a man on the wall, a bench below."""
    p.box(W, 3.5, 0.24, at=(0, 0, -0.42), col="drift_dk", tex="planks", bevel=0, cut=1.1, skip="kb", m=1.7)
    for x in (-1.88, 1.88):
        p.box(0.24, 3.7, 0.36, at=(x, 0, -0.16), col="tar", bevel=0.03)
    p.box(W, 0.22, 0.44, at=(0, 3.5, -0.2), col="tar", bevel=0.03)
    for i, (y, l) in enumerate(((2.85, 2.7), (2.25, 2.9), (1.62, 2.4))):
        h = 0.34
        teeth = []
        m = 22
        for k in range(m + 1):
            t = k / m
            teeth.append((-l / 2 + l * t, -0.02 - (0.07 if k % 2 else 0.0)))
        p.slab(teeth + [(l / 2, h * 0.6), (-l / 2, h)], 0.03, at=(0.05 * (i % 2), y - h / 2, -0.2), r=(0, 0, (2, -3, 1)[i]), col="stone_lt", tex="metal", back=False, m=1.0)
        for s in (-1, 1):
            p.bar([s * (l / 2 + 0.02), y - 0.2, -0.19], [s * (l / 2 + 0.06), y + 0.28, -0.19], 0.035, col="leather")
    p.box(3.3, 0.12, 0.5, at=(0, 0.82, 0.0), col="drift", tex="planks", along="x", bevel=0.02)
    for x in (-1.5, 0, 1.5):
        p.box(0.16, 0.82, 0.36, at=(x, 0, 0), col="drift_dk")
    p.box(1.2, 0.14, 0.24, at=(-0.6, 0.94, 0.02), r=(0, 5, 0), col="sawdust", bevel=0.01)
    p.box(0.34, 0.1, 0.1, at=(0.6, 0.94, 0.05), r=(0, -20, 0), col="leather")
    lantern_(p, 1.2, 1.55, 0.05, 1.0)


@piece()
def pillar_saw(p):
    """The saw frame, a trunk stood in it half cut."""
    p.lathe([(1.02, 0), (1.02, 0.16), (0.96, 0.2)], 12, col="tar", tex="planks", smooth=False)
    log_(p, [0, 0.2, 0], [0, 3.1, 0], 0.62, seg=12)
    for s in (-1, 1):
        p.box(0.22, 3.6, 0.24, at=(s * 0.8, 0.1, 0.28), col="drift", bevel=0.03)
        p.bar([s * 0.8, 0.3, -0.5], [s * 0.8, 1.8, 0.2], 0.08, col="drift_dk", square=True)
    p.box(2.0, 0.26, 0.3, at=(0, 3.45, 0.28), col="drift", bevel=0.03)
    p.box(1.9, 0.2, 0.26, at=(0, 0.35, 0.62), col="drift_dk", bevel=0.03)
    teeth = [((0.0 if k % 2 else -0.09), 3.4 - k * 0.12) for k in range(24)]
    p.slab(teeth[::-1] + [(0.3, 3.4), (0.3, 0.64)], 0.035, at=(-0.1, 0, 0.68), col="stone_lt", tex="metal", m=1.0)
    chain(p, [-0.62, 1.1, 0.35], [0.62, 1.1, 0.35], 9, 0.1, 0.045)


@piece()
def saw_pit(p):
    """The pit itself, boarded over with gratings now: dark between the slats, and safe to cross."""
    w, d = 7.0, 2.2
    p.box(w, 0.006, d, col="black", tex="paint", bevel=0, vary=0)
    for s in (-1, 1):
        p.box(w + 0.5, 0.02, 0.28, at=(0, 0, s * (d / 2 + 0.1)), col="drift", bevel=0.006, along="x")
        p.box(0.28, 0.02, d, at=(s * (w / 2 + 0.1), 0, 0), col="drift", bevel=0.006, along="z")
    n = 24
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        if i in (7, 16):
            continue
        p.box(w / n - 0.08, 0.016, d, at=(x, 0, 0), r=(0, p.rng.uniform(-0.8, 0.8), 0), col="drift_dk", bevel=0.004, along="z", vary=0.14)


@piece()
def dust_heap(p):
    p.lathe([(0.8, 0), (0.55, 0.32), (0.22, 0.66), (0, 0.74)], 11, col="sawdust", tex="silt", sy=0.6)
    p.lathe([(0.42, 0), (0.22, 0.26), (0, 0.36)], 9, at=(0.75, 0, 0.08), col="drift_lt", tex="silt", sy=0.8)
    p.bar([-0.25, 0.4, 0.1], [-0.5, 1.5, -0.2], 0.028, col="drift_dk")


# ---------------------------------------------------------------- the Dry Dock

@piece()
def dock_wall(p):
    """The dock's side: stepped stone altars, green to the tide line, with shores wedged on them."""
    for i in range(4):
        p.box(W, 0.92, 0.7, at=(0, i * 0.9, -0.36 - i * 0.24), col="stone" if i > 1 else "stone_dk", tex="ashlar", bevel=0.04, cut=1.1, along="x", skip="kb")
    p.box(W, 0.2, 0.9, at=(0, 3.58, -1.05), col="stone", tex="flags", bevel=0.04)
    p.box(0.24, 3.5, 0.24, at=(-1.7, 0, 0.02), r=(-13, 0, 0), col="drift", bevel=0.03)
    p.box(0.24, 2.6, 0.24, at=(0.9, 0, 0.05), r=(-13, 0, 4), col="drift_dk", bevel=0.03)
    p.weed(1.6, 0.8, at=(0.2, 1.84, -0.24))
    p.weed(1.2, 0.8, at=(-0.9, 0.95, 0.02))
    p.tube([[math.sin(a) * 0.17 + 1.55, 2.35 + math.cos(a) * 0.17, -0.42] for a in np.linspace(0, 2 * math.pi, 11)[:-1]], 0.032, 5, "iron", "metal", closed=True)


@piece()
def dock_stair(p):
    """The same, with a stair cut down through it."""
    for i in range(4):
        for s in (-1, 1):
            p.box(1.3, 0.92, 0.7, at=(s * 1.35, i * 0.9, -0.36 - i * 0.24), col="stone" if i > 1 else "stone_dk", tex="ashlar", bevel=0.04, along="x", skip="kb")
    for i in range(12):
        p.box(1.4, 0.3 * (i + 1), 0.24, at=(0, 0, 0.04 - i * 0.13), col="stone_lt" if i % 2 else "stone", tex="flags", bevel=0.03, along="x", skip="kb")
    for s in (-1, 1):
        p.box(1.3, 0.2, 0.9, at=(s * 1.35, 3.58, -1.05), col="stone", tex="flags", bevel=0.04)
    lantern_(p, 0.98, 2.2, 0.1, 1.2)
    p.bar([0.98, 2.24, -0.2], [0.98, 2.22, 0.12], 0.026, col="iron_dk", tex="metal")


@piece(ground=False)
def great_hull(p):
    """Garrow's last ship: a bow twelve metres high on the slip, never launched. Its stem points
    to +z, over the dock."""
    L, B, D = 19.0, 7.4, 7.6
    n, m = 18, 8

    def f(t, v, s, k=1.0):
        # t from the stern (0) to the stem (1), v from the keel (0) to the rail (1)
        full = min(1.0, (t + 0.25) * 1.6) * (1 - max(0.0, (t - 0.55) / 0.45) ** 2.1)
        flare = v ** (0.42 + 1.1 * max(0.0, t - 0.6))
        sheer = D * (0.86 + 0.16 * (2 * t - 0.9) ** 2)
        rake = 2.6 * v * max(0.0, (t - 0.7) / 0.3) ** 1.3
        return np.array([s * B / 2 * full * flare * k, 0.7 + sheer * v, -L + L * t * 0.94 + rake])
    for s in (1, -1):
        P = [[f(i / n, j / m, s) for j in range(m + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(m):
                if s < 0 and 4 <= j <= 6 and 9 <= i <= 12 and (i + j) % 2 == 0:
                    continue  # planks never fitted
                q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
                q = q if s < 0 else q[::-1]
                uv = [[v[2] / 2.2, -v[1] / 2.2] for v in q]
                c = "tar" if j < 4 else "drift_dk" if j < 7 else "red_dk"
                p.face(q, p.shade(c, 0.05), "planks", uv)
        for j, r in ((4, 0.12), (7, 0.16), (8, 0.18)):
            for i in range(n):
                a, b = f(i / n, j / m, s, 1.02), f((i + 1) / n, j / m, s, 1.02)
                if np.linalg.norm(a - b) > 1e-3:
                    p.bar(a, b, r * 0.7, r, col="drift_lt" if j == 8 else "drift", square=True, bevel=0.02)
        # inside, dark
        for i in range(n):
            q = [f(i / n, 0.86, s, 0.96), f((i + 1) / n, 0.86, s, 0.96), [0, D * 0.8, f((i + 1) / n, 0.86, s)[2]], [0, D * 0.8, f(i / n, 0.86, s)[2]]]
            p.face(q if s > 0 else q[::-1], "drift", "deck")
    # stem, keel and figurehead
    st = [f(1.0, v, 1) + [0, 0, 0.06] for v in np.linspace(0, 1, 7)]
    for a, b in zip(st, st[1:]):
        p.bar(a, b, 0.17, 0.3, col="drift", square=True)
    p.bar([0, 0.6, -L], st[0], 0.2, 0.3, col="tar", square=True)
    top = st[-1]
    p.bar(top + [0, -0.3, -0.4], top + [0, 1.9, 3.4], 0.2, 0.1, col="drift", seg=8)
    p.ball(0.36, at=top + [0, -1.0, 0.45], col="bone", seg=8, rings=6)
    p.lathe([(0.2, 0), (0.42, 0.5), (0.36, 1.0), (0.2, 1.3)], 9, at=top + [0, -2.4, -0.2], r=(24, 0, 0), col="bone", tex="wood")
    for s in (-1, 1):
        p.bar(top + [s * 0.3, -1.5, 0.3], top + [s * 0.75, -1.9, 0.9], 0.1, 0.06, col="bone")
        p.picture("fish", 1.0, 1.0, at=f(0.86, 0.8, s, 1.04), r=(0, s * 64, 0), col="bone")
        # cradle and shores
        for t in (0.35, 0.55, 0.75, 0.9):
            q = f(t, 0.42, s, 1.0)
            p.bar([q[0] * 1.0 + s * 1.9, -1.0, q[2]], q, 0.16, col="drift", square=True)
    for t in (0.2, 0.4, 0.6, 0.8, 0.94):
        z = f(t, 0, 1)[2]
        p.box(1.6, 1.5, 0.5, at=(0, -0.9, z), col="tar", bevel=0.05)
    for i, t in enumerate((0.45, 0.62)):
        z = f(t, 1, 1)[2]
        p.cyl(0.3, 4.5 if i else 7.0, at=(0, D * 0.8, z), r1=0.22, seg=9, col="drift")
    p.weed(1.4, 1.0, at=(1.3, 2.4, -2.2), r=(0, 60, 0))


@piece(ground=False)
def ship_ribs(p):
    """A second ship, only ribs, standing on its keel beside the dock. Bow to +z."""
    p.bar([0, 0.0, -8], [0, 0.0, 7.4], 0.26, 0.3, col="tar", square=True)
    p.bar([0, 0.0, 7.4], [0, 6.0, 9.2], 0.22, 0.28, col="drift", square=True)
    for i in range(12):
        z = -7.2 + i * 1.22
        w = 3.0 * (1 - abs((i - 5) / 7.6) ** 2.6)
        h = 5.0 + 0.10 * (i - 5) ** 2
        for s in (-1, 1):
            if (i, s) in ((3, 1), (8, -1)):
                h2 = h * 0.45
            else:
                h2 = h
            pts = [[s * w * k, h2 * y, z] for k, y in ((0.0, 0.03), (0.5, 0.07), (0.85, 0.28), (1.0, 0.62), (0.96, 1.0))]
            for a, b in zip(pts, pts[1:]):
                p.bar(a, b, 0.13, 0.15, col="drift" if i % 3 else "drift_lt", square=True, bevel=0.02)
    for s in (-1, 1):
        for y in (0.45, 0.75):
            p.tube([[s * (3.05 * (1 - abs((i - 5) / 7.6) ** 2.6)), 5.1 * y, -7.2 + i * 1.22] for i in range(12)], 0.08, 4, "drift_dk", "wood")
        for z in (-4.5, 0, 4.0):
            p.bar([s * 4.4, -1.0, z], [s * 2.7, 2.4, z], 0.13, col="drift_dk", square=True)
    for z in (-6, -2, 2, 6):
        p.box(1.2, 1.2, 0.5, at=(0, -1.2, z), col="tar")


@piece()
def slip(p):
    """A slipway let into the dock floor: a bed of dark baulks with two greased ways on it, 6 m long
    and 7 m wide, running along z. It says where the hulls come down."""
    p.box(5.6, 0.010, 6.0, at=(0, 0, 0), col="tar", tex="planks", bevel=0, along="x")
    for i in range(12):
        p.box(5.4 + 0.25 * (i % 3), 0.013, 0.44, at=(0, 0, -2.75 + i * 0.5), col="drift_dk", tex="planks", bevel=0, along="x", vary=0.22)
    for s in (-1, 1):
        p.box(0.95, 0.017, 6.0, at=(s * 1.75, 0, 0), col="drift", tex="planks", bevel=0.004, along="z")
        p.box(0.40, 0.0185, 6.0, at=(s * 1.75, 0, 0), col="tar_dk", tex="silt", bevel=0, along="z")
        p.box(0.10, 0.012, 6.0, at=(s * 3.4, 0, 0), col="mustard", tex="planks", bevel=0, along="z")


@piece()
def pillar_shore(p):
    """A crib of timbers with a great post through it, for holding up ships."""
    p.lathe([(1.02, 0), (1.02, 0.22), (0.95, 0.28)], 8, col="stone_dk", tex="ashlar", smooth=False)
    p.cyl(0.52, 3.3, at=(0, 0.2, 0), r1=0.46, seg=10, col="drift_dk")
    for j in range(4):
        y = 0.28 + j * 0.3
        for s in (-1, 1):
            if j % 2:
                p.box(0.28, 0.28, 1.72, at=(s * 0.7, y, 0), col="drift", bevel=0.03, along="z", vary=0.12)
            else:
                p.box(1.72, 0.28, 0.28, at=(0, y, s * 0.7), col="drift_lt", bevel=0.03, along="x", vary=0.12)
    for y in (2.0, 2.9):
        p.lathe([(0.54, 0), (0.58, 0.06), (0.58, 0.18), (0.54, 0.24)], 12, at=(0, y, 0), col="iron", tex="metal", cap=False)
    p.box(1.3, 0.3, 1.3, at=(0, 3.4, 0), col="drift", bevel=0.05)
    for k in range(4):
        with p.at(0, 0, 0, ry=45 + 90 * k):
            p.bar([0, 1.5, 0.92], [0, 2.8, 0.5], 0.09, col="tar", square=True)
    p.tube([[math.sin(a) * 0.56, 2.35 + 0.02 * a, math.cos(a) * 0.56] for a in np.linspace(0, 19, 38)], 0.05)


common.PIECES = _keep
