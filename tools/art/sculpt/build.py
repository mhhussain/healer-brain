# build.py: turns a sculpted figure (a function in cast_*.py) into a .glb the game can use: facing +Z,
# on the floor, in metres, one painted texture, bound to the free KayKit skeleton (CC0) and playing
# KayKit's clips under the game's names. Needs: pip install bpy==5.2.5 numpy scipy scikit-image xatlas pillow
#   python build.py KITS_FOLDER OUT_FOLDER NAME [NAME ...]
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Euler, Matrix, Quaternion, Vector  # noqa: E402

import paint  # noqa: E402
import sdf  # noqa: E402

BASE = "kaykit-skeletons/addons/kaykit_character_pack_skeletons/Characters/gltf/Skeleton_Warrior.glb"
FPS = 30
# the bones that move the body; the pack's control bones are dropped
BONES = ["root", "hips", "spine", "chest", "head"] + [b + s for s in (".l", ".r") for b in (
    "upperarm", "lowerarm", "wrist", "hand", "handslot", "upperleg", "lowerleg", "foot", "toes")]
CLIPS = {"idle": "Idle", "run": "Running_A", "attack": "1H_Melee_Attack_Chop", "cast": "Spellcasting", "hit": "Hit_A", "fall": "Death_A"}
LOOPS = ("idle", "run", "cast")
# How many of the triangles a cast_*.py asks for are kept. The game is downloaded, and its figures are
# seen a hand high at most; faces keep more.
THIN = 0.72

# How a held thing sits in the hand: its own Z runs up its shaft and out of the top of the fist, and
# its own -Y is the way the knuckles point.
RIGHT = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0.033), (0, 1, 0, 0), (0, 0, 0, 1)))
LEFT = Matrix(((1, 0, 0, 0), (0, 0, 1, 0.017), (0, -1, 0, 0), (0, 0, 0, 1)))
SHIELD = Matrix(((1, 0, 0, 0), (0, 0, 1, 0.017), (0, -1, 0, 0.156), (0, 0, 0, 1)))
STAFF = Matrix.Rotation(math.radians(90), 4, "Z") @ RIGHT



def _wave(t, every, late=0.0):
    return math.sin(2 * math.pi * (t / every - late))


# A blow drawn back is never still: he leans back into it, shifts from side to side, and shakes more
# the longer he holds it.
STRAIN = {
    "spine": lambda t, k: (-3 * k + 4.0 * _wave(t, 1.5), 5.0 * _wave(t, 3.0), 0),
    "chest": lambda t, k: (-4 - 5 * k + 4.0 * _wave(t, 1.5, 0.12) + 1.3 * k * _wave(t, 0.21), 0, 8.0 * _wave(t, 3.0, 0.15)),
    "head": lambda t, k: (4 - 2.0 * _wave(t, 1.5, 0.3), 0, -8.0 * _wave(t, 3.0, 0.25)),
    "upperarm.r": lambda t, k: (7.0 * _wave(t, 1.5, 0.25) + 1.5 * k * _wave(t, 0.19), 0, 0),
    "upperarm.l": lambda t, k: (8.0 * _wave(t, 1.5, 0.35), 0, 0),
}


class Spec:
    """Everything a figure is. The functions in cast_*.py fill one in."""

    def __init__(self, name, height, crown):
        self.name = name
        self.height = height    # metres from the floor to `crown` in the finished figure
        self.crown = crown      # where the top of the head is, in rest-pose units
        self.pieces = []
        self.mats = {}
        self.clips = {}         # game's clip name -> the pack's
        self.rates = {}         # game's clip name -> played this much faster
        self.lean = {}          # bone -> (rx, ry, rz) added to every clip; or per clip {clip: {...}}
        self.lean_in = {}
        self.strain = STRAIN    # how a held blow moves while it is held: bone -> fn(seconds, 0 to 1) -> degrees
        self.sway = {}          # the same, laid over other clips: clip -> {bone: function}
        self.turn_in = {}       # clip -> degrees the right hand turns what it holds, out of the staff grip
        self.own = {}           # clips made by hand: name -> (frames, {bone: function})
        self.extra = []         # hanging things: dict(name, parent, head, tail, stiff, damp, weight)
        self.tex = 512
        self.glow_reach = 0.038
        self.seed = 0


