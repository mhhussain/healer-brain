# custom.py: the custom quarter: Chandlers' Cross, the Counting Rooms, the Bonded Store and the
# Custom House.
import math

import numpy as np

import common
from common import (W, THICK, SEA, _behind, barrel_, chain, crate_, door, fish_, framing, lantern_, plinth, roof, sack_, window)
from market import awning, sign, shop, counter

PIECES = []
common.PIECES, _keep = PIECES, common.PIECES
piece = common.piece


def candle_(p, x, y, z, h=0.2, r=0.035, lit=True):
    p.lathe([(r * 1.25, 0), (r, 0.03), (r * 0.95, h)], 6, at=(x, y, z), col="bone", tex="paint", vary=0)
    if lit:
        p.lathe([(0.0, h + 0.02), (r * 0.7, h + 0.07), (0.0, h + 0.17)], 5, at=(x, y, z), col="amber", glow=1.0, cap=False)


def books(p, x0, x1, y, z, h=0.34, lean=True):
    """A run of ledgers on a shelf."""
    x = x0
    while x < x1 - 0.05:
        w = p.rng.uniform(0.08, 0.17)
        hh = h * p.rng.uniform(0.75, 1.0)
        c = ("leather", "red_dk", "blue_dk", "verd_dk", "drift_dk", "tar")[p.rng.integers(6)]
        p.box(w - 0.012, hh, 0.24, at=(x + w / 2, y, z), col=c, tex="paint", bevel=0, vary=0.16, skip="bk")
        x += w
        if p.rng.random() < 0.12:
            x += p.rng.uniform(0.08, 0.25)


def column(p, x, z, h, r=0.26, col="stone_lt"):
    p.box(r * 2.7, 0.22, r * 2.7, at=(x, 0, z), col=col, tex="flags", bevel=0.03)
    p.lathe([(r * 1.15, 0.2), (r * 1.2, 0.28), (r, 0.36), (r * 0.9, h - 0.4), (r * 1.1, h - 0.32), (r * 1.3, h - 0.2)], 10, at=(x, 0, z), col=col, tex="paint", cap=False)
    p.box(r * 2.8, 0.2, r * 2.8, at=(x, h - 0.2, z), col=col, tex="flags", bevel=0.03)


# ---------------------------------------------------------------- Chandlers' Cross

@piece()
def shop_candle(p):
    """The chandler's: a bow window full of candles, still burning."""
    _behind(p, W - 0.03, 4.9, 2.8, "slate", tex="ashlar")
    p.panel(W, 4.9, col="stone", tex="ashlar")
    plinth(p, W, 0.45)
    door(p, 1.15, 0.95, 2.05, col="red_dk")
    # the bow window
    p.box(2.0, 0.8, 0.42, at=(-0.62, 0, 0.05), col="blue_dk", tex="planks", bevel=0.03)
    p.box(2.1, 0.07, 0.5, at=(-0.62, 0.8, 0.06), col="drift")
    p.face([[-1.55, 0.86, 0.01], [0.3, 0.86, 0.01], [0.3, 2.2, 0.01], [-1.55, 2.2, 0.01]], "amber", glow=0.45)
    for i in range(9):
        candle_(p, -1.42 + i * 0.2, 0.87, 0.12 + 0.08 * (i % 2), 0.18 + 0.12 * ((i * 5) % 3))
    p.box(1.9, 0.04, 0.2, at=(-0.62, 1.5, 0.1), col="drift", bevel=0.01)
    for i in range(7):
        candle_(p, -1.34 + i * 0.24, 1.54, 0.12, 0.14 + 0.08 * ((i * 3) % 3), 0.045)
    for x in (-1.6, -0.62, 0.36):
        p.box(0.07, 1.42, 0.08, at=(x, 0.86, 0.27), col="blue_dk", bevel=0.01)
    p.box(2.2, 0.16, 0.5, at=(-0.62, 2.25, 0.08), col="blue_dk", tex="planks", bevel=0.03)
    p.box(W, 0.18, 0.2, at=(0, 2.75, 0.04), col="stone_lt", tex="flags", bevel=0.03)
    window(p, -0.95, 3.3, 0.8, 1.05, frame="stone_lt", shut="blue_dk")
    window(p, 0.95, 3.3, 0.8, 1.05, frame="stone_lt", shut="blue_dk", glow=0)
    roof(p, W, 4.85, 3.0, 1.6, col="roof")
    sign(p, 0.42, 3.1, 0.06, "candle", 0.7, "red_dk")


@piece()
def shop_chandler(p):
    """Ship's chandler: blocks, lamps, coils and cordage."""
    shop(p, "slate", "tar_dk", 3.1, "roof", 1.2)
    counter(p, "drift_dk", w=2.3, tilt=0)
    with p.at(0, 0.8, -0.28):
        for i in range(3):
            p.coil(0.08, 0.2, 2, 0.032, at=(-0.8 + i * 0.5, 0.04, 0), layers=2)
        lantern_(p, 0.72, 0.62, 0, 1.0)
        lantern_(p, 0.98, 0.6, 0.1, 0.8, light="verd")
    for i in range(5):
        x = -1.45 + i * 0.6
        p.tube([[x + math.sin(a) * 0.16, 2.1 + math.cos(a) * 0.26, -1.4] for a in np.linspace(0, 9, 16)], 0.035)
    for x in (-1.45, 1.45):
        p.lathe([(0.22, 0), (0.24, 0.1), (0.06, 0.16), (0.05, 0.75), (0.02, 0.8)], 8, at=(x, 0, -0.1), col="iron", tex="metal")
    awning(p, 3.7, 2.72, 0.7, 0.4, ["blue", "bone"], z=0.03)
    sign(p, 0, 3.28, 0.3, "rope_sign", 0.8)
    lantern_(p, 0, 2.45, -0.5, 1.2)


