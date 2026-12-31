"""finish.py raw.glb out.glb [--faces N] [--size 2048] [--glow]
Makes the handover copy of a Pixal3D model: welds and simplifies the mesh, unwraps it again,
bakes colour and metal/roughness from the raw model, saves JPEG textures. --glow adds an
emissive map for the bright sea-teal texels in the upper part of the figure (drowned eyes)."""
import argparse, io, json, struct
import numpy as np, trimesh, xatlas, fast_simplification, moderngl
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--faces", type=int, default=120000)
ap.add_argument("--size", type=int, default=2048)
ap.add_argument("--eyes", help="lx,ly,rx,ry,w,h: the two eye centres and half sizes in pixels of the left panel of face.py; tints the pale or teal texels there and makes them glow")
ap.add_argument("--square", action="store_true", help="turn a flat prop about the vertical so its broad face looks along +Z")
ap.add_argument("--warm", action="store_true", help="make bright amber texels (flames, lamp glass) glow")
ap.add_argument("--glass", action="store_true", help="tint pale window panes lamp amber and make them glow")
ap.add_argument("--flip", action="store_true", help="turn a prop upside down (half a turn about +Z)")
a = ap.parse_args()
np.random.seed(0)

hi = trimesh.load(a.src, force="mesh")
uvh = np.asarray(hi.visual.uv)
if a.square:
    xz = trimesh.sample.sample_surface(hi, 100_000)[0][:, [0, 2]]
    w, v = np.linalg.eigh(np.cov(xz.T))
    n = v[:, 0] if v[1, 0] > 0 else -v[:, 0]  # thinnest horizontal direction, towards the viewer
    R = np.eye(4)
    R[0, 0], R[0, 2], R[2, 0], R[2, 2] = n[1], -n[0], n[0], n[1]
    mat_keep = hi.visual
    hi = trimesh.Trimesh(trimesh.transform_points(hi.vertices, R), hi.faces, visual=mat_keep, process=False)
if a.flip:
    hi = trimesh.Trimesh(hi.vertices * [-1, -1, 1], hi.faces, visual=hi.visual, process=False)
mat = hi.visual.material
base = np.asarray(mat.baseColorTexture.convert("RGB"))
mr = mat.metallicRoughnessTexture
mr = np.asarray(mr.convert("RGB")) if mr is not None else None

ctx = moderngl.create_standalone_context()


def seen_from_outside(mesh, views=120, res=2048):
    """Which triangles show their front from somewhere outside. Pixal3D builds a thin double
    wall; the hidden inner skin must not reach the simplifier or the bake."""
    corner = np.repeat(np.arange(1, len(mesh.faces) + 1, dtype="u4"), 3)
    ids = np.stack([corner & 255, (corner >> 8) & 255, (corner >> 16) & 255], 1) / 255.0
    data = np.hstack([mesh.triangles.reshape(-1, 3), ids]).astype("f4")
    prog = ctx.program(vertex_shader="""#version 330
in vec3 p; in vec3 c; uniform mat4 m; flat out vec3 C; void main(){ C=c; gl_Position=m*vec4(p,1.0); }""",
                       fragment_shader="""#version 330
flat in vec3 C; out vec4 f; void main(){ f = gl_FrontFacing ? vec4(C,1.0) : vec4(0.0,0.0,0.0,1.0); }""")
    vao = ctx.vertex_array(prog, [(ctx.buffer(data.tobytes()), "3f 3f", "p", "c")])
    fbo = ctx.simple_framebuffer((res, res), components=4)
    centre = mesh.bounds.mean(0)
    scale = 1.02 * np.linalg.norm(mesh.extents) / 2
    seen = np.zeros(len(mesh.faces) + 1, bool)
    for i in range(views):
        z = 1 - 2 * (i + 0.5) / views
        r, phi = np.sqrt(1 - z * z), i * 2.399963
        d = np.array([r * np.cos(phi), z, r * np.sin(phi)])  # towards the eye
        right = np.cross([0.0, 1.0, 0.0], d); right /= np.linalg.norm(right)
        M = np.eye(4)
        M[0, :3], M[1, :3], M[2, :3] = right / scale, np.cross(d, right) / scale, -d / scale
        M[:3, 3] = -M[:3, :3] @ centre
        fbo.use(); ctx.enable(moderngl.DEPTH_TEST); ctx.clear(0, 0, 0, 1)
        prog["m"].write(M.T.astype("f4").tobytes())
        vao.render()
        px = np.frombuffer(fbo.read(components=4), "u1").reshape(-1, 4).astype("u4")
        seen[px[:, 0] | (px[:, 1] << 8) | (px[:, 2] << 16)] = True
    return seen[1:]


