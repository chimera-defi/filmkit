"""Code looks for any subject: fn(rgb, al, t=0, seed=0) -> float32 HxWx3 in 0..1. numpy + Pillow only.
Lifted from examples/shrek_mug/tools (styles_fx, renderers, fx); sizes read from the input (constants were for 1280x720).
CLI: python -m filmkit.looks_fx NAME in.png out.png [t]   |   python -m filmkit.looks_fx --list"""
import io, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from .safeio import atomic_replace

F = np.float32
def _c(*v): return np.array(v, F)
def _yx(a): h, w = a.shape[:2]; return np.mgrid[0:h, 0:w].astype(F)
def _k(a): return a.shape[0] / 720.0                       # size scale vs the 720p originals
def lum(a): return a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114
def sat(a, k): l = lum(a)[..., None]; return np.clip(l + (a - l) * k, 0, 1)
def _u8(a): return (np.clip(a, 0, 1) * 255).astype(np.uint8)
def _rng(seed, k=0): return np.random.RandomState((seed * 7919 + int(k)) % (2 ** 31))
def over(bg, rgb, al): return bg * (1 - al[..., None]) + rgb * al[..., None]
def screen(a, b): return 1 - (1 - a) * (1 - b)
def posterize(a, n): return np.floor(np.clip(a, 0, .9999) * n) / (n - 1)
def hue(a, ang):
    c, s = math.cos(ang), math.sin(ang)
    m = np.array([[.299 + .701 * c + .168 * s, .587 - .587 * c + .330 * s, .114 - .114 * c - .497 * s],
                  [.299 - .299 * c - .328 * s, .587 + .413 * c + .035 * s, .114 - .114 * c + .292 * s],
                  [.299 - .300 * c + 1.25 * s, .587 - .588 * c - 1.05 * s, .114 + .886 * c - .203 * s]], F)
    return np.clip(a @ m.T, 0, 1)
def gmap(l, stops):
    p = [s[0] for s in stops]; c = np.array([s[1] for s in stops], F)
    return np.stack([np.interp(l, p, c[:, i]) for i in range(3)], -1).astype(F)
def vgrad(like, c1, c2): t = (_yx(like)[0] / like.shape[0])[..., None]; return _c(*c1) * (1 - t) + _c(*c2) * t
def blur(a, s):
    if s <= 0: return a
    if a.ndim == 2: return np.asarray(Image.fromarray(_u8(a)).filter(ImageFilter.GaussianBlur(s)), F) / 255
    ch = [np.asarray(Image.fromarray(_u8(a[..., i])).filter(ImageFilter.GaussianBlur(s)), F) / 255 for i in range(a.shape[-1])]
    return np.stack(ch, -1)
def vignette(a, k=.5, p=2.0):
    y, x = _yx(a); h, w = a.shape[:2]
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    return a * (1 - k * np.clip(r / 1.3, 0, 1) ** p)[..., None]
def remap(a, mx, my):
    h, w = a.shape[:2]; mx = np.clip(mx, 0, max(0, w - 1.001)); my = np.clip(my, 0, max(0, h - 1.001))
    x0 = mx.astype(np.int32); y0 = my.astype(np.int32); fx = (mx - x0)[..., None]; fy = (my - y0)[..., None]
    x1 = np.minimum(x0 + 1, w - 1); y1 = np.minimum(y0 + 1, h - 1)
    return a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy) + a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy
def shift_ch(a, dx, dy=0):
    o = a.copy(); o[..., 0] = np.roll(a[..., 0], (int(dy), int(dx)), (0, 1)); o[..., 2] = np.roll(a[..., 2], (-int(dy), -int(dx)), (0, 1)); return o
