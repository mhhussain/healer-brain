# kit.py: shared helpers for building Fourfold art procedurally in Blender (bpy 5.2).
# Everything is made from simple shapes, painted from one small swatch image (like KayKit),
# so a model is one or two materials and one tiny texture.
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

CELLS = 16  # swatch grid is CELLS x CELLS


def hexrgb(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return srgb


class Palette:
    """A grid of flat colour swatches in one image. paint(obj, name) maps every face to a swatch."""

    def __init__(self, name, colours, size=256):
        self.name = name
        self.size = size
        self.index = {}
        self.colours = colours
        from PIL import Image
        import tempfile
        im = Image.new("RGB", (size, size), (0, 0, 0))
        cell = size // CELLS
        for i, (key, hx) in enumerate(colours.items()):
            self.index[key] = i
            cx, cy = i % CELLS, i // CELLS
            # Blender's UV origin is the bottom-left; PIL's is the top-left
            y0 = size - (cy + 1) * cell
            h = hx.lstrip("#")
            im.paste(tuple(int(h[k:k + 2], 16) for k in (0, 2, 4)), (cx * cell, y0, cx * cell + cell, y0 + cell))
        path = os.path.join(tempfile.mkdtemp(), name + ".png")
        im.save(path)
        img = bpy.data.images.load(path)
        img.name = name
        self.image = img
        self.cell = cell

    def uv(self, key):
        i = self.index[key]
        cx, cy = i % CELLS, i // CELLS
        return Vector(((cx + 0.5) / CELLS, (cy + 0.5) / CELLS))

    def paint(self, ob, key, faces=None):
        me = ob.data
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        uvl = me.uv_layers.active.data
        c = self.uv(key)
        for p in me.polygons:
            if faces is not None and p.index not in faces:
                continue
            for li in p.loop_indices:
                uvl[li].uv = c
        return ob

    def save(self, path):
        import shutil
        shutil.copy(bpy.path.abspath(self.image.filepath), path)
        self.image.filepath = path
        return path


def material(name, image, emission_image=None, emission_strength=1.0, alpha=None, rough=0.85):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    out = nt.nodes.get("Material Output")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    if image is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = image
        tex.interpolation = "Closest"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_image is not None:
        et = nt.nodes.new("ShaderNodeTexImage")
        et.image = emission_image
        et.interpolation = "Closest"
        nt.links.new(et.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha is not None:
        bsdf.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    return m


def new_obj(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def prism(name, sides, r_bot, r_top, h, z=0.0, x=0.0, y=0.0, rot=0.0, sy=1.0, cap_top=True, cap_bot=True):
    """A cylinder or frustum with `sides` sides, from z to z+h. sy squashes it in Y."""
    bm = bmesh.new()
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides,
                                radius1=r_bot, radius2=r_top, depth=h)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(rot, 3, "Z"))
    bmesh.ops.scale(bm, verts=bm.verts, vec=(1, sy, 1))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z + h / 2))
    return new_obj(name, bm)