@piece()
def house_stone(p):
    """A merchant's house, dressed stone, three windows and a porch."""
    _behind(p, W - 0.03, 5.6, 2.9, "slate", tex="ashlar")
    p.panel(W, 5.6, col="stone", tex="ashlar")
    plinth(p, W, 0.55)
    for x in (-1.85, 1.85):
        for i in range(9):
            p.box(0.4 if i % 2 else 0.28, 0.52, 0.12, at=(x * (0.985 if i % 2 else 1.0), 0.55 + i * 0.55, 0.02), col="stone_lt", tex="flags", bevel=0.03)
    door(p, 0, 1.1, 2.2, col="verd_dk", frame="stone_lt")
    for s in (-1, 1):
        column(p, s * 0.86, 0.22, 2.6, 0.12)
        window(p, s * 1.38, 1.05, 0.55, 1.15, frame="stone_lt", bars=(1, 2), glow=float(s < 0))
    p.slab([(-1.2, 0), (1.2, 0), (0, 0.62)], 0.5, at=(0, 2.6, 0.42), col="stone_lt", tex="flags")
    p.box(W, 0.18, 0.2, at=(0, 3.25, 0.04), col="stone_lt", tex="flags", bevel=0.03)
    for i, x in enumerate((-1.2, 0, 1.2)):
        window(p, x, 3.75, 0.72, 1.2, frame="stone_lt", arch=True, glow=float(i != 1))
    p.box(W + 0.1, 0.28, 0.4, at=(0, 5.42, 0.06), col="stone_lt", tex="flags", bevel=0.05)
    roof(p, W, 5.6, 3.0, 1.4, col="roof", over=0.12)


@piece()
def pillar_well(p):
    """The Cross Well: a stone ring, a shingled roof, and a bucket that never came up."""
    for r, h, y, c in ((1.02, 0.16, 0, "stone_dk"),):
        p.lathe([(r, 0), (r, h)], 12, at=(0, y, 0), col=c, tex="flags", smooth=False)
    p.lathe([(0.9, 0.16), (0.88, 0.98), (0.95, 1.0), (0.95, 1.14), (0.64, 1.14), (0.62, 0.5), (0, 0.5)], 12, col="stone", tex="ashlar", smooth=False, m=1.6, cols=[None, "stone_lt", "stone_lt", "stone_lt", "stone_dk", "black"])
    for s in (-1, 1):
        p.box(0.18, 2.3, 0.18, at=(s * 0.8, 1.0, 0), col="tar", bevel=0.03)
    p.bar([-0.95, 2.2, 0], [1.0, 2.2, 0], 0.09, col="drift", seg=8)
    p.tube([[math.sin(a) * 0.11 , 2.2 + math.cos(a) * 0.11, 0] + np.array([-0.2 + a * 0.02, 0, 0]) for a in np.linspace(0, 19, 34)], 0.028)
    p.tube([[0.16, 2.12, 0.09], [0.16, 1.45, 0.09]], 0.02)
    p.lathe([(0.12, 0), (0.17, 0.26), (0.15, 0.26), (0.11, 0.03)], 8, at=(0.16, 1.2, 0.09), col="drift", cap=False)
    p.tube([[1.0, 2.2, 0], [1.12, 2.2, 0], [1.12, 1.95, 0], [1.24, 1.95, 0]], 0.028, 5, "iron_dk", "metal")
    with p.at(0, 0, 0.0):
        roof(p, 2.0, 3.0, 1.7, 0.75, over=0.25, front=0.85, col="roof_green", sag=0.03)
    lantern_(p, -0.35, 2.95, 0.1, 1.1)
    p.weed(1.0, 0.6, at=(-0.2, 1.1, 0.96))
    p.weed(0.8, 0.5, at=(-0.9, 1.1, 0.3), r=(0, -70, 0))


@piece()
def signpost(p):
    """Which way to what, for people who are not coming."""
    p.box(0.16, 2.9, 0.16, col="tar", bevel=0.03)
    for y, r, c in ((2.4, 12, "bone"), (2.1, -160, "canvas"), (1.8, 80, "bone")):
        with p.at(0, y, 0, ry=r):
            p.slab([(0.05, 0), (0.95, 0), (1.12, 0.12), (0.95, 0.24), (0.05, 0.24)], 0.05, at=(0, 0, 0.1), col=c, tex="planks", m=1.0)
            for k in range(5):
                p.box(0.08, 0.05, 0.004, at=(0.2 + k * 0.14, 0.1, 0.102), col="tar", bevel=0, vary=0)
    p.ball(0.11, at=(0, 2.98, 0), col="brass", tex="metal")


@piece()
def paving_cross(p):
    """A band of pale stones set in the street, 4 m of it."""
    for i in range(6):
        p.box(0.63, 0.012, 0.62, at=(-1.67 + i * 0.667, 0, 0), col="stone_lt" if i % 2 else "stone", tex="flags", bevel=0.004, vary=0.08)