class Rig:
    """The skeleton, with its proportions changed to suit the figure."""

    def __init__(self, kits):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = FPS
        bpy.ops.import_scene.gltf(filepath=os.path.join(kits, BASE))
        self.ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        for o in list(bpy.data.objects):
            if o is not self.ob:
                bpy.data.objects.remove(o)
        self.actions = {t.name: t.strips[0].action for t in self.ob.animation_data.nla_tracks if t.strips}
        self.ob.animation_data.action = None
        for t in list(self.ob.animation_data.nla_tracks):
            self.ob.animation_data.nla_tracks.remove(t)
        self.read()

    def read(self):
        self.J = {b.name: sdf.V(*b.head_local) for b in self.ob.data.bones}

    def reshape(self, moves):
        """moves: bone -> (sx, sy, sz) scaling its distance from its parent's joint, or a dict
        {"by": (x, y, z)} moving it. Everything hanging from it goes along. '.*' does both sides."""
        full = {}
        for b, m in moves.items():
            for s in ((".l", ".r") if b.endswith(".*") else ("",)):
                n = b[:-2] + s if s else b
                if isinstance(m, dict):
                    v = list(m["by"])
                    if s == ".r":
                        v[0] = -v[0]
                    full[n] = ("by", v)
                else:
                    full[n] = ("scale", m)
        old = {b.name: Vector(b.head_local) for b in self.ob.data.bones}
        par = {b.name: b.parent.name if b.parent else None for b in self.ob.data.bones}
        new = {}

        def place(n):
            if n in new:
                return new[n]
            if par[n] is None:
                new[n] = old[n].copy()
                return new[n]
            base = place(par[n])
            off = old[n] - old[par[n]]
            kind = full.get(n)
            if kind and kind[0] == "scale":
                off = Vector(off[i] * kind[1][i] for i in range(3))
            elif kind:
                off = off + Vector(kind[1])
            new[n] = base + off
            return new[n]

        for n in old:
            place(n)
        bpy.context.view_layer.objects.active = self.ob
        bpy.ops.object.mode_set(mode="EDIT")
        for eb in self.ob.data.edit_bones:
            eb.use_connect = False
        for eb in self.ob.data.edit_bones:
            d = new[eb.name] - eb.head
            eb.head, eb.tail = eb.head + d, eb.tail + d
        bpy.ops.object.mode_set(mode="OBJECT")
        self.read()

    def finish(self, extra):
        """Drops the control bones and adds the hanging ones."""
        # clips are sampled before this, while the control bones are there
        bpy.context.view_layer.objects.active = self.ob
        bpy.ops.object.mode_set(mode="EDIT")
        eb = self.ob.data.edit_bones
        for b in list(eb):
            if b.name not in BONES:
                eb.remove(b)
        for e in extra:
            b = eb.new(e["name"])
            b.head, b.tail = Vector(e["head"]), Vector(e["tail"])
            b.parent = eb[e["parent"]]
        bpy.ops.object.mode_set(mode="OBJECT")
        self.read()


# ------------------------------------------------------------------ clips

def sample(rig, action, rate=1.0):
    """The clip as {bone: [matrix_basis per frame]} at 30 frames a second."""
    ob = rig.ob
    ob.animation_data.action = action
    if action.slots:
        ob.animation_data.action_slot = action.slots[0]
    f0, f1 = action.frame_range
    n = max(int(round((f1 - f0) / rate)), 1)
    out = {b: [] for b in BONES}
    for i in range(n + 1):
        f = f0 + (f1 - f0) * i / n
        bpy.context.scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        for b in BONES:
            out[b].append(ob.pose.bones[b].matrix_basis.copy())
    return out


