# figures_def.py: what each figure is made of. Coordinates are the KayKit skeleton's rest pose
# (a T-pose, front to -Y, about 1.5 m tall); the build sizes the finished figure to its height.
import math

import bmesh
from mathutils import Matrix, Vector

ADV = "kaykit-adventurers/addons/kaykit_character_pack_adventures"
SKE = "kaykit-skeletons/addons/kaykit_character_pack_skeletons"

# How a held thing sits on the hand bone (from make_figures.py, read off the packs' own gear).
RIGHT = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0.033), (0, 1, 0, 0), (0, 0, 0, 1)))
LEFT = Matrix(((1, 0, 0, 0), (0, 0, 1, 0.017), (0, -1, 0, 0), (0, 0, 0, 1)))
SHIELD = Matrix(((1, 0, 0, 0), (0, 0, 1, 0.017), (0, -1, 0, 0.156), (0, 0, 0, 1)))

AX = 1.107  # arm height in the rest pose


def cut_below(ob, z):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z - 1e-4], context="VERTS")
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def P(ob, bone, **kw):
    d = {"ob": ob, "bone": bone}
    d.update(kw)
    return d


def both(k, ob, bone, **kw):
    """The part on the figure's left (+X) and its mirror on the right."""
    return [P(ob, bone, **kw), P(k.mirror_x(ob), bone.replace(".l", ".r"), **kw)]


# ------------------------------------------------------------------ the Gatewarden