# ---------------------------------------------------------------- the Counting Rooms

@piece()
def count_wall(p):
    """Panelling below, ledgers above, a century of sums."""
    p.box(W, 4.3, 0.24, at=(0, 0, -0.42), col="leather", tex="planks", bevel=0, cut=1.1, skip="kb", m=2.0)
    for x in (-1.9, 0, 1.9):
        p.box(0.2, 4.2, 0.42, at=(x, 0, -0.16), col="tar", bevel=0.03)
    p.box(W, 0.18, 0.5, at=(0, 4.15, -0.14), col="drift_dk", bevel=0.04)
    p.box(W, 0.14, 0.42, at=(0, 0, -0.14), col="tar")
    for y in (0.14, 0.86, 1.58, 2.3, 3.02, 3.6):
        p.box(W, 0.05, 0.36, at=(0, y, -0.15), col="drift_dk", bevel=0.01)
        for a, b in ((-1.78, -0.12), (0.12, 1.78)):
            if y < 3.5:
                books(p, a, b, y + 0.05, -0.16, 0.56)


@piece()
def count_window(p):
    """Tall windows between pilasters, with a clerk's lamp."""
    p.box(W, 4.3, 0.24, at=(0, 0, -0.42), col="slate_lt", tex="ashlar", bevel=0, cut=1.1, skip="kb")
    p.box(W, 1.0, 0.3, at=(0, 0, -0.2), col="leather", tex="planks", bevel=0.02, along="x")
    for s in (-1, 1):
        window(p, s * 0.95, 1.35, 1.1, 2.2, z=-0.28, glow=0.6, col="blue", frame="stone_lt", arch=True, bars=(1, 3))
    for x in (-1.88, 0, 1.88):
        p.box(0.24, 4.1, 0.34, at=(x, 0, -0.17), col="stone_lt", tex="flags", bevel=0.03)
    p.box(W, 0.26, 0.5, at=(0, 4.1, -0.12), col="stone_lt", tex="flags", bevel=0.05)
    lantern_(p, 0, 2.6, 0.14, 1.1, "brass_dk")
    p.bar([0, 2.66, -0.05], [0, 2.62, 0.16], 0.022, col="brass_dk", tex="metal")


@piece()
def desk_tall(p):
    """A clerk's high desk with its stool, book open, candle burning."""
    for x in (-0.55, 0.55):
        for z in (-0.18, 0.16):
            p.box(0.08, 1.05, 0.08, at=(x, 0, z), col="tar")
    p.box(1.3, 0.08, 0.5, at=(0, 1.02, 0), r=(12, 0, 0), col="leather", tex="planks", along="x", bevel=0.015)
    p.box(1.3, 0.05, 0.16, at=(0, 1.13, -0.22), col="tar")
    p.box(1.1, 0.06, 0.06, at=(0, 0.3, 0.16), col="tar")
    with p.at(0.05, 1.115, 0.02, rx=12):
        p.box(0.62, 0.03, 0.36, col="red_dk", bevel=0.008)
        p.box(0.56, 0.045, 0.33, at=(0, 0.005, 0), col="paper", tex="paint", bevel=0.008, vary=0)
        p.picture("ledger", 0.55, 0.33, at=(0, 0.052, 0), r=(-90, 0, 0))
    candle_(p, -0.5, 1.17, -0.2, 0.2)
    p.lathe([(0.045, 0), (0.05, 0.06), (0.03, 0.09)], 6, at=(0.52, 1.17, -0.2), col="ink", tex="paint")
    p.tube([[0.53, 1.22, -0.2], [0.6, 1.4, -0.24], [0.58, 1.55, -0.3]], [0.008, 0.03, 0.004], 4, "bone", "paint")


@piece()
def strongroom(p):
    """The strongroom: an iron door as thick as a wall, not quite shut."""
    p.box(W, 4.3, 0.5, at=(0, 0, -0.46), col="stone_dk", tex="ashlar", bevel=0.03, cut=1.0, skip="kb")
    p.lathe([(1.62, 0), (1.62, 0.16), (1.36, 0.22), (1.36, 0.0)], 20, at=(0, 1.72, -0.2), r=(90, 0, 0), col="iron", tex="metal", cap=False)
    p.lathe([(1.36, 0.02), (0, 0.02)], 20, at=(0, 1.72, -0.2), r=(90, 0, 0), col="black", cap=False)
    with p.at(-1.3, 1.72, 0.02, ry=-17):
        p.lathe([(1.3, 0.0), (1.3, 0.16), (1.18, 0.22), (0.0, 0.22)], 20, at=(1.3, 0, -0.1), r=(90, 0, 0), col="iron_dk", tex="metal")
        for a in range(8):
            q = a * math.pi / 4
            p.ball(0.075, at=(1.3 + math.cos(q) * 1.04, math.sin(q) * 1.04, 0.12), col="brass", tex="metal", seg=6, rings=4)
        p.lathe([(0.34, 0), (0.36, 0.04), (0.34, 0.08)], 12, at=(1.3, 0, 0.18), r=(90, 0, 0), col="brass", tex="metal", cap=False)
        for a in range(4):
            q = a * math.pi / 4
            p.bar([1.3 - math.cos(q) * 0.44, -math.sin(q) * 0.44, 0.24], [1.3 + math.cos(q) * 0.44, math.sin(q) * 0.44, 0.24], 0.03, col="brass", tex="metal")
        p.picture("crown", 0.5, 0.5, at=(1.3, 0.66, 0.125))
    for x in (-1.85, 1.85):
        p.box(0.28, 4.3, 0.3, at=(x, 0, -0.14), col="stone", tex="ashlar", bevel=0.04)
    p.box(W, 0.26, 0.5, at=(0, 4.1, -0.12), col="stone_lt", tex="flags", bevel=0.05)
    for i in range(12):
        a, r = p.rng.uniform(0, 6.3), p.rng.uniform(0, 0.5)
        p.cyl(0.05, 0.015, at=(0.9 + math.cos(a) * r, 0.0, 0.32 + math.sin(a) * r * 0.4), seg=7, col="amber", tex="metal", bevel=0)