def clips_of(rig, spec):
    """Every clip the game wants, with the figure's own bearing and its hanging parts swinging."""
    rest = {b: rig.ob.data.bones[b].matrix_local.copy() for b in BONES}
    par = {b: rig.ob.data.bones[b].parent.name if rig.ob.data.bones[b].parent else None for b in BONES}
    done = {}
    for ours, theirs in {**CLIPS, **spec.clips}.items():
        held = None
        if isinstance(theirs, tuple):  # a blow drawn back and held: (clip, how far through it, seconds)
            theirs, *held = theirs
        if theirs not in rig.actions:
            sys.exit("%s: the pack has no clip named %s" % (spec.name, theirs))
        s = sample(rig, rig.actions[theirs], spec.rates.get(ours, 1.0))
        if held:
            top = int(held[0] * (len(s["root"]) - 1))
            n = int(held[1] * FPS)
            for b in s:
                s[b] = [s[b][min(i, top)] for i in range(n + 1)]
            _strain(s, rest, n, top, spec.strain)
        if ours in spec.turn_in:  # a pole carried upright is swung round to strike with its head
            n = len(s["root"]) - 1
            for i in range(n + 1):
                u = max(0.0, min(i / 5, (n - i) / 9, 1.0))
                s["handslot.r"][i] = s["handslot.r"][i] @ Matrix.Rotation(math.radians(spec.turn_in[ours] * u * u * (3 - 2 * u)), 4, "Z")
        if ours in spec.sway:
            n = len(s["root"]) - 1
            _strain(s, rest, n, 0, spec.sway[ours], loop=True)
        lean = dict(spec.lean)
        lean.update(spec.lean_in.get(ours, {}))
        if ours in spec.own:  # a clip made by hand: {bone: fn(t from 0 to 1) -> 4x4 matrix}
            n = spec.own[ours][0]
            s = {b: [Matrix.Identity(4) for _ in range(n + 1)] for b in BONES}
            for b, f in spec.own[ours][1].items():
                s[b] = [f(i / n) for i in range(n + 1)]
            done[ours] = s
            continue
        for b, deg in _sides(lean).items():
            R = rest[b].to_3x3()
            D = Euler([math.radians(a) for a in deg]).to_matrix()
            D = (R.inverted() @ D @ R).to_4x4()
            s[b] = [D @ m for m in s[b]]
        for e in spec.extra:
            s[e["name"]] = swing(e, s, rest, par, loop=ours in LOOPS)
        done[ours] = s
    rig.ob.animation_data.action = None
    return done


def _strain(s, rest, n, top, how, loop=False):
    """Lays a figure's own small movements over a clip, coming in as the wind-up ends."""
    for b, f in how.items():
        R = rest[b].to_3x3()
        for i in range(n + 1):
            k = 1.0 if loop else min(max((i - top) / 10, 0), 1)
            D = Euler([math.radians(a * k) for a in f(i / FPS, i / n)]).to_matrix()
            s[b][i] = (R.inverted() @ D @ R).to_4x4() @ s[b][i]


def _sides(lean):
    out = {}
    for b, deg in lean.items():
        if b.endswith(".*"):
            out[b[:-1] + "l"] = deg
            out[b[:-1] + "r"] = (deg[0], -deg[1], -deg[2])
        else:
            out[b] = deg
    return out


def world(b, i, s, rest, par):
    if par[b] is None:
        return rest[b] @ s[b][i]
    return world(par[b], i, s, rest, par) @ (rest[par[b]].inverted() @ rest[b]) @ s[b][i]


