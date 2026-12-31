# common.py: what every quarter of Tollhaven is made of: quays, walls, house fronts, roofs, lamps,
# boats, and the drowned streets beyond the quays.
import math

import numpy as np

from forge import Piece, borrow, lin

W = 4.0        # how wide a length of wall or a house front is
THICK = 0.6    # how thick the level's walls are
SEA = -1.1     # where the water stands

PIECES = []


def piece(ground=True, **finish):
    """Marks a function as making one piece, named after itself."""
    def wrap(f):
        def make():
            p = Piece(f.__name__)
            f(p)
            return p.finish(ground=ground, **finish)
        PIECES.append((f.__name__, make))
        f.make = make
        return f
    return wrap


# ---------------------------------------------------------------- parts used again and again

def roof(p, w, eave, depth, rise, over=0.4, col="roof", tex="shingle", front=0.0, sag=0.05, gable="tar", ridge=True, thick=0.09, broken=0.0):
    """A pitched roof with its ridge along the wall. Its front eave hangs over z = front."""
    half = depth / 2
    mid = front - half
    k = rise / half
    n = 6
    for side in (1, -1):
        zo = mid + side * (half + over)
        yo = eave - k * over

        def f(u, v, lift=0.0):
            x = (u - 0.5) * (w + 0.24)
            z = mid * (1 - v) + zo * v if True else 0
            y = (eave + rise) * (1 - v) + yo * v - math.sin(math.pi * u) * sag * (1 - v * 0.5) + lift
            return [x, y, z]
        # the slates: a sheet with u along the roof and v down it
        L = math.hypot(half + over, rise + k * over)
        off = p.rng.random()
        c = p.shade(col, 0.05)
        P = lambda i, j, l=0.0: np.array(f(i / n, j / 3, l))
        for i in range(n):
            for j in range(3):
                q = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]
                if side < 0:
                    q = q[::-1]
                uv = [[(a[0]) / 2.1 + off, (np.linalg.norm(a - P(0, 0) * [0, 1, 1] - [a[0], 0, 0])) / 2.1] for a in q]
                p.face(q, c * (0.88 + 0.12 * (j / 3)), tex, uv)
        # the thickness of the eave, and its board
        a, b = P(0, 3), P(n, 3)
        d = np.array([0, -thick, 0])
        for i in range(n):
            q = [P(i, 3), P(i, 3) + d, P(i + 1, 3) + d, P(i + 1, 3)]
            p.face(q if side > 0 else q[::-1], "drift_dk", "wood")
        q = [P(0, 3) + d, P(0, 0) + d, P(n, 0) + d, P(n, 3) + d]
        p.face(q if side > 0 else q[::-1], "tar_dk", "wood")
        for e in (0, n):
            q = [P(e, 0), P(e, 0) + d * 1.6, P(e, 3) + d * 1.6, P(e, 3)]
            q = q if (e == 0) == (side > 0) else q[::-1]
            p.face(q, "drift_dk", "wood")
    if ridge:
        for i in range(n):
            x = (i + 0.5) / n
            y = eave + rise - math.sin(math.pi * x) * sag
            p.box((w + 0.24) / n - 0.02, 0.1, 0.26, at=((x - 0.5) * (w + 0.24), y - 0.03, mid), col=col, tex="paint", bevel=0.04)
    if gable:
        for s in (-1, 1):
            x = s * w / 2
            q = [[x, eave - 0.02, front], [x, eave - 0.02, front - depth], [x, eave + rise - 0.06, mid]]
            p.face(q if s > 0 else q[::-1], gable, "planks", m=1.5)


def window(p, x, y, w=0.8, h=1.0, z=0.0, glow=1.0, col="amber", frame="drift_dk", shut=None, bars=(1, 2), arch=False, sill=True):
    """A window in a wall that faces +z. glow 0 is a dark one; shut is a colour for its shutters."""
    pane = "amber" if glow else "deep"
    if col != "amber" and glow:
        pane = col
    if arch:
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.65)] + [(math.cos(a) * w / 2, h * 0.65 + math.sin(a) * h * 0.35) for a in np.linspace(0, math.pi, 7)[1:-1]] + [(-w / 2, h * 0.65)]
        p.face([[x + a, y + b, z + 0.012] for a, b in pts], pane, "paint", glow=glow)
        out = [(a * 1.18, b if b == 0 else b * 1.08) for a, b in pts]
        for i in range(len(pts) - 1 + 1):
            j = (i + 1) % len(pts)
            a, b, c, d = pts[i], pts[j], out[j], out[i]
            p.face([[x + q[0], y + q[1], z + 0.06] for q in (a, d, c, b)], frame, "wood")
            p.face([[x + a[0], y + a[1], z + 0.06], [x + b[0], y + b[1], z + 0.06], [x + b[0], y + b[1], z], [x + a[0], y + a[1], z]], frame, "wood")
    else:
        p.face([[x - w / 2, y, z + 0.012], [x + w / 2, y, z + 0.012], [x + w / 2, y + h, z + 0.012], [x - w / 2, y + h, z + 0.012]], pane, "paint", glow=glow)
        for s in (-1, 1):
            p.box(0.09, h + 0.18, 0.1, at=(x + s * (w / 2 + 0.03), y - 0.09, z + 0.04), col=frame)
            p.box(w + 0.2, 0.09, 0.1, at=(x, y + (h if s > 0 else -0.09), z + 0.04), col=frame)
    for i in range(1, bars[0] + 1):
        p.box(0.04, h, 0.04, at=(x - w / 2 + w * i / (bars[0] + 1), y, z + 0.03), col=frame, bevel=0.0)
    for i in range(1, bars[1] + 1):
        p.box(w, 0.04, 0.04, at=(x, y + h * i / (bars[1] + 1) - 0.02, z + 0.03), col=frame, bevel=0.0)
    if sill:
        p.box(w + 0.3, 0.07, 0.2, at=(x, y - 0.14, z + 0.08), col=frame)
    if shut:
        for s in (-1, 1):
            with p.at(x + s * (w / 2 + 0.07), y - 0.04, z + 0.07, ry=-s * p.rng.uniform(8, 34)):
                p.box(w / 2, h + 0.08, 0.05, at=(s * w / 4, 0, 0), col=shut, tex="planks", along="y", m=0.8)
                for yy in (0.18, 0.78):
                    p.box(w / 2 - 0.02, 0.07, 0.03, at=(s * w / 4, h * yy, 0.035), col=shut, bevel=0.008)