@piece()
def coin_chest(p):
    p.box(1.0, 0.5, 0.52, col="leather", tex="planks", bevel=0.02, along="x")
    for x in (-0.4, 0, 0.4):
        p.box(0.09, 0.52, 0.55, at=(x, 0, 0), col="brass_dk", tex="metal", bevel=0.01)
    with p.at(0, 0.5, -0.24, rx=-62):
        p.lathe([(0.26, -0.5), (0.26, 0.5)], 8, at=(0, 0.0, 0.26), r=(0, 0, 90), col="leather", tex="planks", arc=180.0) if False else None
        p.box(1.0, 0.16, 0.5, at=(0, 0, 0.25), col="leather", tex="planks", bevel=0.05, along="x")
    p.box(0.88, 0.04, 0.42, at=(0, 0.47, 0), col="brass", tex="crust", bevel=0.01, m=0.8)
    for i in range(10):
        p.cyl(0.05, 0.02, at=(p.rng.uniform(-0.38, 0.38), 0.51 + 0.01 * (i % 3), p.rng.uniform(-0.15, 0.15)), r=(p.rng.uniform(-30, 30), 0, p.rng.uniform(-30, 30)), seg=7, col="amber", tex="metal", bevel=0)


@piece()
def ledger_stack(p):
    y = 0.0
    for i in range(7):
        w = 0.5 + p.rng.uniform(-0.05, 0.1)
        h = p.rng.uniform(0.07, 0.13)
        c = ("leather", "red_dk", "blue_dk", "verd_dk")[i % 4]
        with p.at(0, y, 0, ry=p.rng.uniform(-22, 22)):
            p.box(w, h, 0.38, col=c, tex="paint", bevel=0.01, wear=0.5)
            p.box(w - 0.02, h - 0.03, 0.385, at=(0.02, 0.015, 0), col="paper", tex="paint", bevel=0)
        y += h
    with p.at(0.62, 0, 0.05, ry=20):
        for i in range(4):
            p.box(0.48, 0.09, 0.36, at=(0, i * 0.095, 0), r=(0, p.rng.uniform(-15, 15), 0), col=("blue_dk", "leather", "red_dk", "drift_dk")[i], tex="paint", bevel=0.01)
        candle_(p, 0, 0.38, 0, 0.12)


@piece()
def papers(p):
    """Pages on the floor."""
    for i in range(14):
        with p.at(p.rng.normal(0, 0.8), 0.006 + i * 0.0007, p.rng.normal(0, 0.55), ry=p.rng.uniform(0, 360)):
            p.picture("ledger", 0.52, 0.4, r=(-90, 0, 0), col="canvas" if i % 3 else "bone")


@piece()
def carpet(p):
    """A runner, 4 m of it, worn down its middle."""
    p.box(4.0, 0.010, 2.0, col="blue_dk", tex="cloth", bevel=0, vary=0, along="x")
    for s in (-1, 1):
        p.box(4.0, 0.0125, 0.12, at=(0, 0, s * 0.82), col="mustard", tex="cloth", bevel=0, vary=0, along="x")
        p.box(4.0, 0.012, 0.05, at=(0, 0, s * 0.64), col="red_dk", tex="cloth", bevel=0, vary=0, along="x")
    for i in range(4):
        x = -1.5 + i
        p.face([[x - 0.3, 0.0128, 0], [x, 0.0128, 0.3], [x + 0.3, 0.0128, 0], [x, 0.0128, -0.3]], "mustard", "cloth")
        p.face([[x - 0.17, 0.0135, 0], [x, 0.0135, 0.17], [x + 0.17, 0.0135, 0], [x, 0.0135, -0.17]], "red_dk", "cloth")


@piece()
def chequer(p):
    """The exchequer's own board, let into the floor: 8 by 5 m of slate and pale stone that money
    was counted out on, in a brass line."""
    for i in range(8):
        for j in range(5):
            p.box(0.98, 0.010, 0.98, at=(i - 3.5, 0, j - 2.0), col="slate" if (i + j) % 2 else "stone_lt", tex="flags", bevel=0, vary=0.16)
    for s in (-1, 1):
        p.box(8.5, 0.012, 0.10, at=(0, 0, s * 2.68), col="mustard", tex="metal", bevel=0, along="x")
        p.box(0.10, 0.012, 5.46, at=(s * 4.2, 0, 0), col="mustard", tex="metal", bevel=0, along="z")
        for t in (-1, 1):
            p.face([[s * 4.2 - 0.3, 0.013, t * 2.68], [s * 4.2, 0.013, t * 2.68 + 0.3], [s * 4.2 + 0.3, 0.013, t * 2.68], [s * 4.2, 0.013, t * 2.68 - 0.3]], "red_dk", "flags")


