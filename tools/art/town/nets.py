# nets.py: the net quarter: Net Row, the Drying Yard, the Smokehouse, the Net Loft and Gutter Lane.
import math

import numpy as np

import common
from common import (W, THICK, SEA, _behind, barrel_, chain, crate_, door, fish_, framing, lantern_, plinth, roof, sack_, window)

PIECES = []
common.PIECES, _keep = PIECES, common.PIECES
piece = common.piece


def swag(p, a, b, drop, hang, z=0.0, cell=2.0, sway=0.25, col="rope", folds=5):
    """A net hung between two spots on a wall, bunched and drooping."""
    a, b = np.array(a, float), np.array(b, float)
    w = np.linalg.norm(b - a)

    def f(u, v):
        top = a + (b - a) * u - np.array([0, math.sin(math.pi * u) * drop, 0])
        return top + np.array([0, -hang * v * (0.75 + 0.25 * math.sin(math.pi * u)), 0.05 + 0.10 * math.sin(u * math.pi * folds) * (0.4 + v) + z])
    p.net(f, 8, 4, w, hang, col, cell, lambda u, v: v * sway)
    p.tube([f(u, 0) for u in np.linspace(0, 1, 9)], 0.035)


def floats(p, pts, r=0.085, cols=("red", "mustard", "bone")):
    for i, q in enumerate(pts):
        p.ball(r, at=q, col=cols[i % len(cols)], seg=6, rings=4)


def split_fish(p, x, y, z, s=1.0, col="fish", ry=0):
    """A fish split and hung by its tail to dry."""
    with p.at(x, y, z, ry=ry, s=s):
        w = p.rng.uniform(0.85, 1.1)
        out = [(0, 0), (0.05, -0.05), (0.03, -0.10), (0.11 * w, -0.30), (0.10 * w, -0.46), (0, -0.60), (-0.10 * w, -0.46), (-0.11 * w, -0.30), (-0.03, -0.10), (-0.05, -0.05)]
        p.face([[a, b, 0.02] for a, b in out][::-1], col, "cloth", both=True, sway=[0.1 * -b for _, b in out])
        p.face([[a * 0.45, b, 0.03] for a, b in out[2:-2]][::-1], "flesh", "paint", sway=[0.1 * -b for _, b in out[2:-2]])


# ---------------------------------------------------------------- Net Row

@piece()
def shed_net(p):
    """A tarred net shed with its doors shut and a net thrown over the roof."""
    _behind(p, W - 0.03, 3.1, 2.5, "tar")
    for i in range(12):
        p.box(0.33, 3.1, 0.06, at=(-1.83 + i * 0.333, 0, -0.03), col="tar" if i % 3 else "drift_dk", vary=0.14, bevel=0.012)
    p.box(W, 0.2, 0.12, at=(0, 2.95, 0.02), col="drift_dk")
    door(p, -0.52, 0.95, 2.1, col="verd_dk", step=False)
    door(p, 0.52, 0.95, 2.1, col="verd_dk", step=False)
    roof(p, W, 3.1, 2.7, 1.5, col="roof")
    f = lambda u, v: [-1.5 + u * 2.6, 4.75 - 1.5 * v - 0.10 * math.sin(u * 7) * v, -1.35 + (1.55 * v if v < 0.93 else 1.44) + 0.09 + 0.05 * math.sin(v * 9)]
    p.net(f, 6, 5, 2.6, 2.3, "rope", 1.8, lambda u, v: max(0, v - 0.7) * 0.5)
    floats(p, [f(i / 6, 1.0) for i in range(7)])
    swag(p, [1.15, 2.2, 0.08], [1.95, 2.3, 0.08], 0.2, 1.2)