def door(p, x, w=1.0, h=2.05, z=0.0, col="verd_dk", frame="drift_dk", arch=False, step=True, ajar=0.0, dark="black"):
    p.box(0.16, h + 0.12, 0.2, at=(x - w / 2 - 0.08, 0, z + 0.03), col=frame)
    p.box(0.16, h + 0.12, 0.2, at=(x + w / 2 + 0.08, 0, z + 0.03), col=frame)
    p.box(w + 0.5, 0.2, 0.24, at=(x, h, z + 0.04), col=frame)
    p.face([[x - w / 2, 0, z + 0.01], [x + w / 2, 0, z + 0.01], [x + w / 2, h, z + 0.01], [x - w / 2, h, z + 0.01]], dark)
    with p.at(x - w / 2, 0, z + 0.05, ry=-ajar):
        p.box(w - 0.02, h - 0.03, 0.06, at=(w / 2, 0.02, 0), col=col, tex="planks", along="y", m=1.6)
        for y in (0.35, h - 0.45):
            p.box(w * 0.8, 0.07, 0.03, at=(w * 0.42, y, 0.045), col="iron_dk", tex="metal", bevel=0.01)
        p.ball(0.05, at=(w * 0.86, h * 0.48, 0.07), col="brass", tex="metal", seg=6, rings=4)
    if step:
        p.box(w + 0.5, 0.1, 0.34, at=(x, 0, z + 0.17), col="stone", tex="flags", bevel=0.03)


def plinth(p, w, h=0.5, z=0.0, col="stone_dk", tex="ashlar", out=0.08):
    p.box(w, h, 0.3, at=(0, 0, z - 0.15 + out), col=col, tex=tex, bevel=0.05, cut=1.0, along="x")


def framing(p, w, y0, y1, z=0.0, col="tar", posts=3, brace=True, size=0.17):
    """Timbers over a plastered wall."""
    p.box(w, size, 0.12, at=(0, y0, z + 0.03), col=col)
    p.box(w, size, 0.12, at=(0, y1 - size, z + 0.03), col=col)
    xs = np.linspace(-w / 2 + size / 2, w / 2 - size / 2, posts)
    for x in xs:
        p.box(size, y1 - y0, 0.13, at=(x, y0, z + 0.035), col=col)
    if brace:
        for s in (0, posts - 2):
            a, b = xs[s] + size / 2, xs[s + 1] - size / 2
            d = 1 if s == 0 else -1
            p.bar([a if d > 0 else b, y0 + size, z + 0.03], [a + 0.7 * (b - a) if d > 0 else b - 0.7 * (b - a), y1 - size, z + 0.03], 0.065, 0.045, col=col, square=True)


def lantern_(p, x, y, z, s=1.0, col="iron_dk", light="amber"):
    """A hanging lantern; y is where its ring is."""
    with p.at(x, y, z, s=s):
        p.lathe([(0.035, -0.09), (0.03, -0.04), (0.0, -0.03)], 6, col=col, tex="metal")
        p.lathe([(0.17, -0.20), (0.05, -0.09)], 4, col=col, tex="metal", smooth=False)
        p.lathe([(0.105, -0.46), (0.125, -0.20)], 4, col=light, tex="paint", glow=1.0, smooth=False, cap=False)
        for i in range(4):
            a = math.radians(90 * i)
            p.bar([math.sin(a) * 0.11, -0.46, math.cos(a) * 0.11], [math.sin(a) * 0.13, -0.19, math.cos(a) * 0.13], 0.014, col=col, tex="metal", seg=4)
        p.lathe([(0.13, -0.52), (0.14, -0.46)], 4, col=col, tex="metal", smooth=False)


def chain(p, a, b, n=8, sag=0.3, rad=0.035, col="iron"):
    a, b = np.array(a, float), np.array(b, float)
    pts = [a + (b - a) * t - np.array([0, math.sin(t * math.pi) * sag, 0]) for t in np.linspace(0, 1, n + 1)]
    for i in range(n):
        m, d = (pts[i] + pts[i + 1]) / 2, pts[i + 1] - pts[i]
        L = np.linalg.norm(d)
        u = d / L
        s = np.cross(u, [0, 1, 0]) if i % 2 else np.cross(np.cross(u, [0, 1, 0]), u)
        if np.linalg.norm(s) < 0.1:
            s = np.array([1.0, 0, 0]) if i % 2 else np.array([0, 0, 1.0])
        s = s / np.linalg.norm(s) * rad * 1.5
        k = u * L * 0.62
        p.tube([m - k, m - k * 0.5 + s, m + k * 0.5 + s, m + k, m + k * 0.5 - s, m - k * 0.5 - s], rad * 0.55, 4, col, "metal", closed=True)


def barrel_(p, r=0.34, h=0.86, at=(0, 0, 0), rr=(0, 0, 0), col="drift", hoop="iron_dk", lid="drift_dk", open_=None, seg=10):
    with p.at(*at, rx=rr[0], ry=rr[1], rz=rr[2]):
        bulge = r * 1.17
        ys = [0, 0.09, 0.15, 0.36, 0.42, 0.58, 0.64, 0.85, 0.91, 1.0]
        rad = lambda t: r + (bulge - r) * math.sin(math.pi * t)
        prof = [(rad(t), t * h) for t in ys]
        cols = [None, hoop, None, hoop, None, hoop, None, hoop, None]
        for i in range(len(prof) - 1):
            k = 1.03 if cols[i] else 1.0
            p.lathe([(prof[i][0] * k, prof[i][1]), (prof[i + 1][0] * k, prof[i + 1][1])], seg, col=cols[i] or col, tex="metal" if cols[i] else "wood", cap=False)
        if open_:
            p.lathe([(r * 0.9, h * 0.86), (0, h * 0.88)], seg, col=open_, tex="paint", cap=False)
            p.lathe([(r, h), (r * 0.9, h), (r * 0.9, h * 0.86)], seg, col=lid, cap=False)
        else:
            p.lathe([(r, h), (r * 0.9, h), (r * 0.88, h - 0.04), (0, h - 0.04)], seg, col=lid, tex="planks", cap=False)
            p.lathe([(0, 0.03), (r * 0.98, 0.0)][::-1], seg, col=lid, cap=False) if rr != (0, 0, 0) else None


def crate_(p, w=0.8, h=0.7, d=0.8, at=(0, 0, 0), ry=0, col="drift", full=None):
    with p.at(*at, ry=ry):
        p.box(w - 0.06, h - (0.12 if full else 0.03), d - 0.06, at=(0, 0.015, 0), col=col, tex="planks", bevel=0.0, m=1.0, along="x")
        t = 0.09
        for sx in (-1, 1):
            for sz in (-1, 1):
                p.box(t, h, t, at=(sx * (w / 2 - t / 2), 0, sz * (d / 2 - t / 2)), col=col, wear=0.5)
        for y in (0.0, h - t):
            for s in (-1, 1):
                p.box(w - 2 * t, t, 0.05, at=(0, y, s * (d / 2 - 0.03)), col=col, wear=0.5)
                p.box(0.05, t, d - 2 * t, at=(s * (w / 2 - 0.03), y, 0), col=col, wear=0.5)
        if full:
            p.box(w - 0.14, 0.03, d - 0.14, at=(0, h - 0.13, 0), col=full, tex="silt", bevel=0)


def sack_(p, at=(0, 0, 0), s=1.0, ry=0, col="sand", lean=0):
    with p.at(*at, ry=ry, rx=lean, s=s):
        p.lathe([(0.24, 0), (0.31, 0.1), (0.29, 0.36), (0.17, 0.52), (0.07, 0.56), (0.12, 0.66)], 8, col=col, tex="cloth", sy=0.8, cap=True)
        p.tube([[math.sin(a) * 0.08, 0.56, math.cos(a) * 0.07] for a in np.linspace(0, 2 * math.pi, 7)[:-1]], 0.02, 4, "rope", closed=True)