def warden_parts(pal, k):
    c = pal.paint
    parts = []
    # head
    head = c(k.sphere("head", 0.24, z=1.43, seg=14, rings=9, sx=1.0, sy=0.93, sz=0.95), "skin")
    parts.append(P(head, "head"))
    for x in (-1, 1):
        parts.append(P(c(k.sphere("ear", 0.05, x=0.235 * x, z=1.40, seg=8, rings=5, sy=0.6), "skin_dk"), "head"))
        parts.append(P(c(k.box("eye", 0.045, 0.05, 0.055, x=0.08 * x, y=-0.195, z=1.375, bevel=0.012), "eye"), "head"))
        parts.append(P(c(k.box("brow", 0.09, 0.05, 0.03, x=0.08 * x, y=-0.2, z=1.44, bevel=0.01), "hair"), "head"))
    parts.append(P(c(k.sphere("nose", 0.045, y=-0.225, z=1.345, seg=8, rings=5, sz=1.1), "skin_dk"), "head"))
    beard = c(k.box("beard", 0.30, 0.10, 0.09, y=-0.165, z=1.235, bevel=0.035, segs=2), "hair")
    parts.append(P(beard, "head"))
    mouth = c(k.box("mouth", 0.09, 0.04, 0.02, y=-0.215, z=1.30, bevel=0.006), "skin_dk")
    parts.append(P(mouth, "head"))
    # round steel helm, with a brim and a nose guard
    dome = cut_below(k.sphere("helm", 0.27, z=1.46, seg=16, rings=10, sz=0.9), 1.46)
    parts.append(P(c(dome, "steel"), "head", hat=True))
    parts.append(P(c(k.torus("brim", 0.27, 0.035, z=1.46, major=16, minor=6), "steel_dk"), "head", hat=True))
    parts.append(P(c(k.box("ridge", 0.05, 0.56, 0.05, z=1.68, bevel=0.015), "steel_dk"), "head", hat=True))
    ridge = parts[-1]["ob"]
    for v in ridge.data.vertices:  # bend the ridge over the dome
        v.co.z -= (v.co.y / 0.28) ** 2 * 0.2
    parts.append(P(c(k.box("nasal", 0.045, 0.035, 0.15, y=-0.27, z=1.33, bevel=0.012), "steel_dk"), "head", hat=True))
    for x in (-1, 1):
        parts.append(P(c(k.sphere("rivet", 0.02, x=0.19 * x, y=-0.19, z=1.47, seg=6, rings=4), "brass"), "head", hat=True))

    # body: a padded steel-blue tabard over mail
    parts.append(P(c(k.torus("gorget", 0.15, 0.055, z=1.235, major=12, minor=6), "steel_dk"), "chest"))
    chest = c(k.box("chest", 0.56, 0.38, 0.31, z=0.94, bevel=0.09, segs=2), "tabard")
    parts.append(P(chest, "chest"))
    emb = c(k.box("emblem", 0.13, 0.03, 0.13, y=-0.19, z=1.01, bevel=0.01), "brass")
    k.xform(emb, Matrix.Translation((0, 0, 1.075)) @ Matrix.Rotation(math.pi / 4, 4, "Y") @ Matrix.Translation((0, 0, -1.075)))
    parts.append(P(emb, "chest"))
    parts.append(P(c(k.sphere("gem", 0.035, y=-0.205, z=1.075, seg=8, rings=5, sy=0.6), "teal"), "chest"))
    for x in (-1, 1):  # quilting lines
        parts.append(P(c(k.box("quilt", 0.025, 0.02, 0.24, x=0.17 * x, y=-0.188, z=0.97), "tabard_dk"), "chest"))
    belly = c(k.box("belly", 0.50, 0.36, 0.34, z=0.62, bevel=0.08, segs=2), "tabard")
    parts.append(P(belly, "spine"))
    for x in (-1, 1):
        parts.append(P(c(k.box("quilt", 0.025, 0.02, 0.24, x=0.15 * x, y=-0.178, z=0.66), "tabard_dk"), "spine"))
    parts.append(P(c(k.box("pelvis", 0.44, 0.32, 0.20, z=0.42, bevel=0.06), "trousers"), "hips"))
    parts.append(P(c(k.box("belt", 0.53, 0.39, 0.075, z=0.575, bevel=0.025), "leather"), "hips"))
    parts.append(P(c(k.box("buckle", 0.10, 0.03, 0.085, y=-0.198, z=0.57, bevel=0.01), "brass"), "hips"))
    for y in (-0.165, 0.165):  # tabard flaps, front and back, ending at the hips
        parts.append(P(c(k.box("flap", 0.30, 0.05, 0.20, y=y, z=0.40, bevel=0.02), "tabard"), "hips"))
        parts.append(P(c(k.box("trim", 0.31, 0.055, 0.04, y=y, z=0.39, bevel=0.012), "tabard_dk"), "hips"))

    # arms: padded sleeve, steel shoulder, steel forearm, leather glove
    parts += both(k, c(k.limb("sleeve", (0.19, 0, AX), (0.47, 0, AX), 0.095, 0.08, 10), "tabard_dk"), "upperarm.l")
    parts += both(k, c(k.sphere("pauldron", 0.135, x=0.26, z=AX + 0.05, seg=12, rings=7, sz=0.72), "steel"), "upperarm.l")
    parts += both(k, c(k.torus("prim", 0.125, 0.024, x=0.26, z=AX - 0.0, major=12, minor=4,
                               rot=Matrix.Rotation(math.radians(70), 3, "Y")), "steel_dk"), "upperarm.l")
    parts += both(k, c(k.sphere("elbow", 0.08, x=0.46, z=AX, seg=10, rings=6), "steel_dk"), "lowerarm.l")
    parts += both(k, c(k.limb("forearm", (0.47, 0, AX), (0.63, 0, AX), 0.078, 0.08, 10), "tabard_dk"), "lowerarm.l")
    parts += both(k, c(k.limb("vambrace", (0.60, 0, AX), (0.72, 0, AX), 0.088, 0.092, 10), "steel"), "lowerarm.l")
    parts += both(k, c(k.box("glove", 0.17, 0.15, 0.13, x=0.80, z=AX - 0.07, bevel=0.045, segs=2), "leather"), "hand.l")
    parts += both(k, c(k.box("thumb", 0.07, 0.06, 0.06, x=0.765, y=-0.085, z=AX - 0.015, bevel=0.02), "leather"), "hand.l")
    parts += both(k, c(k.limb("cuff", (0.70, 0, AX), (0.75, 0, AX), 0.1, 0.1, 10), "leather"), "hand.l")

    # legs: dark trousers, heavy boots
    parts += both(k, c(k.limb("thigh", (0.17, 0, 0.52), (0.17, 0, 0.27), 0.115, 0.10, 10), "trousers"), "upperleg.l")
    parts += both(k, c(k.limb("boot", (0.17, 0.01, 0.30), (0.17, 0.01, 0.10), 0.105, 0.11, 10), "boot"), "lowerleg.l")
    parts += both(k, c(k.prism("bootcuff", 10, 0.13, 0.125, 0.06, x=0.17, y=0.01, z=0.25), "boot_dk"), "lowerleg.l")
    parts += both(k, c(k.box("foot", 0.19, 0.31, 0.13, x=0.17, y=-0.055, z=0.0, bevel=0.05, segs=2), "boot"), "foot.l")
    parts += both(k, c(k.box("sole", 0.20, 0.32, 0.03, x=0.17, y=-0.055, z=0.0, bevel=0.01), "boot_dk"), "foot.l")

    # gear: arming sword in the right hand, round shield on the left (made in the hand's own frame)
    blade = c(k.box("blade", 0.10, 0.025, 0.56, z=0.11, bevel=0.008), "steel")
    tip = c(k.prism("tip", 4, 0.07, 0.004, 0.09, z=0.67, rot=math.pi / 4, sy=0.35), "steel")
    fuller = c(k.box("fuller", 0.02, 0.03, 0.44, z=0.15), "steel_dk")
    guard = c(k.box("guard", 0.26, 0.05, 0.045, z=0.07, bevel=0.015), "brass")
    grip = c(k.limb("grip", (0, 0, -0.09), (0, 0, 0.08), 0.025, 0.025, 6), "leather")
    pommel = c(k.sphere("pommel", 0.04, z=-0.10, seg=8, rings=5), "brass")
    for o in (blade, tip, fuller, guard, grip, pommel):
        parts.append(P(o, "handslot.r", grip=RIGHT))
    face = c(k.prism("shield", 14, 0.30, 0.30, 0.05, z=-0.025), "tabard")
    rim = c(k.torus("rim", 0.30, 0.03, major=14, minor=5), "steel_dk")
    boss = c(k.sphere("boss", 0.08, seg=10, rings=6, sz=0.6), "steel")
    bar_v = c(k.box("band", 0.05, 0.6, 0.06, z=-0.03), "brass")
    bar_h = c(k.box("band", 0.6, 0.05, 0.06, z=-0.03), "brass")
    for o in (face, rim, boss, bar_v, bar_h):
        # build flat in XY, then stand it so it faces along the hand's local Y like the pack's shields
        k.xform(o, Matrix.Rotation(math.pi / 2, 4, "X"))
        parts.append(P(o, "handslot.l", grip=SHIELD))
    return parts


