"""Preview of the d4 using the real Dice So Nice! d4 UVs: each face samples the
pattern texture through its own tile triangle; numbers are approximated."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
m = json.load(open(os.path.join(HERE, "dsn-meshes.json")))["d4"]
pos = np.array(m["pos"]).reshape(-1, 3); uv = np.array(m["uv"]).reshape(-1, 2)
tex = np.array(Image.open(os.path.join(HERE, "..", "textures", "d4-pattern.png")).convert("RGB")) / 255
TS = tex.shape[0]
FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
EDGE = np.array([0x1a, 0x4a, 0x2c]) / 255
faces = m["tris"][:4]
def rot(ax, ay):
    cx, sx, cy, sy = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay)
    return np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
def render(ax, ay, size=300):
    P = pos @ rot(ax, ay).T; P /= np.abs(P[np.array(faces).ravel()]).max(); P *= size * 0.42
    img = np.zeros((size, size, 3)) + 0.12; z = np.full((size, size), -1e9)
    L = np.array([0.3, -0.5, 0.8]); L /= np.linalg.norm(L)
    for f in faces:
        a, b, c = P[f]; n = np.cross(b - a, c - a)
        if n[2] <= 0: continue
        shade = 0.5 + 0.5 * max(n / np.linalg.norm(n) @ L, 0)
        tu = uv[f]; tile = np.floor(tu.mean(0) / 0.25)
        fr = (tu - tile * 0.25) / 0.25
        ys, xs = np.mgrid[0:size, 0:size]; X = xs - size / 2 + .5; Y = -(ys - size / 2 + .5)
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
        w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d; w2 = 1 - w0 - w1
        ins = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); Z = w0 * a[2] + w1 * b[2] + w2 * c[2]; upd = ins & (Z > z)
        t = w0[..., None] * fr[0] + w1[..., None] * fr[1] + w2[..., None] * fr[2]
        tx = np.clip((t[..., 0] * TS).astype(int), 0, TS - 1); ty = np.clip((t[..., 1] * TS).astype(int), 0, TS - 1)
        img[upd] = tex[ty, tx][upd] * shade; z[upd] = Z[upd]
        edge = ins & ((w0 < 0.03) | (w1 < 0.03) | (w2 < 0.03)) & upd
        img[edge] = EDGE
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(out)
    f = ImageFont.truetype(FONT, 26)
    for fc in faces:
        a, b, c = P[fc]
        if np.cross(b - a, c - a)[2] <= 0: continue
        cen = (a + b + c) / 3
        for v in (a, b, c):
            q = v * 0.72 + cen * 0.28
            d.text((q[0] + size / 2, -q[1] + size / 2), "•", font=f, fill="#fcf2de", anchor="mm")
    return out
o = Image.new("RGB", (600, 300), (30, 30, 30)); o.paste(render(-0.5, 0.7), (0, 0)); o.paste(render(0.9, 2.1), (300, 0)); o.save(sys.argv[1])
