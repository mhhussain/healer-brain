# sdf.py: solid shapes described by distance, with numpy. A figure is sculpted by adding, cutting,
# wrapping and painting these one after another; because everything is a distance, shapes melt into
# each other smoothly, straps follow the body under them, and dark creases and worn edges can be
# read straight off the sculpture when its texture is painted (paint.py).
#
# Units are metres in the KayKit skeleton's rest pose: Z up, front to -Y, the figure's left on +X.
import math

import numpy as np

BIG = 1.0


def V(*a):
    return np.array(a, dtype=np.float32)


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    m = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
         "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
    return np.array(m, dtype=np.float32)


def euler(rx=0, ry=0, rz=0):
    return rot("z", rz) @ rot("y", ry) @ rot("x", rx)


# ------------------------------------------------------------------ noise

def _hash(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = (h ^ (h >> 16)) & 0xFFFFFFFF
    return (h.astype(np.float64) / 4294967295.0).astype(np.float32)


def noise(p, freq=1.0, seed=0, octaves=1):
    """Smooth noise from -1 to 1 at each point. freq may be a triple, to stretch it."""
    out = np.zeros(len(p), np.float32)
    amp, tot = 1.0, 0.0
    f = np.asarray(freq, np.float32) * np.ones(3, np.float32)
    for o in range(octaves):
        q = p * f + 100.0
        i = np.floor(q).astype(np.int64)
        t = (q - i).astype(np.float32)
        t = t * t * (3 - 2 * t)
        r = 0
        for dx in (0, 1):
            wx = t[:, 0] if dx else 1 - t[:, 0]
            for dy in (0, 1):
                wy = t[:, 1] if dy else 1 - t[:, 1]
                for dz in (0, 1):
                    wz = t[:, 2] if dz else 1 - t[:, 2]
                    r = r + wx * wy * wz * _hash(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed + o * 17)
        out += (r * 2 - 1) * amp
        tot += amp
        amp *= 0.5
        f = f * 2.03
    return out / tot


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ shapes

class Shape:
    """Distance `d(p)` and a box `lo, hi` that holds it."""
    lo = V(-9, -9, -9)
    hi = V(9, 9, 9)

    def d(self, p):
        raise NotImplementedError

    def at(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1.0):
        """This shape turned (X, then Y, then Z), sized and moved."""
        return Placed(self, euler(rx, ry, rz), V(x, y, z), s)

    def shell(self, t):
        return Hollow(self, t)

    def bump(self, fn, amp):
        """Pushed out (or in) by fn(p), which gives about -1 to 1, times amp."""
        return Bumped(self, fn, amp)

    def rough(self, amp, freq=12, seed=0, octaves=2):
        return Bumped(self, lambda p: noise(p, freq, seed, octaves), amp)

    def cut(self, other, k=0.0):
        return Cut(self, other, k)

    def also(self, other, k=0.0):
        return Union(self, other, k)

    def within(self, other):
        return Both(self, other)

    def sym(self):
        """Mirrored across the middle: the same shape on both sides."""
        return Sym(self)

    def flip(self):
        """Moved to the figure's other side."""
        return Flip(self)

    def grow(self, r):
        return Grown(self, r)


class Placed(Shape):
    def __init__(self, a, R, t, s):
        self.a, self.R, self.t, self.s = a, R, t, s
        c = np.array([[x, y, z] for x in (a.lo[0], a.hi[0]) for y in (a.lo[1], a.hi[1]) for z in (a.lo[2], a.hi[2])])
        c = (c * s) @ R.T + t
        self.lo, self.hi = c.min(0), c.max(0)

    def d(self, p):
        return self.a.d(((p - self.t) @ self.R) / self.s) * self.s


class Hollow(Shape):
    def __init__(self, a, t):
        self.a, self.t = a, t
        self.lo, self.hi = a.lo - t, a.hi + t

    def d(self, p):
        return np.abs(self.a.d(p)) - self.t


class Grown(Shape):
    def __init__(self, a, r):
        self.a, self.r = a, r
        self.lo, self.hi = a.lo - r, a.hi + r

    def d(self, p):
        return self.a.d(p) - self.r


class Bumped(Shape):
    def __init__(self, a, fn, amp):
        self.a, self.fn, self.amp = a, fn, amp
        self.lo, self.hi = a.lo - abs(amp), a.hi + abs(amp)

    def d(self, p):
        return self.a.d(p) - self.fn(p) * self.amp


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


class Cut(Shape):
    def __init__(self, a, b, k):
        self.a, self.b, self.k = a, b, k
        self.lo, self.hi = a.lo, a.hi

    def d(self, p):
        return -smin(-self.a.d(p), self.b.d(p), self.k)


class Union(Shape):
    def __init__(self, a, b, k):
        self.a, self.b, self.k = a, b, k
        self.lo, self.hi = np.minimum(a.lo, b.lo) - k / 4, np.maximum(a.hi, b.hi) + k / 4

    def d(self, p):
        return smin(self.a.d(p), self.b.d(p), self.k)


class Both(Shape):
    def __init__(self, a, b):
        self.a, self.b = a, b
        self.lo, self.hi = np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi)

    def d(self, p):
        return np.maximum(self.a.d(p), self.b.d(p))