# ------------------------------------------------------------------ the Drowned Porter

def porter_parts(pal, k):
    c = pal.paint
    parts = []
    # a small head hung low and forward of huge hunched shoulders
    hz, hy = 1.33, -0.17
    parts.append(P(c(k.sphere("skull", 0.2, y=hy, z=hz, seg=14, rings=9, sx=1.05, sy=0.95), "skin"), "head"))
    parts.append(P(c(k.box("brow", 0.34, 0.09, 0.07, y=hy - 0.16, z=hz + 0.04, bevel=0.03, segs=2), "skin_dk"), "head"))
    for x in (-1, 1):
        parts.append(P(c(k.sphere("socket", 0.055, x=0.085 * x, y=hy - 0.165, z=hz - 0.01, seg=8, rings=5, sy=0.5), "socket"), "head"))
        parts.append(P(c(k.sphere("eye", 0.03, x=0.085 * x, y=hy - 0.19, z=hz - 0.01, seg=8, rings=5, sy=0.6), "eye"), "head"))
        parts.append(P(c(k.sphere("ear", 0.045, x=0.205 * x, y=hy, z=hz, seg=8, rings=5, sy=0.6), "skin_dk"), "head"))
    parts.append(P(c(k.sphere("nose", 0.04, y=hy - 0.2, z=hz - 0.06, seg=8, rings=5, sz=0.8), "skin_dk"), "head"))
    parts.append(P(c(k.box("jaw", 0.32, 0.24, 0.13, y=hy - 0.04, z=hz - 0.21, bevel=0.05, segs=2), "skin"), "head"))
    for x in (-0.07, 0.07):
        parts.append(P(c(k.box("tusk", 0.035, 0.03, 0.05, x=x, y=hy - 0.155, z=hz - 0.1, bevel=0.008), "bone"), "head"))
    for (x, y, z, r) in ((0.12, hy - 0.02, hz + 0.16, 0.025), (0.15, hy + 0.05, hz + 0.12, 0.02), (-0.16, hy + 0.06, hz + 0.08, 0.022)):
        parts.append(P(c(k.prism("barnacle", 6, r, r * 0.55, r * 0.9, x=x, y=y, z=z), "barnacle"), "head"))
    parts.append(P(c(k.torus("cowl", 0.21, 0.07, y=-0.04, z=1.22, major=14, minor=6), "tunic_dk"), "chest"))

    # torso: barrel chest and a hump under a ragged brown tunic
    parts.append(P(c(k.box("chest", 0.76, 0.48, 0.36, z=0.93, bevel=0.13, segs=2), "tunic"), "chest"))
    parts.append(P(c(k.sphere("hump", 0.30, y=0.10, z=1.20, seg=14, rings=8, sx=1.15, sy=0.85, sz=0.75), "tunic"), "chest"))
    for (x, y, z, r) in ((0.18, 0.30, 1.32, 0.03), (0.08, 0.34, 1.2, 0.025), (-0.15, 0.32, 1.28, 0.03), (-0.05, 0.3, 1.36, 0.022)):
        b = c(k.prism("barnacle", 6, r, r * 0.55, r * 0.9, x=x, y=y, z=z), "barnacle")
        parts.append(P(b, "chest"))
    for (x, z) in ((0.2, 1.0), (-0.12, 1.06)):  # patches
        parts.append(P(c(k.box("patch", 0.13, 0.03, 0.11, x=x, y=-0.245, z=z, bevel=0.01), "tunic_dk"), "chest"))
    parts.append(P(c(k.box("belly", 0.68, 0.46, 0.36, z=0.60, bevel=0.13, segs=2), "tunic"), "spine"))
    parts.append(P(c(k.box("pelvis", 0.56, 0.40, 0.22, z=0.42, bevel=0.07), "tunic"), "hips"))
    rope = c(k.torus("belt", 0.32, 0.035, z=0.64, major=16, minor=5), "rope")
    k.xform(rope, Matrix.Scale(0.78, 4, (0, 1, 0)))
    parts.append(P(rope, "hips"))
    parts.append(P(c(k.sphere("knot", 0.05, x=0.08, y=-0.25, z=0.63, seg=8, rings=5), "rope"), "hips"))
    parts.append(P(c(k.limb("end", (0.09, -0.25, 0.61), (0.11, -0.26, 0.46), 0.022, 0.02, 5), "rope"), "hips"))
    # ragged skirt: flaps of uneven length, ending above the knee
    for i, (a, ln) in enumerate(((-90, 0.30), (-60, 0.25), (-120, 0.27), (90, 0.29), (60, 0.24), (120, 0.28), (0, 0.22), (180, 0.22))):
        r = math.radians(a)
        fl = c(k.box("flap", 0.20, 0.05, ln, z=0.64 - ln, bevel=0.015), "tunic" if i % 3 else "tunic_dk")
        k.xform(fl, Matrix.Rotation(r + math.pi / 2, 4, "Z") @ Matrix.Translation((0, -0.235, 0)))
        k.xform(fl, Matrix.Scale(1.0, 4))
        parts.append(P(fl, "hips"))

    # a coil of rope over the left shoulder, across to the right hip
    for i, off in enumerate((-0.035, 0.0, 0.035)):
        ring = c(k.torus("coil", 0.44 + off * 0.3, 0.03, major=18, minor=5), "rope" if i != 1 else "rope_dk")
        k.xform(ring, Matrix.Scale(0.62, 4, (0, 1, 0)))
        k.xform(ring, Matrix.Rotation(math.radians(-42), 4, "Y"))
        k.xform(ring, Matrix.Translation((0.03 + off, 0, 1.02)))
        parts.append(P(ring, "chest"))

    # arms: bare, thick, with rag wraps at the wrist
    parts += both(k, c(k.sphere("shoulder", 0.19, x=0.33, z=AX + 0.04, seg=12, rings=7, sz=0.9), "skin"), "upperarm.l")
    parts += both(k, c(k.limb("upper", (0.30, 0, AX), (0.47, 0, AX), 0.13, 0.115, 10), "skin"), "upperarm.l")
    parts += both(k, c(k.sphere("elbow", 0.11, x=0.465, z=AX, seg=10, rings=6), "skin_dk"), "lowerarm.l")
    parts += both(k, c(k.limb("fore", (0.46, 0, AX), (0.72, 0, AX), 0.12, 0.135, 10), "skin"), "lowerarm.l")
    parts += both(k, c(k.limb("wrap", (0.66, 0, AX), (0.75, 0, AX), 0.14, 0.135, 10), "tunic_dk"), "lowerarm.l")
    parts += both(k, c(k.prism("barnacle", 6, 0.03, 0.017, 0.03, x=0.56, y=0.0, z=AX + 0.115), "barnacle"), "lowerarm.l")
    parts += both(k, c(k.prism("barnacle", 6, 0.025, 0.014, 0.025, x=0.36, y=0.09, z=AX + 0.17), "barnacle"), "upperarm.l")
    parts += both(k, c(k.box("hand", 0.22, 0.19, 0.17, x=0.84, z=AX - 0.09, bevel=0.06, segs=2), "skin_dk"), "hand.l")
    parts += both(k, c(k.box("thumb", 0.08, 0.07, 0.07, x=0.79, y=-0.11, z=AX - 0.03, bevel=0.025), "skin_dk"), "hand.l")

    # legs: bare and thick, big bare feet
    parts += both(k, c(k.limb("thigh", (0.18, 0, 0.54), (0.18, 0, 0.27), 0.15, 0.13, 10), "skin"), "upperleg.l")
    parts += both(k, c(k.sphere("knee", 0.12, x=0.18, y=-0.01, z=0.285, seg=10, rings=6), "skin_dk"), "lowerleg.l")
    parts += both(k, c(k.limb("calf", (0.18, 0.01, 0.29), (0.18, 0.01, 0.09), 0.13, 0.10, 10), "skin"), "lowerleg.l")
    parts += both(k, c(k.limb("anklewrap", (0.18, 0.01, 0.17), (0.18, 0.01, 0.10), 0.115, 0.11, 10), "tunic_dk"), "lowerleg.l")
    parts += both(k, c(k.box("foot", 0.22, 0.32, 0.11, x=0.18, y=-0.06, z=0.0, bevel=0.045, segs=2), "skin_dk"), "foot.l")
    for i, x in enumerate((0.11, 0.18, 0.25)):
        parts += both(k, c(k.sphere("toe", 0.035, x=x, y=-0.215, z=0.03, seg=8, rings=5), "skin_dk"), "foot.l")

    # the abbey's great iron key, held like a club
    shaft = c(k.limb("shaft", (0, 0, -0.06), (0, 0, 0.74), 0.045, 0.045, 8), "iron")
    bow = c(k.torus("bow", 0.11, 0.035, z=-0.15, major=12, minor=5, rot=Matrix.Rotation(math.pi / 2, 3, "Y")), "iron")
    collar = c(k.prism("collar", 8, 0.055, 0.055, 0.05, z=0.0), "rust")
    bit = c(k.box("bit", 0.24, 0.08, 0.26, x=0.13, z=0.48, bevel=0.015), "iron")
    notch = c(k.box("notch", 0.08, 0.085, 0.07, x=0.21, z=0.58), "rust")
    tipk = c(k.prism("tip", 8, 0.05, 0.03, 0.06, z=0.74), "iron")
    patina = c(k.box("patina", 0.1, 0.085, 0.08, x=0.08, z=0.5), "patina")
    for o in (shaft, bow, collar, bit, notch, tipk, patina):
        parts.append(P(o, "handslot.r", grip=RIGHT))
    return parts