@piece()
def shed_loft(p):
    """A two-floored net store: a loading door, a beam and hook, a lamp."""
    _behind(p, W - 0.03, 4.9, 2.7, "tar")
    p.panel(W, 4.9, col="drift_dk", tex="planks")
    plinth(p, W, 0.45)
    for x in (-1.9, 1.9):
        p.box(0.2, 4.9, 0.14, at=(x, 0, 0.03), col="tar")
    p.box(W, 0.2, 0.16, at=(0, 2.6, 0.04), col="tar")
    door(p, -0.9, 1.05, 2.1, col="blue_dk")
    window(p, 1.0, 1.1, 0.8, 0.9)
    p.box(1.4, 1.7, 0.05, at=(0.25, 2.85, 0.01), col="black", tex="paint", bevel=0)
    for s in (-1, 1):
        with p.at(0.25 + s * 0.72, 2.85, 0.06, ry=-s * 62):
            p.box(0.7, 1.7, 0.06, at=(-s * 0.35, 0, 0), col="verd_dk", tex="planks", along="y", m=1.0)
    p.box(0.18, 0.2, 1.0, at=(0.25, 4.6, 0.3), col="tar")
    p.tube([[0.25, 4.6, 0.68], [0.25, 3.3, 0.68]], 0.02)
    p.ball(0.42, at=(0.25, 2.95, 0.68), sc=(1, 0.85, 0.7), col="rope", tex="rope", seg=8, rings=5)
    roof(p, W, 4.85, 2.8, 1.5, col="roof_green")


@piece()
def net_rack(p):
    """Poles and a net hung out to dry, against a wall."""
    for x in (-1.6, 0.0, 1.6):
        p.cyl(0.08, 2.75, at=(x, 0, 0), r1=0.06, seg=6, col="drift", r=(p.rng.uniform(-3, 0), 0, p.rng.uniform(-2, 2)))
    p.bar([-1.85, 2.6, -0.05], [1.85, 2.62, -0.05], 0.05, col="drift_lt")
    swag(p, [-1.6, 2.62, -0.05], [0, 2.62, -0.05], 0.12, 1.9)
    swag(p, [0, 2.62, -0.05], [1.6, 2.62, -0.05], 0.18, 1.5, col="verd")
    floats(p, [[-1.5 + i * 0.27, 0.72 - 0.06 * math.sin(i * 2), 0.06] for i in range(6)])


@piece()
def net_heap(p):
    """A net, dropped in a heap."""
    def f(u, v):
        a, r = u * 2 * math.pi, (1 - v)
        return [math.cos(a) * r * 0.95, 0.62 * v ** 0.7 + 0.09 * math.sin(a * 5 + v * 9) * r, math.sin(a) * r * 0.5]
    p.sheet(f, 14, 5, "rope", "rope")
    p.net(lambda u, v: np.array(f(u, v)) * [1.06, 1.08, 1.1] + [0, 0.03, 0], 14, 5, 4.0, 1.2, "bone", 1.4)
    floats(p, [[math.cos(a) * 0.85, 0.12, math.sin(a) * 0.46] for a in (0.4, 1.0, 1.5, 2.1, 2.7)], 0.1)
    floats(p, [[0.2, 0.62, 0.1], [-0.25, 0.55, 0.16], [0.0, 0.5, 0.3]], 0.13, ("green_glass", "verd", "green_glass"))


@piece()
def float_string(p):
    """Glass floats and corks hung on a wall."""
    p.bar([-0.9, 2.35, 0.06], [0.9, 2.35, 0.06], 0.035, col="tar")
    for i, x in enumerate((-0.7, -0.35, 0.02, 0.38, 0.72)):
        n = 3 + (i * 2) % 4
        p.tube([[x, 2.35, 0.1], [x, 2.35 - n * 0.21, 0.12]], 0.018)
        for k in range(n):
            big = (i + k) % 3 == 0
            p.ball(0.14 if big else 0.085, at=(x, 2.2 - k * 0.21, 0.15), col="verd" if big else ("red", "mustard", "bone")[(i + k) % 3], tex="paint", seg=7, rings=5)


@piece()
def net_spread(p):
    """A net laid flat on the ground for mending. It is underfoot, not in the way."""
    f = lambda u, v: [(u - 0.5) * 5.2 + 0.18 * math.sin(v * 5), 0.014, (v - 0.5) * 3.4 + 0.16 * math.sin(u * 6)]
    p.net(f, 6, 4, 5.2, 3.4, "rope", 2.2)
    n = 26
    edge = [f(u, 0) for u in np.linspace(0, 1, 9)] + [f(1, v) for v in np.linspace(0, 1, 6)[1:]] + [f(u, 1) for u in np.linspace(1, 0, 9)[1:]] + [f(0, v) for v in np.linspace(1, 0, 6)[1:-1]]
    for i in range(len(edge)):
        a, b = np.array(edge[i]), np.array(edge[(i + 1) % len(edge)])
        d = (b - a) / np.linalg.norm(b - a)
        s = np.array([-d[2], 0, d[0]]) * 0.035
        p.face([a - s, a + s, b + s, b - s], "drift", "rope", both=True)
        if i % 2:
            r = 0.075
            m = (a + b) / 2 + [0, 0.003, 0]
            p.face([[m[0] + math.cos(q) * r, m[1], m[2] - math.sin(q) * r] for q in np.linspace(0, 2 * math.pi, 7)[:-1]], ("red", "mustard", "bone")[i % 3], "paint")


