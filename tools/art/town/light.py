# light.py: the Mole and the Harbour Light.
import math

import numpy as np

import common
from common import (W, THICK, SEA, chain, crate_, lantern_, window)

PIECES = []
common.PIECES, _keep = PIECES, common.PIECES
piece = common.piece


@piece()
def pier_screen(p):
    """The weather side of the Mole: tall posts and storm boards, half of them gone."""
    z = -THICK / 2
    for x in (-1.75, 0.0, 1.75):
        h = 3.2 + p.rng.uniform(-0.3, 0.5)
        p.box(0.3, h, 0.32, at=(x, 0, z), col="drift_dk", bevel=0.045, r=(p.rng.uniform(-1.5, 1.5), 0, p.rng.uniform(-1.5, 1.5)))
        p.cyl(0.21, 0.1, at=(x, h - 0.04, z), seg=8, col="iron", tex="metal")
    for i, y in enumerate((0.1, 0.5, 0.9, 1.3, 2.0, 2.45)):
        w = W if i != 4 else 1.9
        x = 0 if i != 4 else -0.95
        p.box(w, 0.34, 0.08, at=(x, y, z + 0.2), col=("drift", "drift_dk", "drift_lt")[i % 3], bevel=0.02, r=(0, 0, p.rng.uniform(-1.2, 1.2)), vary=0.12)
    p.bar([0.15, 1.7, z + 0.14], [1.7, 2.9, z + 0.14], 0.07, col="tar", square=True)
    p.weed(1.0, 0.6, at=(-0.9, 0.62, z + 0.27))


@piece()
def pier_screen_net(p):
    """The same, with a storm-torn sail lashed across it."""
    z = -THICK / 2
    for x in (-1.75, 0.0, 1.75):
        h = 3.2 + p.rng.uniform(-0.3, 0.5)
        p.box(0.3, h, 0.32, at=(x, 0, z), col="drift_dk", bevel=0.045, r=(p.rng.uniform(-1.5, 1.5), 0, p.rng.uniform(-1.5, 1.5)))
    for i, y in enumerate((0.1, 0.5, 0.9)):
        p.box(W, 0.34, 0.08, at=(0, y, z + 0.2), col=("drift", "drift_dk", "drift_lt")[i % 3], bevel=0.02, vary=0.12)
    f = lambda u, v: [-1.7 + u * 3.3, 3.0 - 0.25 * math.sin(u * math.pi) - v * (1.7 + 0.35 * math.sin(u * 11)), z + 0.24 + 0.12 * math.sin(u * 6 + v * 3)]
    p.sheet(f, 7, 4, "canvas", "cloth", True, lambda u, v: 0.15 + v * 0.7)
    p.tube([f(u, 0) for u in np.linspace(0, 1, 9)], 0.03)
    p.ball(0.3, at=(1.2, 0.95, z + 0.42), sc=(1, 1, 0.4), col="red", seg=10, rings=5) if False else None


