# intro: FilmKit character looks (low-poly mesh cuts) -> bald guy grows hair at a CRT showing the mug -> mug bursts out.
import math, os, sys, functools
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import Delaunay
sys.path.insert(0, os.path.dirname(__file__))
from fx import *
ROOT = "."
OFF = 17.0
HOOKS = {}
_UNUSED = [("fox", "WATERCOLOUR ANIME", (1, .93, .82), (.95, .74, .55)), ("knight", "PAPERCUT", (.2, .36, .42), (.08, .17, .22)),
         ("monk", "INK WASH", (.94, .92, .87), (.78, .76, .7)), ("bear", "STORYBOOK GOUACHE", (.98, .9, .6), (.5, .72, .85)),
         ("robot", "CEL-SHADED CHROME", (.75, .88, .98), (.3, .45, .68)), ("real", "THEN A HUMAN", (.1, .13, .15), (.02, .03, .04))]
CT = [0.0, 2.2, 3.5, 4.8, 6.1, 7.4, 9.0]          # char plate start times; bald ends 9.0 -> room
HAIR = [(9.8, "MONDAY."), (10.2, "STUBBLE. FINALLY."), (11.4, "NOBODY ORDERED THIS."), (12.6, "TOO MUCH HAIR.")]
T_CRACK, T_BURST, T_SETTLE = 14.0, 14.9, 16.5

@functools.lru_cache(None)
def LI(path):
    return np.asarray(Image.open(ROOT + "/art/" + path).convert("RGBA").resize((W, H), Image.LANCZOS), np.float32) / 255
def scene(i): return LI("scene2_h%d.png" % i)[..., :3]
def sprite(im, s, th, cxo, cyo, cxi=W / 2, cyi=H * .55):
    """RGBA PIL image, its point (cxi,cyi) goes to (cxo,cyo), scaled s, rotated th -> premult float rgb, a"""
    a, b = math.cos(th) / s, math.sin(th) / s
    d, e = -b, a
    c = cxi - (a * cxo + b * cyo); f = cyi - (d * cxo + e * cyo)
    o = np.asarray(im.convert("RGBa").transform((W, H), Image.AFFINE, (a, b, c, d, e, f), Image.BICUBIC).convert("RGBA"), np.float32) / 255
    return o[..., :3], o[..., 3]
@functools.lru_cache(None)
def pil(path): return Image.open(ROOT + "/art/k/" + path).convert("RGBA")

# ---------- low-poly mesh transition
@functools.lru_cache(None)
def mesh():
    r = np.random.RandomState(5); nx, ny = 29, 17
    P = []
    for j in range(ny):
        for i in range(nx):
            jx = 0 if i in (0, nx - 1) else r.uniform(-.38, .38) * W / (nx - 1)
            jy = 0 if j in (0, ny - 1) else r.uniform(-.38, .38) * H / (ny - 1)
            P.append((i * W / (nx - 1) + jx, j * H / (ny - 1) + jy))
    P = np.array(P); tri = Delaunay(P).simplices; nt = len(tri)
    im = Image.new("I", (W, H), 0); d = ImageDraw.Draw(im)
    for k, t in enumerate(tri): d.polygon([tuple(P[i]) for i in t], fill=k + 1)
    lab = np.asarray(im).astype(np.int64)
    if (lab == 0).any():
        idx = ndi.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); lab = lab[idx[0], idx[1]]
    cnt = np.maximum(np.bincount(lab.ravel(), minlength=nt + 1), 1).astype(np.float32)
    cx = np.bincount(lab.ravel(), XX.ravel(), nt + 1) / cnt; cy = np.bincount(lab.ravel(), YY.ravel(), nt + 1) / cnt
    dl = np.clip(cx / W * .7 + cy / H * .3 + r.uniform(0, .25, nt + 1), 0, 1.25); dl = dl / dl.max() * .55
    e = (lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1)); e = ndi.binary_dilation(e)
    sh = r.uniform(-.09, .09, nt + 1).astype(np.float32)
    return dict(lab=lab, cnt=cnt, dl=dl, e=e.astype(np.float32), sh=sh, nt=nt)
