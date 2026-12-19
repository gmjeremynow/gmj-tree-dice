"""Paint per-face images for GM Jeremy's Christmas Tree Dice.

Each face looks like a close-up of a decorated tree: dense evergreen needles,
a gold tinsel garland, a string of glowing multicolor bulbs and a few glass
baubles. A centred cream number sits on a soft shadow so it reads over the
branches. The highest face of each die shows a whole decorated tree with a
star on top, in a snowy night-sky window.

Face layout uses the standard Dice So Nice! meshes (tools/dsn-meshes.json).
Run from the module root:  python3 tools/build_faces.py .
"""
import json, math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
HERE = os.path.dirname(os.path.abspath(__file__))
MESHES = json.load(open(os.path.join(HERE, "dsn-meshes.json")))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
T, SS = 256, 3
W = T * SS

PINE = (14, 52, 30)
NEEDLES = [(22, 78, 42), (30, 96, 52), (40, 112, 60), (18, 66, 36), (56, 128, 70), (26, 88, 58)]
CREAM, INK = (255, 246, 224), (8, 26, 14)
GOLD, GOLD_HI = (224, 178, 64), (255, 232, 150)
BULBS = [(240, 50, 50), (60, 120, 250), (255, 200, 40), (60, 200, 90), (255, 130, 30), (220, 80, 220)]
BAUBLES = [(200, 24, 40), (210, 170, 50), (40, 90, 200), (190, 190, 205), (150, 30, 120)]

LABELS = {
    "d6":   [str(i) for i in range(1, 7)],
    "d8":   [str(i) for i in range(1, 9)],
    "d10":  [str(i) for i in range(1, 10)] + ["0"],
    "d12":  [str(i) for i in range(1, 13)],
    "d20":  [str(i) for i in range(1, 21)],
    "d100": ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"],
}
TREE = {"d6": "6", "d8": "8", "d10": "0", "d12": "12", "d20": "20", "d100": "00"}
MESH_OF = {"d100": "d10"}
DOTTED = {"d8", "d10", "d12", "d20"}


def needles(rng, n=2600):
    img = Image.new("RGB", (W, W), PINE)
    d = ImageDraw.Draw(img)
    # branches: needles fan out down and to the sides from short branch lines
    for _ in range(n):
        x, y = rng.uniform(-20, W + 20), rng.uniform(-20, W + 20)
        side = rng.choice((-1, 1))
        a = math.pi / 2 + side * rng.uniform(0.5, 1.2)
        L = rng.uniform(10, 26) * SS / 2
        d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=rng.choice(NEEDLES), width=rng.choice((2, 3, 3, 4)))
    # soft shading so it doesn't look flat
    ys = np.linspace(0, 1, W)[:, None, None]
    arr = np.asarray(img, float) * (1.08 - 0.25 * ys)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def swag(x0, y0, x1, y1, sag, n=60):
    return [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, n)]

def tinsel(img, pts, rng, w):
    d = ImageDraw.Draw(img)
    d.line(pts, fill=(140, 100, 30), width=int(w * 1.4), joint="curve")
    d.line(pts, fill=GOLD, width=int(w), joint="curve")
    for _ in range(len(pts) * 6):  # shiny strands
        x, y = pts[rng.randrange(len(pts))]
        a = rng.uniform(0, 2 * math.pi); L = rng.uniform(0.3, 0.9) * w
        d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=rng.choice((GOLD_HI, GOLD, (255, 250, 220))), width=2)