@piece()
def bay_marks(p):
    """A storage bay painted on the bricks, 5 by 3.6 m, with a pallet's worth of boards left in it."""
    for s in (-1, 1):
        p.box(5.0, 0.008, 0.11, at=(0, 0, s * 1.8), col="mustard", tex="crust", bevel=0, along="x")
        p.box(0.11, 0.008, 3.6, at=(s * 2.45, 0, 0), col="mustard", tex="crust", bevel=0, along="z")
    for i in range(5):
        p.box(2.2, 0.014, 0.26, at=(-0.7, 0, -0.9 + i * 0.36), col="drift_dk", tex="planks", bevel=0, along="x", vary=0.25)


@piece()
def pillar_ledger(p):
    """A column with a ring of desk and shelves built round it."""
    p.lathe([(1.02, 0), (1.02, 0.12), (0.95, 0.16)], 12, col="tar", tex="planks", smooth=False)
    p.lathe([(0.9, 0.14), (0.9, 1.0)], 12, col="leather", tex="planks", smooth=False, cap=False)
    p.lathe([(1.0, 1.0), (1.04, 1.04), (1.0, 1.1), (0.5, 1.14)], 12, col="drift_dk", tex="planks", smooth=False, cap=False)
    p.lathe([(0.5, 1.1), (0.46, 3.4)], 12, col="stone_lt", tex="paint", cap=False)
    p.lathe([(0.5, 3.4), (0.72, 3.55), (0.74, 3.75)], 12, col="stone", tex="flags", smooth=False)
    for y in (1.75, 2.45):
        p.lathe([(0.82, 0), (0.82, 0.05)], 12, at=(0, y, 0), col="drift_dk", tex="planks", smooth=False)
        for k in range(20):
            if p.rng.random() < 0.85:
                with p.at(0, y + 0.05, 0, ry=18 * k):
                    p.box(0.16, p.rng.uniform(0.32, 0.48), 0.22, at=(0, 0, 0.66), col=("leather", "red_dk", "blue_dk", "verd_dk", "tar")[p.rng.integers(5)], tex="paint", bevel=0.012, wear=0.5)
    for k in range(6):
        with p.at(0, 1.13, 0, ry=60 * k + 10):
            if k % 2:
                candle_(p, 0, 0, 0.82, 0.22)
            else:
                with p.at(0, 0.02, 0.76, rx=8):
                    p.box(0.46, 0.04, 0.32, col="paper", tex="paint", bevel=0.006, vary=0)
                    p.picture("ledger", 0.45, 0.31, at=(0, 0.045, 0), r=(-90, 0, 0))


# ---------------------------------------------------------------- the Bonded Store

def box_(p, w, h, d, at, ry=0, col="drift"):
    """A plain crate for the back of a shelf."""
    with p.at(*at, ry=ry):
        p.box(w, h, d, col=col, tex="planks", bevel=0.015, m=0.9, along="x", skip="bk")
        for s in (-1, 1):
            p.box(0.08, h + 0.01, 0.03, at=(s * (w / 2 - 0.05), 0, d / 2 + 0.01), col=col, bevel=0, wear=0.4, skip="bk")


def cask_end(p, x, y, z, r=0.42, ln=1.0, seal=True):
    """A cask on its side, its end to the room."""
    barrel_(p, r * 0.88, ln, at=(x, y, z), rr=(90, 0, 0), col="drift" if p.rng.random() < 0.6 else "drift_dk", seg=11)
    p.cyl(0.035, 0.07, at=(x, y - r * 0.55, z + ln - 0.03), r=(90, 0, 0), seg=6, col="brass", tex="metal", bevel=0)
    if seal:
        p.lathe([(0.085, 0), (0.07, 0.02), (0, 0.022)], 8, at=(x + 0.1, y + 0.1, z + ln - 0.035), r=(90, 0, 0), col="wax", cap=False)


@piece()
def store_wall(p):
    """Brick vaults with the bonded casks racked in them, under the Crown's seal."""
    p.box(W, 0.9, 0.55, at=(0, 3.1, -0.3), col="brick", tex="brick", bevel=0, skip="kb", along="x")
    p.panel(W, 3.2, at=(0, 0, -1.25), col="brick_dk", tex="brick")
    for x in (-1.78, 1.78):
        p.box(0.44, 3.2, 1.2, at=(x, 0, -0.62), col="brick", tex="brick", bevel=0.03, cut=1.0, along="y")
    for a in np.linspace(0.12, math.pi - 0.12, 11):
        p.box(0.34, 0.44, 0.62, at=(math.cos(a) * 1.62, 2.3 + math.sin(a) * 0.95 - 0.22, -0.28), r=(0, 0, math.degrees(a) - 90), col="stone", tex="flags", bevel=0.03)
    p.box(W, 0.22, 0.7, at=(0, 3.95, -0.26), col="stone", tex="flags", bevel=0.05)
    p.box(3.1, 0.14, 0.9, at=(0, 0.02, -0.7), col="tar", tex="planks", along="x")
    for x in (-1.02, 0, 1.02):
        cask_end(p, x, 0.62, -1.12, 0.46)
    for x in (-0.52, 0.52):
        cask_end(p, x, 1.42, -1.12, 0.46)
    cask_end(p, 0.0, 2.2, -1.12, 0.44)


