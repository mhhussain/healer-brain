"""render.py out.png model.glb [model.glb ...] : one row per model: front, three-quarter,
side, back, the game's high camera, and the same small (as seen in play)."""
import sys
import numpy as np
import trimesh, moderngl
from PIL import Image

ctx = moderngl.create_standalone_context()
prog = ctx.program(vertex_shader="""#version 330
in vec3 p; in vec3 n; in vec2 uv; uniform mat4 mvp; uniform mat3 rot; out vec3 N; out vec2 T;
void main(){ N = rot*n; T = uv; gl_Position = mvp*vec4(p,1.0); }""",
    fragment_shader="""#version 330
in vec3 N; in vec2 T; uniform sampler2D tex; uniform sampler2D em; out vec4 f;
void main(){ vec3 n = normalize(N); if(!gl_FrontFacing) discard;
  float l = 0.85 + 0.35*max(dot(n, normalize(vec3(0.4,0.7,0.6))),0.0);
  f = vec4(texture(tex,T).rgb*l + texture(em,T).rgb*0.6, 1.0); }""")


def load(path):
    out = []
    for g in trimesh.load(path, force="scene").dump():
        m = g.visual.material
        img = getattr(m, "baseColorTexture", None)
        if img is None:
            img = Image.new("RGB", (4, 4), (180, 180, 180))
        img = img.convert("RGB")
        uv = getattr(g.visual, "uv", None)
        if uv is None:
            uv = np.zeros((len(g.vertices), 2))
        tex = ctx.texture(img.size, 3, img.transpose(Image.FLIP_TOP_BOTTOM).tobytes())
        tex.build_mipmaps()
        data = np.hstack([g.vertices, g.vertex_normals, uv]).astype("f4")
        vao = ctx.vertex_array(prog, [(ctx.buffer(data.tobytes()), "3f 3f 2f", "p", "n", "uv")],
                               ctx.buffer(g.faces.astype("i4").tobytes()))
        e = getattr(m, "emissiveTexture", None)
        e = e.convert("RGB") if e is not None else Image.new("RGB", (4, 4))
        glow = ctx.texture(e.size, 3, e.transpose(Image.FLIP_TOP_BOTTOM).tobytes())
        out.append((vao, (tex, glow), g.bounds))
    return out


def view(parts, yaw, pitch, size=600):
    lo = np.min([b[0] for _, _, b in parts], axis=0)
    hi = np.max([b[1] for _, _, b in parts], axis=0)
    c, r = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    R = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    M = np.eye(4)
    M[:3, :3] = R / (r * 0.92)
    M[:3, 3] = -R @ c / (r * 0.92)
    M[2] *= -0.5
    fbo = ctx.simple_framebuffer((size * 2, size * 2))
    fbo.use()
    ctx.enable(moderngl.DEPTH_TEST)
    ctx.clear(0.42, 0.45, 0.47)
    prog["mvp"].write(M.T.astype("f4").tobytes())
    prog["rot"].write(R.T.astype("f4").tobytes())
    for vao, tex, _ in parts:
        tex[0].use(0)
        tex[1].use(1)
        prog['em'].value = 1
        vao.render()
    return Image.frombytes("RGB", fbo.size, fbo.read()).transpose(Image.FLIP_TOP_BOTTOM).resize((size, size), Image.LANCZOS)


out, files = sys.argv[1], sys.argv[2:]
S = 600
sheet = Image.new("RGB", (S * 5 + 200, S * len(files)), (107, 115, 120))
for row, f in enumerate(files):
    parts = load(f)
    for i, (yaw, pitch) in enumerate([(0, 0), (-0.7, 0.1), (-1.5708, 0), (3.1416, 0), (-0.4, 0.9)]):
        im = view(parts, yaw, pitch)
        sheet.paste(im, (i * S, row * S))
    for j, px in enumerate([160, 96]):
        sheet.paste(view(parts, -0.4, 0.9, px), (5 * S + 20, row * S + 60 + j * 220))
sheet.save(out)