def swing(e, s, rest, par, loop):
    """A hanging part, moved by a small weight on a spring as its parent moves."""
    head, tail = Vector(e["head"]), Vector(e["tail"])
    prest = rest[e["parent"]]
    n = len(s["root"])
    W = [world(e["parent"], i, s, rest, par) @ prest.inverted() for i in range(n)]
    length = (tail - head).length
    stiff, damp, weight = e.get("stiff", 60.0), e.get("damp", 6.0), e.get("weight", 6.0)
    b = bpy.data.armatures.new("tmp")  # only to get the new bone's own axes, as the rig will have them
    o = bpy.data.objects.new("tmp", b)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    eb = b.edit_bones.new("x")
    eb.head, eb.tail = head, tail
    bpy.ops.object.mode_set(mode="OBJECT")
    own = b.bones["x"].matrix_local.to_3x3()
    bpy.data.objects.remove(o)
    pos, vel = W[0] @ tail, Vector()
    out = []
    passes = 4 if loop else 2
    frames = [i for _ in range(passes - 1) for i in (range(n) if loop else [0] * n)] + list(range(n))
    sub, dt = 4, 1.0 / FPS / 4
    prev = W[frames[0]]
    for t, i in enumerate(frames):
        for k in range(sub):
            M = prev.lerp(W[i], (k + 1) / sub)
            at, home = M @ head, M @ tail
            acc = (home - pos) * stiff - vel * damp + Vector((0, 0, -9.8 * weight * 0.1))
            vel += acc * dt
            pos += vel * dt
            way = (pos - at)
            pos = at + way.normalized() * length
        prev = W[i]
        if t >= len(frames) - n:
            now = (W[i].to_3x3().inverted() @ (pos - W[i] @ head)).normalized()
            q = (tail - head).normalized().rotation_difference(now)
            lim = math.radians(e.get("limit", 55))
            if q.angle > lim:
                q = Quaternion(q.axis, lim)
            R = own.inverted() @ q.to_matrix() @ own
            out.append(R.to_4x4())
    if loop:  # close the loop
        a, z = out[0].to_quaternion(), out[-1].to_quaternion()
        for j in range(min(5, n)):
            w = 1 - j / 5
            out[-1 - j] = out[-1 - j].to_quaternion().slerp(a, w * 0.999).to_matrix().to_4x4()
    return out


def write_clips(rig, clips):
    ob = rig.ob
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for ours, s in clips.items():
        name = ours + ("-loop" if ours in LOOPS else "")
        act = bpy.data.actions.new(name)
        ob.animation_data.action = act
        slot = act.slots.new("OBJECT", "Rig")
        ob.animation_data.action_slot = slot
        bag = act.layers.new("L").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
        for b, ms in s.items():
            pb = ob.pose.bones[b]
            pb.rotation_mode = "QUATERNION"
            qs, last = [], None
            for m in ms:
                q = m.to_quaternion()
                if last is not None and q.dot(last) < 0:
                    q.negate()
                qs.append(q)
                last = q
            sets = [("rotation_quaternion", 4, qs)]
            locs = [m.to_translation() for m in ms]
            if max(v.length for v in locs) > 1e-4:
                sets.append(("location", 3, locs))
            sizes = [m.to_scale() for m in ms]
            if max(max(abs(c - 1) for c in v) for v in sizes) > 1e-3:
                sets.append(("scale", 3, sizes))
            for path, k, vals in sets:
                for c in range(k):
                    fc = bag.fcurves.new('pose.bones["%s"].%s' % (b, path), index=c)
                    fc.keyframe_points.add(len(vals))
                    co = np.empty(len(vals) * 2)
                    co[0::2] = np.arange(len(vals))
                    co[1::2] = [v[c] for v in vals]
                    fc.keyframe_points.foreach_set("co", co)
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
                    fc.update()
        tr = ob.animation_data.nla_tracks.new()
        tr.name = name
        st = tr.strips.new(name, 0, act)
        if hasattr(st, "action_slot") and st.action_slot is None:
            st.action_slot = slot
        ob.animation_data.action = None


# ------------------------------------------------------------------ from clay to triangles

