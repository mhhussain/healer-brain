# figure.py: build a Fourfold figure from shapes on the free KayKit skeleton (CC0), with KayKit's
# clips, in the form the game expects: facing +Z, on the floor, sized in metres, six clips.
#   python figure.py KITS_FOLDER OUT_FOLDER NAME [NAME ...]
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import figures_def  # noqa: E402

CLIPS = {"idle-loop": "Idle", "run-loop": "Running_A", "cast-loop": "Spellcasting", "hit": "Hit_A", "fall": "Death_A"}


def build(name, spec, kits, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(kits, spec["base"]))
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in list(bpy.data.objects):
        if o.type == "MESH":
            bpy.data.objects.remove(o)
    tracks = rig.animation_data.nla_tracks
    rig.animation_data.action = None
    for t in tracks:
        t.mute = True
    for b in rig.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()

    pal = kit.Palette(name + "_colour", spec["colours"], size=spec.get("tex", 256))
    glow_cols = {k: spec.get("glow", {}).get(k, "#000000") for k in spec["colours"]}
    glow = kit.Palette(name + "_glow", glow_cols, size=spec.get("tex", 256)) if spec.get("glow") else None

    parts = spec["parts"](pal, kit)  # list of dicts: ob, bone, hat (bool), grip (Matrix or None)
    body_pts = []
    obs = []
    for p in parts:
        ob = p["ob"]
        kit.apply_all(ob)
        if p.get("grip") is not None:
            ob.data.transform(rig.matrix_world @ rig.pose.bones[p["bone"]].matrix @ p["grip"])
        kit.smooth(ob, p.get("smooth", 38))
        if not p.get("hat"):
            body_pts += [v.co.z for v in ob.data.vertices]
        ob.vertex_groups.new(name=p["bone"]).add(range(len(ob.data.vertices)), 1.0, "REPLACE")
        obs.append(ob)
    fig = kit.join(obs, name)
    fig.parent = rig
    fig.modifiers.new("Armature", "ARMATURE").object = rig
    mat = kit.material(name, pal.image, emission_image=glow.image if glow else None,
                       emission_strength=spec.get("glow_strength", 3.0))
    fig.data.materials.append(mat)
    pal.save(os.path.join(out, name + "_colour.png"))
    if glow:
        glow.save(os.path.join(out, name + "_glow.png"))

    # clips under the game's names
    wanted = dict(CLIPS)
    wanted.update(spec.get("clips", {}))
    wanted["attack"] = spec["attack"]
    source = {theirs: ours for ours, theirs in wanted.items()}
    for t in list(tracks):
        action = t.strips[0].action if t.strips else None
        if action and action.name in source:
            t.name = source.pop(action.name)
            action.name = t.name
        else:
            tracks.remove(t)
    if source:
        sys.exit("%s: the pack has no clip named %s" % (name, sorted(source)))
    used = {t.strips[0].action for t in tracks}
    for a in list(bpy.data.actions):
        if a not in used:
            bpy.data.actions.remove(a)

    lo, hi = min(body_pts), max(body_pts)
    rig.scale = (spec["height"] / (hi - lo),) * 3
    rig.location.z = -lo * rig.scale.z
    rig.name = "Figure"
    bpy.context.view_layer.update()

    os.makedirs(out, exist_ok=True)
    glb = os.path.join(out, name + ".glb")
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_animation_mode="NLA_TRACKS",
                              export_anim_slide_to_zero=True, export_optimize_animation_size=True)
    kit.name_images(glb)
    tri = kit.tris(fig)
    whole = max((fig.matrix_world @ v.co).z for v in fig.data.vertices)
    print("FIGURE %-8s body %.2f m (with hat %.2f m), %d triangles, %d clips (%s), %.0f KB" % (
        name, spec["height"], whole, tri, len(tracks), ", ".join(sorted(t.name for t in tracks)),
        os.path.getsize(glb) / 1024))
    return rig, fig, tracks


def pose(rig, clip, frac):
    a = bpy.data.actions[clip]
    rig.animation_data.action = a
    if a.slots:
        rig.animation_data.action_slot = a.slots[0]
    f0, f1 = a.frame_range
    bpy.context.scene.frame_set(int(f0 + (f1 - f0) * frac))


def previews(name, spec, rig, out):
    floor = kit.box("floor", 6, 6, 0.02, z=-0.02)
    fm = bpy.data.materials.new("floor")
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.16, 0.17, 1)
    floor.data.materials.append(fm)
    h = spec["height"]
    base = os.path.join(out, "preview_" + name)
    pose(rig, "idle-loop", 0.0)
    kit.render_views(base + "_idle", target_z=h * 0.55, dist=h * 2.6, views=((25, 12), (200, 12)))
    for clip, frac in (("attack", 0.45), ("run-loop", 0.25), ("cast-loop", 0.3)):
        pose(rig, clip, frac)
        kit.render_views(base + "_" + clip.replace("-loop", ""), target_z=h * 0.55, dist=h * 2.6, views=((35, 15),), res=512)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    kits, out = args[0], os.path.abspath(args[1])
    os.makedirs(out, exist_ok=True)
    for n in args[2:]:
        spec = figures_def.CAST[n]
        rig, fig, tracks = build(n, spec, kits, out)
        if os.environ.get("NOPREVIEW") != "1":
            previews(n, spec, rig, out)
