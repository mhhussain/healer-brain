# body.py: the parts most figures share, as steps on a sdf.Clay: heads with faces, torsos, arms with
# hands that hold, legs, boots, robes, and the clutter of the sea (barnacles, rope, weed, floats).
import math

import numpy as np

from sdf import (V, box, cap, ell, euler, fn, half, lathe, noise, plate, rot, slab, smoothstep, torus, tube)  # noqa: F401


def skirt(J, top, bot, share=0.75, wide=0.23):
    """Bone pull for cloth that hangs from the hips over the legs, from z=top down to z=bot. Between the
    legs it goes over from one to the other across `wide` to each side, or a stride would tear at it."""
    def w(p):
        t = np.clip((top - p[:, 2]) / (top - bot), 0, 1) ** 1.2 * share
        s = smoothstep(-wide, wide, p[:, 0])
        return {"hips": 1 - t, "upperleg.l": t * s, "upperleg.r": t * (1 - s)}
    return w


def spine_pull(J, low="hips", soft=0.10):
    """Bone pull for a coat or torso: hips, spine and chest, one melting into the next."""
    a, b = J["spine"][2], J["chest"][2]

    def w(p):
        u = smoothstep(a - soft, a + soft, p[:, 2])
        v = smoothstep(b - soft, b + soft, p[:, 2])
        return {low: 1 - u, "spine": u - v, "chest": v}
    return w


def coat_pull(J, top, bot, share=0.75, soft=0.10):
    """A long coat in one piece: spine_pull above the waist and skirt below it."""
    up, down = spine_pull(J, soft=soft), skirt(J, top, bot, share)

    def w(p):
        a, b = up(p), down(p)  # what the hips would move, the skirt shares out among hips and legs
        out = {k: a["hips"] * v for k, v in b.items()}
        out["spine"], out["chest"] = a["spine"], a["chest"]
        return out
    return w


# ------------------------------------------------------------------ heads