def fish_(p, at=(0, 0, 0), ry=0, rx=0, rz=0, s=1.0, col="fish", belly="bone"):
    """A fish lying on its side, its nose to +x, on the plane y = 0."""
    with p.at(*at, ry=ry, rx=rx, rz=rz, s=s):
        n = 7
        prof = [0.0, 0.055, 0.085, 0.085, 0.065, 0.04, 0.02]
        xs = [0.27, 0.21, 0.11, 0.0, -0.10, -0.18, -0.23]
        for i in range(n - 1):
            for half, c in ((1, col), (-1, belly)):
                a, b = prof[i], prof[i + 1]
                q = [[xs[i], 0.0, 0], [xs[i], 0.0, half * a], [xs[i + 1], 0.0, half * b], [xs[i + 1], 0.0, 0]]
                q[0][1], q[3][1] = 0.045 * (a > 0) + 0.005, 0.045
                if half < 0:
                    q = q[::-1]
                p.face(q, c, "paint")
        p.face([[-0.22, 0.03, 0], [-0.33, 0.02, 0.09], [-0.30, 0.02, 0], [-0.33, 0.02, -0.09]][::-1], col)
        p.face([[0.20, 0.052, 0.012], [0.185, 0.052, 0.012], [0.185, 0.052, 0.03], [0.20, 0.052, 0.03]][::-1], "black")


# ---------------------------------------------------------------- quays: the faces below the floor

def _quay_face(p, deep=1.9):
    # behind the wall line, facing away from the room (-z), from the floor down into the water
    with p.at(0, 0, -THICK, ry=180):
        yield


@piece(ground=False, reach=0.8)
def quay_stone(p):
    with p.at(0, 0, -THICK, ry=180):
        p.panel(W, 1.95, at=(0, -1.95, 0), col="stone_dk", tex="ashlar", cut=1.0)
        p.box(W, 0.2, 0.18, at=(0, -0.2, 0.05), col="stone", tex="ashlar", bevel=0.04)
        p.panel(W, 0.62, at=(0, -1.45, 0.02), col="stone_dk", tex="crust", cut=1.0)
        p.weed(1.5, 0.62, at=(-0.9, -0.35, 0.06))
        p.box(0.7, 1.9, 0.3, at=(1.45, -1.95, 0.13), col="stone_dk", tex="ashlar", taper=(0.86, 0.6), bevel=0.05)


@piece(ground=False, reach=0.8)
def quay_ladder(p):
    with p.at(0, 0, -THICK, ry=180):
        p.panel(W, 1.95, at=(0, -1.95, 0), col="stone_dk", tex="ashlar", cut=1.0)
        p.box(W, 0.2, 0.18, at=(0, -0.2, 0.05), col="stone", tex="ashlar", bevel=0.04)
        p.panel(W, 0.62, at=(0, -1.45, 0.02), col="stone_dk", tex="crust", cut=1.0)
        for s in (-1, 1):
            p.bar([0.4 + s * 0.26, -1.9, 0.16], [0.4 + s * 0.26, 0.12, 0.16], 0.04, col="iron", tex="metal")
        for i in range(7):
            p.bar([0.14, -1.6 + i * 0.27, 0.16], [0.66, -1.6 + i * 0.27, 0.16], 0.028, col="iron", tex="metal", seg=5)
        p.tube([[math.sin(a) * 0.17 - 1.1, -0.62 + math.cos(a) * 0.17, 0.1] for a in np.linspace(0, 2 * math.pi, 11)[:-1]], 0.032, 5, "iron", "metal", closed=True)
        p.weed(0.9, 0.5, at=(-1.2, -0.62, 0.05))


@piece(ground=False, reach=0.8)
def quay_chain(p):
    with p.at(0, 0, -THICK, ry=180):
        p.panel(W, 1.95, at=(0, -1.95, 0), col="stone_dk", tex="ashlar", cut=1.0)
        p.box(W, 0.2, 0.18, at=(0, -0.2, 0.05), col="stone", tex="ashlar", bevel=0.04)
        p.panel(W, 0.62, at=(0, -1.45, 0.02), col="stone_dk", tex="crust", cut=1.0)
        for x in (-1.6, 0.1, 1.7):
            p.box(0.16, 0.16, 0.1, at=(x, -0.5, 0.05), col="iron", tex="metal")
        chain(p, [-1.6, -0.44, 0.13], [0.1, -0.44, 0.13], 9, 0.42, 0.045)
        chain(p, [0.1, -0.44, 0.13], [1.7, -0.44, 0.13], 9, 0.52, 0.045)
        p.lathe([(0.0, -0.17), (0.22, -0.12), (0.24, 0.12), (0.0, 0.17)], 9, at=(1.1, -1.0, 0.24), col="tar_dk", tex="rope")
        p.lathe([(0.22, -0.4), (0.15, -0.1)], 6, at=(-0.9, -1.35, 0.1), col="weed_dk", tex="crust")


@piece(ground=False, reach=0.8)
def quay_pile(p):
    with p.at(0, 0, -THICK, ry=180):
        p.panel(W, 1.95, at=(0, -1.95, -0.25), col="black", tex="planks", cut=0)
        p.box(W, 0.26, 0.24, at=(0, -0.27, 0.02), col="drift_dk")
        p.box(W, 0.2, 0.14, at=(0, -0.95, -0.02), col="tar")
        for i, x in enumerate((-1.62, -0.72, 0.42, 1.38)):
            r = 0.17 + 0.03 * (i % 2)
            p.cyl(r * 1.08, 1.95, at=(x, -1.95, 0.02), r1=r, seg=8, col="tar")
            p.cyl(r * 1.16, 0.5, at=(x, -1.38, 0.02), r1=r * 1.12, seg=8, col="stone_dk", tex="crust")
        p.bar([-1.6, -1.7, 0.14], [-0.7, -0.2, 0.14], 0.07, col="tar", square=True)
        p.bar([1.38, -1.7, 0.14], [0.42, -0.2, 0.14], 0.07, col="tar", square=True)
        p.weed(1.0, 0.55, at=(-0.1, -0.25, 0.1))


# ---------------------------------------------------------------- low walls: the ones the camera looks over

@piece(ground=True)
def low_stone(p):
    z = -THICK / 2
    p.box(W, 1.12, THICK - 0.08, at=(0, 0, z), col="stone", tex="ashlar", bevel=0.03, cut=1.0, along="x")
    for i in range(4):
        p.box(0.98, 0.22, THICK + 0.06, at=(-1.5 + i, 1.10, z), col="stone", tex="flags", bevel=0.05, r=(p.rng.uniform(-1, 1), p.rng.uniform(-1.4, 1.4), p.rng.uniform(-1, 1)))


@piece(ground=True)
def low_stone_weed(p):
    low_stone(p)
    p.weed(1.5, 0.8, at=(0.5, 1.12, -THICK - 0.06), r=(0, 180, 0))
    p.weed(0.6, 0.5, at=(-1.3, 1.12, -THICK - 0.06), r=(0, 180, 0))
    p.weed(0.9, 0.6, at=(-0.6, 1.12, 0.06))


