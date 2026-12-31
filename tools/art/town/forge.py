# forge.py: a small workshop for building Tollhaven's pieces from shapes.
#
# A Piece is made in metres the way Godot sees it: y up, its front to +z, standing at the origin.
# Every face carries a colour, which surface it is painted with (a layer of surfaces.png), how
# much it glows and how much it sways. When a piece is finished, the dark of its corners is worked
# out by casting rays (Blender's ray tree, from the bpy module) and painted into its colours.
import json
import math
import os
import struct

import numpy as np
import bpy  # noqa: F401  (brings mathutils with it)
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LAYERS = ["paint", "planks", "wood", "cobble", "flags", "ashlar", "plaster", "shingle",
          "boards", "deck", "metal", "cloth", "crust", "silt", "brick", "rope"]
# metres of a thing that one tile covers
TILE = {"paint": 2.0, "planks": 1.5, "wood": 1.1, "cobble": 3.2, "flags": 3.4, "ashlar": 2.6, "plaster": 3.2, "shingle": 2.1,
        "boards": 2.1, "deck": 2.1, "metal": 1.2, "cloth": 1.6, "crust": 1.3, "silt": 4.0, "brick": 1.5, "rope": 0.42}
CUT = {"net": 0, "weed": 1}
PICTURES = ["fish", "anchor", "candle", "coin", "key", "hook", "saw", "rope_sign",
            "barrel_sign", "scales", "crown", "bell", "compass", "ledger", "chalk", "gull"]

# the palette, from the shared direction, with a few in-between tones
COL = {
    "ink": "#0B1A20", "deep": "#12303A", "slate": "#3A4F55", "slate_lt": "#566c70", "stone": "#6E7F7C", "stone_lt": "#7f8d88",
    "stone_dk": "#4b5b5b", "sand": "#8f8a74", "tar": "#3B2A22", "tar_dk": "#261c19", "drift": "#8A6F52", "drift_lt": "#a88c68", "drift_dk": "#604a37",
    "rope": "#C2A36B", "verd": "#4E9A87", "verd_dk": "#2f6a60", "glow": "#5FE3D0", "amber": "#F2B24C", "ember": "#E2683C",
    "bone": "#DED5BF", "red": "#B8423A", "red_dk": "#7c2f2c", "brass": "#b98d44", "brass_dk": "#7d5c2c", "iron": "#48535a", "iron_dk": "#2b3338",
    "plaster": "#b3ab93", "plaster_teal": "#7d9a92", "plaster_rose": "#a98474", "brick": "#8a5a48", "brick_dk": "#67453b",
    "roof": "#4a5a66", "roof_red": "#7a4a40", "roof_green": "#4c6a5e", "canvas": "#c9bfa0", "weed": "#5d7a52", "weed_dk": "#3c5741",
    "fish": "#9fb4b4", "fish_red": "#c0705a", "leather": "#74492f", "paper": "#d8cba8", "wax": "#a8332e", "blue": "#3f6e8c", "blue_dk": "#2a4a60",
    "mustard": "#b98f3a", "sawdust": "#c09a62", "white": "#ffffff", "black": "#0a0f12", "green_glass": "#3f7a5c", "flesh": "#c98f74",
}


def lin(c):
    if isinstance(c, str):
        c = COL.get(c, c).lstrip("#")
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return np.array(c[:3], float)


def rot(rx=0, ry=0, rz=0):
    """Turns about x, then z, then y, in degrees."""
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ Z @ X