def head(c, o, s=1.0, skin="skin", dark="skin_dk", eye="eye", jaw=1.0, nose=1.0, brow=1.0, cheek=1.0,
         mouth="mouth", eye_size=1.0, ears=True, gaunt=0.0, lids=None, brow_mat=None, eye_z=0.0, white=None, tilt=0.0, lift=0.0, smile=0.0):
    """A big-featured storybook head centred on o, facing -Y. s sizes it (1 is about 0.44 tall).
    eye glows or not by its material; white puts a pale ball behind a dark pupil."""
    x0, y0, z0 = o

    def E(x, y, z, *r):
        return ell(x0 + x * s, y0 + y * s, z0 + z * s, *[q * s for q in r])

    def C(a, b, ra, rb=None):
        q = [(x0 + p[0] * s, y0 + p[1] * s, z0 + p[2] * s) for p in (a, b)]
        return cap(q[0], q[1], ra * s, (rb if rb is not None else ra) * s)

    c.add(E(0, 0.01, 0.02, 0.205, 0.215, 0.21), skin, "head")
    c.add(E(0, -0.055, -0.125, 0.135 * jaw, 0.145, 0.105), skin, "head", k=0.10 * s)
    c.add(E(0, -0.165, -0.175, 0.055 * jaw, 0.045, 0.04), skin, "head", k=0.05 * s)
    c.add(E(0.098, -0.135, -0.062, 0.062 * cheek, 0.055, 0.05).sym(), skin, "head", k=0.05 * s)
    if gaunt:
        c.sub(E(0.135, -0.13, -0.135, 0.05, 0.07, 0.055).sym(), None, k=0.06 * s)
    ez = 0.012 + eye_z
    c.sub(E(0.080, -0.222, ez, 0.052 * eye_size, 0.055, 0.040 * eye_size).sym(), dark, k=0.03 * s)
    c.add(C((0.026, -0.205, 0.062 + eye_z), (0.135, -0.158, 0.066 + eye_z + 0.02 * tilt), 0.026 * brow, 0.022 * brow).sym(), skin, "head", k=0.035 * s)
    if white:
        c.add(E(0.080, -0.170, ez, 0.043 * eye_size, 0.036, 0.040 * eye_size).sym(), white, "head")
        c.paint(E(0.074, -0.208, ez - 0.002, 0.022 * eye_size, 0.03, 0.027 * eye_size).sym(), eye)
    else:
        c.add(E(0.080, -0.172, ez, 0.041 * eye_size, 0.036, 0.036 * eye_size).sym(), eye, "head")
    if lids:
        c.add(E(0.080, -0.168, ez + 0.012, 0.050 * eye_size, 0.044, 0.042 * eye_size).sym().within(
            half((0, 0, z0 + (ez + 0.010) * s), (0.0, -0.25, -1))), lids, "head")
    if brow_mat:
        c.add(C((0.034, -0.228, 0.070 + eye_z + lift), (0.135, -0.176, 0.080 + eye_z + lift + 0.02 * tilt), 0.016 * brow, 0.011 * brow).sym(), brow_mat, "head", k=0.008)
    c.add(C((0, -0.205, 0.035), (0, -0.245 - 0.025 * (nose - 1), -0.050), 0.020 * nose, 0.040 * nose), skin, "head", k=0.03 * s)
    c.add(E(0.030 * nose, -0.222, -0.058, 0.022 * nose, 0.024, 0.020 * nose).sym(), skin, "head", k=0.018 * s)
    if mouth:
        c.sub(tube([(x0 - 0.062 * s * jaw, y0 - 0.165 * s, z0 - (0.122 - 0.022 * smile) * s), (x0, y0 - 0.215 * s, z0 - 0.114 * s),
                    (x0 + 0.062 * s * jaw, y0 - 0.165 * s, z0 - (0.122 - 0.022 * smile) * s)], 0.011 * s), mouth, k=0.012 * s)
    if ears:
        c.add(E(0.205, 0.015, -0.02, 0.026, 0.045, 0.062).sym(), skin, "head", k=0.02 * s)
        c.sub(E(0.232, 0.002, -0.015, 0.016, 0.022, 0.034).sym(), dark, k=0.012 * s)


def neck(c, J, r=0.085, mat="skin", y=0.0):
    h, t = J["head"], J["chest"]
    c.add(cap((0, y + 0.01, (h[2] + t[2]) / 2), (0, y, h[2] + 0.10), r * 1.25, r), mat, "head", k=0.06, wk=0.10)


# ------------------------------------------------------------------ arms and hands

def arms(c, J, mat="skin", r=(0.085, 0.066, 0.060), side="*", k=0.05, elbow=None):
    """Upper arm and forearm. r is the thickness at the shoulder, the elbow and the wrist."""
    a, b, w = J["upperarm.l"], J["lowerarm.l"], J["wrist.l"]
    s1 = cap(a, b, r[0], r[1])
    s2 = cap(b, w, r[1], r[2])
    for shp, bone in ((s1, "upperarm."), (s2, "lowerarm.")):
        shp = shp.sym() if side == "*" else shp if side == "l" else shp.flip()
        c.add(shp, mat, bone + side, k=k, wk=0.09)
    if elbow:
        e = ell(b[0], b[1] + 0.02, b[2], elbow)
        c.add(e.sym() if side == "*" else e if side == "l" else e.flip(), mat, "lowerarm." + side, k=0.05, wk=0.08)