def thin_out(name, ver, fac, target):
    me = bpy.data.meshes.new(name)
    me.from_pydata(ver.tolist(), [], fac.tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    if len(fac) > target:
        # two passes: a gentle one to rid the surface of the sculpting grid, then the real one
        for ratio in ((max(target * 6 / len(fac), 0.02),) if len(fac) > target * 8 else ()) + (None,):
            m = ob.modifiers.new("D", "DECIMATE")
            m.ratio = ratio if ratio else target / len(ob.data.polygons)
            m.use_collapse_triangulate = True
            bpy.ops.object.modifier_apply(modifier="D")
    me = ob.data
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    f = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", f)
    bpy.data.objects.remove(ob)
    return v.reshape(-1, 3), f.reshape(-1, 3)


def corner_normals(piece, v, f):
    """A smooth normal for every corner of every triangle, from the sculpture itself, but kept
    apart where the surface has a real edge."""
    tri = v[f]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(fn, axis=1, keepdims=True)
    fn = fn / np.maximum(area, 1e-12)
    mid = tri.mean(1, keepdims=True)
    at = (tri * 0.8 + mid * 0.2).reshape(-1, 3)
    n = piece.grad(at.astype(np.float32), h=max(piece.voxel * 0.8, 0.003))
    if not np.isfinite(n).all() or not np.isfinite(v).all():
        print("WARNING", piece.name, "has points with no distance:", (~np.isfinite(n)).sum(), (~np.isfinite(v)).sum())
        n = np.nan_to_num(n)
    fnc = np.repeat(fn, 3, 0)
    bad = (n * fnc).sum(1) < 0.55
    n[bad] = fnc[bad]
    n = n * 0.75 + fnc * 0.25
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    # corners that nearly agree at a vertex share one normal, which also saves vertices
    idx = f.ravel()
    order = np.argsort(idx, kind="stable")
    out = n.copy()
    weight = np.repeat(area.ravel(), 3)
    start = np.searchsorted(idx[order], np.arange(len(v) + 1))
    for a, b in zip(start[:-1], start[1:]):
        left = list(order[a:b])
        while left:
            seed = max(left, key=lambda c: weight[c])
            grp = [c for c in left if c == seed or n[c] @ n[seed] > 0.68]
            m = (n[grp] * weight[grp, None]).sum(0)
            m /= max(np.linalg.norm(m), 1e-9)
            out[grp] = m
            left = [c for c in left if c not in grp]
    return out


def sculpt(spec):
    """Every piece as triangles with normals and bone weights, in its own frame."""
    bones = BONES + [e["name"] for e in spec.extra]
    mats = list(spec.mats)
    done = []
    for pc in spec.pieces:
        ver, fac = pc.march()
        v, f = thin_out(pc.name, ver, fac, int(pc.tris * (0.86 if pc.name == "head" else THIN)))
        done.append(dict(piece=pc, v=v, f=f, dense=len(fac)))
    for a in done:  # what is buried inside another piece is never seen
        if a["piece"].solo or a["piece"].frame is not None:
            continue
        v, f = a["v"], a["f"]
        pts = np.concatenate([v, v[f].mean(1)])
        deep = np.zeros(len(pts), bool)
        for b in done:
            if b is a or b["piece"].solo or b["piece"].frame is not None:
                continue
            deep |= b["piece"].ev(pts.astype(np.float32)) < -0.026
        gone = deep[: len(v)][f].all(1) & deep[len(v):]
        f = f[~gone]
        used = np.unique(f)
        re = np.full(len(v), -1)
        re[used] = np.arange(len(used))
        a["v"], a["f"] = v[used], re[f]
    for a in done:
        a["n"] = corner_normals(a["piece"], a["v"], a["f"])
        _, w = a["piece"].ev(a["v"], bones=bones)
        top = np.argsort(-w, axis=1)[:, 4:]
        np.put_along_axis(w, top, 0, axis=1)
        w[w < 0.04] = 0
        a["w"] = w / np.maximum(w.sum(1, keepdims=True), 1e-6)
    return done, bones, mats


def unwrap(done, size):
    import xatlas
    V_, F_, N_, D_ = [], [], [], []
    base = 0
    for a in done:
        k = getattr(a["piece"], "dense", 1.0)
        f = a["f"]
        V_.append(a["v"] * k)
        F_.append(f + base)
        nn = np.zeros_like(a["v"])
        np.add.at(nn, f.ravel(), a["n"])
        N_.append(nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9))
        base += len(a["v"])
    v, f, n = np.concatenate(V_).astype(np.float32), np.concatenate(F_).astype(np.uint32), np.concatenate(N_).astype(np.float32)
    # pieces are set far apart so that charts never join two
    off = np.concatenate([np.full(len(a["v"]), 10.0 * i) for i, a in enumerate(done)])
    v = v + np.stack([off, off * 0, off * 0], 1).astype(np.float32)
    tpu = 0
    for _ in range(30):
        at = xatlas.Atlas()
        at.add_mesh(v, f, n)
        co, po = xatlas.ChartOptions(), xatlas.PackOptions()
        co.max_iterations = 3
        co.max_cost = 6.0
        co.normal_deviation_weight = 1.2
        po.padding = 2
        po.resolution = size
        po.texels_per_unit = tpu
        po.bilinear = True
        at.generate(co, po)
        if at.atlas_count == 1 and max(at.width, at.height) <= size:
            break
        tpu = at.texels_per_unit * 0.97
    vm, fi, uv = at[0]
    uv = uv * np.array([at.width, at.height]) / size
    return vm, fi.astype(np.int64), uv.astype(np.float64), at.utilization


