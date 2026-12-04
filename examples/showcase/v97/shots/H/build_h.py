"""Shot H composite: 53 frames, 24 fps, 1080x1350. Paths relative to the film folder (run from shots/H with .venv python).
Inputs: art/tt/view_XX.png (model3d turntable, 32 views), rd/out/b_XXX.png (RD bake), ../../build/v4/G.mp4 last frame."""
import sys, math, pathlib, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, N = 1080, 1350, 53
FL = (540, 675)                       # flame = frame centre (iris and next shot centre here)
P1 = 29                               # phase 2 (drops, stain) starts at frame 29 = 1.2 s
OUT = pathlib.Path("out"); OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(7)
ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def sstep(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

views = [np.array(Image.open(f"art/tt/view_{i:02d}.png")).astype(np.float32) / 255 for i in range(32)]
# body centre in the sprite (paper-coloured pixels' centroid; the sprite image centre is the bbox centre incl. handle and base)
v8 = views[8]; pm = (v8[..., 3] > .5) & (abs(v8[..., 0] - 1) < .1) & (abs(v8[..., 1] - .63) < .1)
cy_b, cx_b = [a.mean() for a in np.nonzero(pm)]

# storm plate: dusk-blue gradient + soft clouds (fixed), lightning flash added per frame
yy = np.linspace(0, 1, H)[:, None, None]
top, bot = np.array([34, 52, 118]) / 255, np.array([10, 16, 46]) / 255
bg = top * (1 - yy) + bot * yy
cl = rng.random((H // 30, W // 30)); cl = np.array(Image.fromarray((cl * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))) / 255
bg = np.clip(bg + (cl[..., None] - .5) * np.array([.16, .2, .3]) * 1.0, 0, 1).astype(np.float32)
Gp = Image.open("../../build/v4/G_stills/G_last.png").convert("RGB") if pathlib.Path("../../build/v4/G_stills/G_last.png").exists() else None
if Gp is None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.05", "-i", "../../build/v4/G.mp4", "-frames:v", "1", "out/G_last.png"], check=True)
    Gp = Image.open("out/G_last.png").convert("RGB")
Gp = np.array(Gp).astype(np.float32) / 255

def bez(p0, p1, p2, u): return (1 - u) ** 2 * np.array(p0) + 2 * (1 - u) * u * np.array(p1) + u * u * np.array(p2)

def pose(f):
    """lantern centre (body), scale, view index (float), roll degrees"""
    if f >= P1:
        k = f - P1; settle = math.exp(-k / 5)
        return np.array(FL, float) + [0, 6 * math.sin(k * .5) * settle], 1.15, 8.0, 1.6 * math.sin(k * .55) * settle
    u = f / (P1 - 1)
    e = sstep(0, 1, u) * .5 + u * .5
    c = bez((745, 720), (660, 380), FL, e); sc = bez((1.25, 0), (.78, 0), (1.15, 0), e)[0]
    view = 8 + 32 * (1 - (1 - u) ** 2.3)
    roll = 24 * (1 - u) * math.sin(u * 2.3 * math.pi)
    return c, sc, view, roll

def sprite(view, sc, roll, ctr):
    i0 = int(math.floor(view)) % 32; i1 = (i0 + 1) % 32; t = view - math.floor(view)
    s = views[i0] * (1 - t) + views[i1] * t                          # premultiplied-ish blend of two turntable views
    a = s[..., 3:4]; rgb = s[..., :3]
    # light from within: paper glows near the flame, edges and caps stay deeper (lit lantern, not grey)
    h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w]
    r = np.hypot((X - cx_b) / 330, (Y - cy_b) / 400)
    lit = np.clip(1.28 - .55 * r, .62, 1.3)[..., None]
    rgb = np.clip(rgb * lit + .10 * np.clip(1 - r, 0, 1)[..., None] * np.array([1, .7, .3]), 0, 1)
    im = Image.fromarray((np.dstack([rgb, a]) * 255).astype(np.uint8), "RGBA")
    S = int(1024 * sc); im = im.resize((S, S), Image.LANCZOS).rotate(roll, resample=Image.BICUBIC, center=(cx_b * sc, cy_b * sc))
    return im, (int(ctr[0] - cx_b * sc), int(ctr[1] - cy_b * sc))

def glow(cx, cy, r, col, amt):
    Y, X = np.mgrid[0:H, 0:W]
    g = np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * r * r)).astype(np.float32)
    return g[..., None] * np.array(col, np.float32) * amt