@piece()
def pillar_drum(p):
    """The great drum the row's nets were wound on."""
    p.lathe([(1.02, 0), (1.02, 0.2), (0.96, 0.24)], 12, col="drift_dk", tex="planks", smooth=False)
    p.lathe([(0.55, 0.24), (0.72, 0.4), (0.86, 0.75), (0.88, 1.35), (0.8, 1.8), (0.6, 2.1)], 14, col="drift", tex="rope")
    p.net(lambda u, v: [math.sin(u * 2 * math.pi) * (0.92 - 0.2 * abs(v - 0.5)), 0.45 + v * 1.55, math.cos(u * 2 * math.pi) * (0.92 - 0.2 * abs(v - 0.5))], 14, 3, 5.6, 1.6, "bone", 1.8)
    p.lathe([(0.9, 0), (0.94, 0.06), (0.9, 0.16)], 12, at=(0, 2.1, 0), col="drift", tex="planks", smooth=False)
    p.cyl(0.2, 1.0, at=(0, 2.2, 0), r1=0.17, seg=8, col="tar")
    for i in range(4):
        with p.at(0, 2.75, 0, ry=45 * i):
            p.bar([-0.95, 0, 0], [0.95, 0, 0], 0.05, col="drift_lt")
    floats(p, [[math.sin(a) * 0.95, 0.55 + 0.1 * (i % 3), math.cos(a) * 0.95] for i, a in enumerate(np.linspace(0, 6.28, 13)[:-1])], 0.09)


# ---------------------------------------------------------------- the Drying Yard

@piece()
def rack_fish(p):
    """A frame of split fish, drying for a hundred years."""
    for x in (-1.7, 1.7):
        p.bar([x, 0, -0.24], [x, 2.5, 0.0], 0.06, col="drift_dk")
        p.bar([x, 0, 0.24], [x, 2.5, 0.0], 0.06, col="drift_dk")
    for y, z in ((2.45, 0.0), (1.55, 0.12)):
        p.bar([-1.95, y, z], [1.95, y, z], 0.045, col="drift_lt")
        for i in range(9):
            split_fish(p, -1.6 + i * 0.4 + p.rng.uniform(-0.04, 0.04), y - 0.03, z + 0.02, 1.1, ("fish", "sand", "fish_red")[p.rng.integers(3)])
    p.bar([-1.7, 1.55, -0.1], [1.7, 1.55, -0.1], 0.04, col="drift_dk")


@piece()
def salt_pan(p):
    """A shallow pan let into the ground, its brine gone to crust."""
    w, d = 3.6, 2.4
    p.face([[-w / 2, 0.006, d / 2], [w / 2, 0.006, d / 2], [w / 2, 0.006, -d / 2], [-w / 2, 0.006, -d / 2]], "verd_dk", "paint")
    # the crust of salt, creeping in from the edge
    n = 28
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n

        def rim(t):
            c, s = math.cos(t), math.sin(t)
            k = 1 / max(abs(c) / (w / 2), abs(s) / (d / 2))
            return np.array([c * k, 0.010, s * k])

        def inner(t):
            return rim(t) * (0.70 + 0.12 * math.sin(t * 7) + 0.07 * math.sin(t * 13)) + [0, 0.003, 0]
        p.face([rim(b), inner(b), inner(a), rim(a)][::-1], p.shade("sand", 0.05), "crust")
    for s in (-1, 1):
        p.box(w + 0.3, 0.018, 0.18, at=(0, 0, s * (d / 2 + 0.05)), col="drift_dk", bevel=0.006)
        p.box(0.18, 0.018, d, at=(s * (w / 2 + 0.05), 0, 0), col="drift_dk", bevel=0.006, along="z")