@piece(ground=True)
def low_stone_worn(p):
    z = -THICK / 2
    p.box(W, 0.98, THICK - 0.08, at=(0, 0, z), col="stone", tex="ashlar", bevel=0.03, cut=1.0, along="x")
    for i, h in enumerate((0.3, 0.16, 0.34, 0.24)):
        p.box(0.94, h, THICK - 0.1 + 0.1 * (i % 2), at=(-1.5 + i, 0.96, z), col="stone", tex="flags", bevel=0.06, r=(p.rng.uniform(-3, 3), p.rng.uniform(-4, 4), p.rng.uniform(-3, 3)))
    p.rock(0.2, at=(-0.5, 1.2, z))
    p.box(1.6, 0.5, 0.05, at=(0.8, 0.1, -THICK + 0.03), col="stone_dk", tex="crust", bevel=0)


@piece(ground=True)
def low_wood(p):
    z = -THICK / 2
    p.box(W, 1.16, 0.2, at=(0, 0.04, z), col="drift_dk", tex="planks", bevel=0.01, along="x", cut=1.0)
    for x in (-1.72, -0.55, 0.62, 1.78):
        p.box(0.22, 1.36, 0.5, at=(x, 0, z), col="tar", r=(0, 0, p.rng.uniform(-1.5, 1.5)), bevel=0.035)
    p.box(W, 0.13, 0.46, at=(0, 1.18, z), col="drift", bevel=0.03)
    p.tube([[x, 1.02 - 0.16 * math.sin((x + 2) / 1.17 * math.pi) ** 2, -THICK - 0.02] for x in np.linspace(-2, 2, 17)], 0.045)


@piece(ground=True)
def low_net(p):
    """The net quarter's fence: poles, with a net thrown over it to dry."""
    z = -THICK / 2
    p.box(W, 1.0, 0.16, at=(0, 0.04, z), col="drift_dk", tex="planks", bevel=0.01, along="x", cut=1.0)
    for x in (-1.75, 0.0, 1.75):
        p.cyl(0.11, 1.5, at=(x, 0, z), r1=0.09, seg=7, col="tar", r=(p.rng.uniform(-3, 3), 0, p.rng.uniform(-3, 3)))
    p.bar([-2, 1.24, z], [2, 1.27, z], 0.07, col="drift", seg=7)

    def f(u, v):
        x = -1.5 + 3.0 * u
        t = v * 2 - 1
        return [x, 1.36 - abs(t) ** 1.6 * (1.0 + 0.18 * math.sin(u * 9)), z + t * 0.34 + 0.03 * math.sin(u * 14 + v * 5)]
    p.net(f, 6, 6, 3.0, 2.3, "rope", 2.0, lambda u, v: abs(v * 2 - 1) * 0.35)
    for i in range(6):
        p.ball(0.075, at=(-1.4 + i * 0.55, 0.42 + 0.1 * math.sin(i * 3), -THICK - 0.07), col="red" if i % 2 else "mustard", seg=6, rings=4)


@piece(ground=True)
def low_timber(p):
    """The yards' wall: baulks of timber, stacked."""
    z = -THICK / 2
    for j, (h, y) in enumerate(((0.36, 0.0), (0.34, 0.37), (0.33, 0.72), (0.28, 1.06))):
        k = 0.0
        x = -2.0
        while x < 2.0 - 1e-6:
            ln = min((1.55, 2.45, 1.3, 2.7)[(j + int(k)) % 4], 2.0 - x)
            if 2.0 - x - ln < 0.4:
                ln = 2.0 - x
            p.box(ln - 0.03, h, THICK - 0.05 - 0.03 * j, at=(x + ln / 2, y, z + p.rng.uniform(-0.02, 0.02)), col="drift" if j % 2 else "drift_dk", bevel=0.04, along="x", vary=0.14)
            x += ln
            k += 1
    for x in (-1.2, 1.3):
        p.box(0.12, 1.42, THICK + 0.1, at=(x, 0, z), col="iron_dk", tex="metal", bevel=0.02)


@piece(ground=True)
def low_custom(p):
    """The custom quarter's: a dressed base, balusters and a heavy rail."""
    z = -THICK / 2
    p.box(W, 0.34, THICK, at=(0, 0, z), col="stone_lt", tex="ashlar", bevel=0.04, along="x")
    p.box(W, 0.74, 0.16, at=(0, 0.3, z), col="slate", tex="flags", bevel=0.0, along="x")
    for i in range(9):
        x = -1.78 + i * 0.445
        p.lathe([(0.10, 0), (0.13, 0.05), (0.08, 0.14), (0.145, 0.34), (0.09, 0.58), (0.12, 0.68), (0.12, 0.74)], 8, at=(x, 0.33, z - 0.13), col="stone_lt", tex="paint")
    p.box(W, 0.2, THICK + 0.08, at=(0, 1.06, z), col="stone_lt", tex="flags", bevel=0.05, along="x")
    p.box(0.62, 1.4, THICK + 0.12, at=(-1.69, 0, z), col="stone", tex="ashlar", bevel=0.04)


@piece(ground=True)
def low_pier(p):
    """The Mole's rail: thick posts and boards, bleached and split."""
    z = -THICK / 2
    for x in (-1.6, -0.27, 1.07):
        p.box(0.26, 1.42, 0.3, at=(x, 0, z), col="drift", bevel=0.045, r=(p.rng.uniform(-2, 2), 0, p.rng.uniform(-2, 2)))
        p.cyl(0.17, 0.09, at=(x, 1.4, z), seg=8, col="iron", tex="metal")
    for y in (0.18, 0.58, 0.98):
        p.box(W, 0.26, 0.09, at=(0, y, z - 0.18), col="drift_dk" if y == 0.58 else "drift", bevel=0.025, r=(0, 0, p.rng.uniform(-0.8, 0.8)))
    p.tube([[x, 1.3 - 0.2 * math.sin((x + 1.6) / 1.33 * math.pi) ** 2, z + 0.02] for x in np.linspace(-1.6, 2.4, 19)], 0.05)


# ---------------------------------------------------------------- posts and lamps

@piece()
def post_stone(p):
    p.box(0.8, 0.3, 0.8, col="stone_dk", tex="ashlar", bevel=0.05)
    p.box(0.64, 1.4, 0.64, at=(0, 0.28, 0), col="stone", tex="ashlar", bevel=0.05, taper=(0.92, 0.92), cut=0.8)
    p.box(0.82, 0.16, 0.82, at=(0, 1.66, 0), col="stone_lt", tex="flags", bevel=0.05)
    p.lathe([(0.17, 0), (0.12, 0.08)], 8, at=(0, 1.82, 0), col="iron_dk", tex="metal")
    lantern_(p, 0, 2.55, 0, 1.45)