def flame(img, cx, cy, size, flick, power=1.0):
    """bright teardrop flame with white core, additive"""
    L = Image.new("RGB", (W, H)); d = ImageDraw.Draw(L)
    for k, col in ((1.0, (255, 140, 30)), (.72, (255, 200, 80)), (.42, (255, 250, 220))):
        w_, h_ = size * .34 * k, size * 1.0 * k * (1 + .08 * flick)
        pts = [(cx + w_ * math.sin(t) * (1 - .15 * math.cos(t)) * 1.0 + flick * 3 * (1 - math.cos(t)) * .3, cy + h_ * (-math.cos(t)) * .62 + h_ * .28) for t in np.linspace(0, 2 * math.pi, 40)]
        d.polygon(pts, fill=col)
    L = L.filter(ImageFilter.GaussianBlur(float(size) * .035))
    return np.clip(img + np.array(L).astype(np.float32) / 255 * power, 0, 1)

def rain(img, f, density, slow):
    L = Image.new("L", (W, H)); d = ImageDraw.Draw(L)
    r2 = np.random.default_rng(3); n = density
    x0 = r2.random(n) * (W + 600) - 300; y0 = r2.random(n) * H; sp = (.7 + .6 * r2.random(n)) * 60 * slow; ln = 50 + r2.random(n) * 70; al = (60 + r2.random(n) * 120).astype(int)
    for i in range(n):
        y = (y0[i] + sp[i] * f) % (H + 200) - 100; x = x0[i] - (y - y0[i]) * 0 - .35 * (y)
        d.line([(x, y), (x - .35 * ln[i], y + ln[i])], fill=int(al[i]), width=2)
    a = np.array(L, np.float32)[..., None] / 255 * .9
    return img * (1 - a) + np.array([.7, .8, 1.0], np.float32) * a