@piece()
def salt_heap(p):
    p.lathe([(0.62, 0), (0.42, 0.36), (0.16, 0.72), (0, 0.8)], 10, col="stone_lt", tex="silt", sy=0.75)
    p.lathe([(0.4, 0), (0.24, 0.28), (0, 0.42)], 9, at=(0.72, 0, 0.05), col="stone_lt", tex="silt")
    p.bar([-0.35, 0.3, 0.15], [-0.62, 1.55, -0.18], 0.03, col="drift_lt")
    p.box(0.3, 0.34, 0.04, at=(-0.3, 0.08, 0.2), r=(-12, 0, 10), col="drift", bevel=0.01)


@piece()
def shed_salt(p):
    """The salt store: open, with a white bank inside."""
    _behind(p, W - 0.03, 3.0, 2.4, "drift_dk", tex="planks")
    p.panel(W, 3.0, at=(0, 0, -1.9), col="drift_dk", tex="planks")
    for x in (-1.88, 0, 1.88):
        p.box(0.24, 3.0, 0.24, at=(x, 0, -0.12), col="tar", bevel=0.03)
    p.box(W, 0.24, 0.26, at=(0, 2.78, -0.12), col="tar")
    p.box(3.5, 0.5, 0.12, at=(0, 0, -0.16), col="drift", tex="planks", along="x")

    def f(u, v):
        return [(u - 0.5) * 3.6, 0.45 + 1.15 * v ** 1.2 * (0.7 + 0.3 * math.sin(u * 5 + 1)), -0.25 - 1.6 * v]
    p.sheet(f, 6, 4, "bone", "silt", both=False)
    roof(p, W, 3.0, 2.6, 1.2, col="roof")
    lantern_(p, 0.9, 2.7, -0.3, 1.2)


@piece()
def pillar_fish(p):
    """A mast hung with three crowns of drying fish."""
    p.lathe([(1.0, 0), (0.98, 0.22), (0.8, 0.3)], 10, col="stone_dk", tex="cobble", smooth=False, m=2)
    p.lathe([(0.55, 0.28), (0.4, 0.7), (0.2, 0.9)], 8, col="stone", tex="cobble", smooth=False, m=2)
    p.cyl(0.17, 3.1, at=(0, 0.6, 0), r1=0.11, seg=8, col="drift_dk")
    for y, r, n in ((1.75, 0.92, 13), (2.6, 0.74, 10), (3.35, 0.5, 7)):
        p.tube([[math.sin(a) * r, y, math.cos(a) * r] for a in np.linspace(0, 2 * math.pi, 15)[:-1]], 0.045, 5, "drift_lt", "wood", closed=True)
        for i in range(2):
            with p.at(0, y, 0, ry=90 * i + 20):
                p.bar([-r, 0, 0], [r, 0, 0], 0.035, col="drift")
        for i in range(n):
            a = 2 * math.pi * i / n
            split_fish(p, math.sin(a) * r, y - 0.02, math.cos(a) * r, 1.05, ("fish", "sand", "fish_red")[i % 3], ry=math.degrees(a))
    p.ball(0.15, at=(0, 3.78, 0), col="brass", tex="metal")


# ---------------------------------------------------------------- the Smokehouse

@piece()
def smoke_wall(p):
    """The smokehouse wall: black with a century of tar, fish on rails up to the roof."""
    p.box(W, 4.1, 0.3, at=(0, 0, -0.32), col="tar_dk", tex="planks", bevel=0, cut=1.0, skip="kb", m=1.4)
    for x in (-1.88, 0, 1.88):
        p.box(0.22, 4.4, 0.24, at=(x, 0, -0.1), col="tar", bevel=0.03)
    for y in (1.55, 2.5, 3.45):
        p.bar([-1.9, y, 0.04], [1.9, y, 0.04], 0.045, col="drift_dk")
        for i in range(9):
            if abs(-1.6 + i * 0.4) > 0.12:
                split_fish(p, -1.6 + i * 0.4, y - 0.02, 0.05, 1.2, ("leather", "brass_dk", "red_dk")[p.rng.integers(3)])
    p.box(W, 0.22, 0.34, at=(0, 4.1, -0.25), col="drift_dk")
    for x in (-1.2, 0.7):
        p.bar([x, 4.2, -0.3], [x + 0.1, 5.1, -0.4], 0.09, 0.07, col="tar", square=True)