@piece()
def store_shelves(p):
    """Racking to the roof: crates, bales and jars, each with its ticket."""
    p.panel(W, 4.2, at=(0, 0, -1.0), col="brick_dk", tex="brick")
    for x in (-1.88, 0, 1.88):
        p.box(0.18, 4.3, 0.18, at=(x, 0, -0.12), col="drift_dk", bevel=0.03)
        p.box(0.18, 4.3, 0.18, at=(x, 0, -0.85), col="drift_dk", bevel=0.0)
    for j, y in enumerate((0.12, 1.45, 2.75)):
        p.box(W, 0.12, 0.92, at=(0, y, -0.5), col="drift", tex="planks", along="x", bevel=0.015)
        for i, x in enumerate((-1.38, -0.5, 0.48, 1.36)):
            k = (i * 3 + j * 5) % 5
            if k in (0, 3):
                box_(p, 0.74, 0.62, 0.7, at=(x, y + 0.12, -0.45), ry=p.rng.uniform(-7, 7), col="drift_lt" if k else "drift")
                if j == 1:
                    box_(p, 0.5, 0.42, 0.5, at=(x + 0.05, y + 0.74, -0.45), ry=14)
            elif k == 1:
                sack_(p, (x - 0.15, y + 0.12, -0.45), 1.0, 20)
                sack_(p, (x + 0.24, y + 0.12, -0.38), 0.85, 100, "canvas")
            elif k == 2:
                for dx in (-0.2, 0.2):
                    p.lathe([(0.12, 0), (0.19, 0.15), (0.18, 0.4), (0.09, 0.52), (0.11, 0.58)], 7, at=(x + dx, y + 0.12, -0.42), col="verd_dk" if dx > 0 else "blue_dk", tex="paint")
            else:
                barrel_(p, 0.26, 0.66, at=(x, y + 0.12, -0.42), seg=8)
            p.box(0.16, 0.11, 0.012, at=(x, y + 0.0, -0.03), col="paper", tex="paint", bevel=0, vary=0)
    p.box(W, 0.14, 0.3, at=(0, 4.2, -0.12), col="drift_dk")


@piece()
def pillar_casks(p):
    """Casks stood on end and stacked, roped and sealed: as good as a wall."""
    for k in range(5):
        a = 2 * math.pi * k / 5
        barrel_(p, 0.36, 1.05, at=(math.sin(a) * 0.62, 0, math.cos(a) * 0.62), col="drift" if k % 2 else "drift_dk")
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.5
        barrel_(p, 0.36, 1.02, at=(math.sin(a) * 0.5, 1.06, math.cos(a) * 0.5), col="drift_dk" if k % 2 else "drift")
    barrel_(p, 0.46, 1.1, at=(0.03, 2.09, 0), col="drift")
    p.tube([[math.sin(a) * 1.0, 0.62 + 0.04 * math.sin(a * 3), math.cos(a) * 1.0] for a in np.linspace(0, 2 * math.pi, 17)[:-1]], 0.045, closed=True)
    p.tube([[math.sin(a) * 0.9, 1.66 + 0.04 * math.sin(a * 2), math.cos(a) * 0.9] for a in np.linspace(0, 2 * math.pi, 17)[:-1]], 0.04, closed=True)
    for a in (-0.6, 0.6, 2.4):
        with p.at(math.sin(a) * 1.03, 0.55, math.cos(a) * 1.03, ry=math.degrees(a)):
            p.box(0.3, 0.38, 0.02, col="paper", tex="paint", bevel=0, vary=0)
            p.lathe([(0.09, 0), (0.07, 0.025), (0, 0.03)], 8, at=(0.02, 0.1, 0.02), r=(90, 0, 0), col="wax", cap=False)


@piece()
def weigh_scales(p):
    """The great beam scales, against a wall."""
    p.box(1.5, 0.14, 0.5, col="tar", tex="planks", along="x")
    p.box(0.16, 2.6, 0.16, at=(0, 0.1, -0.08), col="iron_dk", tex="metal", bevel=0.03)
    p.lathe([(0.16, 0), (0.13, 0.08), (0, 0.16)], 8, at=(0, 2.68, -0.08), col="brass", tex="metal")
    with p.at(0, 2.45, 0.04, rz=5):
        p.box(2.2, 0.12, 0.08, at=(0, -0.06, 0), col="brass", tex="metal", bevel=0.02)
    for s in (-1, 1):
        y = 2.45 + s * 1.05 * math.sin(math.radians(5))
        for k in range(3):
            a = 2 * math.pi * k / 3
            p.bar([s * 1.05, y, 0.04], [s * 1.05 + math.sin(a) * 0.4, y - 1.4, 0.04 + math.cos(a) * 0.22], 0.012, col="iron", tex="metal", seg=3)
        p.lathe([(0.1, -0.1), (0.36, -0.05), (0.44, 0.03), (0.40, 0.03), (0.0, -0.05)], 12, at=(s * 1.05, y - 1.4, 0.04), col="brass", tex="metal", sy=0.55, cap=False)
    for i in range(3):
        p.lathe([(0.12 - i * 0.02, 0), (0.12 - i * 0.02, 0.16), (0.04, 0.2), (0.05, 0.25)], 8, at=(-1.05 + i * 0.12, 0.98, 0.04), col="iron", tex="metal")
    sack_(p, (1.05, 1.14, 0.04), 0.7, 30)