def hand(c, J, mat="skin", s=1.0, side="*", open_=0.0, claw=None, dark=None):
    """A big mitten of a hand: palm, four fingers round the handle that runs front to back
    through the grip, and a thumb. open_ (0 to 1) uncurls the fingers. claw: material of nails."""
    h = J["hand.l"]
    gx, gz = J["handslot.l"][0], J["handslot.l"][2]

    def put(shape, m, k=0.0, wk=0.05):
        shape = shape.sym() if side == "*" else shape if side == "l" else shape.flip()
        c.add(shape, m, "hand." + side, k=k, wk=wk)

    put(cap((h[0] - 0.05, 0, h[2]), (h[0] + 0.03, 0, h[2] - 0.006), 0.052 * s, 0.062 * s), mat, k=0.03, wk=0.08)
    put(ell(h[0] + 0.055 * s, 0, h[2] - 0.002, 0.070 * s, 0.092 * s, 0.050 * s), mat, k=0.03)
    for i, (y, l) in enumerate(((-0.069, 0.92), (-0.023, 1.0), (0.023, 0.97), (0.069, 0.84))):
        y *= s
        bx, bz = h[0] + 0.105 * s, h[2] + 0.006
        if open_ > 0:
            f = 1 - open_ * 0.75
            pts = [(bx, y, bz), (bx + 0.055 * s * l, y * 1.12, bz - 0.022 * s * (1 + f)), (bx + 0.085 * s * l, y * 1.2, bz - 0.075 * s * l),
                   (bx + (0.085 - 0.05 * f) * s * l, y * 1.22, bz - 0.125 * s * l)]
        else:
            pts = [(bx, y, bz), (gx + 0.062 * s * l, y, gz + 0.020), (gx + 0.050 * s * l, y, gz - 0.040 * s), (gx - 0.008, y, gz - 0.055 * s)]
        put(tube(pts, [0.029 * s, 0.028 * s, 0.026 * s, 0.022 * s], smooth=3), mat, k=0.010)
        if claw and open_ > 0:
            q = pts[-1]
            put(cap(q, (q[0] - 0.02 * s, q[1], q[2] - 0.055 * s), 0.016 * s, 0.003), claw)
    put(tube([(h[0] + 0.01 * s, -0.065 * s, h[2] - 0.01), (h[0] + 0.045 * s, -0.108 * s, h[2] - 0.045 * s),
              (gx - 0.012 + 0.03 * open_, -0.098 * s, gz - 0.030 * s - 0.03 * open_)], [0.034 * s, 0.031 * s, 0.024 * s], smooth=3), mat, k=0.018)


def sleeve(c, J, mat, r=(0.105, 0.10, 0.12), to=1.0, side="*", folds=0.006, k=0.03, inside=None, trim=None, seed=0):
    """A sleeve from the shoulder; `to` says how far down the forearm (1 is the wrist)."""
    a, b, w = J["upperarm.l"], J["lowerarm.l"], J["wrist.l"]
    end = b + (w - b) * to

    def wr(p):
        return noise(p * np.array([1.0, 0.5, 0.5], np.float32), 26, 5 + seed, 1) * 0.6 + np.sin(p[:, 0] * 75 + 3 * noise(p, 7, 9 + seed)) * 0.5

    s1 = cap(a, b, r[0], r[1]).bump(wr, folds)
    s2 = cap(b, end, r[1], r[2]).bump(wr, folds).within(half((end[0], 0, 0), (1, 0, 0)))
    put = (lambda s: s.sym()) if side == "*" else (lambda s: s) if side == "l" else (lambda s: s.flip())
    c.add(put(s1), mat, "upperarm." + side, k=k, wk=0.09)
    c.add(put(s2), mat, "lowerarm." + side, k=0.04, wk=0.09)
    if inside:
        c.sub(put(cap((end[0] - 0.05, end[1], end[2]), (end[0] + 0.1, end[1], end[2]), r[2] * 0.74, r[2] * 0.86)), inside)
    if trim:
        c.wrap(put(box(end[0] - 0.012, 0, end[2], 0.034, 0.5, 0.5)), 0.010, trim, r=0.008)


# ------------------------------------------------------------------ legs and feet