def _premul(rgb, al): return np.dstack([rgb * al[..., None], al])
def _warp(rgb, al, mx, my): return remap(_premul(rgb, al), mx, my)
def _unpremul(w): return w[..., :3] / np.maximum(w[..., 3:], 1e-4)
def nz(like, scale, seed, ox=0, oy=0):
    """seeded periodic value noise 0..1 (bicubic over a random grid), scrolled by ox,oy px"""
    h, w = like.shape[:2]; sc = max(2, int(scale * h / 720)); gw, gh = max(2, w // sc), max(2, h // sc)
    g = np.pad(np.random.RandomState(seed % (2 ** 32)).rand(gh, gw).astype(F), ((1, 3), (1, 3)), "wrap")
    n = np.asarray(Image.fromarray(g, "F").resize(((gw + 4) * sc, (gh + 4) * sc), Image.BICUBIC))[sc:sc + h, sc:sc + w]
    n = np.pad(n, ((0, max(0, h - n.shape[0])), (0, max(0, w - n.shape[1]))), "edge")
    return np.roll(n, (int(oy * _k(like)) % h, int(ox * _k(like)) % w), (0, 1))
def fbm(like, t, seed=0, sp=30):
    return .55 * nz(like, 80, seed, t * sp, t * sp * .4) + .3 * nz(like, 40, seed + 1, -t * sp * 1.3, t * sp) + .15 * nz(like, 16, seed + 2, t * sp * 2, -t * sp)
def _pix(a, bs):
    bs = max(1, int(round(bs * _k(a)))); h, w = a.shape[:2]
    return Image.fromarray(_u8(a)).resize((max(1, w // bs), max(1, h // bs)), Image.BOX)
def _up(small, like):
    return np.asarray(Image.fromarray(_u8(small)).resize((like.shape[1], like.shape[0]), Image.NEAREST), F) / 255
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], F) + .5) / 16
def quant(a, pal, dither=.08):
    a = a + (BAYER[np.arange(a.shape[0])[:, None] % 4, np.arange(a.shape[1])[None] % 4] - .5)[..., None] * dither
    return pal[((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1)]
def _jpeg(a, q):
    b = io.BytesIO(); Image.fromarray(_u8(a)).save(b, "JPEG", quality=q); b.seek(0)
    return np.asarray(Image.open(b).convert("RGB"), F) / 255
def _box1d(a, n):
    c = np.cumsum(np.pad(a, ((0, 0), (n // 2 + 1, n - n // 2 - 1), (0, 0)), "edge"), 1)
    return (c[:, n:] - c[:, :-n]) / n

PAL8 = np.array([[0, 0, 0], [29, 43, 83], [126, 37, 83], [0, 135, 81], [171, 82, 54], [95, 87, 79], [194, 195, 199], [255, 241, 232],
                 [255, 0, 77], [255, 163, 0], [255, 236, 39], [0, 228, 54], [41, 173, 255], [131, 118, 156], [255, 119, 168], [255, 204, 170]], F) / 255
PALDOOM = np.array([[0, 0, 0], [.2, .05, .02], [.4, .1, .05], [.6, .15, .08], [.8, .2, .1], [1, .35, .1], [1, .6, .1], [1, .9, .3],
                    [.35, .25, .15], [.55, .42, .25], [.9, .8, .6], [.1, .3, .1]], F)
FIRE = [(0, (0, 0, 0)), (.2, (.45, 0, 0)), (.5, (.9, .25, 0)), (.8, (1, .75, .1)), (1, (1, 1, .8))]
RAMP = " .'`,:;-~=+*ixtfLCGO08#@"

def halftone(rgb, al, t=0.0, seed=0):
    """cream paper, cyan 15 / magenta 75 / yellow 0 degree dot screens, 8 px pitch, dot radius from channel density"""
    yy, xx = _yx(al); p = max(2.0, 8.0 * _k(al)); f = np.ones(rgb.shape, F) * _c(.94, .91, .82)
    f = f * (.96 + .04 * nz(al, 4, 9 + seed))[..., None]
    for c, (ang, ink) in enumerate([(15, (0, .62, .82)), (75, (.9, .05, .55)), (0, (1, .88, 0))]):
        th = math.radians(ang + 3 * math.sin(t * 5)); u = xx * math.cos(th) + yy * math.sin(th); v = -xx * math.sin(th) + yy * math.cos(th)
        d = np.hypot((u / p) % 1 - .5, (v / p) % 1 - .5)
        dots = (d < np.sqrt(np.clip((1 - rgb[..., c]) * al, 0, 1)) * .62).astype(F)
        f = f * (1 - dots[..., None] * (1 - _c(*ink)) * .95)
    return f * (1 - (np.clip((.28 - lum(rgb)) * 4, 0, 1) * al)[..., None] * .8)

def dither(rgb, al, t=0.0, seed=0):
    """1-bit ink-green on pale paper, 3 px blocks, 8x8 Bayer threshold"""
    px = max(1, int(round(3 * _k(al)))); h, w = al.shape
    l = np.clip((lum(rgb) * al + (1 - al)) * 1.15 + .06, 0, 1)
    sm = np.asarray(Image.fromarray(_u8(l)).resize((max(1, w // px), max(1, h // px)), Image.BOX), F) / 255
    b = np.array([[0, 2], [3, 1]], F)
    for _ in range(2): b = np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])
    th = np.tile((b + .5) / 64., (sm.shape[0] // 8 + 1, sm.shape[1] // 8 + 1))[:sm.shape[0], :sm.shape[1]]
    big = _up((sm > th + .02 * math.sin(t * 9 + seed)).astype(F), al)[..., None]
    return _c(.04, .08, .05) * (1 - big) + _c(.9, .94, .86) * big

def ascii(rgb, al, t=0.0, seed=0):
    """terminal-green 23-glyph ramp in 7x12 cells over near-black, source colour kept under each glyph (tint .55)"""
    cw, ch = max(3, round(7 * _k(al))), max(5, round(12 * _k(al))); h, w = al.shape; R, C = max(1, h // ch), max(1, w // cw)
    try: fnt = ImageFont.load_default(size=ch)
    except TypeError: fnt = ImageFont.load_default()
    atlas = []
    for g in RAMP:
        im = Image.new("L", (cw, ch), 0); ImageDraw.Draw(im).text((cw / 2, ch / 2), g, font=fnt, fill=255, anchor="mm"); atlas.append(np.asarray(im, F) / 255)
    atlas = np.stack(atlas)
    def pad(x):
        y = x[:R * ch, :C * cw]
        if y.shape[:2] != (R * ch, C * cw):
            y = np.pad(y, ((0, R * ch - y.shape[0]), (0, C * cw - y.shape[1])) + ((0, 0),) * (x.ndim - 2), "edge")
        return y
    al_, rgb_ = pad(al), pad(rgb)
    a = al_.reshape(R, ch, C, cw).mean((1, 3)); col = (rgb_ * al_[..., None]).reshape(R, ch, C, cw, 3).mean((1, 3)) / (a[..., None] + 1e-4)
    l = np.clip(lum(col) ** .4 * 1.9, 0, 1) + .12 * (nz(al, 16, 5, t * 40, t * 25)[:R, :C] - .5)
    idx = np.clip(l * (len(RAMP) - 1), 1, len(RAMP) - 1).astype(int); idx = np.where(a > .35, idx, 0)
    m = atlas[idx].transpose(0, 2, 1, 3).reshape(R * ch, C * cw)
    cc = np.clip(col * 1.35, 0, 1) * .45 + _c(.15, 1, .45) * .55 * np.clip(l[..., None] * 1.5 + .3, 0, 1)
    cc = np.repeat(np.repeat(cc, ch, 0), cw, 1)
    f = np.ones((h, w, 3), F) * _c(0, .03, .012); hh, ww = min(h, R * ch), min(w, C * cw)
    f[:hh, :ww] = over(f[:hh, :ww], cc[:hh, :ww], m[:hh, :ww])
    return f

def pixel8(rgb, al, t=0.0, seed=0):
    """sky-blue gradient with drifting clouds and green ground, 5 px blocks, 16-colour palette, 4x4 Bayer dither"""
    h, w = al.shape; yy, xx = _yx(al); bg = vgrad(al, (.2, .5, 1), (.7, .9, 1)); k = _k(al)
    im = Image.fromarray(_u8(bg)).convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i in range(5):
        x = ((i * 300 - t * 60 * (1 + i % 2)) % (w + 300 * k)) - 150 * k; y = (90 + i * 70) * k
        d.ellipse([x - 90 * k, y - 30 * k, x + 90 * k, y + 30 * k], fill=(255, 255, 255, 255)); d.ellipse([x - 40 * k, y - 55 * k, x + 60 * k, y + 20 * k], fill=(255, 255, 255, 255))
    bg = np.asarray(Image.alpha_composite(im, ov).convert("RGB"), F) / 255; bg[int(h * .88):] = _c(.1, .6, .2)
    small = np.asarray(_pix(over(bg, rgb, al), 5), F) / 255
    return _up(quant(small, PAL8, .14), al)

def pixeldoom(rgb, al, t=0.0, seed=0):
    """rising fire gradient (black-red-yellow), reddened subject, 4 px blocks, 12-colour hell palette, grey floor strip"""
    yy, _ = _yx(al); h = al.shape[0]
    heat = np.clip(1.5 * (yy / h) ** 1.4 + (nz(al, 16, 181 + seed, 0, -t * 260) - .5) * 1.1 + (nz(al, 8, 182 + seed, t * 20, -t * 400) - .5) * .5 - .25, 0, 1)
    f = over(gmap(heat, FIRE), rgb * _c(1.2, .6, .5), al)
    out = _up(quant(np.asarray(_pix(f, 4), F) / 255, PALDOOM, .12), al)
    out[int(h * .86):] = _c(.25, .2, .18); out[int(h * .86):int(h * .86) + max(1, int(4 * _k(al)))] = .05
    return out

def vhs(rgb, al, t=0.0, seed=0):
    """navy-violet field, torn row bands, red/blue channel split, scanlines, rolling noise bar, tape grain"""
    h, w = al.shape; yy, _ = _yx(al); k = _k(al); kk = int(t * 24); r = _rng(seed, kk)
    out = over(vgrad(al, (.06, .06, .18), (.12, .05, .2)) + nz(al, 4, 7 + seed, t * 400, 0)[..., None] * .12, rgb, al)
    for _ in range(7):
        bh = max(1, int(r.randint(6, 60) * k)); y = r.randint(0, max(1, h - bh)); s = int(r.randn() * 60 * k * (1 + 2 * (r.rand() > .7)))
        out[y:y + bh] = np.roll(out[y:y + bh], s, 1)
    out = sat(shift_ch(out, max(1, int(9 * k))), .8) * _c(.9, 1.0, 1.15)
    yb = int(((t * 160 * k) % (h + 100 * k)) - 50 * k); nb = max(1, int(40 * k)); y0, y1 = max(0, yb), min(h, yb + nb)
    if y0 < y1: out[y0:y1] += .35 * nz(al, 4, 9 + seed, kk * 200, 0)[y0:y1, :, None]
    out *= (.8 + .2 * (yy % max(2, 4 * k) < max(1, 2 * k)))[..., None]
    return np.clip(out + (r.rand(h, w, 1).astype(F) - .5) * .25, 0, 1)

def noir(rgb, al, t=0.0, seed=0):
    """true grey, contrast up, sweeping venetian-blind shadow stripes, moving spotlight, film grain, closing vignette"""
    yy, xx = _yx(al); h, w = al.shape; k = _k(al); g = lum(rgb)
    band = ((yy + xx * .35 - t * 80 * k) % (60 * k)) < 28 * k
    sub = np.clip((np.dstack([g] * 3) - .5) * 1.5 + .62, 0, 1) * np.where(band, 1.0, .35)[..., None]
    n = fbm(al, t, 101 + seed, 12)
    bg = np.clip(np.ones((h, w, 3), F) * .02 + np.exp(-((xx - w * .5 - 150 * k * math.sin(t)) ** 2) / (2 * (220 * k) ** 2))[..., None] * n[..., None] * .45, 0, 1)
    f = over(bg * np.where(band, 1, .25)[..., None], sub, al)
    return np.clip(vignette(f + (_rng(seed, int(t * 24)).rand(h, w, 1).astype(F) - .5) * .12, .6), 0, 1).astype(F)

def found(rgb, al, t=0.0, seed=0):
    """night-vision green, spotlight beam falloff, breathing focus blur, grain, near-black field"""
    h, w = al.shape; yy, xx = _yx(al); k = _k(al); f = over(np.ones((h, w, 3), F) * _c(.01, .02, .01), rgb, al)
    g = lum(blur(f, (1 + 7 * abs(math.sin(t * 2.6))) * .3 * k))
    beam = np.exp(-(((xx - w * (.5 + .08 * math.sin(t * 3))) / (480 * k)) ** 2 + ((yy - h * .5) / (330 * k)) ** 2))
    g = np.clip(g * .85 * (.2 + beam), 0, 1)
    return np.clip(np.dstack([g * .35, g, g * .4]) + (_rng(seed, int(t * 24)).rand(h, w, 1).astype(F) - .5) * .3, 0, 1)

def holo(rgb, al, t=0.0, seed=0):
    """black-blue dot grid, iridescent rainbow from luma, 22% flicker with dropout, row glitches, scanlines, bloom"""
    h, w = al.shape; yy, xx = _yx(al); k = _k(al); r = _rng(seed, int(t * 24)); l = lum(rgb)
    bg = np.ones((h, w, 3), F) * _c(0, .02, .05) + (np.sin(xx * .05 / k) * np.sin(yy * .05 / k) > .97)[..., None] * _c(0, .4, .6)
    x = (l * 1.5 + yy / (500 * k) - t * .5)[..., None] + np.array([0, 1 / 3., 2 / 3.], F)
    iri = (.5 + .5 * np.cos(6.2832 * x)).astype(F)
    gy = np.gradient(l, axis=0) if h > 1 else np.zeros_like(l); gx = np.gradient(l, axis=1) if w > 1 else np.zeros_like(l); e = np.hypot(gx, gy)
    c = np.clip(iri * (.4 + l[..., None]) + e[..., None] * .02 * _c(0, 1, 1), 0, 1)
    a = al * (.78 + .15 * math.sin(t * 40) + (r.rand() > .9) * -.4); out = np.dstack([c, a])
    for _ in range(6):
        bh = max(1, int(r.randint(8, 50) * k)); y = r.randint(0, max(1, h - bh)); out[y:y + bh] = np.roll(out[y:y + bh], int(r.randn() * 45 * k), 1)
    f = over(bg, out[..., :3], np.clip(out[..., 3], 0, 1))
    f = f * (.7 + .3 * (yy % max(2, 3 * k) < max(1, 1.5 * k)))[..., None]
    return np.clip(screen(f, blur(f, 6 * k) * .6), 0, 1).astype(F)

def vaporwave(rgb, al, t=0.0, seed=0):
    """purple-to-pink sky, striped yellow-magenta sun, cyan perspective grid floor, channel split and scanlines"""
    h, w = al.shape; yy, xx = _yx(al); k = _k(al); bg = vgrad(al, (.1, .02, .3), (1, .3, .6)); hz = int(h * .62)
    cx, cy, R = w * .5, h * .5, 230 * k
    sun = (np.hypot(xx - cx, yy - cy) < R) & (yy < hz)
    bands = (((yy - cy) / (14 * k) + t * 1.5) % 3 < (1 + ((yy - cy) / R).clip(0, 1) * 2))
    bg = over(bg, gmap(((yy - (cy - R)) / (2 * R)).clip(0, 1), [(0, (1, .9, .2)), (1, (1, .1, .6))]), (sun & ((yy < cy - 5 * k) | bands)).astype(F))
    z = 1 / np.maximum((yy - hz) / max(1, h - hz), 1e-3); gx = (xx - w / 2) * z / (300 * k); gz = z + t * 3
    line = np.maximum(np.abs((gx % 1) - .5) < .02 * z, np.abs((gz % 1) - .5) < .03 * np.minimum(z, 5) * .4)
    fl = vgrad(al, (.15, 0, .3), (.4, 0, .5)) + line[..., None] * _c(0, .9, 1) * np.clip(1.2 / z ** .35, 0, 1)[..., None]
    f = over(np.where((yy >= hz)[..., None], fl, bg), rgb, al)
    return np.clip(shift_ch(f, max(1, int(5 * k))) * (.9 + .1 * (yy % max(2, 3 * k) < max(1, 2 * k)))[..., None], 0, 1).astype(F)

def deepfried(rgb, al, t=0.0, seed=0):
    """orange sunburst rays, contrast x2.2, saturation x2.4, posterize 7, JPEG quality 6"""
    h, w = al.shape; yy, xx = _yx(al); ang = np.arctan2(yy - h / 2, xx - w / 2)
    bg = gmap((np.sin(ang * 14 + t * 8 + seed) > 0).astype(F), [(0, (1, .85, 0)), (1, (1, .2, 0))])
    f = sat(np.clip((over(bg, rgb, al) - .5) * 2.2 + .5, 0, 1), 2.4)
    return np.clip(_jpeg(posterize(f, 7), 6), 0, 1)

def claymation(rgb, al, t=0.0, seed=0):
    """pastel pink-to-mint, thumbprint noise, 8 Hz jitter, sagging melt warp"""
    h, w = al.shape; yy, xx = _yx(al); k = _k(al); n = int(t * 8); r = _rng(seed, n); jx, jy = r.randn(2) * 3 * k
    bg = vgrad(al, (.95, .62, .72), (.55, .85, .8)) * (.9 + .1 * nz(al, 8, 5 + seed))[..., None]
    melt = (38 * k) * (yy / h) ** 2.2 * min(1.0, t / 3) + 3 * k * np.sin(xx * .03 / k + n)
    w = _warp(rgb, al, xx - jx, yy - jy - melt)
    thumb = (nz(al, 8, 11 + seed, n * 3, n * 5) - .5) * .12
    return np.clip(over(bg, np.clip(_unpremul(w) + thumb[..., None], 0, 1), w[..., 3]), 0, 1).astype(F)

def impressionist(rgb, al, t=0.0, seed=0):
    """blue-lilac-gold haze with soft colour blotches, 14 px jitter warp, light blur and bloom"""
    yy, xx = _yx(al); k = _k(al); bg = gmap(fbm(al, t * .4, 131 + seed, 12), [(0, (.3, .5, .75)), (.5, (.6, .55, .75)), (1, (.85, .7, .45))])
    for i, col in enumerate([(.3, .7, .5), (.8, .5, .7), (.9, .9, .6)]):
        m = (nz(al, 16, 140 + i + seed, t * 20 * (i + 1), 0) > .62)[..., None]; bg = bg * (1 - m * .5) + m * _c(*col) * .5
    w = _warp(rgb, al, xx + (nz(al, 20, 150 + seed, t * 10, 0) - .5) * 28 * k, yy + (nz(al, 20, 151 + seed, 0, t * 10) - .5) * 28 * k)
    a = blur(w[..., 3], 2 * k); col = blur(w[..., :3], 1.6 * k) / np.maximum(a[..., None], 1e-4)
    f = over(bg, col, np.clip(a * 1.2, 0, 1))
    return np.clip(blur(f, 1.3 * k) * .9 + .1 * blur(f, 9 * k), 0, 1)

def futurist(rgb, al, t=0.0, seed=0):
    """cream ground with red/black/orange/blue streaks, 8 ghost copies sliding right with blur and hue steps"""
    h, w = al.shape; yy, xx = _yx(al); k = _k(al); r = _rng(seed, 3)
    im = Image.fromarray(_u8(np.ones((h, w, 3), F) * _c(.9, .85, .7))).convert("RGBA"); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i in range(14):
        y = r.rand() * h; a = (r.rand() * 300 + 100) * k; x0 = (r.rand() * w + t * 900 * k * (.5 + r.rand())) % (w + 400 * k) - 400 * k
        d.polygon([(x0, y), (x0 + a * 3, y - 40 * k), (x0 + a * 3, y + (40 + r.rand() * 80) * k), (x0, y + 60 * k)], fill=[(210, 30, 30), (20, 20, 20), (230, 150, 30), (40, 80, 160)][i % 4] + (255,))
    f = np.asarray(Image.alpha_composite(im, ov).convert("RGB"), F) / 255; base = _premul(rgb, al)
    for i in range(7, -1, -1):
        tr = remap(base, xx + (i * 46 + 12 * math.sin(t * 6 + i)) * k, yy + 4 * i * k * math.sin(t * 8))
        tr = _box1d(tr, max(1, int(30 * k))) if i else tr
        a = tr[..., 3] * (1 - i * .1); f = over(f, hue(_unpremul(tr), i * .35), a)
    return np.clip(f, 0, 1).astype(F)

LOOKS = {f.__name__: f for f in (halftone, dither, ascii, pixel8, pixeldoom, vhs, noir, found, holo, vaporwave, deepfried, claymation, impressionist, futurist)}

def apply(name, rgb, al, t=0.0, seed=0):
    if name not in LOOKS: raise ValueError(f"unknown look {name!r}; try --list")
    try: t = float(t)
    except (TypeError, ValueError): raise ValueError(f"bad time {t!r}")
    if not math.isfinite(t) or abs(t) > 1e9: raise ValueError(f"time must be finite and within +/-1e9, got {t!r}")
    return np.clip(LOOKS[name](np.asarray(rgb, F), np.asarray(al, F), t, seed), 0, 1).astype(F)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--list"] or len(a) < 3: print("\n".join(LOOKS)); sys.exit(0 if a[:1] == ["--list"] else 2)
    try:
        t = float(a[3]) if len(a) > 3 else 0.0
        with Image.open(a[1]) as src: im = np.asarray(src.convert("RGBA"), F) / 255
        with atomic_replace(a[2]) as tmp:
            Image.fromarray(_u8(apply(a[0], im[..., :3], im[..., 3], t))).save(tmp)
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"looks_fx: {e}")