@piece()
def post_wood(p):
    p.cyl(0.17, 2.7, r1=0.12, seg=8, col="tar", r=(0, 0, 1.5))
    p.box(0.42, 0.5, 0.42, col="stone_dk", tex="crust", bevel=0.09, taper=(0.75, 0.75))
    p.bar([0, 2.45, 0], [0, 2.52, 0.72], 0.05, col="tar")
    p.bar([0, 1.95, 0], [0, 2.5, 0.5], 0.035, col="tar")
    p.tube([[0.13 * math.sin(a), 1.62 + a * 0.018, 0.13 * math.cos(a)] for a in np.linspace(0, 14, 24)], 0.028)
    lantern_(p, 0, 2.47, 0.66, 1.3)


@piece()
def post_corner(p):
    """Where two walls meet: a squat stone pier that goes down into the water."""
    p.box(0.78, 3.45, 0.78, at=(0, -1.95, 0), col="stone_dk", tex="ashlar", bevel=0.06, cut=0.9)
    p.box(0.84, 0.6, 0.84, at=(0, -1.45, 0), col="stone_dk", tex="crust", bevel=0.05)
    p.box(0.92, 0.18, 0.92, at=(0, 1.48, 0), col="stone_lt", tex="flags", bevel=0.05)
    p.ball(0.24, at=(0, 1.82, 0), col="stone", tex="paint")


@piece()
def post_pile(p):
    """The same in timber: three piles bound with chain."""
    for x, z, h in ((-0.17, 0.12, 1.7), (0.2, 0.14, 1.5), (0.02, -0.2, 1.85)):
        p.cyl(0.21, h + 1.95, at=(x, -1.95, z), r1=0.19, seg=8, col="tar")
        p.cyl(0.235, 0.5, at=(x, -1.4, z), seg=8, col="stone_dk", tex="crust")
    for y in (0.5, 1.15):
        p.lathe([(0.43, 0), (0.45, 0.05), (0.43, 0.1)], 9, at=(0.01, y, 0.02), col="iron_dk", tex="metal", cap=False)


@piece()
def bollard(p):
    p.lathe([(0.2, 0), (0.2, 0.06), (0.13, 0.1), (0.12, 0.38), (0.21, 0.44), (0.21, 0.54), (0.12, 0.6), (0, 0.61)], 10, col="iron", tex="metal")
    p.tube([[math.sin(a) * 0.16, 0.16 + a * 0.012, math.cos(a) * 0.16] for a in np.linspace(0, 17, 30)], 0.035)


@piece()
def lamp_wall(p):
    """A lantern on a bracket, its back to a wall at z = 0."""
    p.box(0.14, 0.4, 0.05, at=(0, 2.2, 0.02), col="iron_dk", tex="metal")
    p.tube([[0, 2.52, 0.04], [0, 2.66, 0.2], [0, 2.66, 0.42], [0, 2.56, 0.5]], 0.028, 5, "iron_dk", "metal")
    p.bar([0, 2.26, 0.03], [0, 2.62, 0.32], 0.018, col="iron_dk", tex="metal")
    lantern_(p, 0, 2.58, 0.48, 1.25)


# ---------------------------------------------------------------- house fronts

def _behind(p, w, h, depth, col="slate", tex="planks", z=0.0):
    """The sides of a house, seen past its neighbours."""
    for s in (-1, 1):
        q = np.array([[s * w / 2, 0, z], [s * w / 2, 0, z - depth], [s * w / 2, h, z - depth], [s * w / 2, h, z]], float)
        p.face(q if s > 0 else q[::-1], col, tex)


@piece()
def house_plaster(p):
    """Timber-framed, one floor and a loft, a lit window and a door."""
    _behind(p, W - 0.03, 3.3, 2.6, "tar")
    p.panel(W, 3.3, col="plaster", tex="plaster")
    plinth(p, W)
    framing(p, W, 0.5, 3.3, posts=4)
    window(p, 0.98, 1.25, 0.86, 1.05, shut="verd_dk")
    door(p, -0.62, 0.95, 2.05, col="blue_dk")
    roof(p, W, 3.25, 2.7, 1.55, col="roof")
    lantern_(p, -1.42, 2.62, 0.3, 1.1)
    p.bar([-1.42, 2.62, 0.02], [-1.42, 2.64, 0.32], 0.025, col="iron_dk", tex="metal")


@piece()
def house_tall(p):
    """Two floors, the upper one leaning out over the street."""
    _behind(p, W - 0.03, 5.4, 2.8, "tar")
    p.panel(W, 2.75, col="brick", tex="brick")
    plinth(p, W, 0.4)
    window(p, -1.05, 1.0, 0.95, 1.1, frame="drift_dk", bars=(2, 2))
    door(p, 0.85, 1.05, 2.1, col="red_dk")
    p.box(W, 0.24, 0.62, at=(0, 2.7, 0.1), col="tar", bevel=0.04)
    for x in (-1.7, -0.55, 0.55, 1.7):
        p.box(0.16, 0.3, 0.6, at=(x, 2.45, 0.14), col="tar", bevel=0.04, taper=(1, 1))
    p.panel(W, 2.5, at=(0, 2.92, 0.32), col="plaster_teal", tex="plaster")
    framing(p, W, 2.92, 5.42, z=0.32, posts=4)
    window(p, 0.0, 3.7, 1.0, 1.0, z=0.32, shut="red_dk")
    roof(p, W, 5.35, 3.3, 1.75, col="roof_red", front=0.32)
    p.box(0.62, 1.3, 0.62, at=(1.15, 6.0, -1.9), col="brick_dk", tex="brick", bevel=0.04)
    p.box(0.76, 0.14, 0.76, at=(1.15, 7.25, -1.9), col="stone_dk", tex="flags")


@piece()
def house_blind(p):
    """Boarded up: the family did not come back."""
    _behind(p, W - 0.03, 3.5, 2.6, "tar")
    p.panel(W, 3.5, col="plaster_rose", tex="plaster")
    plinth(p, W)
    framing(p, W, 0.5, 3.5, posts=3)
    window(p, -0.95, 1.3, 0.95, 1.1, glow=0.0)
    for i in range(3):
        p.box(1.3, 0.16, 0.05, at=(-0.95, 1.36 + i * 0.36, 0.13), col="drift", r=(0, 0, p.rng.uniform(-9, 9)))
    door(p, 0.95, 1.0, 2.05, col="drift_dk")
    for i in range(3):
        p.box(1.35, 0.17, 0.05, at=(0.95, 0.5 + i * 0.6, 0.17), col="drift", r=(0, 0, p.rng.uniform(-12, 12)))
    roof(p, W, 3.45, 2.7, 1.5, col="roof_green")
    p.weed(1.3, 0.9, at=(-1.1, 3.18, 0.42))
    p.weed(0.9, 0.7, at=(1.2, 3.18, 0.42))