def legs(c, J, mat="cloth", r=(0.125, 0.095, 0.085), k=0.05, folds=0.0):
    a, b, f = J["upperleg.l"], J["lowerleg.l"], J["foot.l"]
    s1 = cap((a[0], a[1], a[2] - 0.02), b, r[0], r[1])
    s2 = cap(b, (f[0], f[1], f[2] - 0.02), r[1], r[2])
    if folds:
        w = lambda p: np.sin(p[:, 2] * 80 + 4 * noise(p, 8, 3))  # noqa: E731
        s1, s2 = s1.bump(w, folds), s2.bump(w, folds)
    c.add(s1.sym(), mat, "upperleg.*", k=k, wk=0.10)
    c.add(s2.sym(), mat, "lowerleg.*", k=0.03, wk=0.08)


def boots(c, J, mat="boot", dark="boot_dk", s=1.0, top=0.24, cuff=None, toe=None):
    """Heavy sea boots with a sole and a heel."""
    f, t = J["foot.l"], J["toes.l"]
    x = f[0]
    c.add(cap((x, f[1], top), (x, f[1], 0.09), 0.098 * s, 0.088 * s).within(half((0, 0, top), (0, 0, 1))), mat, "lowerleg.*", k=0.0)
    c.steps[-1] = (c.steps[-1][0], c.steps[-1][1].sym(), *c.steps[-1][2:])
    c.add(ell(x, t[1] + 0.035, 0.070, 0.094 * s, 0.150 * s, 0.078 * s).cut(half((0, 0, 0.012), (0, 0, 1))).sym(), mat, "foot.*", k=0.05, wk=0.05)
    c.add(ell(x, t[1] - 0.055 * s, 0.058, 0.090 * s, 0.092 * s, 0.066 * s).cut(half((0, 0, 0.012), (0, 0, 1))).sym(), toe or mat, "toes.*", k=0.02, wk=0.05)
    sole = box(x, t[1] - 0.012 * s, 0.014, 0.205 * s, 0.335 * s, 0.028, 0.012).within(ell(x, t[1] - 0.012 * s, 0.014, 0.106 * s, 0.178 * s, 0.2))
    c.add(sole.sym(), dark, "foot.*")
    c.add(box(x, f[1] + 0.045 * s, 0.022, 0.150 * s, 0.10 * s, 0.045, 0.012).sym(), dark, "foot.*", k=0.01)
    if cuff:
        c.add(torus(x, f[1], top - 0.012, 0.092 * s, 0.026 * s, tall=1.3).sym(), cuff, "lowerleg.*", k=0.012)


def bare_feet(c, J, mat="skin", s=1.0, claw=None):
    f, t = J["foot.l"], J["toes.l"]
    x = f[0]
    c.add(cap((x, f[1] + 0.01, 0.075), (x, t[1] - 0.05, 0.045), 0.070 * s, 0.062 * s).sym(), mat, "foot.*", k=0.05)
    for dx, l in ((-0.055, 1.0), (0.0, 1.05), (0.055, 0.9)):
        q = (x + dx * s * 1.1, t[1] - 0.115 * s * l, 0.032)
        c.add(cap((x + dx * s * 0.8, t[1] - 0.03, 0.045), q, 0.034 * s, 0.031 * s).sym(), mat, "toes.*", k=0.018)
        if claw:
            c.add(cap(q, (q[0], q[1] - 0.045 * s, 0.018), 0.018 * s, 0.004).sym(), claw, "toes.*")


# ------------------------------------------------------------------ clutter of the sea

def on_surface(c, start, way=None):
    """The nearest point of the sculpture to a guess, and the way out of it there."""
    p = np.array([start], np.float32)
    for _ in range(12):
        p = p - c.grad(p, 0.004) * np.clip(c.ev(p), -0.05, 0.05)[:, None]
    n = c.grad(p, 0.006)[0]
    return p[0], n


