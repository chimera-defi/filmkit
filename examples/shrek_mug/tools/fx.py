# helpers: noise, warps, colour, text. All frames float32 HxWx3 in 0..1 at 1280x720.
import math, io, functools, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi

W, H = 1280, 720
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
FD = "/usr/share/fonts/truetype/dejavu/"
@functools.lru_cache(None)
def font(sz, bold=True, mono=False):
    n = "DejaVuSansMono-Bold.ttf" if mono and bold else "DejaVuSansMono.ttf" if mono else "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(FD + n, sz)
@functools.lru_cache(None)
def cjk(sz):
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", sz, index=2)

# ---- noise (periodic, so np.roll scrolls it without seams)
@functools.lru_cache(None)
def _grid(scale, seed):
    r = np.random.RandomState(seed)
    gw, gh = W // scale, H // scale
    g = r.rand(gh, gw).astype(np.float32)
    g = np.pad(g, ((1, 3), (1, 3)), "wrap")
    im = Image.fromarray(g, "F").resize(((gw + 4) * scale, (gh + 4) * scale), Image.BICUBIC)
    return np.asarray(im)[scale:scale + H, scale:scale + W].copy()
def nz(scale, seed, ox=0, oy=0):
    n = _grid(scale, seed)
    return np.roll(n, (int(oy) % H, int(ox) % W), (0, 1))
def fbm(t, seed=0, sp=30):
    return (0.55 * nz(80, seed, t * sp, t * sp * .4) + 0.3 * nz(40, seed + 1, -t * sp * 1.3, t * sp) + 0.15 * nz(16, seed + 2, t * sp * 2, -t * sp))

# ---- colour
def lum(a): return a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114
def hue(a, ang):
    c, s = math.cos(ang), math.sin(ang)
    m = np.array([[.299 + .701 * c + .168 * s, .587 - .587 * c + .330 * s, .114 - .114 * c - .497 * s],
                  [.299 - .299 * c - .328 * s, .587 + .413 * c + .035 * s, .114 - .114 * c + .292 * s],
                  [.299 - .300 * c + 1.25 * s, .587 - .588 * c - 1.05 * s, .114 + .886 * c - .203 * s]], np.float32)
    return np.clip(a @ m.T, 0, 1)
def sat(a, k):
    l = lum(a)[..., None]
    return np.clip(l + (a - l) * k, 0, 1)
def gmap(l, stops):
    """gradient map: l in 0..1 -> rgb through [(pos, (r,g,b))...]"""
    p = np.array([s[0] for s in stops], np.float32); c = np.array([s[1] for s in stops], np.float32)
    return np.stack([np.interp(l, p, c[:, i]) for i in range(3)], -1).astype(np.float32)
def rainbow(x):
    x = np.asarray(x, np.float32)
    return np.stack([.5 + .5 * np.cos(6.2832 * (x + k / 3.)) for k in (0, 1, 2)], -1).astype(np.float32)
def solid(c): return np.ones((H, W, 3), np.float32) * np.array(c, np.float32)
def vgrad(c1, c2):
    t = (YY / H)[..., None]; return np.array(c1, np.float32) * (1 - t) + np.array(c2, np.float32) * t
def over(bg, rgb, a):
    a = a[..., None] if a.ndim == 2 else a
    return bg * (1 - a) + rgb * a
def screen(a, b): return 1 - (1 - a) * (1 - b)
def blur(a, s):
    return ndi.gaussian_filter(a, (s, s, 0) if a.ndim == 3 else s)
def vignette(a, k=0.5, p=2.0):
    r = np.sqrt(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2)
    return a * (1 - k * np.clip(r / 1.3, 0, 1) ** p)[..., None]
def remap(a, mx, my):
    """bilinear sample a at (mx,my) pixel coords; edge clamp"""
    mx = np.clip(mx, 0, W - 1.001); my = np.clip(my, 0, H - 1.001)
    x0 = mx.astype(np.int32); y0 = my.astype(np.int32); fx = (mx - x0)[..., None]; fy = (my - y0)[..., None]
    x1 = x0 + 1; y1 = y0 + 1
    return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy) + a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy)
def warp(a, dx, dy): return remap(a, XX + dx, YY + dy)
def pix(a, bs):
    h, w = H // bs, W // bs
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BOX)
    return im
def pixelate(a, bs, levels=None):
    im = pix(a, bs).resize((W, H), Image.NEAREST)
    return np.asarray(im, np.float32) / 255
def jpeg(a, q):
    b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(b, "JPEG", quality=q); b.seek(0)
    return np.asarray(Image.open(b).convert("RGB"), np.float32) / 255
def to_img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def from_img(im): return np.asarray(im.convert("RGB"), np.float32) / 255
def shift_ch(a, dx, dy=0):
    o = a.copy()
    o[..., 0] = np.roll(a[..., 0], (int(dy), int(dx)), (0, 1)); o[..., 2] = np.roll(a[..., 2], (-int(dy), -int(dx)), (0, 1))
    return o
def edges(a):
    l = lum(a) if a.ndim == 3 else a
    return np.hypot(ndi.sobel(l, 0), ndi.sobel(l, 1))
def posterize(a, n): return np.floor(np.clip(a, 0, .9999) * n) / (n - 1)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + .5) / 16

# ---- text (draws onto a float frame)
def text(a, s, xy, sz, fill=(1, 1, 1), stroke=0, sfill=(0, 0, 0), bold=True, anchor="mm", mono=False, f=None):
    im = to_img(a); d = ImageDraw.Draw(im)
    d.text(xy, s, font=f or font(sz, bold, mono), fill=tuple(int(c * 255) for c in fill), anchor=anchor,
           stroke_width=stroke, stroke_fill=tuple(int(c * 255) for c in sfill))
    return from_img(im)
def draw(a, fn):
    """fn(ImageDraw) mutates a PIL copy of a"""
    im = to_img(a); fn(ImageDraw.Draw(im)); return from_img(im)
def drawA(a, fn, mode="RGBA"):
    """draw RGBA shapes with alpha on top of a"""
    im = to_img(a).convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(ov))
    return from_img(Image.alpha_composite(im, ov).convert("RGB"))
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def rnd(*k): return np.random.RandomState(zlib.crc32(repr(k).encode()) % (2 ** 31))