def texture(spec, done, mats, vm, fi, uv):
    """Paints the picture. fi has the same triangles in the same order as the pieces do."""
    S = spec.tex
    tri, bary = paint.raster(uv * S, fi, S)
    ys, xs = np.nonzero(tri >= 0)
    t, b = tri[ys, xs], bary[ys, xs]
    first = np.cumsum([0] + [len(a["f"]) for a in done])
    col = np.zeros((S, S, 3), np.float32)
    glo = np.zeros((S, S, 3), np.float32)
    # arms and swinging things do not cast the shade of the rest pose on what is under them
    rest = [a for a in done if a["piece"].frame is None]
    allv = np.concatenate([a["v"] for a in rest])
    still = [a["piece"] for a in rest if not (a["piece"].solo or a["piece"].name in ("arms", "hands"))]
    vol, lo, vx = _volume(still, allv.min(0) - 0.1, allv.max(0) + 0.1)
    mlist = [spec.mats[m] for m in mats]
    P_, C_, G_, N_, where = [], [], [], [], []
    for i, a in enumerate(done):
        on = (t >= first[i]) & (t < first[i + 1])
        if not on.any():
            continue
        pc = a["piece"]
        c = a["v"][a["f"][t[on] - first[i]]]
        p = (c * b[on][:, :, None]).sum(1).astype(np.float32)
        nn = (a["n"].reshape(-1, 3, 3)[t[on] - first[i]] * b[on][:, :, None]).sum(1)
        flat = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        g = pc.grad(p, h=0.004)
        d = pc.ev(p)
        for _ in range(2):  # back onto the true surface the triangles only follow roughly
            p = p - g * np.clip(d, -0.012, 0.012)[:, None]
            d = pc.ev(p)
        g = pc.grad(p, h=0.004)
        g = np.where(((g * flat).sum(1) < 0.1)[:, None], flat, g).astype(np.float32)
        ids = pc.ev(p + g * 0.0005, mats=mats)[1]
        if pc.frame is None:
            v2, lo2, vx2 = (vol, lo, vx) if pc in still else _volume([pc], a["v"].min(0) - 0.08, a["v"].max(0) + 0.08)
            h = np.clip(p[:, 2] / spec.crown, 0, 1.3)
        else:
            v2, lo2, vx2 = _volume([pc], a["v"].min(0) - 0.08, a["v"].max(0) + 0.08)
            h = None
        ao = _open(p, g, v2, lo2, vx2)
        cv = _curve(pc, p, g)
        C, G = paint.colours(p, g, ids, mlist, ao, cv, h, spec.seed)
        C = paint.spill(p, g, C, G, getattr(pc, "glow_reach", spec.glow_reach))
        col[ys[on], xs[on]] = C
        glo[ys[on], xs[on]] = G
    known = tri >= 0
    col = paint.clean(paint.fill(col, known))
    return col, paint.fill(glo, known), known.mean()