def aim(n):
    """A turn that takes Z to n."""
    n = np.array(n, np.float32) / np.linalg.norm(n)
    a = np.cross([0, 0, 1], n)
    s, co = np.linalg.norm(a), n[2]
    if s < 1e-5:
        return np.eye(3, dtype=np.float32) if co > 0 else np.diag([1, -1, -1]).astype(np.float32)
    a = a / s
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return (np.eye(3) + K * s + K @ K * (1 - co)).astype(np.float32)


def stuck(shape, p, n, s=1.0):
    from sdf import Placed
    return Placed(shape, aim(n), np.array(p, np.float32), s)


def barnacles(c, spots, bone, mat="barnacle", hole="barnacle_dk", size=0.03, seed=0):
    """Little ringed cones in clusters, seated on whatever is there. spots: rough places."""
    rng = np.random.default_rng(seed)
    todo = []
    for sp in spots:
        for j in range(int(rng.integers(2, 5))):
            g = np.array(sp) + rng.normal(0, size * 1.1, 3) * (j > 0)
            p, n = on_surface(c, g)
            todo.append((p, n, size * rng.uniform(0.6, 1.15) * (1.0 if j == 0 else 0.75)))
    for p, n, r in todo:
        co = lathe([(-0.4, 1.05), (0.0, 1.0), (0.55, 0.72), (0.9, 0.52)], folds=(7, 0.07), even=True, smooth=False, r=0.1)
        c.add(stuck(co, p, n, r), mat, bone)
        c.sub(stuck(ell(0, 0, 0.95, 0.34, 0.34, 0.45), p, n, r), hole)


def rope_ring(c, x, y, z, R, r, mat="rope", bone="hips", sx=1.0, sy=1.0, turns=1, rx=0, ry=0, twist=26):
    """A laid rope round something, its strands showing."""
    for i in range(turns):
        t = torus(0, 0, 0, R, r, sx, sy)
        def strands(p, n=twist, R=R):  # noqa: E306
            a = np.arctan2(p[:, 1], p[:, 0])
            b = np.arctan2(p[:, 2], np.hypot(p[:, 0] / sx, p[:, 1] / sy) - R)
            return np.abs(np.sin((a * n + b * 1.0) / 2 * 1.0)) * 2 - 1
        c.add(t.bump(strands, r * 0.16).at(x, y, z + (i - (turns - 1) / 2) * r * 1.75, rx=rx, ry=ry), mat, bone, k=0.0)


def weed(c, pts, bone, mat="weed", w=0.03, t=0.35, seed=0):
    """A flat, wavy ribbon of kelp through the points."""
    n = len(pts)
    r = [w * (0.8 + 0.4 * math.sin(i * 2.1 + seed)) * (1.0 if i < n - 1 else 0.3) for i in range(n)]
    c.add(tube(pts, r, smooth=4), mat, bone, k=0.006)


def net_lines(p, size, line=0.16, about=(0, 0), wrapr=0.3):
    """How much a point lies on the cords of a net wrapped round Z: 1 on a cord, 0 between."""
    u = np.arctan2(p[:, 1] - about[1], p[:, 0] - about[0]) * wrapr
    v = p[:, 2]
    a, b = np.abs(np.sin((u + v) / size * math.pi)), np.abs(np.sin((u - v) / size * math.pi))
    return 1 - smoothstep(line * 0.7, line * 1.4, np.minimum(a, b))


def brim_disc(R, t, wave=0.0, n=3, phase=1.0):
    """A hat's brim: a flat round about Z, t thick each way, its edge waving up and down."""
    def d(p):
        r = np.hypot(p[:, 0], p[:, 1])
        up = wave * np.sin(np.arctan2(p[:, 1], p[:, 0]) * n + phase) * (r / R) ** 2
        q = np.stack([np.abs(p[:, 2] - up) - t + 0.008, r - R + 0.008], 1)
        return (np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - 0.008).astype(np.float32)
    return fn(d, (-R, -R, -t - wave), (R, R, t + wave))