@piece()
def smoke_oven(p):
    """A brick kiln let into the wall, still alight."""
    p.box(3.2, 2.9, 1.0, at=(0, 0, -0.52), col="brick_dk", tex="brick", bevel=0.04, cut=1.0, along="x", skip="k")
    p.box(0.4, 4.1, 0.3, at=(-1.8, 0, -0.3), col="tar_dk", tex="planks", skip="k")
    p.box(0.4, 4.1, 0.3, at=(1.8, 0, -0.3), col="tar_dk", tex="planks", skip="k")
    p.box(3.4, 0.24, 1.1, at=(0, 2.88, -0.5), col="stone_dk", tex="flags", bevel=0.04)
    p.box(1.9, 2.6, 0.9, at=(0, 3.1, -0.6), col="brick_dk", tex="brick", bevel=0.04, taper=(0.6, 0.75), cut=1.0)
    p.box(1.3, 0.2, 0.8, at=(0, 5.65, -0.6), col="stone_dk", tex="flags", bevel=0.04)
    for x in (-0.82, 0.82):
        pts = [(-0.5, 0), (0.5, 0), (0.5, 0.65)] + [(math.cos(a) * 0.5, 0.65 + math.sin(a) * 0.42) for a in np.linspace(0, math.pi, 7)[1:-1]] + [(-0.5, 0.65)]
        p.face([[x + a, 0.3 + b, 0.0] for a, b in pts], "tar_dk")
        p.face([[x + a * 0.82, 0.32 + b * 0.5, 0.012] for a, b in pts], "ember", glow=1.0)
        p.face([[x + a * 0.5, 0.32 + b * 0.26, 0.018] for a, b in pts], "amber", glow=1.0)
        for a in np.linspace(0, math.pi, 7):
            p.box(0.24, 0.2, 0.1, at=(x + math.cos(a) * 0.6, 0.98 + math.sin(a) * 0.52 - 0.1, 0.02), r=(0, 0, math.degrees(a) - 90), col="stone_dk", tex="flags", bevel=0.02)
        for i in range(4):
            p.bar([x - 0.33 + i * 0.22, 0.3, 0.05], [x - 0.33 + i * 0.22, 1.1, 0.05], 0.022, col="iron_dk", tex="metal", seg=4)
    p.box(3.3, 0.26, 0.3, at=(0, 0, 0.1), col="stone_dk", tex="flags", bevel=0.03)


@piece()
def wall_vats(p):
    """Three brine vats, taller than a man, set back under a lean-to."""
    p.panel(W, 3.6, at=(0, 0, -2.3), col="tar_dk", tex="planks")
    for x in (-1.9, 1.9):
        p.box(0.2, 3.6, 0.22, at=(x, 0, -0.12), col="tar")
        q = [[x, 0, -0.1], [x, 0, -2.3], [x, 3.6, -2.3], [x, 3.1, -0.1]]
        p.face(q if x > 0 else q[::-1], "tar_dk", "planks", both=True)
    for i, x in enumerate((-0.93, 0.93)):
        r = 0.86
        for (a, b, c) in ((0, 0.25, None), (0.25, 0.36, "iron_dk"), (0.36, 1.05, None), (1.05, 1.16, "iron_dk"), (1.16, 1.7, None)):
            k = 1.02 if c else 1.0
            p.lathe([((r + 0.08 * (1 - a / 1.7)) * k, a), ((r + 0.08 * (1 - b / 1.7)) * k, b)], 14, at=(x, 0, -1.0), col=c or ("drift" if i else "drift_dk"), tex="metal" if c else "planks", cap=False)
        p.lathe([(r, 1.7), (r * 0.9, 1.7), (r * 0.88, 1.52), (0, 1.54)], 14, at=(x, 0, -1.0), col="drift_dk", cap=False, cols=[None, None, "verd"])
        p.bar([x, 0.2, -0.1], [x, 0.2, 0.16], 0.05, col="brass_dk", tex="metal")
    p.bar([0.5, 1.6, -0.9], [0.95, 2.6, -0.2], 0.035, col="drift_lt")
    p.box(W, 0.06, 0.4, at=(0, 0.0, 0.05), col="stone_dk", tex="crust", bevel=0.01)
    lantern_(p, 0, 2.95, -0.2, 1.2)
    p.box(W, 0.18, 0.2, at=(0, 2.95, -0.12), col="tar")