@piece()
def house_gable(p):
    """Its gable to the street, a round lit window under the peak."""
    _behind(p, W - 0.03, 3.0, 2.8, "tar")
    p.panel(W, 3.0, col="slate_lt", tex="planks", m=1.8)
    plinth(p, W, 0.45)
    p.slab([(-2.0, 3.0), (2.0, 3.0), (0, 5.4)], 0.1, at=(0, 0, 0.0), col="slate_lt", tex="planks", m=1.8, back=False)
    for s in (-1, 1):
        p.box(0.2, 3.0, 0.14, at=(s * 1.9, 0, 0.03), col="tar")
        # the slopes run back from the street
        q = np.array([[s * 2.35, 2.62, 0.4], [s * 2.35, 2.62, -2.8], [0, 5.5, -2.8], [0, 5.5, 0.4]], float)
        n = 4
        for i in range(n):
            a, b = i / n, (i + 1) / n
            f = [q[0] * (1 - a) + q[3] * a, q[1] * (1 - a) + q[2] * a, q[1] * (1 - b) + q[2] * b, q[0] * (1 - b) + q[3] * b]
            uv = [[(0.4 - v[2]) / 2.1, -(v[1]) / 1.62] for v in f]
            p.face(f if s > 0 else f[::-1], "roof", "shingle", uv if s > 0 else uv[::-1])
        p.bar([s * 2.4, 2.52, 0.42], [0, 5.46, 0.42], 0.05, 0.13, col="drift_lt", square=True)
    p.box(W, 0.2, 0.16, at=(0, 2.95, 0.04), col="tar")
    p.lathe([(0.52, 0), (0.52, 0.1), (0.4, 0.1)], 12, at=(0, 3.85, 0.02), r=(90, 0, 0), col="drift_lt", cap=False)
    p.lathe([(0.4, 0.04), (0, 0.04)], 12, at=(0, 3.85, 0.02), r=(90, 0, 0), col="amber", glow=1.0, cap=False)
    p.box(0.05, 0.8, 0.05, at=(0, 3.45, 0.08), col="tar", bevel=0); p.box(0.8, 0.05, 0.05, at=(0, 3.82, 0.08), col="tar", bevel=0)
    door(p, 0.75, 1.0, 2.1, col="verd_dk")
    window(p, -0.95, 1.15, 0.95, 1.05, bars=(2, 2))


@piece()
def wall_stone(p):
    """A length of plain town wall, 3 m, with a coping and a buttress."""
    p.box(W, 2.86, THICK, at=(0, 0, -THICK / 2), col="stone", tex="ashlar", bevel=0.02, cut=1.0, along="x", skip="k")
    for i in range(4):
        p.box(0.98, 0.24, THICK + 0.16, at=(-1.5 + i, 2.82, -THICK / 2), col="stone", tex="flags", bevel=0.05, r=(0, p.rng.uniform(-1, 1), p.rng.uniform(-1, 1)))
    p.box(0.7, 2.3, 0.3, at=(-1.5, 0, 0.08), col="stone_dk", tex="ashlar", taper=(0.9, 0.4), bevel=0.05, cut=0.9)


@piece()
def wall_stone_weed(p):
    wall_stone(p)
    p.weed(1.8, 1.4, at=(0.7, 2.9, 0.1))
    p.weed(0.7, 0.8, at=(-0.9, 2.9, 0.1))


@piece()
def wall_stone_grate(p):
    """The same, with a barred opening down to the drains, and a mooring ring."""
    p.box(W, 2.7, THICK, at=(0, 0, -THICK / 2), col="stone", tex="ashlar", bevel=0.02, cut=1.0, along="x", skip="k")
    for i, h in enumerate((0.24, 0.42, 0.3, 0.14)):
        p.box(0.98, h, THICK + 0.12, at=(-1.5 + i, 2.66, -THICK / 2), col="stone", tex="flags", bevel=0.06, r=(0, p.rng.uniform(-3, 3), p.rng.uniform(-3, 3)))
    pts = [(-0.6, 0), (0.6, 0), (0.6, 0.75)] + [(math.cos(a) * 0.6, 0.75 + math.sin(a) * 0.4) for a in np.linspace(0, math.pi, 7)[1:-1]] + [(-0.6, 0.75)]
    p.face([[0.5 + a, b, 0.012] for a, b in pts], "black", "paint")
    for i in range(5):
        p.bar([0.5 - 0.42 + i * 0.21, 0, 0.03], [0.5 - 0.42 + i * 0.21, 1.02, 0.03], 0.026, col="iron", tex="metal", seg=5)
    for a in np.linspace(0, math.pi, 7):
        p.box(0.3, 0.2, 0.12, at=(0.5 + math.cos(a) * 0.7, 0.78 + math.sin(a) * 0.5 - 0.1, 0.03), r=(0, 0, math.degrees(a) - 90), col="stone_lt", tex="flags", bevel=0.03)
    p.tube([[math.sin(a) * 0.16 - 1.2, 1.5 + math.cos(a) * 0.16, 0.07] for a in np.linspace(0, 2 * math.pi, 11)[:-1]], 0.03, 5, "iron", "metal", closed=True)
    p.box(0.9, 0.05, 0.5, at=(0.5, 0, 0.2), col="stone_dk", tex="crust", bevel=0.02)


@piece()
def wall_plank(p):
    """A tall tarred fence."""
    z = -THICK / 2
    for i in range(12):
        h = 2.75 + p.rng.uniform(-0.18, 0.22)
        p.box(0.325, h, 0.07, at=(-1.83 + i * 0.333, 0, z + 0.2), col="tar" if p.rng.random() < 0.65 else "drift_dk", r=(0, 0, p.rng.uniform(-0.8, 0.8)), vary=0.16, bevel=0.015)
    for x in (-1.8, 0.05, 1.85):
        p.box(0.24, 3.0, 0.24, at=(x, 0, z), col="drift_dk", bevel=0.03)
    for y in (0.6, 2.2):
        p.box(W, 0.16, 0.09, at=(0, y, z + 0.27), col="drift", bevel=0.02)


# ---------------------------------------------------------------- the drowned town beyond the quays

def _sunk_house(p, w, d, wall, rise, col, plaster, lean):
    with p.at(0, SEA - 1.2, 0, rz=lean[0], rx=lean[1]):
        p.box(w, 1.2 + wall, d, col=plaster, tex="plaster", bevel=0.03, cut=1.1, skip="b")
        for x in (-w / 2 + 0.1, w / 2 - 0.1):
            for z in (-d / 2, d / 2):
                p.box(0.22, 1.2 + wall, 0.1, at=(x, 0, z), col="tar")
        roof(p, w, 1.2 + wall, d, rise, col=col, front=d / 2, over=0.35, sag=0.16)


@piece(ground=False)
def sunk_house_a(p):
    _sunk_house(p, 5.0, 4.4, 0.9, 1.9, "roof", "plaster", (2, 4))
    with p.at(0, SEA, 0, rz=2, rx=4):
        p.box(0.66, 1.5, 0.66, at=(1.4, 2.0, -0.5), col="brick_dk", tex="brick", bevel=0.04)


@piece(ground=False)
def sunk_house_b(p):
    _sunk_house(p, 6.4, 4.2, 0.3, 2.0, "roof_green", "plaster_teal", (-4, -3))
    # a hole where the slates have gone
    with p.at(0, SEA, 0, rz=-4, rx=-3):
        p.box(1.3, 0.06, 1.1, at=(0.6, 1.32, 1.25), r=(43, 0, 0), col="black", bevel=0)
        for i in range(3):
            p.bar([0.1 + i * 0.5, 2.0, 0.5], [0.1 + i * 0.5, 0.55, 2.0], 0.05, col="drift_dk", square=True)