class Sym(Shape):
    def __init__(self, a):
        self.a = a
        m = max(abs(a.lo[0]), abs(a.hi[0]))
        self.lo, self.hi = V(-m, a.lo[1], a.lo[2]), V(m, a.hi[1], a.hi[2])

    def d(self, p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        return self.a.d(q)


class Flip(Shape):
    def __init__(self, a):
        self.a = a
        self.lo, self.hi = V(-a.hi[0], a.lo[1], a.lo[2]), V(-a.lo[0], a.hi[1], a.hi[2])

    def d(self, p):
        q = p.copy()
        q[:, 0] = -q[:, 0]
        return self.a.d(q)


class ell(Shape):
    """An egg: radii along X, Y and Z."""

    def __init__(self, x, y, z, rx, ry=None, rz=None):
        self.c = V(x, y, z)
        self.r = V(rx, ry if ry else rx, rz if rz else rx)
        self.lo, self.hi = self.c - self.r, self.c + self.r

    def d(self, p):
        q = p - self.c
        k0 = np.linalg.norm(q / self.r, axis=1)
        k1 = np.linalg.norm(q / (self.r * self.r), axis=1)
        return np.where(k0 < 1e-4, -self.r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-6)).astype(np.float32)


class box(Shape):
    """A block: centre, full sizes, and how round its edges are."""

    def __init__(self, x, y, z, sx, sy, sz, r=0.01):
        self.c, self.h, self.r = V(x, y, z), V(sx, sy, sz) / 2, min(r, min(sx, sy, sz) / 2)
        self.lo, self.hi = self.c - self.h, self.c + self.h

    def d(self, p):
        q = np.abs(p - self.c) - self.h + self.r
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - self.r


class cap(Shape):
    """A limb from a to b, thick ra at a and rb at b. flat squashes it along Y or the axis given."""

    def __init__(self, a, b, ra, rb=None):
        self.a, self.b = V(*a), V(*b)
        self.ra, self.rb = ra, ra if rb is None else rb
        m = max(self.ra, self.rb)
        self.lo, self.hi = np.minimum(self.a, self.b) - m, np.maximum(self.a, self.b) + m

    def d(self, p):
        ab = self.b - self.a
        t = np.clip(((p - self.a) @ ab) / max(float(ab @ ab), 1e-9), 0, 1)
        return np.linalg.norm(p - self.a - t[:, None] * ab, axis=1) - (self.ra + (self.rb - self.ra) * t)