@piece()
def rails(p):
    """Barrow rails let into the floor, 4 m."""
    for s in (-1, 1):
        p.box(4.0, 0.016, 0.08, at=(0, 0, s * 0.42), col="iron", tex="metal", bevel=0.004, along="x")
    for i in range(5):
        p.box(0.2, 0.010, 1.3, at=(-1.6 + i * 0.8, 0, 0), col="drift_dk", bevel=0.003, along="z")


# ---------------------------------------------------------------- the Custom House

@piece()
def hall_wall(p):
    """The Custom House: pilasters, a tall window and the Crown's banner."""
    p.box(W, 5.4, 0.24, at=(0, 0, -0.44), col="slate_lt", tex="ashlar", bevel=0, cut=1.1, skip="kb")
    p.box(W, 0.9, 0.36, at=(0, 0, -0.24), col="stone", tex="flags", bevel=0.03, along="x")
    window(p, 0, 1.35, 1.7, 3.2, z=-0.31, glow=0.6, col="blue", frame="stone_lt", arch=True, bars=(2, 4))
    column(p, -2.0 + 0.001, -0.08, 5.0, 0.27)
    p.box(W, 0.5, 0.62, at=(0, 5.0, -0.18), col="stone_lt", tex="flags", bevel=0.06)
    p.box(W, 0.14, 0.76, at=(0, 5.46, -0.14), col="stone", tex="flags", bevel=0.04)


@piece()
def hall_banner(p):
    """The same, with a banner where the window would be."""
    p.box(W, 5.4, 0.24, at=(0, 0, -0.44), col="slate_lt", tex="ashlar", bevel=0, cut=1.1, skip="kb")
    p.box(W, 0.9, 0.36, at=(0, 0, -0.24), col="stone", tex="flags", bevel=0.03, along="x")
    column(p, -2.0 + 0.001, -0.08, 5.0, 0.27)
    p.box(W, 0.5, 0.62, at=(0, 5.0, -0.18), col="stone_lt", tex="flags", bevel=0.06)
    p.box(W, 0.14, 0.76, at=(0, 5.46, -0.14), col="stone", tex="flags", bevel=0.04)
    p.bar([-0.95, 4.72, 0.02], [0.95, 4.72, 0.02], 0.04, col="brass", tex="metal")
    f = lambda u, v: [(u - 0.5) * 1.6, 4.7 - v * (3.1 - 0.4 * abs(u - 0.5) * 2), 0.02 + 0.05 * math.sin(u * 9 + v * 2)]
    p.sheet(f, 6, 5, "blue_dk", "cloth", False, lambda u, v: v * 0.4)
    p.picture("crown", 1.1, 1.1, at=(0, 3.75, 0.09), sway=0.1)
    p.picture("scales", 0.95, 0.95, at=(0, 2.65, 0.09), sway=0.25)


@piece()
def hall_bench(p):
    """Corrow's bench: a wall of oak with a chair above it, and scales a man could sit in."""
    p.box(6.6, 1.5, 0.6, at=(0, 0, 0.0), col="leather", tex="planks", bevel=0.04, cut=1.2, along="x")
    p.box(6.9, 0.14, 0.72, at=(0, 1.5, 0.0), col="tar", bevel=0.03)
    for i in range(6):
        x = -2.75 + i * 1.1
        p.box(0.8, 0.95, 0.05, at=(x, 0.28, 0.31), col="drift_dk", tex="planks", bevel=0.02, along="y")
        p.box(0.12, 1.5, 0.1, at=(x - 0.55, 0, 0.31), col="tar")
    p.box(2.4, 2.9, 0.4, at=(0, 1.6, -0.22), col="tar", tex="planks", bevel=0.05, cut=1.2)
    p.slab([(-1.45, 0), (1.45, 0), (1.45, 0.2), (0, 1.05), (-1.45, 0.2)], 0.55, at=(0, 4.5, 0.06), col="leather", tex="planks")
    p.lathe([(0.78, 0), (0.8, 0.05), (0.7, 0.1), (0, 0.1)], 18, at=(0, 3.35, 0.0), r=(90, 0, 0), col="brass", tex="metal")
    p.picture("crown", 1.05, 1.05, at=(0, 3.35, 0.115))
    p.box(1.1, 1.0, 0.1, at=(0, 1.65, 0.02), col="red_dk", tex="cloth", bevel=0.04)
    for s in (-1, 1):
        # the scales, one each side, hung from brass arms
        p.bar([s * 1.9, 1.6, 0.0], [s * 1.9, 4.4, 0.0], 0.07, col="brass", tex="metal", seg=8)
        with p.at(s * 1.9, 4.35, 0.05, rz=-s * 7):
            p.box(1.9, 0.1, 0.1, at=(0, -0.05, 0), col="brass", tex="metal", bevel=0.02)
            for k in (-1, 1):
                for q in (-0.28, 0.28):
                    p.bar([k * 0.88, 0, 0], [k * 0.88 + q, -1.1, 0.12], 0.013, col="brass", tex="metal", seg=3)
                p.lathe([(0.1, -0.08), (0.34, 0.0), (0.30, 0.0), (0, -0.05)], 10, at=(k * 0.88, -1.1, 0.08), col="brass", tex="metal", sy=0.6, cap=False)
        for i in range(3):
            candle_(p, s * (2.6 + i * 0.22), 1.64, 0.1, 0.2 + 0.08 * i, 0.05)
        for i in range(4):
            p.box(0.5, 0.1, 0.36, at=(s * 1.25, 1.64 + i * 0.1, 0.05), r=(0, p.rng.uniform(-14, 14), 0), col=("red_dk", "blue_dk", "leather", "verd_dk")[i], tex="paint", bevel=0.01)