def _volume(pieces, lo, hi):
    vx = max(0.010, float((hi - lo).max()) / 190)
    dims = np.ceil((hi - lo) / vx).astype(int) + 1
    ax = [lo[a] + np.arange(dims[a]) * vx for a in range(3)]
    vol = np.full(dims, 0.25, np.float32)
    N = 24
    for i in range(0, dims[0], N):
        for j in range(0, dims[1], N):
            for k in range(0, dims[2], N):
                sl = (slice(i, min(i + N, dims[0])), slice(j, min(j + N, dims[1])), slice(k, min(k + N, dims[2])))
                g = np.meshgrid(*(ax[a][sl[a]] for a in range(3)), indexing="ij")
                pts = np.stack([c.ravel() for c in g], 1).astype(np.float32)
                far = []
                for pc in pieces:
                    plo, phi = pc.bounds()
                    if np.all(pts[-1] > plo - 0.2) and np.all(pts[0] < phi + 0.2):
                        far.append(pc.ev(pts, pad=0.16))
                if far:
                    vol[sl] = np.minimum.reduce(far + [np.full(len(pts), 0.25, np.float32)]).reshape(g[0].shape)
    return vol, lo, vx


_DIRS = None


def _open(p, n, vol, lo, vx):
    """How open to the sky each point is: 1 in the open, 0 deep in a crease."""
    from scipy.ndimage import map_coordinates
    global _DIRS
    if _DIRS is None:
        k = np.arange(14) + 0.5
        ph, th = np.arccos(1 - 2 * k / 14), math.pi * (1 + 5 ** 0.5) * k
        _DIRS = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1).astype(np.float32)
    acc, tot = np.zeros(len(p), np.float32), 0.0
    for w in list(_DIRS) + [None]:
        way = n if w is None else n * 1.05 + w
        way = way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
        for h, k in ((0.02, 0.7), (0.05, 1.0), (0.11, 0.8)):
            q = (p + way * h - lo) / vx
            d = map_coordinates(vol, q.T, order=1, mode="nearest")
            up = np.maximum((way * n).sum(1), 0.15)
            acc += k * np.clip(d / (h * up), 0, 1)
            tot += k
    a = acc / tot
    return np.clip((a - 0.28) / 0.62, 0, 1)


def _curve(pc, p, n):
    """Above 0 where the surface turns away (an edge), below 0 where it folds in."""
    h = 0.011
    t1 = np.cross(n, np.where(np.abs(n[:, 2:3]) < 0.8, sdf.V(0, 0, 1), sdf.V(1, 0, 0)))
    t1 /= np.maximum(np.linalg.norm(t1, axis=1, keepdims=True), 1e-6)
    t2 = np.cross(n, t1)
    s = sum(pc.ev((p + t * (h * k)).astype(np.float32)) for t in (t1, t2) for k in (-1, 1))
    return s / (4 * h) * 1.4


# ------------------------------------------------------------------ the finished file

def save_image(arr, path, quality=None):
    from PIL import Image
    im = Image.fromarray((np.clip(arr, 0, 1)[::-1] * 255 + 0.5).astype(np.uint8))
    im.save(path, **({"quality": quality, "subsampling": 0} if quality else {}))
    return im


def material(name, colour, glow):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.82
    for path, sock, tag in ((colour, "Base Color", "colour"), (glow, "Emission Color", "glow")):
        if path:
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(path)
            tex.image.name = tag
            nt.links.new(tex.outputs["Color"], bsdf.inputs[sock])
            if tag == "glow":
                bsdf.inputs["Emission Strength"].default_value = 1.0
    return m