whole = hi
keep = seen_from_outside(whole)
pos, inv = np.unique(np.round(whole.vertices, 6), axis=0, return_inverse=True)
welded = inv.reshape(-1)[whole.faces]
for _ in range(2):  # grow into neighbours too small to have caught a pixel, facing the same way
    vn = np.zeros((len(pos), 3))
    np.add.at(vn, welded[keep].reshape(-1), np.repeat(whole.face_normals[keep], 3, axis=0))
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    keep |= ((vn[welded] * whole.face_normals[:, None, :]).sum(2) > 0.5).any(1)
print("outer faces %d of %d" % (keep.sum(), len(keep)))
normals_in = whole.vertex_normals
hi = trimesh.Trimesh(whole.vertices, whole.faces[keep], vertex_normals=normals_in, process=False)
uvh_vertices = uvh
used = np.unique(welded[keep])
remap = np.zeros(len(pos), int); remap[used] = np.arange(len(used))
pos, faces = pos[used], remap[welded[keep]]
if len(faces) > a.faces:
    pos, faces = fast_simplification.simplify(pos.astype("f4"), faces.astype("i4"),
                                              target_reduction=1 - a.faces / len(faces))
# dense samples of the raw surface, with its own smooth normals
pts, fid = trimesh.sample.sample_surface(hi, 6_000_000)
bary = np.nan_to_num(trimesh.triangles.points_to_barycentric(hi.triangles[fid], pts))
sn = (hi.vertex_normals[hi.faces[fid]] * bary[:, :, None]).sum(1)
sn = np.nan_to_num(sn / (np.linalg.norm(sn, axis=1, keepdims=True) + 1e-12)).astype("f4")
ptree = cKDTree(pts)


def normal_at(q):
    n = sn[ptree.query(q, k=6, workers=-1)[1]].sum(1)
    return (n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)).astype("f4")


# turn any triangle the simplifier left facing inwards
pos = np.asarray(pos, "f4")
faces = np.array(faces)
tri = pos[faces]
facing = (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * normal_at(tri.mean(1))).sum(1)
faces[facing < 0] = faces[facing < 0][:, ::-1]
print("turned", int((facing < 0).sum()), "of", len(faces))
normals = normal_at(pos)
atlas = xatlas.Atlas()
atlas.add_mesh(np.asarray(pos, "f4"), np.asarray(faces, "u4"), np.asarray(normals, "f4"))
pack = xatlas.PackOptions(); pack.resolution = a.size; pack.padding = 4
atlas.generate(pack_options=pack)
vmap, idx, uv = atlas[0]
pos, normals = np.asarray(pos, "f4")[vmap], normals[vmap].astype("f4")

suv = (uvh[hi.faces[fid]] * bary[:, :, None]).sum(1)


def fetch(img, st):
    h, w = img.shape[:2]
    x = np.clip((st[:, 0] % 1.0) * w, 0, w - 1).astype(int)
    y = np.clip((1 - (st[:, 1] % 1.0)) * h, 0, h - 1).astype(int)
    return img[y, x]


NW = 0.004  # keeps the two sides of thin cloth apart
tree = cKDTree(np.nan_to_num(np.hstack([pts, sn * NW])).astype("f4"))

# positions and normals of every texel of the new unwrap
S = a.size
prog = ctx.program(vertex_shader="""#version 330
in vec2 uv; in vec3 p; in vec3 n; out vec3 P; out vec3 N;
void main(){ P=p; N=n; gl_Position=vec4(uv*2.0-1.0,0.0,1.0); }""", fragment_shader="""#version 330
in vec3 P; in vec3 N; layout(location=0) out vec4 a; layout(location=1) out vec4 b;
void main(){ a=vec4(P,1.0); b=vec4(normalize(N),1.0); }""")
fbo = ctx.framebuffer([ctx.texture((S, S), 4, dtype="f4"), ctx.texture((S, S), 4, dtype="f4")])
fbo.use(); fbo.clear()
data = np.hstack([uv, pos, normals]).astype("f4")
ctx.vertex_array(prog, [(ctx.buffer(data.tobytes()), "2f 3f 3f", "uv", "p", "n")],
                 ctx.buffer(idx.astype("i4").tobytes())).render()
P = np.frombuffer(fbo.read(attachment=0, components=4, dtype="f4"), "f4").reshape(S, S, 4)
N = np.nan_to_num(np.frombuffer(fbo.read(attachment=1, components=4, dtype="f4"), "f4").reshape(S, S, 4))
mask = P[..., 3] > 0.5
_, near = tree.query(np.hstack([P[mask][:, :3], N[mask][:, :3] * NW]), workers=-1)


def bake(img):
    t = np.zeros((S, S, 3), "u1")
    t[mask] = fetch(img, suv[near])
    _, (iy, ix) = ndimage.distance_transform_edt(~mask, return_indices=True)
    return t[iy, ix][::-1]  # glTF puts v=0 at the top row


