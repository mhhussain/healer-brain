# market.py: the Fish Market and the Sea Stair.
import math

import numpy as np

import common
from common import (W, THICK, SEA, _behind, barrel_, chain, crate_, door, fish_, framing, lantern_, plinth, roof, sack_, window)

PIECES = []
common.PIECES, _keep = PIECES, common.PIECES
piece = common.piece


def awning(p, w, y, out, drop, stripes, z=0.0, scallop=True):
    """A striped cloth over a stall, sagging between its poles."""
    n = 10

    def f(u, v):
        sag = 0.10 * math.sin(math.pi * u * 2) ** 2 * v
        return [(u - 0.5) * w, y - drop * v - sag, z + out * v]
    p.sheet(f, n, 3, stripes=stripes, sway=lambda u, v: 0.10 * v)
    if scallop:
        def g(u, v):
            a = f(u, 1.0)
            k = 0.24 if int(round(u * n)) % 2 else 0.14
            return [a[0], a[1] - v * k, a[2] + 0.02 * v]
        p.sheet(g, n, 1, stripes=stripes, sway=lambda u, v: 0.10 + 0.35 * v)


def shop(p, wall="tar", back="tar_dk", h=3.1, roof_col="roof", rise=1.1):
    """An open-fronted shop: a dark room behind a counter, under a low roof."""
    _behind(p, W - 0.03, h, 2.4, wall)
    p.panel(W, h, at=(0, 0, -1.5), col=back, tex="planks", cut=1.0)
    p.box(W, 0.03, 1.5, at=(0, 0.0, -0.75), col="drift_dk", tex="boards", bevel=0, along="x")
    for s in (-1, 1):
        p.box(0.24, h, 0.24, at=(s * 1.87, 0, -0.12), col=wall, bevel=0.03)
        q = [[s * 1.76, 0, -0.1], [s * 1.76, 0, -1.5], [s * 1.76, h, -1.5], [s * 1.76, h, -0.1]]
        p.face(q if s < 0 else q[::-1], back, "planks")
    p.box(W, 0.3, 0.26, at=(0, h - 0.3, -0.11), col=wall, bevel=0.03)
    roof(p, W, h, 2.6, rise, over=0.22, col=roof_col)


def counter(p, col="drift", y=0.86, tilt=9, z=-0.28, d=0.95, w=3.4):
    p.box(w, y - 0.12, 0.1, at=(0, 0.04, z + d / 2 - 0.1), col=col, tex="planks", bevel=0.01, along="x")
    for x in np.linspace(-w / 2 + 0.08, w / 2 - 0.08, 4):
        p.box(0.12, y - 0.02, 0.14, at=(x, 0, z + d / 2 - 0.04), col="drift_dk")
    p.box(w + 0.1, 0.09, d, at=(0, y - 0.09, z), r=(tilt, 0, 0), col="drift_lt", tex="planks", along="x", bevel=0.02)


def sign(p, x, y, z, pic, w=0.72, back="blue_dk", rim="brass"):
    """A painted board hung from an iron arm, its face to the street and its edge to the wall."""
    p.tube([[x, y + 0.42, z], [x, y + 0.5, z + 0.12]], 0.02, 4, "iron_dk", "metal")
    p.box(w + 0.1, w + 0.1, 0.06, at=(x, y - w / 2 - 0.05, z + 0.1), col=rim, tex="metal", bevel=0.02)
    p.box(w, w, 0.05, at=(x, y - w / 2, z + 0.12), col=back, tex="planks", bevel=0.0)
    p.picture(pic, w * 0.86, w * 0.86, at=(x, y, z + 0.150))


@piece()
def stall_fish(p):
    shop(p)
    counter(p)
    with p.at(0, 0.80, -0.28, rx=9):
        p.box(3.3, 0.05, 0.85, at=(0, 0.0, 0), col="bone", tex="paint", bevel=0.02, vary=0)
        for i in range(9):
            for j in range(2):
                fish_(p, (-1.45 + i * 0.36, 0.055, -0.2 + j * 0.4 + p.rng.uniform(-0.03, 0.03)), ry=90 + p.rng.uniform(-14, 14), s=1.25, col=["fish", "fish", "blue", "fish_red"][p.rng.integers(4)])
    for i in range(5):
        fish_(p, (-1.3 + i * 0.42, 2.02, -1.15), rz=-90, rx=20, s=1.5, col="fish" if i % 2 else "blue")
    p.bar([-1.7, 2.45, -1.15], [1.0, 2.45, -1.15], 0.03, col="iron", tex="metal")
    awning(p, 3.7, 2.72, 0.75, 0.42, ["verd", "bone"], z=0.03)
    sign(p, 0, 3.28, 0.3, "fish", 0.8)
    lantern_(p, 1.35, 2.45, -0.5, 1.2)