class tube(Shape):
    """A rope, horn or tentacle through points; r is one thickness or one per point."""

    def __init__(self, pts, r, smooth=4, closed=False, flat=None):
        pts = np.array(pts, np.float32)
        r = np.ones(len(pts), np.float32) * r if np.isscalar(r) else np.array(r, np.float32)
        if closed:
            pts, r = np.vstack([pts, pts[:1]]), np.append(r, r[0])
        if smooth > 1 and len(pts) > 2:
            pts, r = _spline(pts, r, smooth, closed)
        self.p, self.r = pts, r
        self.flat = flat  # (axis vector, factor): squash across that axis
        m = r.max()
        self.lo, self.hi = pts.min(0) - m, pts.max(0) + m

    def d(self, p):
        best = np.full(len(p), 9.0, np.float32)
        for i in range(len(self.p) - 1):
            a, b = self.p[i], self.p[i + 1]
            ab = b - a
            t = np.clip(((p - a) @ ab) / max(float(ab @ ab), 1e-9), 0, 1)
            q = p - a - t[:, None] * ab
            if self.flat is not None:
                ax, f = self.flat
                ax = np.asarray(ax, np.float32)
                q = q + (q @ ax)[:, None] * ax * (f - 1)
            best = np.minimum(best, np.linalg.norm(q, axis=1) - (self.r[i] + (self.r[i + 1] - self.r[i]) * t))
        return best


def _spline(pts, r, n, closed):
    P = np.column_stack([pts, r])
    out = []
    m = len(P)
    for i in range(m - 1):
        p0 = P[i - 1] if i > 0 else (P[m - 2] if closed else P[0])
        p3 = P[i + 2] if i + 2 < m else (P[1] if closed else P[m - 1])
        p1, p2 = P[i], P[i + 1]
        for j in range(n):
            t = j / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    out = np.array(out, np.float32)
    return out[:, :3], np.maximum(out[:, 3], 0.001)


class lathe(Shape):
    """Turned on a wheel about Z: profile is [(z, radius), ...] from the bottom up. sx, sy squash
    it; folds=(count, depth) flutes it like cloth, deeper towards the bottom (or evenly with
    even=True); r rounds its rims."""

    def __init__(self, profile, x=0, y=0, sx=1.0, sy=1.0, folds=None, even=False, smooth=True, r=0.0, seed=0):
        pr = np.array(sorted(profile), np.float32)
        if smooth and len(pr) > 2:
            from scipy.interpolate import PchipInterpolator
            z = np.linspace(pr[0, 0], pr[-1, 0], 40)
            pr = np.column_stack([z, PchipInterpolator(pr[:, 0], pr[:, 1])(z)]).astype(np.float32)
        self.z, self.rad = pr[:, 0], pr[:, 1]
        self.c = V(x, y)
        self.sx, self.sy = sx, sy
        self.folds, self.even, self.r, self.seed = folds, even, r, seed
        slope = np.gradient(self.rad, self.z) if len(self.z) > 1 else np.zeros(1)
        self.cos = (1 / np.sqrt(1 + slope ** 2)).astype(np.float32)
        m = self.rad.max() + (folds[1] if folds else 0)
        self.lo = V(x - m * sx, y - m * sy, self.z[0])
        self.hi = V(x + m * sx, y + m * sy, self.z[-1])

    def d(self, p):
        x, y, z = (p[:, 0] - self.c[0]) / self.sx, (p[:, 1] - self.c[1]) / self.sy, p[:, 2]
        rr = np.hypot(x, y)
        R = np.interp(z, self.z, self.rad)
        if self.folds:
            n, amp = self.folds
            a = np.arctan2(y, x)
            t = 1.0 if self.even else np.clip((self.z[-1] - z) / (self.z[-1] - self.z[0]), 0, 1) ** 0.8
            wob = 0.6 * np.sin(a * 3 + self.seed) + 0.5 * np.sin(z * 9 + self.seed * 2 + a)
            R = R + amp * t * np.sin(a * n + wob)
        side = (rr - R) * np.interp(z, self.z, self.cos) * min(self.sx, self.sy)
        ends = np.maximum(self.z[0] - z, z - self.z[-1])
        q = np.stack([side + self.r, ends + self.r], 1)
        return (np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - self.r).astype(np.float32)