def load_stain(k):
    """RD B-field (frame k of the bake) -> stain amount in screen space, 0..1"""
    fp = pathlib.Path(f"rd/out/b_{min(k, 29):03d}.png")
    a = np.array(Image.open(fp)).astype(np.float32); v = (a[..., 0] * 256 + a[..., 1]) / 65535   # B/0.4
    B = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8), "L")
    blob = np.array(B.filter(ImageFilter.GaussianBlur(3.2)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255   # area covered
    fine = np.array(B.resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    area = ss(.10, .34, blob)
    return np.clip(area * (.78 + .30 * fine), 0, 1)

STAIN_END = 45      # frame the stain reaches the flame
def wet_paper(img, stain, f):
    if stain is None: return img
    m = stain[..., None]
    edge = np.clip(np.abs(np.gradient(stain, axis=0)) + np.abs(np.gradient(stain, axis=1)), 0, 1)[..., None] * 9
    dark = img * np.array([.28, .22, .26], np.float32) + np.array([.015, .02, .06], np.float32)   # soaked paper: dark, cool, translucent
    out = img * (1 - m * .9) + dark * (m * .9)
    return np.clip(out + edge * np.array([.35, .22, .12], np.float32) * (1 - m) * .8, 0, 1)

def iris(img, f, dot):
    t0, t1 = 43, 52
    if f < t0: return img
    u = (f - t0) / (t1 - t0)
    R = 1000 * (1 - u) ** 2.2 if u < 1 else 0
    Y, X = np.mgrid[0:H, 0:W]; d = np.hypot(X - FL[0], Y - FL[1])
    mask = ss(R - 3, R + 3, d) if R > 0 else np.ones_like(d)
    out = img * (1 - mask[..., None])
    if f == 52:       # closed iris: black, one tiny lit lantern dot at the centre
        out = np.zeros_like(img)
        out += glow(FL[0], FL[1], 16, (1, .55, .15), .9) + glow(FL[0], FL[1], 5.5, (1, .95, .8), 1.0)
    return np.clip(out, 0, 1)

NOIRIS = False; STAIN_K = None
def render(f, stain_k):
    c, sc, view, roll = pose(f)
    flash = 0.55 * math.exp(-((f - 6) / 1.8) ** 2) + .35 * math.exp(-((f - 22) / 1.2) ** 2) if f < P1 else .12 * math.exp(-((f - 33) / 1.5) ** 2)
    img = np.clip(bg * (1 + flash * 1.6) + flash * .12, 0, 1)
    ps = 1.0 if f >= 8 else 0.0
    # painted G frame fades out, zooming away (continuity from the swing)
    if f < 10:
        al = 1 - sstep(0, 9, f); z = 1 + .03 * f
        im = Image.fromarray((Gp * 255).astype(np.uint8)).resize((int(W * z), int(H * z)), Image.BICUBIC)
        ox, oy = int((im.width - W) * .69), int((im.height - H) * .5); im = im.crop((ox, oy, ox + W, oy + H)).filter(ImageFilter.GaussianBlur(f * .9))
        img = img * (1 - al) + np.array(im).astype(np.float32) / 255 * al
    # halo
    halo_a = .55 * sstep(0, 5, f) + .15
    img = np.clip(img + glow(c[0], c[1], 330 * sc, (1, .5, .12), halo_a * .55), 0, 1)
    wet = None
    if f >= P1: wet = load_stain(f - P1 if STAIN_K is None else STAIN_K)
    # lantern sprite
    im, pos = sprite(view, sc, roll, c)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); layer.paste(im, pos, im)
    L = np.array(layer).astype(np.float32) / 255; a = L[..., 3:4] * sstep(0, 4, f)
    body = L[..., :3]
    if wet is not None: body = wet_paper(body, wet, f)
    img = img * (1 - a) + body * a
    # flame glow inside the paper
    fs = 150 * sc / 1.15; alive = 1.0
    if wet is not None:
        reach = sstep(STAIN_END - 14, STAIN_END, f - 0)      # flame dims as the stain closes in
        alive = 1 - .45 * reach
    cx, cy = c[0], c[1] + 20 * sc
    flick = math.sin(f * 1.9) * .6 + math.sin(f * 4.1) * .4
    img = np.clip(img + glow(cx, cy, 120 * sc, (1, .62, .18), .55 * alive) * a, 0, 1)
    img = flame(img, cx, cy - 10 * sc, fs * (.75 + .25 * alive), flick, .95 * alive * sstep(0, 5, f))
    # drops on paper (phase 2)
    if f >= P1:
        k = f - P1
        from rd_seeds import D
        L2 = Image.new("RGB", (W, H)); dd = ImageDraw.Draw(L2)
        for dx, dy, fr in D:
            age = k - fr
            if 0 <= age < 7:
                r = 6 + age * 5; al = (1 - age / 7)
                dd.ellipse([540 + dx - r, 675 + dy - r * .6, 540 + dx + r, 675 + dy + r * .6], outline=(int(200 * al), int(225 * al), int(255 * al)), width=3)
        img = np.clip(img + np.array(L2.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255 * .9, 0, 1)
    img = rain(img, f, 260 if f < P1 else 200, .45 if f < P1 else .6)
    if not NOIRIS: img = iris(img, f, None)
    return (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "stainlast":
        NOIRIS = True; STAIN_K = 23
        Image.fromarray(render(46, 0)).save(OUT / "stain_last.png"); sys.exit()
    fr = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(N)
    for f in fr: Image.fromarray(render(f, f - P1)).save(OUT / f"f_{f:03d}.png")