@piece()
def ash_grate(p):
    """A grating in the floor over an old fire. Dark at its edges, warm at its heart."""
    p.box(1.7, 0.012, 0.8, col="iron_dk", tex="metal", bevel=0.004)
    p.face([[-0.7, 0.014, 0.28], [0.7, 0.014, 0.28], [0.7, 0.014, -0.28], [-0.7, 0.014, -0.28]], "tar_dk")
    p.face([[-0.4, 0.0145, 0.14], [0.36, 0.0145, 0.17], [0.42, 0.0145, -0.13], [-0.36, 0.0145, -0.15]], "ember", glow=0.35)
    for i in range(8):
        p.box(0.07, 0.016, 0.6, at=(-0.66 + i * 0.19, 0.0, 0), col="iron", tex="metal", bevel=0.0, along="z")


@piece()
def wood_pile(p):
    """Oak for the fires, split and stacked."""
    for j in range(4):
        for i in range(8 - j % 2):
            p.cyl(0.115, 0.6, at=(-0.86 + i * 0.235 + (j % 2) * 0.12, 0.13 + j * 0.2, -0.3), r=(90, 0, 0), seg=6, col="drift" if (i + j) % 3 else "drift_dk", bevel=0)
    for x in (-1.05, 1.02):
        p.box(0.1, 1.15, 0.5, at=(x, 0, 0), col="tar")


# ---------------------------------------------------------------- the Net Loft

@piece()
def loft_wall(p):
    """The loft's side: posts, boards and swags of net."""
    p.box(W, 4.7, 0.24, at=(0, 0, -0.34), col="drift_dk", tex="planks", bevel=0, cut=1.1, skip="kb", m=1.8)
    for x in (-1.88, 1.88):
        p.box(0.26, 5.1, 0.34, at=(x, 0, -0.1), col="tar", bevel=0.04)
    p.box(W, 0.24, 0.28, at=(0, 2.9, -0.1), col="tar")
    p.box(W, 0.26, 0.4, at=(0, 4.7, -0.2), col="tar")
    swag(p, [-1.8, 4.55, 0.1], [1.8, 4.6, 0.1], 0.5, 1.4, folds=7)
    swag(p, [-1.8, 2.85, 0.08], [0.2, 2.85, 0.08], 0.25, 1.7, col="verd")
    floats(p, [[0.5 + i * 0.22, 2.5 - 0.3 * math.sin(i * 0.9), 0.1] for i in range(6)], 0.1)
    for i in range(3):
        p.coil(0.1, 0.24, 2, 0.035, at=(0, 0, 0)) if False else None
    p.tube([[1.0 + math.sin(a) * 0.24, 1.6 + math.cos(a) * 0.36, 0.05] for a in np.linspace(0, 12.5, 24)], 0.04)


@piece()
def loft_window(p):
    """The same, with a great window the moon comes in by."""
    p.box(W, 4.7, 0.24, at=(0, 0, -0.34), col="drift_dk", tex="planks", bevel=0, cut=1.1, skip="kb", m=1.8)
    for x in (-1.88, 1.88):
        p.box(0.26, 5.1, 0.34, at=(x, 0, -0.1), col="tar", bevel=0.04)
    p.box(W, 0.26, 0.4, at=(0, 4.7, -0.2), col="tar")
    window(p, 0, 1.3, 2.2, 2.6, z=-0.2, glow=0.55, col="verd", frame="tar", bars=(3, 3), arch=True)
    p.box(2.9, 0.1, 0.36, at=(0, 1.15, -0.05), col="drift")
    p.box(0.7, 0.5, 0.36, at=(-1.3, 0, 0.0), col="drift", tex="planks")
    swag(p, [-1.8, 4.5, 0.1], [1.8, 4.5, 0.1], 0.35, 0.7, folds=7)