@piece()
def pillar_marble(p):
    """A marble column, banded in brass."""
    p.lathe([(1.02, 0), (1.02, 0.24), (0.94, 0.3)], 8, col="slate", tex="flags", smooth=False)
    p.lathe([(0.86, 0.3), (0.88, 0.42), (0.74, 0.52)], 14, col="stone_lt", tex="paint", cap=False)
    for k in range(14):
        a = 2 * math.pi * k / 14
        p.cyl(0.155, 2.7, at=(math.sin(a) * 0.58, 0.5, math.cos(a) * 0.58), r1=0.14, seg=6, col="stone_lt", tex="paint", bevel=0, vary=0.03)
    p.lathe([(0.6, 0.5), (0.55, 3.2)], 12, col="stone", tex="paint", cap=False)
    for y in (0.62, 2.95):
        p.lathe([(0.75, 0), (0.79, 0.05), (0.75, 0.1)], 16, at=(0, y, 0), col="brass", tex="metal", cap=False)
    p.lathe([(0.72, 3.15), (0.95, 3.4), (0.98, 3.45)], 14, col="stone_lt", tex="paint", cap=False)
    p.box(1.9, 0.26, 1.9, at=(0, 3.42, 0), col="stone_lt", tex="flags", bevel=0.06)
    p.lathe([(0.3, 0), (0.28, 0.05), (0, 0.06)], 12, at=(-0.52, 1.8, 0.52), r=(90, 0, 0), col="wax") if False else None


@piece()
def seal_floor(p):
    """The Crown's seal, inlaid in the hall floor, sixteen metres across."""
    def ring(r0, r1, n, cols, y=0.010, tex="flags"):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            m = 3 if r0 > 4 else 1
            for k in range(m):
                a0, b0 = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
                p.face([[math.cos(a0) * r0, y, math.sin(a0) * r0], [math.cos(a0) * r1, y, math.sin(a0) * r1], [math.cos(b0) * r1, y, math.sin(b0) * r1], [math.cos(b0) * r0, y, math.sin(b0) * r0]], cols[i % len(cols)], tex)
    ring(8.0, 7.7, 24, ["brass_dk"], tex="metal")
    ring(7.7, 6.2, 24, ["slate", "stone"])
    ring(6.2, 6.0, 24, ["brass_dk"], tex="metal")
    ring(6.0, 4.4, 16, ["blue_dk", "slate"])
    ring(4.4, 4.2, 24, ["brass_dk"], tex="metal")
    ring(4.2, 0.01, 16, ["slate_lt", "blue_dk"])
    p.picture("crown", 4.6, 4.6, at=(0, 0.013, 0.2), r=(-90, 0, 0), col="drift_lt")
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        p.picture("coin" if i % 2 else "scales", 1.0, 1.0, at=(math.cos(a) * 6.95, 0.013, math.sin(a) * 6.95), r=(-90, 0, 0), col="drift")


@piece()
def queue_rope(p):
    """Brass posts and a red rope, for people waiting to be taxed."""
    for x in (-1.4, 0, 1.4):
        p.lathe([(0.2, 0), (0.18, 0.05), (0.04, 0.09), (0.035, 0.9), (0.07, 0.94), (0.06, 1.0), (0, 1.03)], 9, at=(x, 0, 0), col="brass", tex="metal")
    for a in (-1.4, 0):
        p.tube([[a + 1.4 * t, 0.9 - 0.28 * math.sin(math.pi * t), 0] for t in np.linspace(0, 1, 9)], 0.04, 6, "red", "rope")


@piece()
def tax_chests(p):
    """What was seized: chests, stacked, chained and sealed."""
    for x, y, w, r in ((-0.55, 0, 1.0, 3), (0.55, 0, 0.95, -4), (0.0, 0.56, 1.0, 8)):
        with p.at(x, y, 0, ry=r):
            p.box(w, 0.54, 0.52, col="leather" if y else "drift_dk", tex="planks", bevel=0.03, along="x")
            for k in (-0.34, 0.34):
                p.box(0.08, 0.56, 0.55, at=(k, 0, 0), col="iron_dk", tex="metal", bevel=0.01)
            p.lathe([(0.11, 0), (0.09, 0.03), (0, 0.035)], 8, at=(0, 0.3, 0.26), r=(90, 0, 0), col="wax", cap=False)
    chain(p, [-1.0, 0.62, 0.3], [1.0, 0.5, 0.3], 11, 0.18, 0.04)


common.PIECES = _keep