def _means(m, a):
    lab = m["lab"]; return np.stack([np.bincount(lab.ravel(), a[..., c].ravel(), m["nt"] + 1) / m["cnt"] for c in range(3)], -1).astype(np.float32)[lab]
def mesh_tr(A, B, p, rev=False, tt=0.0):
    if p <= 0: return A
    if p >= 1: return B
    m = mesh(); lab = m["lab"]
    dl = (.55 - m["dl"]) if rev else m["dl"]
    q = np.clip(p * 1.55 - dl, 0, 1)[lab]
    sh = (1 + m["sh"][lab])[..., None]
    fa = _means(m, A) * sh; fb = _means(m, B) * sh
    s1 = smooth(q, 0, .3)[..., None]; s2 = smooth(q, .3, .65)[..., None]; s3 = smooth(q, .65, 1)[..., None]
    o = A * (1 - s1) + fa * s1; o = o * (1 - s2) + fb * s2; o = o * (1 - s3) + B * s3
    w = (m["e"] * ((q > 0) & (q < 1)) * (.3 + .7 * np.sin(np.pi * q)))[..., None]
    col = np.array([.35, 1, .95], np.float32) * .8 + .2 * rainbow(tt * .5)
    return o * (1 - w) + col * w

# ---------- the mug through every renderer: nice anime -> unhinged
import renderers as RR
ST = [("L1", "WATERCOLOUR ANIME", "LOVELY."), ("L2", "PAPERCUT", "STILL FINE."), ("L3", "INK WASH", "HE'S LOOKING AT US."), ("L4", "STORYBOOK GOUACHE", "THAT'S MORE EYES."),
      ("G1", "NEWSPRINT HALFTONE", "TOO MANY TEETH."), ("G1", "ASCII RASTER", "IT KNOWS."), ("G2", "1-BIT DITHER", "STILL SMILING."), ("G2", "LOW-POLY WIREFRAME", "NO SKIN LEFT.")]
SB = [0.0, 1.5, 2.6, 3.7, 4.8, 5.9, 7.2, 8.1, 9.0]
def stage_bg(k, t):
    if k == 0: return vgrad((1, .9, .94), (.78, .9, 1)) * (.93 + .07 * nz(80, 3))[..., None]
    if k == 1: return vgrad((.13, .36, .4), (.07, .22, .27)) * (.93 + .07 * nz(8, 4))[..., None]
    if k == 2: return solid((.93, .9, .82)) * (.9 + .1 * nz(40, 6))[..., None]
    if k == 3: return vgrad((.96, .76, .46), (.55, .3, .22)) * (.95 + .05 * nz(6, 7))[..., None]
    return solid((.05, .06, .1))
def mug_layer(k, t, tl):
    s = 1.0 + .06 * tl / 1.2 + .015 * k * math.sin(t * 9); r = np.random.RandomState(int(t * 24))
    jit = (1.0 + 2.5 * k) * r.randn(2)
    return sprite(pil(ST[k][0] + ".png"), s, .01 * k * math.sin(t * 7), W / 2 + jit[0], H * .55 + jit[1])
def stage_frame(k, t, tl):
    rgb, al = mug_layer(k, t, tl)
    if k <= 3:
        f = stage_bg(k, t)
        if k == 1: f = drawA(f, lambda d: d.ellipse([330, 600, 950, 690], fill=(0, 0, 0, 80)))
        f = f * (1 - al[..., None]) + rgb
        if k == 3: f = HOOKS["slime"](f, t, (634 + 4 * math.sin(t * 8), 497), "normal")
        if k == 0: f = screen(f, blur(np.clip(f - .8, 0, 1), 10) * .8)
    elif k == 4: f = RR.halftone(rgb, al, t)
    elif k == 5: f = RR.ascii_print(rgb, al, t, chaos=.04 * (t % 1.0))
    elif k == 6: f = RR.dither(rgb, al, t)
    else:
        bg = stage_bg(k, t); f0 = bg * (1 - al[..., None]) + rgb; m = mesh()
        f = _means(m, f0) * (1 + m["sh"][m["lab"]])[..., None]
        wv = m["e"][..., None] * .55 * (.6 + .4 * math.sin(t * 12)); f = f * (1 - wv) + np.array([.35, 1, .95], np.float32) * wv
    return f