@piece()
def hask_bower(p):
    """Where Mother Hask sits: oars, driftwood and a net like a spider's, eleven metres across."""
    c = np.array([0, 2.6, -0.05])
    n = 15
    rays = []
    for i in range(n):
        a = math.radians(-12 + 204 * i / (n - 1))
        ln = 5.3 * (0.82 + 0.18 * math.sin(i * 2.1)) * (1.0 if 0.35 < math.sin(a) + 0.4 else 0.8)
        e = c + np.array([math.cos(a) * ln, max(math.sin(a) * ln * 0.86, -2.45), 0.02])
        rays.append(e)
        p.bar(c, e, 0.09, 0.05, col="drift" if i % 2 else "drift_lt", seg=5)
        if i % 3 == 1:
            with p.at(*e, rz=math.degrees(a) - 90):
                p.box(0.3, 0.95, 0.06, at=(0, -0.35, 0), col="bone", tex="wood", bevel=0.02, taper=(0.7, 1))
    for k in range(1, 7):
        t = k / 6.6
        pts = []
        for i in range(n):
            q = c + (rays[i] - c) * t
            pts.append(q + [0, 0, 0.1])
            if i < n - 1:
                m = c + ((rays[i] + rays[i + 1]) / 2 - c) * t * 0.93
                pts.append(m + [0, -0.05, 0.1])
        p.tube(pts, 0.032, 4)
    p.net(lambda u, v: c + (rays[0] * (1 - u) + rays[-1] * u - c) * 0 + np.array([math.cos(math.radians(-12 + 204 * u)) * 4.2 * v, max(math.sin(math.radians(-12 + 204 * u)) * 3.7 * v, -2.4), 0.06]), 16, 4, 11, 4, "rope", 1.8)
    floats(p, [c + (rays[i] - c) * 0.62 + [0, 0, 0.14] for i in range(0, n)], 0.15, ("green_glass", "red", "verd"))
    # the seat
    p.box(1.6, 0.7, 0.5, at=(0, 0, 0.0), col="drift_dk", tex="planks")
    for s in (-1, 1):
        p.box(0.2, 1.4, 0.5, at=(s * 0.8, 0, 0.0), col="tar")
        p.ball(0.17, at=(s * 0.8, 1.5, 0.02), col="bone")
        lantern_(p, s * 2.2, 2.9, 0.3, 1.5, light="glow")
        p.bar([s * 2.2, 2.95, 0.0], [s * 2.2, 2.9, 0.32], 0.03, col="iron_dk", tex="metal")
    p.lathe([(0.9, 0), (0.9, 0.06), (0.7, 0.1)], 18, at=(0, 2.6, 0.0), r=(90, 0, 0), col="brass", tex="metal", cap=True)
    p.picture("hook", 1.1, 1.1, at=(0, 2.6, 0.12))


@piece()
def pillar_loft(p):
    """A roof post as thick as a mast, bound with rope, nets heaped about its foot."""
    def f(u, v):
        a = u * 2 * math.pi
        r = 0.36 + 0.66 * (1 - v) ** 1.5 + 0.06 * math.sin(a * 5 + v * 4) * (1 - v)
        return [math.sin(a) * r, v * 1.35, math.cos(a) * r]
    p.sheet(f, 14, 5, "drift", "rope", both=False)
    p.net(lambda u, v: np.array(f(u, v)) * [1.05, 1.02, 1.05], 14, 5, 5, 1.8, "bone", 1.5)
    p.cyl(0.4, 4.0, r1=0.34, seg=9, col="tar")
    p.lathe([(0.42, 0), (0.46, 0.05), (0.46, 0.5), (0.42, 0.55)], 10, at=(0, 2.0, 0), col="rope", tex="rope", cap=False)
    p.box(1.0, 0.24, 1.0, at=(0, 3.9, 0), col="drift_dk", bevel=0.05)
    for i in range(4):
        with p.at(0, 0, 0, ry=90 * i):
            p.bar([0, 3.0, 0.3], [0, 3.9, 0.85], 0.09, col="tar", square=True)
    floats(p, [[math.sin(a) * 0.86, 0.24 + 0.12 * (i % 2), math.cos(a) * 0.86] for i, a in enumerate(np.linspace(0, 6.28, 10)[:-1])], 0.1, ("green_glass", "red", "mustard"))