@piece()
def life_ring(p):
    with p.at(0, 1.35, 0.06, rx=90):
        n = 16
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p.tube([[math.sin(a) * 0.34, 0, math.cos(a) * 0.34], [math.sin(b) * 0.34, 0, math.cos(b) * 0.34]], 0.09, 6, "red" if (i // 2) % 2 else "bone", "paint")
    p.tube([[math.sin(a) * 0.45, 1.35 + math.cos(a) * 0.45, 0.1] for a in np.linspace(0, 2 * math.pi, 17)[:-1]], 0.018, closed=True)


@piece()
def pier_deck(p):
    """A run of heavier boards down the middle of the pier, 4 m, bolted."""
    for i in range(3):
        p.box(4.0, 0.014, 0.52, at=(0, 0, -0.56 + i * 0.56), col=("drift", "drift_dk", "drift")[i], bevel=0.004, along="x", vary=0.1)
        for x in (-1.85, 1.85):
            p.cyl(0.05, 0.018, at=(x, 0, -0.56 + i * 0.56), seg=6, col="iron", tex="metal", bevel=0)


@piece()
def mole_gate(p):
    """The Mole's gate, shut: two leaves of tarred oak and iron, three dead lamps over them."""
    for s in (-1, 1):
        p.box(0.4, 3.1, 0.5, at=(s * 2.82, 0, 0), col="stone_dk", tex="ashlar", bevel=0.05)
        p.box(0.52, 0.2, 0.62, at=(s * 2.82, 3.1, 0), col="stone_lt", tex="flags", bevel=0.04)
        for i in range(6):
            p.box(0.42, 2.55 + 0.04 * (i % 2), 0.16, at=(s * (0.22 + i * 0.425), 0.06, 0), col="tar" if i % 2 else "drift_dk", bevel=0.02, vary=0.1)
        for y in (0.45, 1.35, 2.2):
            p.box(2.5, 0.16, 0.24, at=(s * 1.3, y, 0), col="iron", tex="metal", bevel=0.02)
            for i in range(5):
                p.ball(0.055, at=(s * (0.3 + i * 0.5), y + 0.08, 0.13), col="brass", tex="metal", seg=5, rings=3)
        p.tube([[math.sin(a) * 0.16 + s * 0.3, 1.12 + math.cos(a) * 0.16, 0.16] for a in np.linspace(0, 2 * math.pi, 10)[:-1]], 0.03, 5, "brass", "metal", closed=True)
    chain(p, [-0.9, 1.7, 0.2], [0.9, 1.7, 0.2], 13, 0.35, 0.055)
    chain(p, [-0.9, 0.95, 0.2], [0.9, 1.5, 0.2], 13, 0.2, 0.055)
    p.box(0.42, 0.5, 0.16, at=(0, 1.0, 0.2), col="brass", tex="metal", bevel=0.04)
    p.picture("key", 0.34, 0.34, at=(0, 1.25, 0.285), col="tar")


@piece()
def mole_gate_open(p):
    """The same leaves, swung back along the wall."""
    for s in (-1, 1):
        p.box(0.4, 3.1, 0.5, at=(s * 2.82, 0, 0), col="stone_dk", tex="ashlar", bevel=0.05)
        p.box(0.52, 0.2, 0.62, at=(s * 2.82, 3.1, 0), col="stone_lt", tex="flags", bevel=0.04)
        with p.at(s * 2.86, 0, 0.1, ry=-s * 88):
            for i in range(6):
                p.box(0.42, 2.55 + 0.04 * (i % 2), 0.12, at=(-s * (0.22 + i * 0.425), 0.06, 0), col="tar" if i % 2 else "drift_dk", bevel=0.02, vary=0.1)
            for y in (0.45, 1.35, 2.2):
                p.box(2.5, 0.16, 0.16, at=(-s * 1.3, y, 0), col="iron", tex="metal", bevel=0.02)


@piece()
def wall_sea(p):
    """The Light's own wall: great blocks and broken rock, crusted to the top."""
    for j in range(4):
        x = -2.0
        k = 0
        while x < 1.99:
            w = min((1.25, 1.6, 0.95, 1.45)[(k + j * 3) % 4], 2.0 - x)
            if 2.0 - x - w < 0.4:
                w = 2.0 - x
            p.box(w - 0.03, 0.78, 0.7, at=(x + w / 2, j * 0.77, -0.38 - 0.05 * j + p.rng.uniform(-0.05, 0.05)), r=(p.rng.uniform(-2, 2), p.rng.uniform(-2, 2), 0), col="stone_dk" if j < 2 else "stone", tex="crust" if j == 0 or (j == 1 and k % 2) else "ashlar", bevel=0.07, along="x", skip="k")
            x += w
            k += 1
    p.rock(0.62, at=(-1.2, 0.05, 0.0), sc=(1.1, 0.7, 0.6), tex="crust")
    p.rock(0.45, at=(1.3, 0.0, 0.02), sc=(1.1, 0.8, 0.6))
    p.rock(0.6, at=(0.7, 3.1, -0.6), sc=(1.2, 0.5, 0.8))
    p.weed(1.4, 0.9, at=(0.2, 1.5, 0.02))


@piece()
def wall_sea_rail(p):
    """The same, lower, with an iron rail and the open sea beyond."""
    for j in range(3):
        x = -2.0
        k = 0
        while x < 1.99:
            w = min((1.6, 0.95, 1.45, 1.25)[(k + j * 3) % 4], 2.0 - x)
            if 2.0 - x - w < 0.4:
                w = 2.0 - x
            p.box(w - 0.03, 0.7, 0.7, at=(x + w / 2, j * 0.69, -0.38 - 0.05 * j), r=(p.rng.uniform(-2, 2), p.rng.uniform(-2, 2), 0), col="stone_dk" if j < 2 else "stone", tex="crust" if j == 0 else "ashlar", bevel=0.07, along="x", skip="k")
            x += w
            k += 1
    for x in (-1.8, -0.6, 0.6, 1.8):
        p.bar([x, 2.05, -0.45], [x, 3.0, -0.45], 0.04, col="iron", tex="metal")
        p.ball(0.07, at=(x, 3.03, -0.45), col="iron", tex="metal", seg=6, rings=4)
    for y in (2.5, 2.92):
        p.bar([-2, y, -0.45], [2, y, -0.45], 0.028, col="iron", tex="metal", seg=5)
    p.rock(0.5, at=(0.4, 0.0, 0.0), sc=(1.2, 0.7, 0.6), tex="crust")


@piece()
def low_sea(p):
    """The low side: rock and block, wet through."""
    z = -THICK / 2
    x = -2.0
    k = 0
    while x < 1.99:
        w = min((1.3, 0.9, 1.5, 1.1)[k % 4], 2.0 - x)
        if 2.0 - x - w < 0.4:
            w = 2.0 - x
        p.box(w - 0.03, 0.72, THICK - 0.04, at=(x + w / 2, 0, z), col="stone_dk", tex="crust" if k % 2 else "ashlar", bevel=0.07, along="x")
        p.box(w - 0.08, 0.6 + 0.1 * (k % 2), THICK - 0.1, at=(x + w / 2, 0.7, z), r=(0, p.rng.uniform(-3, 3), p.rng.uniform(-1.5, 1.5)), col="stone", tex="ashlar", bevel=0.08, along="x")
        x += w
        k += 1
    p.weed(1.3, 0.7, at=(0.5, 1.2, -THICK - 0.05), r=(0, 180, 0))


@piece(ground=False)
def quay_rock(p):
    """Under the Light there is no quay, only the reef."""
    with p.at(0, 0, -THICK, ry=180):
        p.panel(W, 1.95, at=(0, -1.95, -0.1), col="stone_dk", tex="crust", cut=1.0)
        for x, y, r, s in ((-1.5, -1.0, 0.75, 1.0), (-0.3, -1.3, 0.8, 0.9), (0.9, -0.95, 0.7, 1.0), (1.8, -1.35, 0.7, 0.9), (-0.9, -0.3, 0.45, 0.8), (0.35, -0.35, 0.42, 0.8)):
            p.rock(r, at=(x, y, 0.1), sc=(1.1, 0.8, 0.7 * s), tex="crust" if y < -0.9 else "paint")
        p.weed(1.4, 0.7, at=(0.6, -0.25, 0.42))


@piece()
def pillar_pier(p):
    """A stone pier of the old breakwater, three metres through, with a dead beacon on it."""
    p.lathe([(1.52, 0), (1.5, 0.5), (1.42, 0.58)], 10, col="stone_dk", tex="crust", smooth=False)
    p.lathe([(1.36, 0.56), (1.24, 2.6)], 10, col="stone", tex="ashlar", smooth=False, cap=False)
    p.lathe([(1.24, 2.55), (1.46, 2.72), (1.46, 3.0), (1.36, 3.06)], 10, col="stone_lt", tex="flags", smooth=False)
    p.lathe([(0.3, 3.05), (0.22, 3.3), (0.62, 3.7), (0.7, 3.95), (0.62, 3.95), (0.5, 3.75), (0, 3.7)], 10, col="iron", tex="metal", cap=False)
    for k in range(6):
        a = k * math.pi / 3
        p.bar([math.sin(a) * 0.62, 3.8, math.cos(a) * 0.62], [math.sin(a) * 0.72, 4.2, math.cos(a) * 0.72], 0.035, 0.01, col="iron", tex="metal", seg=4)
    for k in range(5):
        with p.at(0, 0, 0, ry=72 * k + 20):
            p.tube([[math.sin(a) * 0.17, 1.75 + math.cos(a) * 0.17, 1.35] for a in np.linspace(0, 2 * math.pi, 10)[:-1]], 0.035, 5, "iron", "metal", closed=True)
    p.weed(1.3, 0.9, at=(0.3, 2.68, 1.34))
    p.weed(1.1, 0.8, at=(-1.33, 2.68, 0.2), r=(0, -90, 0))


@piece()
def light_floor(p):
    """The Light's floor: rings of pale stone and long rays, for the beam to run round."""
    def ring(r0, r1, n, cols, y=0.010, m=2):
        for i in range(n * m):
            a, b = 2 * math.pi * i / (n * m), 2 * math.pi * (i + 1) / (n * m)
            p.face([[math.cos(a) * r0, y, math.sin(a) * r0], [math.cos(a) * r1, y, math.sin(a) * r1], [math.cos(b) * r1, y, math.sin(b) * r1], [math.cos(b) * r0, y, math.sin(b) * r0]], p.shade(cols[(i // m) % len(cols)], 0.06), "flags")
    ring(9.6, 9.1, 24, ["stone_lt", "stone"])
    ring(6.4, 6.0, 20, ["stone_lt", "stone"])
    ring(3.2, 2.9, 14, ["brass_dk"], 0.012)
    for i in range(16):
        a = 2 * math.pi * i / 16
        d, s = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        w0, w1 = (0.42, 0.05) if i % 2 == 0 else (0.22, 0.03)
        p.face([d * 3.2 + s * w0 * 0.6 + [0, 0.011, 0], d * 3.2 - s * w0 * 0.6 + [0, 0.011, 0], d * (9.1 if i % 2 == 0 else 6.0) - s * w1 + [0, 0.011, 0], d * (9.1 if i % 2 == 0 else 6.0) + s * w1 + [0, 0.011, 0]], "stone_lt" if i % 4 == 0 else "stone", "flags", both=True)
    p.picture("compass", 5.6, 5.6, at=(0, 0.013, 0), r=(-90, 0, 0), col="stone_lt")


@piece(ground=False)
def lighthouse(p):
    """The Harbour Light: eighteen metres of whitewashed stone, streaked with a hundred years of
    sea. The lamp room is open; the beam is drawn by the game."""
    p.lathe([(5.4, -2.2), (5.0, -0.4), (4.6, 0.5), (4.0, 0.9)], 12, col="stone_dk", tex="crust", smooth=False)
    for i in range(9):
        a = i * 0.7
        p.rock(1.1 + 0.4 * (i % 3), at=(math.sin(a) * 4.9, -0.7, math.cos(a) * 4.9), sc=(1.1, 0.7, 1.0), tex="crust" if i % 2 else "paint")
    prof = [(3.5, 0.8), (3.2, 2.2), (2.95, 4.2), (2.72, 6.2), (2.52, 8.2), (2.36, 10.2), (2.26, 12.0)]
    p.lathe(prof, 16, col="bone", tex="plaster", cols=["stone", "bone", "red_dk", "bone", "red_dk", "bone"], cap=False)
    p.lathe([(2.26, 12.0), (3.1, 12.35), (3.1, 12.6), (2.0, 12.62)], 16, col="stone_lt", tex="flags", cap=False)
    for k in range(16):
        a = 2 * math.pi * k / 16
        b = 2 * math.pi * (k + 1) / 16
        q = [math.sin(a) * 3.0, 12.6, math.cos(a) * 3.0]
        p.bar(q, [q[0], 13.6, q[2]], 0.04, col="iron", tex="metal", seg=4)
        for y in (13.1, 13.6):
            p.bar([math.sin(a) * 3.0, y, math.cos(a) * 3.0], [math.sin(b) * 3.0, y, math.cos(b) * 3.0], 0.035, col="iron", tex="metal", seg=4)
    p.lathe([(1.75, 12.6), (1.7, 13.3)], 12, col="slate", tex="metal", cap=False)
    p.lathe([(0.75, 13.2), (0.95, 13.9), (0.95, 14.7), (0.75, 15.3)], 12, col="bone", glow=1.0, cap=True)
    for k in range(8):
        a = 2 * math.pi * k / 8
        p.bar([math.sin(a) * 1.7, 13.3, math.cos(a) * 1.7], [math.sin(a) * 1.7, 15.5, math.cos(a) * 1.7], 0.06, col="iron_dk", tex="metal")
    p.lathe([(2.0, 15.45), (1.9, 15.7), (1.2, 16.5), (0.3, 17.1), (0.22, 17.5), (0, 17.6)], 12, col="verd_dk", tex="metal")
    p.bar([0, 17.5, 0], [0, 18.9, 0], 0.05, col="iron_dk", tex="metal")
    for h, a in ((3.6, -45), (6.6, -100), (9.4, -20)):
        with p.at(0, 0, 0, ry=a):
            r = 3.5 - h * 0.115
            window(p, 0, h, 0.7, 1.2, z=r, glow=1.0, frame="stone_dk", arch=True, bars=(1, 1))
    with p.at(0, 0, 0, ry=-45):
        p.box(1.5, 2.4, 0.5, at=(0, 0.7, 3.3), col="stone_dk", tex="ashlar", bevel=0.05)
        p.box(1.0, 1.95, 0.2, at=(0, 0.75, 3.52), col="blue_dk", tex="planks", bevel=0.02, along="y")
        for i in range(4):
            p.box(1.8, 0.2, 0.4, at=(0, 0.55 - i * 0.2, 3.8 + i * 0.36), col="stone", tex="flags", bevel=0.03, along="x")
    p.weed(2.0, 1.3, at=(-1.9, 2.3, 2.5), r=(0, -40, 0))


@piece(ground=False)
def abbey_far(p):
    """The Abbey on its rock, small with distance, for the far side of the harbour."""
    p.rock(5.0, at=(0, -1.6, 0), sc=(1.4, 0.55, 1.0), sub=1)
    p.box(5.0, 3.4, 2.4, at=(0, 0.6, 0), col="slate", tex="ashlar", bevel=0.05)
    for s in (-1, 1):
        q = [[-2.6, 4.0, s * 1.4], [2.6, 4.0, s * 1.4], [2.6, 5.6, 0], [-2.6, 5.6, 0]]
        p.face(q if s > 0 else q[::-1], "roof", "shingle")
    p.box(1.8, 7.4, 1.8, at=(-3.0, 0.4, 0), col="slate", tex="ashlar", bevel=0.05)
    for i in range(4):
        a, b = math.radians(45 + 90 * i), math.radians(135 + 90 * i)
        p.face([[-3 + math.sin(a) * 1.35, 7.8, math.cos(a) * 1.35], [-3 + math.sin(b) * 1.35, 7.8, math.cos(b) * 1.35], [-3, 11.4, 0]], "roof", "shingle")
    for x in (-1.4, 0, 1.4):
        window(p, x, 1.7, 0.6, 1.7, z=1.21, glow=1.0, col="glow", frame="slate_lt", arch=True, bars=(0, 0), sill=False)
    window(p, -3.0, 5.6, 0.6, 1.3, z=0.91, glow=1.0, frame="slate_lt", arch=True, bars=(0, 0), sill=False)


common.PIECES = _keep