class torus(Shape):
    """A ring about Z, squashed by sx, sy."""

    def __init__(self, x, y, z, R, r, sx=1.0, sy=1.0, tall=1.0):
        self.c, self.R, self.r_, self.sx, self.sy, self.tall = V(x, y, z), R, r, sx, sy, tall
        self.lo = self.c - V((R + r) * sx, (R + r) * sy, r * tall)
        self.hi = self.c + V((R + r) * sx, (R + r) * sy, r * tall)

    def d(self, p):
        q = p - self.c
        a = np.hypot(q[:, 0] / self.sx, q[:, 1] / self.sy) - self.R
        return np.hypot(a * min(self.sx, self.sy), q[:, 2] / self.tall) - self.r_


class plate(Shape):
    """A flat shape cut to an outline: points in X and Z, `t` thick along Y, rounded by r."""

    def __init__(self, pts, t, r=0.004, smooth=0):
        pts = np.array(pts, np.float32)
        if smooth > 1:
            pp = np.column_stack([pts[:, 0], pts[:, 1], np.zeros(len(pts))])
            pp = np.vstack([pp, pp[:1]])
            pts, _ = _spline(pp.astype(np.float32), np.ones(len(pp), np.float32), smooth, True)
            pts = pts[:-1, :2]
        self.pts, self.t, self.r = pts, t / 2, min(r, t / 2)
        self.lo = V(pts[:, 0].min(), -self.t, pts[:, 1].min())
        self.hi = V(pts[:, 0].max(), self.t, pts[:, 1].max())

    def d(self, p):
        q = p[:, [0, 2]]
        best = np.full(len(p), 81.0, np.float32)
        sign = np.ones(len(p), np.float32)
        n = len(self.pts)
        for i in range(n):
            a, b = self.pts[i], self.pts[(i + 1) % n]
            e, w = b - a, q - a
            t = np.clip((w @ e) / max(float(e @ e), 1e-12), 0, 1)
            v = w - t[:, None] * e
            best = np.minimum(best, (v * v).sum(1))
            c1, c2, c3 = q[:, 1] >= a[1], q[:, 1] < b[1], e[0] * w[:, 1] > e[1] * w[:, 0]
            flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
            sign = np.where(flip, -sign, sign)
        flat = sign * np.sqrt(best) + self.r
        deep = np.abs(p[:, 1]) - self.t + self.r
        k = np.stack([flat, deep], 1)
        return (np.linalg.norm(np.maximum(k, 0), axis=1) + np.minimum(k.max(1), 0) - self.r).astype(np.float32)


class half(Shape):
    """Everything on the far side of a plane from its normal n: solid where (p - at).n < 0."""

    def __init__(self, at, n):
        self.at_ = V(*at)
        n = V(*n)
        self.n = n / np.linalg.norm(n)

    def d(self, p):
        return (p - self.at_) @ self.n


class slab(Shape):
    """The space between two planes w apart, round the plane through `at` facing n."""

    def __init__(self, at, n, w):
        self.at_, self.w = V(*at), w / 2
        n = V(*n)
        self.n = n / np.linalg.norm(n)

    def d(self, p):
        return np.abs((p - self.at_) @ self.n) - self.w


class fn(Shape):
    """Any distance you can write yourself."""

    def __init__(self, f, lo=(-9, -9, -9), hi=(9, 9, 9)):
        self.f, self.lo, self.hi = f, V(*lo), V(*hi)

    def d(self, p):
        return self.f(p)


# ------------------------------------------------------------------ a sculpture