@piece()
def web_floor(p):
    """Rope laid out over the loft floor like a web: her fishing ground."""
    n, R = 16, 8.0
    y = 0.013
    P = lambda a, r: np.array([math.cos(a) * r, y, math.sin(a) * r])

    def strip(a, b, w, col="drift"):
        d = (b - a) / np.linalg.norm(b - a)
        s = np.array([-d[2], 0, d[0]]) * w
        p.face([a - s, a + s, b + s, b - s], p.shade(col, 0.06), "rope", both=True)
    for i in range(n):
        a = 2 * math.pi * i / n
        strip(P(a, 1.0), P(a, R * (0.93 + 0.07 * (i % 2))), 0.05)
    for k in range(8):
        r = 1.0 + k * 0.98
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            m = (a + b) / 2
            strip(P(a, r), P(m, r * 0.955), 0.035)
            strip(P(m, r * 0.955), P(b, r), 0.035)


@piece()
def oars(p):
    """Oars and boathooks leaning on a wall."""
    for i, (x, l) in enumerate(((-0.6, 2.9), (-0.25, 3.2), (0.15, 2.7), (0.5, 3.1))):
        p.bar([x, 0.02, 0.18], [x + 0.18 - i * 0.07, l, -0.24], 0.035, col="drift_lt")
        with p.at(x + 0.18 - i * 0.07, l, -0.24, rx=-9):
            if i % 2 == 0:
                p.box(0.2, 0.75, 0.04, at=(0, -0.2, 0), col=("bone", "red", "verd")[i % 3], bevel=0.015)
            else:
                p.tube([[0, 0, 0], [0, 0.16, 0], [0.1, 0.2, 0], [0.14, 0.1, 0]], 0.022, 5, "iron", "metal")


# ---------------------------------------------------------------- Gutter Lane

@piece()
def tenement(p):
    """Three crooked floors of lodgings, each further out over the lane."""
    _behind(p, W - 0.03, 7.2, 3.0, "tar")
    p.panel(W, 2.7, col="brick_dk", tex="brick")
    plinth(p, W, 0.35)
    door(p, -1.0, 0.95, 2.0, col="drift_dk")
    window(p, 0.75, 1.05, 0.8, 0.9, glow=1.0)
    for lvl, (y, z, c) in enumerate(((2.7, 0.28, "plaster_rose"), (5.0, 0.5, "plaster"))):
        p.box(W, 0.2, 0.4 + z, at=(0, y - 0.1, z / 2 - 0.05), col="tar", bevel=0.03)
        p.panel(W, 2.3, at=(0, y, z), col=c, tex="plaster")
        framing(p, W, y + 0.05, y + 2.3, z=z, posts=3 + lvl)
        window(p, -0.9 + 1.8 * (lvl % 2) * 0.1, y + 0.75, 0.8, 0.95, z=z, glow=float(lvl == 1), shut="verd_dk" if lvl else None)
        window(p, 0.95, y + 0.75, 0.75, 0.95, z=z, glow=float(lvl == 0))
    roof(p, W, 7.25, 3.4, 1.8, col="roof", front=0.5, over=0.35)
    p.box(0.6, 1.3, 0.6, at=(-1.2, 8.0, -1.8), col="brick_dk", tex="brick", bevel=0.04)


@piece()
def washing(p):
    """A line across the front of the houses, and what was on it that night."""
    f = lambda u: np.array([(u - 0.5) * 3.8, 4.3 - 0.35 * math.sin(math.pi * u), 0.75])
    p.tube([f(u) for u in np.linspace(0, 1, 9)], 0.016)
    for u, w, h, c in ((0.14, 0.5, 0.75, "bone"), (0.32, 0.42, 0.95, "blue"), (0.5, 0.55, 0.6, "canvas"), (0.68, 0.36, 0.85, "red_dk"), (0.85, 0.5, 0.7, "bone")):
        q = f(u)
        p.sheet(lambda a, b: q + [(a - 0.5) * w * (1 - 0.1 * b), -0.02 - b * h, 0.05 * math.sin(a * 5 + b * 3)], 2, 3, c, "cloth", True, lambda a, b: b * 0.8)


@piece()
def rain_butt(p):
    barrel_(p, 0.38, 1.05, col="drift_dk", open_="deep")
    p.tube([[0.1, 2.9, -0.2], [0.1, 1.5, -0.2], [0.04, 1.2, -0.05]], 0.06, 6, "iron_dk", "metal")


common.PIECES = _keep