def stage_text(f, k, t, tl):
    nm, label, quip = ST[k]
    f = text(f, "FILMKIT  //  %s  //  %d/8" % (label, k + 1), (46, 40), 26, (1, 1, 1), 4, (0, 0, 0), anchor="lm")
    r = np.random.RandomState(int(t * 24)); j = k * 1.2
    sz = 54 + 5 * k
    return text(f, quip, (W / 2 + r.randn() * j, 650 + r.randn() * j), sz, (1, 1, 1) if k < 4 else (1, .25, .2), 7, (0, 0, 0))
def intro_stage(t):
    k = max(j for j in range(8) if t >= SB[j]); tl = t - SB[k]
    f = stage_frame(k, t, tl)
    if k > 0 and tl < .5:
        f = mesh_tr(stage_frame(k - 1, t, SB[k] - SB[k - 1]), f, tl / .5, k % 2 == 0, t)
    f = stage_text(f, k, t, tl)
    return f

# ---------- the CRT with the mug on it
@functools.lru_cache(None)
def crt():
    a = (scene(0) * 255).astype(int)
    m = (a[..., 0] > 170) & (a[..., 2] > 170) & (a[..., 1] < 110)
    lab, n = ndi.label(m); s = ndi.sum(m, lab, range(1, n + 1)); mm = lab == (np.argmax(s) + 1)
    mm = ndi.binary_fill_holes(mm); ys, xs = np.nonzero(mm)
    P = np.stack([xs, ys], 1).astype(np.float32)
    TL = P[np.argmin(P.sum(1))]; BR = P[np.argmax(P.sum(1))]; TR = P[np.argmax(P[:, 0] - P[:, 1])]; BL = P[np.argmin(P[:, 0] - P[:, 1])]
    c = P.mean(0); q = [c + (p - c) * 1.05 for p in (TL, TR, BR, BL)]
    mk = ndi.gaussian_filter(ndi.binary_dilation(mm, iterations=2).astype(np.float32), 1.0)
    cw = int((np.hypot(*(q[1] - q[0])) + np.hypot(*(q[2] - q[3]))) / 2); ch = int((np.hypot(*(q[3] - q[0])) + np.hypot(*(q[2] - q[1]))) / 2)
    out = np.array(q, np.float64); src = np.array([[0, 0], [cw, 0], [cw, ch], [0, ch]], np.float64)
    A = []; B = []
    for (x, y), (u, v) in zip(out, src):
        A.append([x, y, 1, 0, 0, 0, -x * u, -y * u]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -x * v, -y * v]); B.append(v)
    co = np.linalg.solve(np.array(A), np.array(B))
    return dict(mask=mk, co=tuple(co), cw=cw, ch=ch, c=(float(c[0]), float(c[1])), qw=float(np.hypot(*(q[1] - q[0]))))
@functools.lru_cache(None)
def mugcrop():
    im = pil("00_base.png"); return im.crop((197, 66, 1172, 671))
def screen_content(t, burst=False):
    g = crt(); cw, ch = g["cw"], g["ch"]
    y = np.linspace(0, 1, ch)[:, None, None]
    bg = np.array([.05, .2, .1]) * (1 - y) + np.array([.02, .08, .05]) * y
    bg = (bg + .04 * np.random.RandomState(int(t * 24) % 97).rand(ch, cw, 1)).astype(np.float32)
    if burst:
        return bg * .0 + .02
    mc = mugcrop(); s = (cw * .96) / mc.width * (1 + .05 * math.sin(t * 9)); th = .06 * math.sin(t * 7.3)
    cv = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    mm = mc.resize((int(mc.width * s), int(mc.height * s)), Image.BICUBIC).rotate(math.degrees(th), Image.BICUBIC, expand=True)
    cv.alpha_composite(mm, (int((cw - mm.width) / 2 + 6 * math.sin(t * 31)), int((ch - mm.height) / 2 + 4 * math.cos(t * 27))))
    a = np.asarray(cv, np.float32) / 255
    f0 = bg * (1 - a[..., 3:4]) + a[..., :3] * a[..., 3:4]
    k = float(np.clip((t - 12.8) / 1.6, 0, 1)) * .85
    if k > 0:
        f = RR.ascii_print(a[..., :3], a[..., 3], t, 5, 9, .5, chaos=max(0, (t - 13.0)) * .05)
        f = np.pad(f, ((0, ch - f.shape[0]), (0, cw - f.shape[1]), (0, 0)), mode="edge")
        f = f0 * (1 - k) + (f + bg * .5) * k
    else:
        f = f0
    f[::3] *= .72
    f *= .93 + .07 * math.sin(t * 40)
    f[:, :, 0] = np.roll(f[:, :, 0], 3, 1)
    rb = (int(t * 180) % (ch + 120)) - 60; f[max(rb, 0):max(rb + 40, 0)] *= 1.18
    return np.clip(f, 0, 1)