@piece()
def stall_crab(p):
    shop(p, "drift_dk", roof_col="roof_red")
    counter(p, "red_dk", w=2.0, z=-0.28)
    p.stack.append((np.eye(3), np.array([0, 0, 0.0])))
    with p.at(0, 0.84, -0.25):
        for i in range(7):
            crab(p, (-0.8 + i * 0.27, 0.06, 0.18 * (-1) ** i), p.rng.uniform(0, 360), 0.9)
    p.stack.pop()
    for x, z, y, r in ((1.42, -0.35, 0, 4), (1.42, -0.32, 0.62, -7), (-1.45, -0.4, 0, -5), (-1.4, -0.4, 0.62, 9), (-1.42, -0.42, 1.24, 0)):
        pot(p, (x, y, z), r)
    awning(p, 3.7, 2.72, 0.75, 0.42, ["red", "bone"], z=0.03)
    sign(p, 0, 3.28, 0.3, "hook", 0.8, "red_dk")
    lantern_(p, -0.3, 2.45, -0.55, 1.2)


@piece()
def stall_eel(p):
    shop(p, "verd_dk", roof_col="roof_green")
    for i, x in enumerate((-1.3, -0.45, 0.42, 1.28)):
        barrel_(p, 0.36, 0.86, at=(x, 0, -0.35 + 0.08 * (i % 2)), col="drift" if i % 2 else "drift_dk", open_="deep" if i != 2 else "bone")
        for k in range(4 if i != 2 else 0):
            a = p.rng.uniform(0, 6.3)
            p.tube([[x + math.cos(a + t) * 0.2 * (1 - t * 0.2), 0.80 + 0.05 * math.sin(t * 3 + k), -0.35 + math.sin(a + t) * 0.2] for t in np.linspace(0, 2.6, 7)], [0.02, 0.035, 0.04, 0.04, 0.035, 0.025, 0.01], 5, "slate", "paint")
    for i in range(9):
        x = -1.6 + i * 0.4
        ln = p.rng.uniform(0.5, 0.95)
        p.tube([[x, 2.5, -1.0], [x + 0.03, 2.5 - ln * 0.5, -0.98], [x - 0.02, 2.5 - ln, -1.0]], [0.045, 0.05, 0.015], 5, "slate" if i % 3 else "fish_red", "paint")
    p.bar([-1.75, 2.52, -1.0], [1.75, 2.52, -1.0], 0.03, col="iron", tex="metal")
    awning(p, 3.7, 2.72, 0.75, 0.42, ["mustard", "bone"], z=0.03)
    sign(p, 0, 3.28, 0.3, "anchor", 0.8, "verd_dk")
    lantern_(p, 0.0, 2.45, -0.45, 1.2)


def crab(p, at, ry, s=1.0):
    with p.at(*at, ry=ry, s=s):
        p.ball(0.12, sc=(1.25, 0.5, 0.9), col="fish_red", seg=7, rings=4)
        for k in (-1, 1):
            for i in range(3):
                p.bar([k * 0.1, 0, -0.06 + i * 0.05], [k * 0.23, -0.03, -0.1 + i * 0.1], 0.013, col="fish_red", tex="paint", seg=3)
            p.ball(0.045, at=(k * 0.17, 0.0, 0.14), sc=(1, 0.7, 1.4), col="ember", seg=5, rings=3)


def pot(p, at, ry):
    """A withy crab pot."""
    with p.at(*at, ry=ry):
        p.box(0.86, 0.06, 0.62, col="drift_dk", tex="wood")
        for x in (-0.36, 0.0, 0.36):
            p.tube([[x, 0.05, 0.29], [x, 0.4, 0.24], [x, 0.56, 0.0], [x, 0.4, -0.24], [x, 0.05, -0.29]], 0.028, 4, "drift", "wood")
        p.net(lambda u, v: [(u - 0.5) * 0.8, 0.05 + 0.5 * math.sin(v * math.pi) ** 0.75, 0.29 * math.cos(v * math.pi)], 2, 6, 0.8, 1.3, "rope", 1.1)
        p.tube([[-0.36, 0.05, -0.29], [-0.36, 0.05, 0.29], [0.36, 0.05, 0.29], [0.36, 0.05, -0.29]], 0.03, 4, "drift", "wood", closed=True)