@piece(ground=False)
def sunk_house_c(p):
    """Only the ridge is left above the water."""
    _sunk_house(p, 7.0, 4.6, -0.7, 2.1, "roof_red", "plaster", (3, 2))


@piece(ground=False)
def sunk_church(p):
    """A bell tower, leaning, its nave under the sea."""
    with p.at(0, SEA - 1.0, 0, rz=5, rx=-3):
        p.box(3.0, 6.2, 3.0, col="stone_dk", tex="ashlar", bevel=0.06, cut=1.2, skip="b", taper=(0.94, 0.94))
        for a in range(4):
            with p.at(0, 0, 0, ry=90 * a):
                window(p, 0, 4.1, 0.95, 1.5, z=1.43, glow=0.7 if a % 2 == 0 else 0.0, col="verd", frame="stone", arch=True, bars=(0, 0))
        p.box(3.4, 0.3, 3.4, at=(0, 6.1, 0), col="stone_lt", tex="flags", bevel=0.06)
        for i in range(4):
            a, b = math.radians(45 + 90 * i), math.radians(135 + 90 * i)
            r = 2.35
            p.face([[math.sin(a) * r, 6.38, math.cos(a) * r], [math.sin(b) * r, 6.38, math.cos(b) * r], [0, 10.0, 0]], "roof", "shingle")
        p.bar([0, 9.9, 0], [0, 11.0, 0], 0.05, col="iron_dk", tex="metal"); p.bar([-0.35, 10.6, 0], [0.35, 10.6, 0], 0.05, col="iron_dk", tex="metal")
        p.box(4.0, 3.0, 7.0, at=(0, -0.4, -5.0), col="stone_dk", tex="ashlar", bevel=0.05, skip="b")
        with p.at(0, 0, -5.0, ry=90):
            roof(p, 7.0, 2.6, 4.0, 1.9, col="roof", front=2.0, sag=0.3)
    p.weed(2.2, 1.3, at=(0.2, 1.6, 1.62), r=(0, 0, 5))


def _hull(p, L, B, D, col, inner="tar_dk", rail="drift", ribs=0, open_=True, n=10, bow=1.0, plank="planks", broken=None):
    """A boat's shell, bow to +x, its rail at y = D, keel at 0."""
    def beam(t):
        return max(0.0, 1 - abs(2 * t - 0.92) ** 2.6 * (1.0 if t > 0.46 else 0.42)) * B / 2

    def f(u, v, s, k=1.0):
        t = u
        b = beam(t) * k
        sheer = D * (1 + 0.22 * (2 * t - 1) ** 2 + (0.12 * bow if t > 0.8 else 0) * (t - 0.8) * 5)
        a = v ** 0.72
        y = sheer * v ** 1.6 + (0.18 * D if False else 0)
        keel = max(0, t - 0.78) * 4.5
        return [-L / 2 + L * t + (0.10 * L * v * keel * 0.5), max(y, D * 0.75 * keel * v * 0 + D * 0.9 * max(0, t - 0.86) * 3 * (1 - v)), s * b * a]
    for s in (1, -1):
        for k, c, flip in ((1.0, col, False), (0.93, inner, True)):
            P = [[np.array(f(i / n, j / 4, s, k)) for j in range(5)] for i in range(n + 1)]
            for i in range(n):
                if broken and broken(i / n, s):
                    continue
                for j in range(4):
                    q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]
                    if (s < 0) != flip:
                        q = q[::-1]
                    uv = [[v[0] / 1.5, j2 * 0.4] for v, j2 in zip(q, ((j, j, j + 1, j + 1) if (s < 0) == flip else (j + 1, j + 1, j, j)))]
                    cc = lin(col if not flip else inner) * (1.0 if j < 3 or flip else 1.25)
                    p.face(q, cc, plank, uv)
        if rail:
            for i in range(n):
                if broken and broken(i / n, s):
                    continue
                a, b = np.array(f(i / n, 1, s)), np.array(f((i + 1) / n, 1, s))
                if np.linalg.norm(a - b) > 1e-3:
                    p.bar(a, b, 0.05, 0.07, col=rail, square=True, bevel=0.01)
    return f


@piece(ground=False)
def rowboat(p):
    with p.at(0, SEA - 0.16, 0):
        _hull(p, 3.4, 1.35, 0.62, "verd_dk", "drift_dk", "drift", n=8)
        for x in (-0.8, 0.1, 0.85):
            p.box(0.26, 0.05, 1.0 if x < 0.8 else 0.7, at=(x, 0.42, 0), col="drift", along="z")
        for s in (-1, 1):
            p.bar([-1.5, 0.52, s * 0.18], [0.9, 0.56, s * 0.34], 0.03, col="drift_lt")
        p.coil(0.1, 0.24, 3, 0.03, at=(1.1, 0.30, 0))


@piece(ground=False)
def smack(p):
    """A fishing smack at her moorings, sail stowed."""
    with p.at(0, SEA - 0.4, 0, rx=2.5):
        _hull(p, 8.2, 2.7, 1.5, "tar", "tar_dk", "drift", n=12)
        p.box(5.4, 0.05, 2.0, at=(-0.4, 1.12, 0), col="drift_dk", tex="deck", bevel=0, along="x")
        p.box(1.5, 0.75, 1.2, at=(-2.3, 1.15, 0), col="blue_dk", tex="planks", bevel=0.04)
        p.box(1.7, 0.1, 1.4, at=(-2.3, 1.88, 0), col="drift", tex="planks", bevel=0.03)
        window(p, -2.3, 1.4, 0.4, 0.3, z=0.6, bars=(1, 0), sill=False)
        p.bar([0.7, 0.6, 0], [0.5, 7.6, 0], 0.11, 0.06, seg=7, col="drift")
        p.bar([0.55, 2.35, 0], [-3.4, 2.7, 0], 0.07, 0.05, col="drift")
        for i in range(6):
            x = 0.2 - i * 0.62
            p.ball(0.24, at=(x, 2.55 + i * 0.03, 0), sc=(1.7, 0.62 + 0.1 * (i % 2), 0.85), col="canvas", tex="cloth", seg=7, rings=4)
        for a in ((3.6, 1.9, 0), (-0.3, 1.6, 1.25), (-0.3, 1.6, -1.25)):
            p.tube([[0.53, 6.9, 0], a], 0.022)
        crate_(p, 0.6, 0.45, 0.6, at=(1.7, 1.15, 0.35), ry=12, full="fish")
        p.coil(0.12, 0.3, 3, 0.04, at=(2.4, 1.16, -0.2))
        lantern_(p, 0.62, 3.2, 0.2, 1.2)