class Piece:
    def __init__(self, name, seed=None):
        self.name = name
        self.rng = np.random.default_rng(abs(hash_name(name)) if seed is None else seed)
        self.t = []  # (P 3x3, N 3x3, UV 3x2, C 3x4, layer, glow, surface)
        self.stack = [(np.eye(3), np.zeros(3))]

    # ---- where the next shapes go
    def at(self, x=0, y=0, z=0, ry=0, rx=0, rz=0, s=1.0):
        return _Place(self, (rot(rx, ry, rz) * s, np.array([x, y, z], float)))

    def _world(self, p):
        for m, o in reversed(self.stack):
            p = p @ m.T + o
        return p

    def _turn(self, n):
        for m, _ in reversed(self.stack):
            n = n @ m.T
        return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)

    # ---- one flat many-sided face
    def face(self, pts, col, tex="paint", uv=None, n=None, glow=0.0, sway=None, surf="town", m=None, both=False):
        pts = np.asarray(pts, float)
        if n is None:
            nn = np.zeros(3)
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                nn += np.cross(a, b)
            l = np.linalg.norm(nn)
            if l < 1e-10:
                return
            n = np.repeat((nn / l)[None], len(pts), 0)
        n = np.asarray(n, float)
        if uv is None:
            uv = self._project(pts, n.mean(0), tex, m)
        uv = np.asarray(uv, float)
        c = lin(col) if not isinstance(col, np.ndarray) else col
        cc = np.ones((len(pts), 4))
        cc[:, :3] = c
        if sway is not None:
            cc[:, 3] = 1.0 - np.asarray(sway, float)
        P, NN = self._world(pts), self._turn(n)
        lay = CUT[tex] if tex in CUT else 2 + PICTURES.index(tex) if tex in PICTURES else LAYERS.index(tex)
        if tex in CUT or tex in PICTURES:
            surf = "cut"
        for i in range(1, len(pts) - 1):
            k = [0, i, i + 1]
            self.t.append((P[k], NN[k], uv[k], cc[k].copy(), lay, glow, surf))
            if both:
                k = [0, i + 1, i]
                self.t.append((P[k], -NN[k], uv[k], cc[k].copy(), lay, glow, surf))

    def _project(self, pts, n, tex, m=None, along="x", off=(0, 0)):
        s = 1.0 / (m or TILE.get(tex, 1.0))
        a = np.argmax(np.abs(n))
        if a == 1:
            uv = np.stack([pts[:, 0], pts[:, 2]], -1)
        elif a == 0:
            uv = np.stack([pts[:, 2], -pts[:, 1]], -1)
        else:
            uv = np.stack([pts[:, 0], -pts[:, 1]], -1)
        return uv * s + np.asarray(off)

    def shade(self, col, by=0.07):
        """A colour a touch lighter or darker than asked, so no two boards match."""
        return lin(col) * (1 + (self.rng.random() - 0.5) * 2 * by) ** 2.0

    # ---- shapes
    def box(self, w, h, d, at=(0, 0, 0), r=(0, 0, 0), col="drift", tex="wood", bevel=0.02, taper=(1, 1), wear=0.35, glow=0.0,
            along=None, cut=0.0, vary=0.07, skip="", mid=False, sway=0.0, m=None):
        """A box with worn edges; `at` is the middle of its foot. taper shrinks its top. skip leaves
        out faces: any of the letters t b f k l r (top, bottom, front, back, left, right)."""
        with self.at(*at, rx=r[0], ry=r[1], rz=r[2]):
            c = self.shade(col, vary) if vary else lin(col)
            b = min(bevel, w * 0.45, h * 0.45, d * 0.45)
            y0 = -h / 2 if mid else 0.0
            if along is None:
                along = "xyz"[int(np.argmax([w, h, d]))]
            off = self.rng.random(2)
            s = 1.0 / (m or TILE.get(tex, 1.0))

            def spot(sx, sy, sz, ix, iy, iz):
                # a corner of the box, pulled in along the given axes by the bevel
                y = h / 2 * sy
                k = (sy + 1) / 2
                hw, hd = w / 2 * (1 + (taper[0] - 1) * k), d / 2 * (1 + (taper[1] - 1) * k)
                return np.array([sx * (hw - b * ix), y - sy * b * iy + h / 2 + y0, sz * (hd - b * iz)])

            def uvs(p, n):
                a = int(np.argmax(np.abs(n)))
                if tex in ("wood", "planks", "boards", "deck", "rope"):
                    u_ax = "xyz".index(along)
                    if a == u_ax:  # an end: put the grain across it
                        others = [i for i in range(3) if i != a]
                        return np.stack([p[:, others[0]], p[:, others[1]]], -1) * s + off
                    v_ax = [i for i in range(3) if i not in (a, u_ax)][0]
                    return np.stack([p[:, u_ax], -p[:, v_ax] if v_ax == 1 else p[:, v_ax]], -1) * s + off
                return self._project(p, n, tex, m, off=off)

            edge = c * (1 + wear)
            faces = {"r": (1, 0, 0), "l": (-1, 0, 0), "t": (0, 1, 0), "b": (0, -1, 0), "f": (0, 0, 1), "k": (0, 0, -1)}
            for k, n in faces.items():
                if k in skip:
                    continue
                n = np.array(n, float)
                a = int(np.argmax(np.abs(n)))
                o1, o2 = [(1, 2), (2, 0), (0, 1)][a]
                q = []
                for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    sg = [0, 0, 0]
                    sg[a], sg[o1], sg[o2] = n[a], s1, s2
                    ins = [1, 1, 1]
                    ins[a] = 0
                    q.append(spot(*sg, *ins))
                if n[a] < 0:
                    q = q[::-1]
                q = np.array(q)
                if cut:
                    self._grid(q, c, tex, uvs, n, cut, glow)
                else:
                    self.face(q, c, tex, uvs(q, n), glow=glow, sway=[sway] * 4)
            if b > 0.001:
                # the twelve edges, lighter, as if worn
                for a in range(3):
                    o1, o2 = [(1, 2), (2, 0), (0, 1)][a]
                    for s1 in (-1, 1):
                        for s2 in (-1, 1):
                            names = {(1, 1): "t", (1, -1): "b", (2, 1): "f", (2, -1): "k", (0, 1): "r", (0, -1): "l"}
                            if names[(o1, s1)] in skip or names[(o2, s2)] in skip:
                                continue
                            q = []
                            for sa, pull in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                                sg = [0, 0, 0]
                                sg[a], sg[o1], sg[o2] = sa, s1, s2
                                ins = [0, 0, 0]
                                ins[a] = 1
                                ins[o1 if pull == 0 else o2] = 1
                                q.append(spot(*sg, *ins))
                            n = np.zeros(3)
                            n[o1], n[o2] = s1, s2
                            q = np.array(q)
                            if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n) < 0:
                                q = q[::-1]
                            self.face(q, edge, tex, uvs(q, np.eye(3)[o1] * s1), glow=glow, sway=[sway] * 4)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        for sz in (-1, 1):
                            if any(x in skip for x in ("r" if sx > 0 else "l", "t" if sy > 0 else "b", "f" if sz > 0 else "k")):
                                continue
                            q = np.array([spot(sx, sy, sz, 0, 1, 1), spot(sx, sy, sz, 1, 0, 1), spot(sx, sy, sz, 1, 1, 0)])
                            if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), (sx, sy, sz)) < 0:
                                q = q[::-1]
                            self.face(q, edge, tex, uvs(q, np.array([0, 1.0, 0])), glow=glow, sway=[sway] * 3)
        return self

    def _grid(self, q, c, tex, uvs, n, cut, glow=0.0):
        """A four-cornered face cut into smaller ones, so that it can carry shading."""
        nu = max(1, round(np.linalg.norm(q[1] - q[0]) / cut))
        nv = max(1, round(np.linalg.norm(q[3] - q[0]) / cut))
        f = lambda a, b: (q[0] * (1 - a) + q[1] * a) * (1 - b) + (q[3] * (1 - a) + q[2] * a) * b
        for i in range(nu):
            for j in range(nv):
                p = np.array([f(i / nu, j / nv), f((i + 1) / nu, j / nv), f((i + 1) / nu, (j + 1) / nv), f(i / nu, (j + 1) / nv)])
                self.face(p, c, tex, uvs(p, n), glow=glow)

    def panel(self, w, h, at=(0, 0, 0), r=(0, 0, 0), col="plaster", tex="plaster", cut=1.0, glow=0.0, m=None):
        """A flat upright sheet facing +z, cut up so it can carry shading."""
        with self.at(*at, rx=r[0], ry=r[1], rz=r[2]):
            off = self.rng.random(2) if tex != "planks" else np.array([self.rng.random(), 0])
            q = np.array([[-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, h, 0], [-w / 2, h, 0]], float)
            self._grid(q, self.shade(col, 0.03), tex, lambda p, n: self._project(p, n, tex, m, off=off), np.array([0, 0, 1.0]), cut or 99, glow)

    def lathe(self, prof, seg=10, at=(0, 0, 0), r=(0, 0, 0), col="drift", tex="wood", glow=0.0, smooth=True, cap=True, sy=1.0, vary=0.05,
              cols=None, along="y", arc=360.0, m=None):
        """A turned shape: prof is a list of (radius, height) from the foot up. cols may give a
        colour for each band."""
        with self.at(*at, rx=r[0], ry=r[1], rz=r[2]):
            base = self.shade(col, vary)
            s = 1.0 / (m or TILE.get(tex, 1.0))
            off = self.rng.random(2)
            full = arc >= 359.9
            A = [math.radians(arc) * i / seg for i in range(seg + 1)]
            rmax = max(p[0] for p in prof)
            for b in range(len(prof) - 1):
                (r0, y0), (r1, y1) = prof[b], prof[b + 1]
                c = base if cols is None or cols[b] is None else self.shade(cols[b], vary)
                sl = math.hypot(r1 - r0, y1 - y0) or 1e-6
                ny, nr = (r0 - r1) / sl, (y1 - y0) / sl
                run = sum(math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(b))
                for i in range(seg):
                    a0, a1 = A[i], A[i + 1]
                    p = lambda rr, y, a: [math.sin(a) * rr, y, math.cos(a) * rr * sy]
                    nn = lambda a: [math.sin(a) * nr, ny, math.cos(a) * nr]
                    am = (a0 + a1) / 2
                    q = [p(r0, y0, a0), p(r0, y0, a1), p(r1, y1, a1), p(r1, y1, a0)]
                    ns = [nn(a0), nn(a1), nn(a1), nn(a0)] if smooth else [nn(am)] * 4
                    u0, u1 = a0 * rmax * s, a1 * rmax * s
                    v0, v1 = -run * s, -(run + sl) * s
                    uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]] if along != "y" or tex not in ("wood", "planks") else [[v0, u0], [v0, u1], [v1, u1], [v1, u0]]
                    if r0 < 1e-5:
                        q, ns, uv = [q[0], q[2], q[3]], [ns[0], ns[2], ns[3]], [uv[0], uv[2], uv[3]]
                    elif r1 < 1e-5:
                        q, ns, uv = q[:3], ns[:3], uv[:3]
                    self.face(q, c, tex, np.array(uv) + off, ns, glow)
            if cap and full:
                for (rr, y), up in ((prof[0], -1), (prof[-1], 1)):
                    if rr < 1e-5 or (up < 0 and at[1] == 0 and r == (0, 0, 0) and y == 0):
                        continue
                    q = np.array([[math.sin(a) * rr, y, math.cos(a) * rr * sy] for a in A[:-1]])
                    if up < 0:
                        q = q[::-1]
                    self.face(q, base * 0.9, tex, self._project(q, np.array([0, 1.0, 0]), tex, m, off=off), glow=glow)
        return self

    def cyl(self, r0, h, at=(0, 0, 0), r=(0, 0, 0), r1=None, seg=10, bevel=0.015, **k):
        r1 = r0 if r1 is None else r1
        b = min(bevel, h * 0.4, r1 * 0.4)
        return self.lathe([(r0, 0), (r1, h - b), (max(r1 - b, 0.001), h)] if b > 0 else [(r0, 0), (r1, h)], seg, at, r, **k)

    def bar(self, a, b, rad, rad1=None, seg=6, col="drift", tex="wood", square=False, **k):
        """A timber, pole or strut from one spot to another."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        L = np.linalg.norm(d)
        y = d / L
        if L < 1e-6:
            return self
        x = np.cross(y, [0, 0, 1.0]) if abs(y[2]) < 0.9 else np.cross(y, [1.0, 0, 0])
        x /= np.linalg.norm(x)
        z = np.cross(x, y)
        self.stack.append((np.stack([x, y, z], 1), a))
        if square:
            self.box(rad * 2, L, (rad1 or rad) * 2, col=col, tex=tex, bevel=k.pop("bevel", 0.015), along="y", **k)
        else:
            self.lathe([(rad, 0), (rad if rad1 is None else rad1, L)], seg, col=col, tex=tex, **k)
        self.stack.pop()
        return self

    def tube(self, pts, rad, seg=5, col="rope", tex="rope", closed=False, **k):
        """A rope or pipe through a list of spots."""
        pts = [np.asarray(p, float) for p in pts]
        n = len(pts)
        c = self.shade(col, 0.05)
        rings, run = [], [0.0]
        up = np.array([0, 1.0, 0])
        for i, p in enumerate(pts):
            a = pts[(i - 1) % n] if closed or i > 0 else p
            b = pts[(i + 1) % n] if closed or i < n - 1 else p
            t = (b - a) / max(np.linalg.norm(b - a), 1e-9)
            x = np.cross(t, up)
            if np.linalg.norm(x) < 0.2:
                x = np.cross(t, [1.0, 0, 0])
            x /= np.linalg.norm(x)
            y = np.cross(x, t)
            rr = rad[i] if isinstance(rad, (list, tuple)) else rad
            rings.append([(p + (x * math.cos(q) + y * math.sin(q)) * rr, x * math.cos(q) + y * math.sin(q)) for q in np.linspace(0, 2 * math.pi, seg, False)])
            if i:
                run.append(run[-1] + np.linalg.norm(p - pts[i - 1]))
        s = 1.0 / TILE.get(tex, 1.0)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            r0, r1 = run[i], run[j] if j else run[i] + np.linalg.norm(pts[0] - pts[i])
            for q in range(seg):
                e = (q + 1) % seg
                f = [rings[i][q], rings[j][q], rings[j][e], rings[i][e]]
                self.face([x[0] for x in f][::-1], c, tex, np.array([[r0 * s, q / seg], [r1 * s, q / seg], [r1 * s, (q + 1) / seg], [r0 * s, (q + 1) / seg]])[::-1], [x[1] for x in f][::-1], **k)
        return self

    def coil(self, r0, r1, turns=3, rad=0.035, at=(0, 0, 0), layers=1, col="rope"):
        """A coil of rope lying flat."""
        with self.at(*at):
            for l in range(layers):
                n = int(turns * 12)
                self.tube([[math.cos(2 * math.pi * i / 12) * (r0 + (r1 - r0) * i / n), rad + l * rad * 1.8, math.sin(2 * math.pi * i / 12) * (r0 + (r1 - r0) * i / n)] for i in range(n + 1)], rad, 5, col)
        return self

    def ball(self, rad, at=(0, 0, 0), sc=(1, 1, 1), seg=8, rings=5, col="stone", tex="paint", half=False, **k):
        lo = 0.0 if half else -math.pi / 2
        prof = [(math.cos(lo + (math.pi / 2 - lo) * i / rings) * rad if i < rings else 0.0, math.sin(lo + (math.pi / 2 - lo) * i / rings) * rad) for i in range(rings + 1)]
        if not half:
            prof[0] = (0.0, -rad)
        self.stack.append((np.diag(sc).astype(float), np.array(at, float)))
        self.lathe(prof, seg, col=col, tex=tex, cap=False, **k)
        self.stack.pop()
        return self

    def rock(self, rad, at=(0, 0, 0), sc=(1, 0.7, 1), col="stone_dk", tex="paint", sub=1):
        """A rough lump."""
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub + 1, radius=rad)
        for v in bm.verts:
            v.co *= 1 + (self.rng.random() - 0.5) * 0.42
        for f in bm.faces:
            p = np.array([[v.co.x * sc[0], v.co.z * sc[1], -v.co.y * sc[2]] for v in f.verts])
            if (p[:, 1] + 0).max() < -rad * 0.45:
                continue
            self.face(p + np.array(at), self.shade(col, 0.07), tex)
        bm.free()
        return self

    def slab(self, poly, depth, at=(0, 0, 0), r=(0, 0, 0), col="drift", tex="planks", wear=0.3, m=None, back=True, vary=0.05):
        """A flat shape given in x and y, standing up and `depth` thick (from z = 0 back)."""
        with self.at(*at, rx=r[0], ry=r[1], rz=r[2]):
            c = self.shade(col, vary)
            pts = np.array([[x, y, 0] for x, y in poly], float)
            area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
            if area < 0:
                pts = pts[::-1]
            off = self.rng.random(2)
            # a many-sided shape that may be hollow is cut into triangles by ear
            for tri in _ears(pts[:, :2]):
                q = pts[list(tri)]
                self.face(q, c, tex, self._project(q, np.array([0, 0, 1.0]), tex, m, off=off))
                if back:
                    q2 = q[::-1] - np.array([0, 0, depth])
                    self.face(q2, c * 0.8, tex, self._project(q2, np.array([0, 0, 1.0]), tex, m, off=off))
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                d = np.array([0, 0, depth])
                self.face([a, a - d, b - d, b], c * (1 + wear), tex if tex != "planks" else "wood", m=m)
        return self

    def sheet(self, f, nu, nv, col="canvas", tex="cloth", both=True, sway=None, size=None, stripes=None, flat=False, uv=None, glow=0.0):
        """A curved sheet: f(u, v) gives a spot for u and v from 0 to 1. stripes gives colours that
        repeat along u; sway(u, v) says how far each spot moves in the wind."""
        P = np.array([[f(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)], float)
        N = np.zeros_like(P)
        du = np.gradient(P, axis=0) if nu > 0 else None
        dv = np.gradient(P, axis=1)
        N = np.cross(dv, du)
        N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
        w, h = size or (np.linalg.norm(P[-1, 0] - P[0, 0]), np.linalg.norm(P[0, -1] - P[0, 0]))
        s = 1.0 / TILE.get(tex, 1.0) if tex not in CUT else 1.0
        base = self.shade(col, 0.04)
        for i in range(nu):
            c = base if not stripes else lin(stripes[i % len(stripes)])
            for j in range(nv):
                k = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                q = np.array([P[a] for a in k])
                t = np.array([[a / nu * w * s, b / nv * h * s] for a, b in k]) if uv is None else np.array([uv(a / nu, b / nv) for a, b in k])
                sw = [sway(a / nu, b / nv) for a, b in k] if sway else None
                self.face(q, c, tex, t, None if flat else [N[a] for a in k], sway=sw, both=both, glow=glow)
        return self

    def picture(self, name, w, h, at=(0, 0, 0), r=(0, 0, 0), glow=0.0, col="white", both=False, sway=0.0):
        """One of the small painted pictures, facing +z, `at` its middle."""
        i = PICTURES.index(name)
        x0, y0 = 0.5 + (i % 4) * 0.125, (i // 4) * 0.125
        e = 0.002
        with self.at(*at, rx=r[0], ry=r[1], rz=r[2]):
            self.face([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], col, name,
                      [[x0 + e, y0 + 0.125 - e], [x0 + 0.125 - e, y0 + 0.125 - e], [x0 + 0.125 - e, y0 + e], [x0 + e, y0 + e]], glow=glow, both=both, sway=[sway] * 4)
        return self

    def net(self, f, nu, nv, w, h, col="rope", cell=2.0, sway=None):
        """A net hung on a curved sheet; cell is metres for four meshes."""
        return self.sheet(f, nu, nv, col, "net", True, sway, uv=lambda a, b: [a * w / cell, b * h / cell])

    def weed(self, w, h, at=(0, 0, 0), r=(0, 0, 0), col="white", bow=0.05):
        """A curtain of weed hanging down from `at`."""
        o = self.rng.random()
        n = max(1, round(w / 1.0))
        with self.at(*at, rx=r[0], ry=r[1], rz=r[2]):
            self.sheet(lambda u, v: [(u - 0.5) * w, -v * h, math.sin(v * 2.4) * bow], n, 2, col, "weed", True, lambda u, v: v * 0.5,
                       uv=lambda a, b: [o + a * w / 1.6, 0.01 + b * 0.97])
        return self

    def add(self, other, x=0, y=0, z=0, ry=0, rx=0, rz=0, s=1.0, tint=None):
        """Another piece, set down in this one."""
        with self.at(x, y, z, ry, rx, rz, s):
            for P, N, UV, C, l, g, sf in other.t:
                c = C.copy()
                if tint is not None:
                    c[:, :3] *= tint
                self.t.append((self._world(P), self._turn(N), UV, c, l, g, sf))
        return self

    # ---- finishing
    def finish(self, ground=True, dark=0.62, reach=1.1, rays=22, grime=0.35, tide=0.0):
        """Works out how closed in each corner is and paints that in, then a little grime at the foot."""
        if not self.t:
            return self
        P = np.array([t[0] for t in self.t])
        solid = [i for i, t in enumerate(self.t) if t[6] == "town"]
        verts = [Vector(v) for i in solid for v in P[i]]
        tris = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(solid))]
        if ground:
            k = len(verts)
            lo, hi = P.min((0, 1)) - 3, P.max((0, 1)) + 3
            verts += [Vector(v) for v in ((lo[0], -0.004, lo[2]), (hi[0], -0.004, lo[2]), (hi[0], -0.004, hi[2]), (lo[0], -0.004, hi[2]))]
            tris += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        tree = BVHTree.FromPolygons(verts, tris, epsilon=0.0)
        rr = np.random.default_rng(1)
        i = np.arange(rays)
        phi = i * 2.399963
        ct = np.sqrt(1 - (i + 0.5) / rays)
        st = np.sqrt(1 - ct ** 2)
        dirs = np.stack([np.cos(phi) * st, np.sin(phi) * st, ct], -1)
        seen = {}
        for t in self.t:
            for v in range(3):
                p, n = t[0][v], t[1][v]
                key = (*np.round(p, 3), *np.round(n, 1))
                a = seen.get(key)
                if a is None:
                    if np.linalg.norm(n) < 0.5:
                        n = np.array([0, 1.0, 0])
                    x = np.cross(n, [0, 1.0, 0]) if abs(n[1]) < 0.9 else np.cross(n, [1.0, 0, 0])
                    x /= max(np.linalg.norm(x), 1e-6)
                    y = np.cross(n, x)
                    o = Vector(p + n * 0.012)
                    shut = 0.0
                    for d in dirs:
                        w = x * d[0] + y * d[1] + n * d[2]
                        hit = tree.ray_cast(o, Vector(w), reach)
                        if hit[0] is not None:
                            shut += 1 - hit[3] / reach * 0.7
                    a = 1 - dark * min(shut / rays * 1.25, 1.0)
                    seen[key] = a
                t[3][v, :3] *= a if t[5] <= 0 else 1.0
                if grime and t[5] <= 0:
                    # damp and dark at the foot
                    k = max(0.0, 1 - max(p[1], 0) / 0.7) if p[1] > -0.02 else 1.0
                    t[3][v, :3] *= 1 - grime * k * k
        return self

    def tris(self):
        return len(self.t)


class _Place:
    def __init__(self, piece, m):
        self.p, self.m = piece, m

    def __enter__(self):
        self.p.stack.append(self.m)
        return self.p

    def __exit__(self, *a):
        self.p.stack.pop()


def hash_name(s):
    h = 2166136261
    for ch in s.encode():
        h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
    return h


def _ears(p):
    """Cuts a flat outline (counter-clockwise) into triangles."""
    idx = list(range(len(p)))
    out = []
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    guard = 0
    while len(idx) > 3 and guard < 999:
        guard += 1
        for k in range(len(idx)):
            a, b, c = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if cr(p[a], p[b], p[c]) <= 1e-9:
                continue
            if any(cr(p[a], p[b], p[q]) >= 0 and cr(p[b], p[c], p[q]) >= 0 and cr(p[c], p[a], p[q]) >= 0 for q in idx if q not in (a, b, c)):
                continue
            out.append((a, b, c))
            idx.pop(k)
            break
        else:
            idx.pop(0)
    out.append(tuple(idx[:3]))
    return out


# ---------------------------------------------------------------- borrowed models

_kay = {}


def kaykit(path):
    """Reads a KayKit model (CC0) as triangles with plain colours, taken from its colour image."""
    if path in _kay:
        return _kay[path]
    import io
    from PIL import Image
    raw = open(path, "rb").read()
    folder = os.path.dirname(path)
    if raw[:4] == b"glTF":
        n = struct.unpack("<I", raw[12:16])[0]
        doc = json.loads(raw[20:20 + n])
        bins = [raw[20 + n + 8:]]
    else:
        doc = json.loads(raw)
        bins = [open(os.path.join(folder, b["uri"]), "rb").read() for b in doc["buffers"]]

    def view(i):
        v = doc["bufferViews"][i]
        return bins[v.get("buffer", 0)][v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]

    def acc(i):
        a = doc["accessors"][i]
        ty = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(view(a["bufferView"]), ty, a["count"] * k, a.get("byteOffset", 0)).reshape(-1, k)
    im = doc["images"][0]
    img = Image.open(io.BytesIO(view(im["bufferView"])) if "bufferView" in im else os.path.join(folder, im["uri"])).convert("RGB")
    px = np.asarray(img) / 255.0
    out = []

    def node(i, m):
        nd = doc["nodes"][i]
        T = np.eye(4)
        if "rotation" in nd:
            x, y, z, w = nd["rotation"]
            T[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        if "scale" in nd:
            T[:3, :3] = T[:3, :3] * np.array(nd["scale"])
        if "translation" in nd:
            T[:3, 3] = nd["translation"]
        m = m @ T
        if "mesh" in nd:
            for pr in doc["meshes"][nd["mesh"]]["primitives"]:
                P = acc(pr["attributes"]["POSITION"]) @ m[:3, :3].T + m[:3, 3]
                N = acc(pr["attributes"]["NORMAL"]) @ np.linalg.inv(m[:3, :3])
                U = acc(pr["attributes"]["TEXCOORD_0"])
                I = acc(pr["indices"]).reshape(-1, 3)
                c = px[np.clip((U[:, 1] % 1 * px.shape[0]).astype(int), 0, px.shape[0] - 1), np.clip((U[:, 0] % 1 * px.shape[1]).astype(int), 0, px.shape[1] - 1)]
                for t in I:
                    out.append((P[t], N[t], c[t]))
        for ch in nd.get("children", []):
            node(ch, m)
    for r in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        node(r, np.eye(4))
    _kay[path] = out
    return out


def borrow(piece, path, tint=None, tex="paint", to=0.55, size=None):
    """Puts a KayKit model in a piece, its colours pulled towards Tollhaven's. tint is a list of
    our colours: each of its colours goes to the nearest of them in brightness and warmth."""
    tr = kaykit(path)
    P = np.array([t[0] for t in tr])
    lo, hi = P.min((0, 1)), P.max((0, 1))
    k = size / (hi[1] - lo[1]) if size else 1.0
    ours = [np.array(lin(c)) for c in tint] if tint else None
    for p, n, c in tr:
        cl = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).mean(0)
        if ours:
            best = min(ours, key=lambda o: abs(np.log((o.mean() + 0.02) / (cl.mean() * 0.6 + 0.02))) * 0.8 + abs((o[0] - o[2]) / (o.mean() + 0.02) - (cl[0] - cl[2]) / (cl.mean() + 0.02)))
            cl = cl * 0.6 * (1 - to) + best * to
        q = (p - np.array([0, lo[1], 0])) * k
        piece.face(q, np.array(cl), tex, n=n)
    return piece


# ---------------------------------------------------------------- writing

def save(pieces, path):
    """Writes pieces as one .glb: a node for each, with one surface called town and, if it has
    any holes in it, another called cut."""
    blob = bytearray()
    views, accs, meshes, nodes = [], [], [], []

    def put(a, kind, target, mm=False):
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": a.nbytes, "target": target})
        blob.extend(a.tobytes())
        ac = {"bufferView": len(views) - 1, "componentType": {"float32": 5126, "uint8": 5121, "uint32": 5125, "uint16": 5123}[str(a.dtype)],
              "count": len(a), "type": kind}
        if str(a.dtype) == "uint8":
            ac["normalized"] = True
        if mm:
            ac["min"], ac["max"] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(ac)
        return len(accs) - 1

    for pc in pieces:
        prims = []
        for mi, surf in enumerate(("town", "cut")):
            tr = [t for t in pc.t if t[6] == surf]
            if not tr:
                continue
            P = np.array([t[0] for t in tr]).reshape(-1, 3)
            N = np.array([t[1] for t in tr]).reshape(-1, 3)
            U = np.array([t[2] for t in tr]).reshape(-1, 2)
            C = np.array([t[3] for t in tr]).reshape(-1, 4)
            L = np.repeat(np.array([[t[4], t[5]] for t in tr], float), 3, 0)
            C = np.clip(np.concatenate([np.sqrt(np.clip(C[:, :3], 0, 1)), C[:, 3:]], 1), 0, 1)  # square root keeps the darks
            row = np.concatenate([P.round(4), N.round(2), U.round(4), C.round(3), L], 1)
            _, first, inv = np.unique(row, axis=0, return_index=True, return_inverse=True)
            inv = inv.reshape(-1)
            idx = inv.astype(np.uint32)
            g = lambda a: a[first]
            at = {"POSITION": put(g(P).astype(np.float32), "VEC3", 34962, True), "NORMAL": put(g(N).astype(np.float32), "VEC3", 34962),
                  "TEXCOORD_0": put(g(U).astype(np.float32), "VEC2", 34962), "TEXCOORD_1": put(g(L).astype(np.float32), "VEC2", 34962),
                  "COLOR_0": put((g(C) * 255).round().astype(np.uint8), "VEC4", 34962)}
            prims.append({"attributes": at, "indices": put(idx, "SCALAR", 34963), "material": mi})
        meshes.append({"name": pc.name, "primitives": prims})
        nodes.append({"name": pc.name, "mesh": len(meshes) - 1})
    while len(blob) % 4:
        blob.append(0)
    doc = {"asset": {"version": "2.0", "generator": "Fourfold tools/art/town"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
           "nodes": nodes, "meshes": meshes, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(blob)}],
           "materials": [{"name": "town"}, {"name": "cut", "alphaMode": "MASK", "doubleSided": True}]}
    js = json.dumps(doc, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as f:
        f.write(b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack("<I", len(js)) + b"JSON" + js + struct.pack("<I", len(blob)) + b"BIN\0" + bytes(blob))