@piece()
def crab_pots(p):
    pot(p, (-0.48, 0, 0), 3)
    pot(p, (0.46, 0, 0.02), -6)
    pot(p, (0.0, 0.58, 0), 10)


@piece()
def tubs(p):
    """Half-barrels of the day's catch, a century old."""
    for x, r, c in ((-0.55, 0.36, "fish"), (0.25, 0.32, "fish_red"), (0.86, 0.24, "blue")):
        p.lathe([(r * 0.84, 0), (r, 0.38), (r * 0.9, 0.38), (r * 0.86, 0.28)], 11, at=(x, 0, 0), col="drift", cap=False)
        p.lathe([(r * 0.93, 0.12), (r * 0.955, 0.18)], 11, at=(x, 0, 0), col="iron_dk", tex="metal", cap=False)
        p.lathe([(r * 0.88, 0.3), (0, 0.34)], 9, at=(x, 0, 0), col="bone", cap=False)
        for i in range(4):
            fish_(p, (x + p.rng.uniform(-0.1, 0.1), 0.31 + i * 0.025, p.rng.uniform(-0.1, 0.1)), p.rng.uniform(0, 360), s=r * 2.1, col=c)


@piece()
def gutting_table(p):
    for x in (-0.95, 0.95):
        for z in (-0.18, 0.2):
            p.box(0.11, 0.8, 0.11, at=(x, 0, z), col="drift_dk")
    p.box(2.2, 0.1, 0.56, at=(0, 0.8, 0), col="drift", tex="planks", along="x", bevel=0.02)
    p.box(2.0, 0.06, 0.1, at=(0, 0.24, 0), col="drift_dk")
    for i in range(3):
        fish_(p, (-0.7 + i * 0.42, 0.90, 0.0), 90 + p.rng.uniform(-30, 30), s=1.3, col="fish_red" if i == 1 else "fish")
    p.box(0.3, 0.012, 0.07, at=(0.72, 0.905, 0.05), r=(0, 24, 0), col="stone_lt", tex="metal", bevel=0.003)
    p.box(0.16, 0.035, 0.05, at=(0.52, 0.905, 0.15), r=(0, 24, 0), col="tar", bevel=0.008)
    p.lathe([(0.15, 0), (0.2, 0.28), (0.17, 0.28), (0.13, 0.03)], 9, at=(0.45, 0, 0.0), col="drift", cap=False)


@piece()
def tide_board(p):
    """The harbourmaster's board: when the tide goes, and when it comes back."""
    for s in (-1, 1):
        p.box(0.14, 2.35, 0.14, at=(s * 0.95, 0, 0), col="tar")
    p.box(2.0, 1.25, 0.08, at=(0, 0.95, 0.02), col="black", tex="planks", along="x", bevel=0.01)
    p.box(2.2, 0.1, 0.14, at=(0, 2.18, 0.03), col="drift")
    p.box(2.2, 0.1, 0.14, at=(0, 0.88, 0.03), col="drift")
    p.box(2.5, 0.07, 0.42, at=(0, 2.33, 0.05), r=(14, 0, 0), col="roof", tex="shingle", bevel=0.01)
    p.picture("chalk", 1.0, 1.1, at=(-0.45, 1.58, 0.072))
    p.picture("bell", 0.45, 0.45, at=(0.55, 1.75, 0.072))
    p.box(0.34, 0.42, 0.012, at=(0.42, 1.0, 0.07), r=(0, 0, 5), col="paper", tex="cloth", bevel=0)
    p.box(0.3, 0.36, 0.012, at=(0.78, 1.02, 0.073), r=(0, 0, -7), col="bone", tex="cloth", bevel=0)