# the mask and positions are in GL order (row 0 is v=0); glTF uv = (u, 1-v)
color = bake(base)
rough = bake(mr) if mr is not None else None
glow = None
if a.eyes:
    v = [float(x) for x in a.eyes.split(",")]
    lx, ly, rx, ry, ew, eh = v
    # the same framing as render.view(parts, 0, 0, 1500), cropped from x=500
    centre = (hi.bounds[0] + hi.bounds[1]) / 2
    scale = np.linalg.norm(hi.bounds[1] - hi.bounds[0]) / 2 * 0.92 / 750
    Q = P[::-1, :, :3]
    hsv = np.asarray(Image.fromarray(color).convert("HSV"), "f4") / 255
    pale = (hsv[..., 2] > 0.36) & ((hsv[..., 1] < 0.3) | ((hsv[..., 0] > 0.38) & (hsv[..., 0] < 0.68) & (hsv[..., 1] > 0.3)))
    near_eye = np.zeros(mask.shape, bool)
    for px, py in ((lx, ly), (rx, ry)):
        cx = centre[0] + (px + 500 - 750) * scale
        cy = centre[1] + (750 - py) * scale
        near_eye |= ((Q[..., 0] - cx) / (ew * scale)) ** 2 + ((Q[..., 1] - cy) / (eh * scale)) ** 2 < 1
    # only the surface seen from the front at that spot, not the back of the head
    sel = pale & mask[::-1] & near_eye & (N[::-1, :, 2] > 0.2) & (Q[..., 2] > centre[2])
    sel = ndimage.binary_dilation(sel, iterations=1)
    lum = color[sel].mean(1, keepdims=True) / 255
    color = color.copy()
    color[sel] = np.clip(lum * np.array([95, 255, 222]), 0, 255)
    glow = np.where(sel[..., None], color, 0).astype("u1")
    print("eye texels", int(sel.sum()))


if a.warm:
    hsv = np.asarray(Image.fromarray(color).convert("HSV"), "f4") / 255
    sel = mask[::-1] & (hsv[..., 0] > 0.04) & (hsv[..., 0] < 0.18) & (hsv[..., 2] > 0.85) & (hsv[..., 1] > 0.3)
    lamp = np.where(sel[..., None], color, 0).astype("u1")
    glow = lamp if glow is None else np.maximum(glow, lamp)
    print("warm texels", int(sel.sum()))


if a.glass:
    hsv = np.asarray(Image.fromarray(color).convert("HSV"), "f4") / 255
    sel = mask[::-1] & (hsv[..., 2] > 0.6) & (hsv[..., 1] < 0.2)
    sel = ndimage.binary_dilation(sel, iterations=2) & (hsv[..., 2] > 0.5) & (hsv[..., 1] < 0.3)
    color = color.copy()
    color[sel] = np.clip(color[sel].mean(1, keepdims=True) * np.array([1.08, 0.74, 0.28]), 0, 255)
    glow = np.where(sel[..., None], color, 0).astype("u1")
    print("glass texels", int(sel.sum()))


def jpg(x, q=90):
    b = io.BytesIO(); Image.fromarray(x).save(b, "JPEG", quality=q); return b.getvalue()


def png(x):
    b = io.BytesIO(); Image.fromarray(x).save(b, "PNG", optimize=True); return b.getvalue()


uv_out = np.column_stack([uv[:, 0], 1 - uv[:, 1]]).astype("f4")
blob, views, accessors, images = b"", [], [], []


def view(raw, target=None):
    global blob
    blob += b"\0" * (-len(blob) % 4)
    v = {"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw)}
    if target:
        v["target"] = target
    views.append(v); blob += raw
    return len(views) - 1


def acc(arr, ctype, typ, target, bounds=False):
    d = {"bufferView": view(arr.tobytes(), target), "componentType": ctype, "count": len(arr), "type": typ}
    if bounds:
        d["min"], d["max"] = arr.min(0).tolist(), arr.max(0).tolist()
    accessors.append(d)
    return len(accessors) - 1


prim = {"attributes": {"POSITION": acc(pos, 5126, "VEC3", 34962, True),
                       "NORMAL": acc(normals, 5126, "VEC3", 34962),
                       "TEXCOORD_0": acc(uv_out, 5126, "VEC2", 34962)},
        "indices": acc(idx.astype("u4").reshape(-1), 5125, "SCALAR", 34963), "material": 0}


def image(raw, mime):
    images.append({"bufferView": view(raw), "mimeType": mime})
    return {"index": len(images) - 1}


m = {"pbrMetallicRoughness": {"baseColorTexture": image(jpg(color), "image/jpeg")}}
if rough is not None:
    m["pbrMetallicRoughness"]["metallicRoughnessTexture"] = image(jpg(rough), "image/jpeg")
else:
    m["pbrMetallicRoughness"].update(metallicFactor=0.0, roughnessFactor=0.8)
if glow is not None and glow.any():
    m["emissiveTexture"] = image(png(glow), "image/png")
    m["emissiveFactor"] = [1, 1, 1]
m["doubleSided"] = True  # hides the odd pinhole left by simplifying
blob += b"\0" * (-len(blob) % 4)
gltf = {"asset": {"version": "2.0", "generator": "fourfold finish.py"}, "scene": 0,
        "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "meshes": [{"primitives": [prim]}],
        "materials": [m], "textures": [{"source": i} for i in range(len(images))], "images": images,
        "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
j = json.dumps(gltf).encode(); j += b" " * (-len(j) % 4)
with open(a.dst, "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j
            + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
print(a.dst, "faces", len(idx), "MB", round((28 + len(j) + len(blob)) / 1e6, 2))