class Clay:
    """One piece of a figure: steps carried out in order, each adding to, cutting or painting what is
    there. It knows, at any point, the distance to its surface, the material there and how much
    each bone moves it."""

    def __init__(self, name, voxel=0.008, tris=2000, frame=None, bone=None, solo=False):
        self.name, self.voxel, self.tris = name, voxel, tris
        self.frame = frame  # None: the rest pose itself; else ("handslot.r", grip matrix)
        self.bone = bone    # the bone for everything that names none
        self.solo = solo    # not hidden by, nor hiding, other pieces
        self.steps = []

    def add(self, shape, mat, bone=None, k=0.0, wk=None):
        """Adds a shape. k melts it into what is there; wk is how far its bone's pull spreads."""
        self.steps.append(("add", shape, mat, bone or self.bone, k, max(k, 0.03) if wk is None else wk))
        return self

    def sub(self, shape, mat=None, k=0.0):
        """Cuts a shape away, painting the cut if mat is given."""
        self.steps.append(("sub", shape, mat, None, k, 0))
        return self

    def paint(self, shape, mat):
        self.steps.append(("paint", shape, mat, None, 0, 0))
        return self

    def wrap(self, region, t, mat, bone=None, r=0.0):
        """Clothes what is there, inside the region, with a layer t thick. r softens its edge."""
        self.steps.append(("wrap", region, mat, bone, r, t))
        return self

    def only(self, region):
        """Throws away everything outside the region."""
        self.steps.append(("only", region, None, None, 0, 0))
        return self

    def bounds(self):
        lo, hi = V(9, 9, 9), V(-9, -9, -9)
        for op, s, *_ in self.steps:
            if op == "add":
                lo, hi = np.minimum(lo, s.lo), np.maximum(hi, s.hi)
        grow = sum(st[5] for st in self.steps if st[0] == "wrap") + 0.03
        for op, s, *_ in self.steps:
            if op == "only":
                lo, hi = np.maximum(lo, s.lo - 0.02), np.minimum(hi, s.hi + 0.02)
        return lo - grow, hi + grow

    def ev(self, p, mats=None, bones=None, pad=0.05):
        """Distance at each point; with mats (a list of names) also which material, and with bones
        (a list) how much each pulls."""
        n = len(p)
        if n > 6000:  # by neighbourhood, so that each only looks at the shapes near it
            out = None
            cell = np.floor(p / 0.16).astype(np.int64)
            key = (cell[:, 0] + 500) * 1000003 + (cell[:, 1] + 500) * 1009 + cell[:, 2] + 500
            order = np.argsort(key, kind="stable")
            cuts = np.nonzero(np.diff(key[order]))[0] + 1
            # small neighbours share a batch
            keep, last = [], 0
            for c in cuts:
                if c - last >= 1500:
                    keep.append(c)
                    last = c
            for i in np.split(order, keep):
                r = self._ev(p[i], mats, bones, pad)
                r = r if isinstance(r, list) else [r]
                if out is None:
                    out = [np.empty((n,) + a.shape[1:], a.dtype) for a in r]
                for o, a in zip(out, r):
                    o[i] = a
            return out[0] if len(out) == 1 else out
        return self._ev(p, mats, bones, pad)

    def _ev(self, p, mats, bones, pad):
        n = len(p)
        plo, phi = p.min(0), p.max(0)
        d = np.full(n, BIG, np.float32)
        m = np.zeros(n, np.int32) if mats is not None else None
        W = np.zeros((n, len(bones)), np.float32) if bones is not None else None
        for op, s, mat, bone, k, x in self.steps:
            q = pad + k + (x if op == "wrap" else 0)
            if op == "only":
                d = np.maximum(d, s.d(p))
                continue
            lo, hi = s.lo - q, s.hi + q
            if (phi <= lo).any() or (plo >= hi).any():
                continue
            if (plo > lo).all() and (phi < hi).all():
                i = slice(None)
            else:
                near = (p[:, 0] > lo[0]) & (p[:, 0] < hi[0]) & (p[:, 1] > lo[1]) & (p[:, 1] < hi[1]) & (p[:, 2] > lo[2]) & (p[:, 2] < hi[2])
                i = np.nonzero(near)[0]
                if not len(i):
                    continue
            pi, di = p[i], d[i]
            sd = s.d(pi)
            if op == "add":
                if mats is not None:
                    m[i] = np.where(sd < di, mats.index(mat), m[i])
                if bones is not None:
                    h = np.clip(0.5 + 0.5 * (di - sd) / max(x, 1e-4), 0, 1)[:, None]
                    W[i] = W[i] * (1 - h) + _pull(bone, pi, bones) * h
                d[i] = smin(di, sd, k)
            elif op == "sub":
                if mats is not None and mat:
                    m[i] = np.where(-sd > di - 0.002, mats.index(mat), m[i])
                d[i] = -smin(-di, sd, k)
            elif op == "paint":
                if mats is not None:
                    m[i] = np.where(sd < 0, mats.index(mat), m[i])
            elif op == "wrap":
                layer = -smin(-(di - x), -sd, k) if k > 0 else np.maximum(di - x, sd)
                over = layer < di
                if mats is not None:
                    m[i] = np.where(over, mats.index(mat), m[i])
                if bones is not None and bone:
                    W[i] = np.where(over[:, None], _pull(bone, pi, bones), W[i])
                d[i] = np.minimum(di, layer)
        out = [d]
        if mats is not None:
            out.append(m)
        if bones is not None:
            out.append(W)
        return out[0] if len(out) == 1 else out

    def grad(self, p, h=0.004):
        g = np.zeros((len(p), 3), np.float32)
        for a in range(3):
            e = np.zeros(3, np.float32)
            e[a] = h
            g[:, a] = self.ev(p + e) - self.ev(p - e)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

    def march(self, voxel=None):
        """The surface as triangles."""
        from skimage.measure import marching_cubes
        v = voxel or self.voxel
        lo, hi = self.bounds()
        dims = np.ceil((hi - lo) / v).astype(int) + 1
        N = 20
        vol = np.full(dims, 0.2, np.float32)
        ax = [lo[a] + np.arange(dims[a]) * v for a in range(3)]
        blocks = [(i, j, k) for i in range(0, dims[0], N) for j in range(0, dims[1], N) for k in range(0, dims[2], N)]
        mid = np.array([[ax[a][min(b[a] + N // 2, dims[a] - 1)] for a in range(3)] for b in blocks], np.float32)
        reach = N * v * 0.87
        dm = self.ev(mid, pad=reach * 2.2)
        for b, m in zip(blocks, dm):
            sl = tuple(slice(b[a], min(b[a] + N, dims[a])) for a in range(3))
            if abs(m) > reach * 1.7:
                vol[sl] = 0.2 if m > 0 else -0.2
                continue
            g = np.meshgrid(*(ax[a][sl[a]] for a in range(3)), indexing="ij")
            pts = np.stack([c.ravel() for c in g], 1).astype(np.float32)
            vol[sl] = self.ev(pts).reshape(g[0].shape)
        if not (vol < 0).any():
            raise ValueError(self.name + " is empty")
        ver, fac, _, _ = marching_cubes(np.clip(vol, -0.2, 0.2), 0.0, spacing=(v, v, v))
        return (ver + lo).astype(np.float32), fac


def _pull(bone, p, bones):
    """How much each bone moves each point: a name, a dict of shares, or a function of the points
    giving a dict. '.*' in a name means the side the point is on."""
    b = bone(p) if callable(bone) else bone
    if isinstance(b, str):
        b = {b: 1.0}
    out = np.zeros((len(p), len(bones)), np.float32)
    left = p[:, 0] >= 0
    for name, w in b.items():
        w = np.broadcast_to(np.asarray(w, np.float32), len(p))
        if name.endswith(".*"):
            out[:, bones.index(name[:-1] + "l")] += np.where(left, w, 0)
            out[:, bones.index(name[:-1] + "r")] += np.where(left, 0, w)
        else:
            out[:, bones.index(name)] += w
    return out / np.maximum(out.sum(1, keepdims=True), 1e-6)