@piece()
def pillar_cross(p):
    """The market cross, stepped and worn, with lamps that somebody still lights."""
    for r, h, y, c in ((1.04, 0.24, 0, "stone_dk"), (0.86, 0.22, 0.24, "stone"), (0.68, 0.2, 0.46, "stone_lt")):
        p.lathe([(r, 0), (r, h - 0.04), (r - 0.05, h)], 8, at=(0, y, 0), col=c, tex="ashlar", smooth=False)
    p.lathe([(0.5, 0), (0.5, 0.5), (0.42, 0.6), (0.36, 0.7), (0.30, 1.9), (0.42, 2.0), (0.46, 2.12), (0.36, 2.2)], 8, at=(0, 0.66, 0), col="stone", tex="ashlar", smooth=False)
    p.lathe([(0.3, 0), (0.24, 0.35), (0.16, 0.42), (0.13, 0.8), (0, 0.86)], 8, at=(0, 2.84, 0), col="stone_lt", tex="paint", smooth=False)
    for a in range(4):
        with p.at(0, 0, 0, ry=45 + 90 * a):
            p.tube([[0, 2.5, 0.3], [0, 2.72, 0.5], [0, 2.7, 0.72], [0, 2.6, 0.78]], 0.028, 5, "iron_dk", "metal")
            lantern_(p, 0, 2.62, 0.78, 1.15)
        with p.at(0, 0, 0, ry=90 * a):
            p.picture("fish" if a % 2 else "anchor", 0.55, 0.55, at=(0, 1.0, 0.515), col="stone_lt")
    p.weed(0.9, 0.5, at=(0.1, 0.72, 0.62))
    p.weed(0.7, 0.45, at=(-0.62, 0.72, 0.1), r=(0, -90, 0))


@piece()
def gutter(p):
    """The channel down the middle of the market that the fish-blood ran away in."""
    p.box(4.0, 0.012, 0.52, col="slate_lt", tex="flags", bevel=0.0, along="x")
    p.box(4.0, 0.014, 0.2, at=(0, 0.0, 0), col="deep", tex="silt", bevel=0.0, along="x")


@piece()
def fish_spill(p):
    for i in range(7):
        a, r = p.rng.uniform(0, 6.3), p.rng.uniform(0.1, 0.7)
        with p.at(math.cos(a) * r, -0.028, math.sin(a) * r, ry=p.rng.uniform(0, 360)):
            fish_(p, s=0.95, col=["fish", "blue", "fish_red"][i % 3])


@piece()
def mosaic(p):
    """Set in the market's floor when the town was rich: a compass with a fish at its heart."""
    n = 40
    for r0, r1, c in ((2.5, 2.32, "stone_lt"), (2.32, 2.05, "verd_dk"), (2.05, 1.95, "stone_lt")):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p.face([[math.cos(a) * r0, 0.010, math.sin(a) * r0], [math.cos(a) * r1, 0.010, math.sin(a) * r1], [math.cos(b) * r1, 0.010, math.sin(b) * r1], [math.cos(b) * r0, 0.010, math.sin(b) * r0]], p.shade(c, 0.10), "flags")
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p.face([[math.cos(a) * 1.95, 0.008, math.sin(a) * 1.95], [0, 0.008, 0], [math.cos(b) * 1.95, 0.008, math.sin(b) * 1.95]], p.shade("blue_dk", 0.10), "flags")
    p.picture("compass", 3.9, 3.9, at=(0, 0.012, 0), r=(-90, 0, 0), col="stone_lt")


# ---------------------------------------------------------------- the Sea Stair

@piece(ground=False)
def sea_stair(p):
    """Steps from the quay down into the harbour, weed to the tide line. Its top is at z = 0 and
    it goes down towards +z."""
    n = 8
    for i in range(n):
        y = -0.16 - i * 0.19
        p.box(4.2, 0.5, 0.42, at=(0, y - 0.5, 0.2 + i * 0.36), col="stone" if i < 5 else "stone_dk", tex="flags" if i < 5 else "crust", bevel=0.04, along="x", vary=0.05)
    for s in (-1, 1):
        p.slab([(0, 0.25), (3.0, -1.35), (3.0, -2.2), (0, -2.2)], 0.4, at=(s * 2.3 + 0.2, 0, 0), r=(0, -90, 0), col="stone_dk", tex="ashlar")
        p.box(0.62, 0.75, 0.62, at=(s * 2.3, 0.0, 0.1), col="stone", tex="ashlar", bevel=0.06)
        p.ball(0.24, at=(s * 2.3, 0.93, 0.1), col="stone_lt")
        p.tube([[s * 2.3, 0.6, 0.35], [s * 2.3, -0.05, 1.5], [s * 2.3, -0.75, 2.7]], 0.04, 5, "iron", "metal")
    p.weed(1.4, 0.35, at=(-0.8, -1.02, 2.18))


@piece(ground=False)
def mooring(p):
    for x, h in ((-0.35, 1.5), (0.3, 1.9)):
        p.cyl(0.2, h + 1.2, at=(x, SEA - 1.0, 0), r1=0.17, seg=8, col="tar", r=(0, 0, x * 6))
        p.cyl(0.23, 0.42, at=(x, SEA - 0.15, 0), seg=8, col="stone_dk", tex="crust")
    p.tube([[math.sin(a) * 0.36 * 1.1, 0.35 + 0.02 * a, math.cos(a) * 0.26] for a in np.linspace(0, 19, 34)], 0.045)
    lantern_(p, 0.36, 1.2, 0.3, 1.2)
    p.bar([0.3, 1.15, 0], [0.38, 1.22, 0.34], 0.03, col="tar")