@functools.lru_cache(None)
def mask_of(i):
    a = (scene(i) * 255).astype(int)
    m = (a[..., 0] > 170) & (a[..., 2] > 170) & (a[..., 1] < 110)
    lab, n = ndi.label(m); s = ndi.sum(m, lab, range(1, n + 1)); mm = lab == (np.argmax(s) + 1)
    mm = ndi.binary_closing(mm, iterations=2)
    return ndi.gaussian_filter(ndi.binary_dilation(mm, iterations=1).astype(np.float32), 1.0)
def room(i, t, burst=False):
    g = crt(); S = scene(i)
    ct = screen_content(t, burst)
    cw, ch = g["cw"], g["ch"]
    full = np.zeros((H, W, 3), np.float32)
    w = Image.fromarray((ct * 255).astype(np.uint8)).transform((W, H), Image.PERSPECTIVE, g["co"], Image.BILINEAR)
    full = np.asarray(w, np.float32) / 255
    mk = mask_of(i)[..., None]
    gl = blur(full * mk, 22) * (.55 if not burst else .1) * (1 - mk)
    return S * (1 - mk) + full * mk + gl * (.9 + .1 * math.sin(t * 40))

def zoom(f, s, cx, cy, tx=0, ty=0):
    im = to_img(f)
    return from_img(im.transform((W, H), Image.AFFINE, (1 / s, 0, cx - cx / s - tx / s, 0, 1 / s, cy - cy / s - ty / s), Image.BICUBIC))
def cracks(f, qc, prog, S):
    r = rnd("crack"); n = int(3 + 22 * prog)
    def fn(d):
        for k in range(n):
            a = r.uniform(0, 2 * math.pi); L = r.uniform(60, 260) * S * min(1, prog * 1.5); p = [qc]
            for j in range(1, 5):
                a += r.uniform(-.35, .35); p.append((qc[0] + math.cos(a) * L * j / 4 + r.uniform(-6, 6), qc[1] + math.sin(a) * L * j / 4 + r.uniform(-6, 6)))
            d.line(p, fill=(230, 255, 255, 230), width=2)
    return drawA(f, fn)
def shards(f, qc, tb, S):
    r = rnd("shard"); k = 40; tb = max(tb, 0)
    def fn(d):
        for j in range(k):
            a = r.uniform(0, 2 * math.pi); v = r.uniform(250, 1100) * S; sz = r.uniform(22, 80)
            ox, oy = r.uniform(-110, 110) * S, r.uniform(-90, 90) * S
            x = qc[0] + ox + math.cos(a) * v * tb; y = qc[1] + oy + math.sin(a) * v * tb + 500 * tb * tb
            rot = a + tb * r.uniform(-8, 8); al = int(200 * max(0, 1 - tb / 1.1))
            pts = [(x + math.cos(rot + q) * sz * rr, y + math.sin(rot + q) * sz * rr) for q, rr in ((0, 1), (2.3, .7), (4.1, .9))]
            d.polygon(pts, fill=(200, 245, 255, al), outline=(255, 255, 255, min(255, al + 40)))
    return drawA(f, fn)

