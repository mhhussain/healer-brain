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
ap.add_argument("--faces", type=int, default=60000)
ap.add_argument("--size", type=int, default=2048)
ap.add_argument("--eyes", help="y0,y1,halfwidth[,zmin] as shares of the height: tint the pale eye texels there sea-teal and make them glow")
a = ap.parse_args()
np.random.seed(0)

hi = trimesh.load(a.src, force="mesh")
uvh = np.asarray(hi.visual.uv)
mat = hi.visual.material
base = np.asarray(mat.baseColorTexture.convert("RGB"))
mr = mat.metallicRoughnessTexture
mr = np.asarray(mr.convert("RGB")) if mr is not None else None

# weld, simplify, unwrap
pos, inv = np.unique(np.round(hi.vertices, 6), axis=0, return_inverse=True)
faces = inv.reshape(-1)[hi.faces]
if len(faces) > a.faces:
    pos, faces = fast_simplification.simplify(pos.astype("f4"), faces.astype("i4"),
                                              target_reduction=1 - a.faces / len(faces))
low = trimesh.Trimesh(pos, faces, process=False)
normals = np.asarray(low.vertex_normals)
atlas = xatlas.Atlas()
atlas.add_mesh(np.asarray(pos, "f4"), np.asarray(faces, "u4"), np.asarray(normals, "f4"))
pack = xatlas.PackOptions(); pack.resolution = a.size; pack.padding = 4
atlas.generate(pack_options=pack)
vmap, idx, uv = atlas[0]
pos, normals = np.asarray(pos, "f4")[vmap], normals[vmap].astype("f4")

# dense coloured samples of the raw surface
pts, fid = trimesh.sample.sample_surface(hi, 6_000_000)
bary = trimesh.triangles.points_to_barycentric(hi.triangles[fid], pts)
suv = (uvh[hi.faces[fid]] * bary[:, :, None]).sum(1)


def fetch(img, st):
    h, w = img.shape[:2]
    x = np.clip((st[:, 0] % 1.0) * w, 0, w - 1).astype(int)
    y = np.clip((1 - (st[:, 1] % 1.0)) * h, 0, h - 1).astype(int)
    return img[y, x]


NW = 0.004  # keeps the two sides of thin cloth apart
tree = cKDTree(np.nan_to_num(np.hstack([pts, hi.face_normals[fid] * NW])).astype("f4"))

# positions and normals of every texel of the new unwrap
S = a.size
ctx = moderngl.create_standalone_context()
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
    y0, y1, hw = v[:3]
    lo, height = hi.bounds[0][1], hi.bounds[1][1] - hi.bounds[0][1]
    Q = P[::-1, :, :3]
    hsv = np.asarray(Image.fromarray(color).convert("HSV"), "f4") / 255
    pale = (hsv[..., 2] > 0.55) & ((hsv[..., 1] < 0.28) | ((hsv[..., 0] > 0.38) & (hsv[..., 0] < 0.68) & (hsv[..., 1] > 0.3)))
    sel = (pale & mask[::-1] & (Q[..., 1] > lo + y0 * height) & (Q[..., 1] < lo + y1 * height)
           & (np.abs(Q[..., 0]) < hw * height) & (np.abs(Q[..., 0]) > 0.22 * hw * height) & (N[::-1, :, 2] > 0.25))
    if len(v) > 3:
        sel &= Q[..., 2] > v[3] * height
    sel = ndimage.binary_dilation(sel, iterations=1)
    lum = color[sel].mean(1, keepdims=True) / 255
    color = color.copy()
    color[sel] = np.clip(lum * np.array([95, 255, 222]), 0, 255)
    glow = np.where(sel[..., None], color, 0).astype("u1")
    print("eye texels", int(sel.sum()))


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