@piece()
def gate_arch(p):
    """The town's water gate, broken: a stone jamb and the start of an arch, with the town's arms."""
    p.box(1.5, 0.5, 0.75, at=(0, 0, -0.3), col="stone_dk", tex="ashlar", bevel=0.06, cut=1.0)
    p.box(1.2, 2.9, 0.62, at=(0, 0.48, -0.3), col="stone", tex="ashlar", bevel=0.05, cut=0.9)
    p.box(1.5, 0.26, 0.8, at=(0, 3.3, -0.3), col="stone_lt", tex="flags", bevel=0.05)
    for i, (x, y, r) in enumerate(((0.28, 3.55, -12), (0.62, 3.95, -30))):
        p.box(0.72, 0.5, 0.6, at=(x, y, -0.3), r=(0, 0, r), col="stone", tex="ashlar", bevel=0.06)
    p.slab([(-0.42, 0.55), (0.42, 0.55), (0.42, 0.0), (0, -0.5), (-0.42, 0.0)], 0.08, at=(0, 2.0, 0.09), col="blue_dk", tex="paint")
    p.picture("bell", 0.6, 0.6, at=(0, 2.12, 0.1))
    p.weed(1.1, 0.9, at=(0.0, 3.32, 0.14))


@piece()
def bunting(p):
    """Little flags on a line, 4 m, for the top of a wall."""
    f = lambda u: [(u - 0.5) * 4.0, 3.55 - 0.42 * math.sin(math.pi * u), 0.12]
    p.tube([f(u) for u in np.linspace(0, 1, 9)], 0.018)
    cols = ["red", "bone", "verd", "mustard", "bone", "blue"]
    for i in range(9):
        a, b = np.array(f((i + 0.15) / 9)), np.array(f((i + 0.85) / 9))
        m = (a + b) / 2 - [0, 0.36, -0.04]
        p.face([a, m, b], cols[i % 6], "cloth", both=True, sway=[0.05, 0.7, 0.05])


@piece()
def gull_sits(p):
    p.ball(0.13, at=(0, 0.2, 0), sc=(0.8, 0.85, 1.5), col="bone", seg=7, rings=5)
    p.ball(0.075, at=(0, 0.33, 0.15), col="white", seg=6, rings=4)
    p.bar([0, 0.32, 0.2], [0, 0.30, 0.31], 0.022, 0.005, col="mustard", tex="paint", seg=4)
    p.box(0.2, 0.05, 0.36, at=(0, 0.23, -0.06), col="stone_lt", tex="paint", bevel=0.02, taper=(0.6, 1))
    p.bar([0, 0.2, -0.16], [0, 0.18, -0.34], 0.045, 0.02, col="black", tex="paint", seg=4)
    for s in (-1, 1):
        p.bar([s * 0.04, 0, 0.02], [s * 0.04, 0.12, 0.0], 0.012, col="mustard", tex="paint", seg=3)


@piece()
def hand_cart(p):
    """Tipped up on its end against a wall."""
    with p.at(0, 0.0, 0.12, rx=-78):
        p.box(1.25, 0.08, 1.7, at=(0, 0.2, 0.95), col="drift", tex="planks", along="z", bevel=0.01)
        for s in (-1, 1):
            p.box(0.07, 0.28, 1.7, at=(s * 0.6, 0.24, 0.95), col="drift_dk")
            p.bar([s * 0.45, 0.16, 0.1], [s * 0.45, 0.2, 2.5], 0.04, col="drift_lt")
    for s in (-1, 1):
        with p.at(s * 0.78, 0.5, 0.05, rz=90):
            p.tube([[math.sin(a) * 0.46, 0, math.cos(a) * 0.46] for a in np.linspace(0, 2 * math.pi, 15)[:-1]], 0.05, 5, "tar", "wood", closed=True)
            for k in range(6):
                a = k * math.pi / 3
                p.bar([0, 0, 0], [math.sin(a) * 0.46, 0, math.cos(a) * 0.46], 0.028, col="drift", seg=4)
            p.cyl(0.09, 0.16, at=(0, -0.08, 0), seg=7, col="iron_dk", tex="metal")


common.PIECES = _keep