@piece(ground=False)
def wreck(p):
    """The ribs of a ship that did not make the harbour."""
    with p.at(0, SEA - 0.75, 0, rx=16, rz=-6):
        _hull(p, 11.0, 3.6, 2.3, "drift_dk", "tar_dk", None, n=14, broken=lambda t, s: (s > 0 and 0.28 < t < 0.72) or (s < 0 and 0.42 < t < 0.6) or t > 0.9)
        for i in range(9):
            x = -3.4 + i * 0.78
            for s in (-1, 1):
                b = 1.75 * (1 - abs(x / 5.4) ** 2.4)
                h = 2.5 * (0.75 + 0.45 * p.rng.random())
                pts = [[x, 0.05, 0], [x, 0.35, s * b * 0.55], [x, 1.1, s * b * 0.92], [x + 0.05, h, s * b]]
                p.tube(pts, [0.12, 0.12, 0.10, 0.06], 5, "drift", "wood")
        p.bar([-4.8, 0.1, 0], [4.4, 0.1, 0], 0.14, 0.2, col="tar", square=True)
        p.bar([-0.6, 0.1, 0], [-1.6, 5.4, 0.9], 0.15, 0.08, col="drift", seg=7)
        p.weed(1.6, 1.0, at=(-1.4, 2.0, 1.65))
        p.weed(1.4, 1.0, at=(2.4, 2.0, -1.4))


@piece(ground=False)
def masts(p):
    """All that shows of a drowned ship: two masts and their rigging."""
    with p.at(0, SEA - 1.0, 0, rz=9, rx=5):
        p.bar([-1.6, 0, 0], [-1.6, 6.6, 0], 0.14, 0.06, seg=7, col="drift_dk")
        p.bar([1.7, 0, 0.1], [1.7, 5.2, 0.1], 0.13, 0.07, seg=7, col="drift_dk")
        p.bar([-1.6, 4.4, -1.3], [-1.6, 4.4, 1.3], 0.06, col="drift")
        p.bar([1.7, 3.5, -1.0], [1.7, 3.5, 1.2], 0.06, col="drift")
        for a, b in (((-1.6, 6.3, 0), (1.7, 5.0, 0.1)), ((-1.6, 6.3, 0), (-4.0, 0.7, 0)), ((1.7, 5.0, 0), (4.0, 0.7, 0)), ((-1.6, 4.4, 1.2), (-1.1, 0.8, 1.4))):
            p.tube([a, b], 0.022)

        def f(u, v):
            return [-1.62 + 0.25 * math.sin(v * 2.4 + u * 2), 4.35 - v * (1.7 + 0.5 * math.sin(u * 8)), -1.2 + 2.4 * u]
        p.sheet(f, 6, 4, "canvas", "cloth", True, lambda u, v: v * 0.9)


@piece(ground=False)
def piles(p):
    """What is left of a jetty."""
    for i, (x, z, h) in enumerate(((-1.4, -0.5, 1.2), (-0.5, -0.6, 1.7), (0.5, -0.4, 0.8), (1.5, -0.6, 1.4), (-1.3, 0.6, 0.7), (-0.4, 0.7, 1.3), (0.7, 0.6, 1.6))):
        p.cyl(0.18, h + 1.0, at=(x, SEA - 1.0, z), r1=0.14, seg=7, col="tar", r=(p.rng.uniform(-6, 6), 0, p.rng.uniform(-6, 6)))
        p.cyl(0.205, 0.45, at=(x, SEA - 0.15, z), r1=0.19, seg=7, col="stone_dk", tex="crust")
    p.box(1.9, 0.09, 0.3, at=(-0.9, SEA + 1.05, -0.5), col="drift", r=(0, 8, 9))
    p.box(1.6, 0.09, 0.28, at=(0.1, SEA + 1.0, 0.6), col="drift_dk", r=(0, -10, -7))


@piece(ground=False)
def rocks(p):
    p.rock(1.1, at=(0, SEA - 0.1, 0), sc=(1.3, 0.7, 1.0), sub=1)
    p.rock(0.7, at=(1.4, SEA - 0.15, 0.6), sc=(1, 0.7, 1.1), tex="crust")
    p.rock(0.55, at=(-1.3, SEA - 0.15, 0.7), sc=(1.1, 0.6, 1.0), tex="crust")
    p.weed(1.2, 0.5, at=(0.2, SEA + 0.45, 0.75), r=(-28, 0, 0))


@piece(ground=False)
def buoy(p):
    with p.at(0, SEA, 0, rz=9, rx=5):
        p.lathe([(0.1, -0.4), (0.5, -0.1), (0.5, 0.18), (0.16, 0.95), (0.14, 1.0)], 10, col="red", tex="metal", cols=["tar_dk", "red_dk", "red", "bone"])
        p.bar([0, 1.0, 0], [0, 1.45, 0], 0.03, col="iron_dk", tex="metal")
        lantern_(p, 0, 1.95, 0, 0.95, light="red")


# ---------------------------------------------------------------- small things for any room

@piece()
def crates_a(p):
    crate_(p, 0.95, 0.8, 0.9, at=(-0.45, 0, 0), ry=3)
    crate_(p, 0.75, 0.62, 0.75, at=(0.52, 0, 0.04), ry=-12, col="drift_dk")
    crate_(p, 0.62, 0.5, 0.62, at=(-0.35, 0.8, 0.02), ry=20, col="drift_lt")


@piece()
def barrels_a(p):
    barrel_(p, at=(-0.42, 0, 0))
    barrel_(p, at=(0.36, 0, 0.08), col="drift_dk", open_="deep")
    barrel_(p, 0.26, 0.62, at=(1.0, 0, 0.0), col="drift_lt")


@piece()
def sacks_a(p):
    sack_(p, (-0.36, 0, 0), 1.05, 20)
    sack_(p, (0.32, 0, 0.03), 1.0, -30, "drift_lt")
    sack_(p, (0.0, 0.42, -0.02), 0.95, 70, lean=60)


@piece()
def coil(p):
    p.coil(0.12, 0.42, 4, 0.045, layers=2)


@piece()
def floor_planks(p):
    """Loose boards laid flat over the wet: they stop nobody."""
    for i, (x, z, r, l) in enumerate(((-0.5, -0.3, 4, 2.6), (0.2, 0.06, -3, 3.0), (-0.1, 0.42, 7, 2.3))):
        p.box(l, 0.018, 0.3, at=(x, 0, z), r=(0, r, 0), col="drift_dk", tex="wood", bevel=0.008, along="x", vary=0.12)


@piece()
def drain(p):
    """An iron grating let into the floor."""
    p.box(1.5, 0.014, 0.75, col="iron_dk", tex="metal", bevel=0.005)
    for i in range(7):
        p.box(0.1, 0.016, 0.56, at=(-0.57 + i * 0.19, 0.001, 0), col="black", tex="paint", bevel=0, vary=0)


@piece()
def weed_patch(p):
    """Weed the tide left, flat on the floor."""
    for i in range(16):
        a, l = p.rng.uniform(0, 360), p.rng.uniform(0.4, 0.95)
        with p.at(p.rng.normal(0, 0.18), 0.004 + i * 0.0009, p.rng.normal(0, 0.18), ry=a):
            w = 0.05
            p.face([[0, 0, -w], [0, 0, w], [l * 0.6, 0, w * 1.3 + 0.05], [l, 0, 0.09], [l * 0.6, 0, -w + 0.05]], "weed" if i % 3 else "weed_dk", "paint")