CAST = {
    "warden": dict(
        base=ADV + "/Characters/gltf/Knight.glb", height=1.6, attack="1H_Melee_Attack_Chop",
        colours={"tabard": "#41648f", "tabard_dk": "#2c4566", "steel": "#b4bec8", "steel_dk": "#7a8794",
                 "trousers": "#34373f", "boot": "#5a3e29", "boot_dk": "#3a281b", "leather": "#6a4628",
                 "brass": "#c99a3b", "skin": "#d8a07a", "skin_dk": "#bb835d", "hair": "#7d6c5b",
                 "eye": "#1c1c22", "teal": "#45d3c2"},
        glow={"teal": "#1d8a7d"}, glow_strength=1.5,
        parts=warden_parts),
    "porter": dict(
        base=SKE + "/Characters/gltf/Skeleton_Warrior.glb", height=2.15, attack="1H_Melee_Attack_Chop",
        colours={"skin": "#7f9a86", "skin_dk": "#627b6a", "tunic": "#6e4b30", "tunic_dk": "#4d3421",
                 "rope": "#b89d6a", "rope_dk": "#8e7547", "barnacle": "#d9d3c0", "socket": "#1f2b26",
                 "eye": "#45d3c2", "bone": "#d6cfb8", "iron": "#5f5c57", "rust": "#8a5a3a", "patina": "#3f8f80"},
        glow={"eye": "#45d3c2"}, glow_strength=4.0,
        parts=porter_parts),
}