def bulbs(img, pts, rng, size, start):
    glow = Image.new("RGB", (W // 4, W // 4), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    d = ImageDraw.Draw(img)
    d.line(pts, fill=(10, 30, 16), width=max(3, int(size * 0.18)), joint="curve")
    marks = []
    for i, k in enumerate(range(4, len(pts) - 2, 9)):
        x, y = pts[k]; col = BULBS[(start + i) % len(BULBS)]
        marks.append((x, y, col))
        r = size * 1.0 / 4
        gd.ellipse([x / 4 - r, y / 4 + size * 0.4 / 4 - r, x / 4 + r, y / 4 + size * 0.4 / 4 + r], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.5 / 4)).resize((W, W), Image.BILINEAR)
    img = Image.fromarray(np.clip(np.asarray(img, float) + np.asarray(glow, float) * 0.5, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for x, y, col in marks:  # C9-style bulb: socket + teardrop
        d.rectangle([x - size * 0.18, y - size * 0.05, x + size * 0.18, y + size * 0.22], fill=(40, 70, 40))
        bulb = [(x + size * 0.32 * math.sin(t) * (1 - 0.35 * (1 - math.cos(t)) / 2),
                 y + size * 0.2 + size * 0.55 * (1 - math.cos(t)) / 2 * 1.4) for t in np.linspace(0, 2 * math.pi, 30)]
        d.polygon(bulb, fill=col)
        light = tuple(min(255, c + 110) for c in col)
        d.ellipse([x - size * 0.1, y + size * 0.35, x + size * 0.03, y + size * 0.55], fill=light)
    return img

def bauble(d, x, y, r, col):
    dark = tuple(int(c * 0.55) for c in col)
    d.ellipse([x - r, y - r, x + r, y + r], fill=dark)
    d.ellipse([x - r * 0.92, y - r * 0.95, x + r * 0.86, y + r * 0.8], fill=col)
    d.ellipse([x - r * 0.55, y - r * 0.6, x - r * 0.15, y - r * 0.25], fill=(255, 255, 255))
    d.rectangle([x - r * 0.25, y - r * 1.22, x + r * 0.25, y - r * 0.9], fill=(200, 170, 90), outline=(90, 70, 30))

def shadow(img, cx, cy, rad, strength=0.55):
    ys, xs = np.mgrid[0:W, 0:W]
    dist = np.hypot(xs - cx, ys - cy) / rad
    k = np.clip(1 - strength * np.exp(-dist ** 2 * 1.2), 0, 1)[..., None]
    return Image.fromarray((np.asarray(img, float) * k).astype(np.uint8))


# ---------------- whole decorated tree (highest face) ----------------
def tree_scene(img, cx, cy, A, rng):
    d = ImageDraw.Draw(img)
    o = max(3, int(A * 0.03))
    d.ellipse([cx - A, cy - A, cx + A, cy + A], fill=(14, 26, 62), outline=GOLD, width=o * 2)
    for _ in range(70):  # snow in the window
        a, rr = rng.uniform(0, 2 * math.pi), A * math.sqrt(rng.uniform(0, 0.9))
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr; s = rng.choice((1.5, 2.5, 3.5)) * SS / 2
        d.ellipse([x - s, y - s, x + s, y + s], fill=(230, 238, 255))
    d.chord([cx - A * 0.97, cy + A * 0.45, cx + A * 0.97, cy + A * 1.3], 180, 360, fill=(236, 242, 252))  # snowy ground
    d.rectangle([cx - A * 0.09, cy + A * 0.5, cx + A * 0.09, cy + A * 0.7], fill=(100, 60, 30))
    tiers = [(-0.62, -0.18, 0.3), (-0.36, 0.14, 0.46), (-0.08, 0.56, 0.62)]
    for y0, y1, w in tiers:
        d.polygon([(cx, cy + y0 * A), (cx + w * A, cy + y1 * A), (cx - w * A, cy + y1 * A)], fill=(30, 110, 56), outline=INK, width=o)
    # garlands and lights
    for (y0, y1, w) in tiers:
        pts = swag(cx - w * A * 0.75, cy + (y1 - 0.14) * A, cx + w * A * 0.75, cy + (y1 - 0.08) * A, A * 0.08, 20)
        d.line(pts, fill=GOLD, width=max(2, int(A * 0.03)))
        for i, (x, y) in enumerate(pts[2::4]):
            col = BULBS[i % len(BULBS)]; r = A * 0.035
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    for i, (x, y) in enumerate(((-0.12, -0.25), (0.15, 0.0), (-0.25, 0.3), (0.3, 0.4), (0.0, 0.18))):
        r = A * 0.055; c = BAUBLES[i % len(BAUBLES)]
        d.ellipse([cx + x * A - r, cy + y * A - r, cx + x * A + r, cy + y * A + r], fill=c, outline=INK)
    # star topper
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = A * (0.17 if i % 2 == 0 else 0.07)
        pts.append((cx + math.cos(a) * r, cy - 0.68 * A + math.sin(a) * r))
    d.polygon(pts, fill=GOLD_HI, outline=(150, 100, 20))
    # presents
    for x, w, h, c in ((-0.48, 0.2, 0.16, (200, 24, 40)), (0.34, 0.22, 0.13, (40, 90, 200)), (0.12, 0.14, 0.1, (210, 170, 50))):
        x0, y1 = cx + x * A, cy + 0.74 * A
        d.rectangle([x0, y1 - h * A, x0 + w * A, y1], fill=c, outline=INK, width=max(2, o // 2))
        d.line([(x0 + w * A / 2, y1 - h * A), (x0 + w * A / 2, y1)], fill=CREAM, width=max(2, o // 2))


# ---------------- helpers ----------------
def bezel(img, px, py, cx, cy):
    dr = ImageDraw.Draw(img)
    pts = np.c_[px, py]; pts = pts[np.argsort(np.arctan2(pts[:, 1] - cy, pts[:, 0] - cx))]
    w = max(3, int(W * 0.01))
    for k, col, ww in ((0.95, INK, w * 2), (0.95, GOLD, w)):
        ring = [((x - cx) * k + cx, (y - cy) * k + cy) for x, y in pts]
        dr.line(ring + [ring[0]], fill=col, width=ww, joint="curve")

def number(img, x, y, text, size):
    f = ImageFont.truetype(FONT, int(size))
    ImageDraw.Draw(img).text((x, y), text, font=f, fill=CREAM, anchor="mm",
                             stroke_width=max(3, int(size * 0.065)), stroke_fill=INK)

def layout(n, mesh):
    edge = 1 if mesh == "d10" else 2
    total = n + edge; per = math.ceil(math.sqrt(total))
    ts = 2 ** math.ceil(math.log2(math.sqrt(total) * 256))
    return edge, per, 256 / ts

def centroid(px, py, cx, cy):
    hp = np.c_[px, py]; hp = hp[np.argsort(np.arctan2(hp[:, 1] - cy, hp[:, 0] - cx))]
    x0, y0 = hp[:, 0], hp[:, 1]; x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
    cr = x0 * y1 - x1 * y0; A = cr.sum() / 2
    return float(((x0 + x1) * cr).sum() / (6 * A)), float(((y0 + y1) * cr).sum() / (6 * A)), hp

def inradius(hp, cx, cy):
    best = 1e9
    for i in range(len(hp)):
        a, b = hp[i], hp[(i + 1) % len(hp)]
        e = b - a; n = np.array([-e[1], e[0]]) / np.linalg.norm(e)
        best = min(best, abs((np.array([cx, cy]) - a) @ n))
    return float(best)

def decorate(img, rng, cx, cy, rin, x0, x1, y0, y1, k):
    """Tinsel above the number, lights below, baubles off to the sides."""
    span = x1 - x0
    t = swag(x0 - span * 0.1, cy - rin * (0.95 + 0.15 * rng.random()), x1 + span * 0.1, cy - rin * (0.85 + 0.15 * rng.random()), rin * 0.3)
    tinsel(img, t, rng, rin * 0.12)
    b = swag(x0 - span * 0.1, cy + rin * (0.45 + 0.15 * rng.random()), x1 + span * 0.1, cy + rin * (0.5 + 0.15 * rng.random()), rin * 0.35)
    img = bulbs(img, b, rng, rin * 0.27, k)
    d = ImageDraw.Draw(img)
    for s in (-1, 1):
        if rng.random() < 0.7:
            bauble(d, cx + s * rin * rng.uniform(0.7, 0.85), cy + rin * rng.uniform(-0.15, 0.15), rin * 0.15, rng.choice(BAUBLES))
    return img


def build(die, seed):
    mesh = MESH_OF.get(die, die); m = MESHES[mesh]
    uv = np.array(m["uv"]).reshape(-1, 2)
    labels = LABELS[die]; edge, per, tuv = layout(len(labels), mesh)
    rng = random.Random(seed)
    faces = {}
    for tri in m["tris"]:
        c = uv[tri].mean(0); col, row = int(c[0] // tuv), int(c[1] // tuv); k = row * per + col
        if k >= edge: faces.setdefault(k, set()).update(tri)
    os.makedirs(f"{OUT}/faces/{die}", exist_ok=True)
    for k, vids in sorted(faces.items()):
        vids = sorted(vids); col, row = k % per, k // per
        px = (uv[vids, 0] - col * tuv) / tuv * W; py = (uv[vids, 1] - row * tuv) / tuv * W
        cx, cy, hp = centroid(px, py, float(px.mean()), float(py.mean()))
        rin = inradius(hp, cx, cy)
        r = float(np.min(np.linalg.norm(np.c_[px, py] - [cx, cy], axis=1)))
        j = k - edge; label = labels[j]
        img = needles(rng)
        if label == TREE[die]:
            tree_scene(img, cx, cy, rin * 0.9, rng)
            bezel(img, px, py, cx, cy)
        else:
            img = decorate(img, rng, cx, cy, rin, float(px.min()), float(px.max()), float(py.min()), float(py.max()), j)
            size = r * (0.6 if len(label) == 1 else 0.46) * (1.2 if mesh == "d10" else 1.0)
            img = shadow(img, cx, cy, size * 1.3, 0.42)
            bezel(img, px, py, cx, cy)
            text = label + ("." if die in DOTTED and label in ("6", "9") else "")
            number(img, cx, cy, text, size)
        img.resize((T, T), Image.LANCZOS).save(f"{OUT}/faces/{die}/{label}.png")
    return len(faces)


def d4_texture():
    rng = random.Random(1225)
    img = needles(rng)
    cx, cy, rin = W * 0.5, W * 0.57, W * 0.2
    img = decorate(img, rng, cx, cy, rin, W * 0.2, W * 0.8, W * 0.2, W * 0.85, 0)
    os.makedirs(f"{OUT}/textures", exist_ok=True)
    img.resize((512, 512), Image.LANCZOS).save(f"{OUT}/textures/d4-pattern.png")


if __name__ == "__main__":
    for i, die in enumerate(LABELS):
        print(die, build(die, 1224 + i * 7), "faces")
    d4_texture()