def build(spec, rig, out):
    if os.environ.get("TEX"):
        spec.tex = int(os.environ["TEX"])  # smaller while trying things out
    t0 = time.time()
    clips = clips_of(rig, spec)
    rig.finish(spec.extra)
    write_clips(rig, clips)
    t1 = time.time()
    done, bones, mats = sculpt(spec)
    t2 = time.time()
    vm, fi, uv, used = unwrap(done, spec.tex)
    col, glo, cover = texture(spec, done, mats, vm, fi, uv)
    t3 = time.time()
    tmp = os.path.join(out, "tex", spec.name)
    os.makedirs(tmp, exist_ok=True)
    save_image(col, os.path.join(tmp, "colour.png"))
    cp = os.path.join(tmp, "colour.jpg")
    save_image(col, cp, 90)
    gp = None
    if glo.max() > 0.02:
        gp = os.path.join(tmp, "glow.jpg")
        save_image(glo[::3, ::3] if spec.tex > 512 else glo[::2, ::2], gp, 88)

    # held things are moved into the hand
    V_, W_, F_, N_ = [], [], [], []
    base = 0
    mw = rig.ob.matrix_world
    for a in done:
        v, n = a["v"], a["n"]
        if a["piece"].frame is not None:
            bone, grip = a["piece"].frame
            M = np.array(mw @ rig.ob.data.bones[bone].matrix_local @ grip, np.float32)
            v = v @ M[:3, :3].T + M[:3, 3]
            n = n @ M[:3, :3].T
            if np.linalg.det(M[:3, :3]) < 0:
                sys.exit("a grip must not mirror")
        V_.append(v)
        W_.append(a["w"])
        F_.append(a["f"] + base)
        N_.append(n)
        base += len(v)
    v, w, f, n = np.concatenate(V_), np.concatenate(W_), np.concatenate(F_), np.concatenate(N_)
    me = bpy.data.meshes.new(spec.name)
    me.from_pydata(v.tolist(), [], f.tolist())
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", uv[fi.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.normals_split_custom_set(n.tolist())
    ob = bpy.data.objects.new(spec.name, me)
    bpy.context.collection.objects.link(ob)
    for i, b in enumerate(bones):
        has = np.nonzero(w[:, i] > 0)[0]
        if len(has):
            g = ob.vertex_groups.new(name=b)
            for j in has:
                g.add([int(j)], float(w[j, i]), "REPLACE")
    ob.parent = rig.ob
    ob.modifiers.new("Armature", "ARMATURE").object = rig.ob
    me.materials.append(material(spec.name, cp, gp))
    rig.ob.scale = (spec.height / spec.crown,) * 3
    rig.ob.name = "Figure"
    bpy.context.view_layer.update()
    glb = os.path.join(out, spec.name + ".glb")
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_animation_mode="NLA_TRACKS",
                              export_anim_slide_to_zero=True, export_optimize_animation_size=True,
                              export_image_format="AUTO", export_force_sampling=True)
    t4 = time.time()
    print("FIGURE %-11s %.2f m, %d triangles (%s), %.0f KB, picture %d%% used | clips %.0fs sculpt %.0fs paint %.0fs write %.0fs" % (
        spec.name, spec.height, len(f), " ".join("%s %d" % (a["piece"].name, len(a["f"])) for a in done),
        os.path.getsize(glb) / 1024, cover * 100, t1 - t0, t2 - t1, t3 - t2, t4 - t3), flush=True)
    return glb


def cast():
    import importlib
    all_ = {}
    here = os.path.dirname(os.path.abspath(__file__))
    for fl in sorted(os.listdir(here)):
        if fl.startswith("cast_") and fl.endswith(".py"):
            all_.update(importlib.import_module(fl[:-3]).CAST)
    return all_


if __name__ == "__main__":
    kits, out = sys.argv[1], os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    everyone = cast()
    for who in sys.argv[3:]:
        rig = Rig(kits)
        build(everyone[who](rig), rig, out)