def box(name, sx, sy, sz, x=0.0, y=0.0, z=0.0, bevel=0.0, segs=1):
    """A box sx by sy by sz with its bottom centre at (x, y, z)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, verts=bm.verts, vec=(sx, sy, sz))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z + sz / 2))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bevel, segments=segs,
                        affect="EDGES", profile=0.5, clamp_overlap=True)
    return new_obj(name, bm)


def sphere(name, r, x=0.0, y=0.0, z=0.0, seg=10, rings=6, sx=1.0, sy=1.0, sz=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, verts=bm.verts, vec=(sx, sy, sz))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z))
    return new_obj(name, bm)


def torus(name, R, r, x=0.0, y=0.0, z=0.0, major=12, minor=6, rot=None):
    bm = bmesh.new()
    verts = []
    for i in range(major):
        a = 2 * math.pi * i / major
        ring = []
        for j in range(minor):
            b = 2 * math.pi * j / minor
            p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            ring.append(bm.verts.new(p))
        verts.append(ring)
    for i in range(major):
        for j in range(minor):
            a, b = verts[i][j], verts[(i + 1) % major][j]
            c, d = verts[(i + 1) % major][(j + 1) % minor], verts[i][(j + 1) % minor]
            bm.faces.new((a, b, c, d))
    if rot is not None:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=rot)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, z))
    return new_obj(name, bm)


def bevel_mod(ob, width, segs=1, limit_angle=0.6):
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = limit_angle
    return m


def subsurf(ob, levels=1):
    m = ob.modifiers.new("Sub", "SUBSURF")
    m.levels = levels
    m.render_levels = levels
    return m


def apply_all(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        if m.type == "ARMATURE":
            continue
        bpy.ops.object.modifier_apply(modifier=m.name)


def smooth(ob, angle=40):
    for p in ob.data.polygons:
        p.use_smooth = True
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    ob.select_set(False)


def join(obs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = obs[0]
    ob.name = ob.data.name = name
    return ob


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def mirror_x(ob):
    """A copy mirrored across X (for left/right pairs)."""
    c = ob.copy()
    c.data = ob.data.copy()
    bpy.context.collection.objects.link(c)
    c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
    c.data.flip_normals()
    return c


def strip_unused_shape():
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.validate()


# ---------------------------------------------------------------- preview renders

def render_views(path_base, target_z, dist, views=((35, 20), (215, 20)), res=768, look_down=0.0,
                 frame=None, background=(0.84, 0.86, 0.86)):
    """Renders the scene from a few angles with Cycles on the CPU. views are (azimuth, elevation) in
    degrees; azimuth 0 looks at the figure's front (the figure faces -Y in Blender)."""
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = 48
    scn.cycles.use_denoising = True
    scn.render.resolution_x = res
    scn.render.resolution_y = res
    scn.render.film_transparent = False
    scn.view_settings.view_transform = "Standard"
    if frame is not None:
        scn.frame_set(frame)
    world = scn.world or bpy.data.worlds.new("World")
    scn.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*background, 1)
    bg.inputs["Strength"].default_value = 0.55
    # warm key, teal fill: the game's Tidelight look
    if "Key" not in bpy.data.objects:
        for nm, rot, col, en in (("Key", (50, 0, 35), (1.0, 0.89, 0.69), 3.2),
                                 ("Fill", (60, 0, -140), (0.27, 0.83, 0.76), 1.4)):
            ld = bpy.data.lights.new(nm, "SUN")
            ld.color = col
            ld.energy = en
            ld.angle = math.radians(8)
            lo = bpy.data.objects.new(nm, ld)
            lo.rotation_euler = [math.radians(a) for a in rot]
            scn.collection.objects.link(lo)
    cam_d = bpy.data.cameras.get("Cam") or bpy.data.cameras.new("Cam")
    cam_d.lens = 60
    cam = bpy.data.objects.get("Cam") or bpy.data.objects.new("Cam", cam_d)
    if cam.name not in scn.collection.objects:
        scn.collection.objects.link(cam)
    scn.camera = cam
    outs = []
    for i, (az, el) in enumerate(views):
        a, e = math.radians(az), math.radians(el)
        tgt = Vector((0, 0, target_z))
        pos = tgt + Vector((math.sin(a) * math.cos(e) * dist, -math.cos(a) * math.cos(e) * dist, math.sin(e) * dist))
        cam.location = pos
        d = tgt - pos
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = "%s_%d.png" % (path_base, i)
        bpy.ops.render.render(write_still=True)
        outs.append(scn.render.filepath)
    return outs


def limb(name, p0, p1, r0, r1, sides=8, sy=1.0, roll=0.0):
    """A frustum from point p0 (radius r0) to p1 (radius r1). sy squashes the cross-section."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = prism(name, sides, r0, r1, d.length, rot=roll, sy=sy)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    ob.data.transform(q.to_matrix().to_4x4())
    ob.data.transform(Matrix.Translation(p0))
    return ob


def xform(ob, m):
    ob.data.transform(m)
    return ob


def name_images(glb):
    """Renames the images in an exported .glb to "colour" and "glow". Godot names the picture it
    writes on import after the file and the image ("porter" + "colour" -> porter_colour.png), so this
    keeps the names the game's other figures use."""
    import json
    import struct
    with open(glb, "rb") as f:
        data = f.read()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    for im in doc.get("images", []):
        for end in ("colour", "glow"):
            if im.get("name", "").endswith(end):
                im["name"] = end
    js = json.dumps(doc, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    rest = data[20 + n:]
    body = struct.pack("<I", len(js)) + b"JSON" + js + rest
    with open(glb, "wb") as f:
        f.write(data[:8] + struct.pack("<I", 12 + len(body)) + body)