# ---------- frame
def cap(f, s, y=640, sz=64, col=(1, 1, 1)):
    return text(f, s, (W / 2, y), sz, col, 7, (0, 0, 0))
def intro_frame(t):
    if t < SB[-1]:
        f = intro_stage(t)
        if t >= SB[-1] - .55:
            f = mesh_tr(f, room(0, t), (t - (SB[-1] - .55)) / .55, False, t)
        return psy_(f, t, .1 + .04 * t, 0)
    # ---- room
    burst = t >= T_BURST
    def R(i): return room(i, t, burst)
    TR = [10.2, 11.4, 12.6]
    k = sum(1 for x in TR if t >= x)
    if k == 0: f = R(0)
    else:
        t0 = TR[k - 1]; f = mesh_tr(R(k - 1), R(k), (t - t0) / .7, k % 2 == 0, t)
    g = crt(); qc = g["c"]
    # camera push
    S = 1 + .06 * max(0, t - 9.8) / 4.2 + .55 * ease((t - 13.3) / 1.6) ** 1.5
    tx = ty = 0.0
    if t > 13.8:
        k = min(1, (t - 13.8) / 1.1) ** 2; r = np.random.RandomState(int(t * 24))
        tx, ty = r.randn(2) * 10 * k
    if t > T_BURST: tx, ty = np.random.RandomState(int(t * 24)).randn(2) * 16 * max(0, 1 - (t - T_BURST) / 1.2) + (tx, ty)
    f = zoom(f, S, qc[0], qc[1], tx, ty)
    # captions
    for t0, s in HAIR:
        if t0 <= t < t0 + (1.1 if s != "TOO MUCH HAIR." else .85): f = cap(f, s, 640)
    if 13.5 <= t < T_BURST - .2: f = cap(f, "IT'S WATCHING BACK.", 640, 56)
    qs = ((qc[0] - qc[0]) * S + qc[0] + tx, (qc[1] - qc[1]) * S + qc[1] + ty)
    if T_CRACK <= t < T_BURST: f = cracks(f, qs, (t - T_CRACK) / (T_BURST - T_CRACK), S)
    if t >= T_BURST:
        tb = t - T_BURST; f = shards(f, qs, tb, S)
        # the mug comes out
        u = ease(tb / 1.3); u2 = u ** 1.4
        s0 = g["qw"] * S * .95 / 975; s1 = 1.08
        sc = (s0 + (s1 - s0) * u2) * (1 + .08 * math.sin(tb * 20) * (1 - u))
        th = (.25 * math.sin(tb * 17) * (1 - ease((t - T_SETTLE) / .5))) if t < T_SETTLE + .5 else 0
        cxo = qs[0] + (W / 2 - qs[0]) * u2; cyo = qs[1] + (H * .55 + 1.5 - qs[1]) * u2
        rgb, al = sprite(pil("00_base.png"), sc, th, cxo, cyo)
        fade = ease((t - 15.3) / 1.0)
        bgc = rainbow(t * .9 + YY / 600) * .22 * np.clip(math.sin((t - 15.3) * 9) * .5 + .6, 0, 1) + solid((.04, .15, .08)) * .6
        f = f * (1 - fade) + bgc * fade
        f = f * (1 - al[..., None]) + rgb
        mouth = (cxo + (HOOKS_MOUTH[0] - W / 2) * sc, cyo + (HOOKS_MOUTH[1] - H * .55) * sc)
        f = HOOKS["slime"](f, t, mouth, "normal")
        if t < T_BURST + 1.7: f = cap(f, "I'M OUT.", 62, 70, (.7, 1, .3))
        f = screen(f, np.ones_like(f) * .95 * math.exp(-tb * 9))
        f = shift_ch(f, int(26 * math.exp(-tb * 6)), 0)
    beat = max(0, 1 - ((t % .4) / .12))
    return psy_(f, t, .55 if t > 13 else .3, beat)
HOOKS_MOUTH = (634, 497)
def psy_(f, t, a, b): return HOOKS["psy"](f, t, a, b) if "psy" in HOOKS else f
def frame_u8(t): return (np.clip(intro_frame(t), 0, 1) * 255 + .5).astype(np.uint8)
