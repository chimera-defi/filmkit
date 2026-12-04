"""Shot D (7.6-13.4 s): tall porch plate, shader storm sky, three tilts down, push to the lantern.
Run from the film folder:  python3 shots/D/render_d.py   (writes build/v4/D.mp4 and build/v4/D_stills/)
Free fallback route: plate = shader storm clouds (shots/D/sky, volume + noise modules, flattened to 5 tones)
stacked above art/k1a2.png and feathered 200 px into the plate's own sky."""
import os, sys, subprocess, shutil, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import scipy.ndimage as ndi

FPS, N = 24, 139                      # 5.8 s = 139.2 frames; E takes 77 so D+E = 216 = 9.0 s
OW, OH = 1080, 1350
OFF = 900                             # k1a2 sits at y=900 in the plate; storm covers y 0..1100 (200 px feather)
import os as _o
SK=_o.environ.get("SKIN")=="1"
TMP = "shots/D/_tmp_frames_"+("m" if SK else "0")
rng = np.random.default_rng(7)

# ---------- plate ----------
base = np.array(Image.open("art/k1a2.png").convert("RGB")).astype(np.float32)      # 1122x1402
PW = base.shape[1]; PH = OFF + base.shape[0]
raw = Image.open("shots/D/sky/storm_raw.png").convert("L").filter(ImageFilter.GaussianBlur(2.0))
lum = np.array(raw).astype(np.float32)
cuts = np.percentile(lum, [20, 42, 64, 84])                                          # flatten to 5 tones
pal = np.array([(10, 9, 20), (24, 22, 44), (44, 42, 72), (72, 70, 104), (112, 108, 140)], np.float32)
storm = pal[np.digitize(lum, cuts)]
storm = np.array(Image.fromarray(storm.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32)
SW = storm.shape[1]                                                                    # 1322: 200 px spare for drift

r_, g_, b_ = base[..., 0], base[..., 1], base[..., 2]
sky_like = ((b_ > r_ * 0.8) & (b_ > g_ + 15)) | ((r_ > 200) & (g_ > 90) & (b_ > 110) & (g_ < 190))   # purples, pinks
fg = (~sky_like).astype(np.float32)
fg = ndi.gaussian_filter(ndi.binary_dilation(fg > 0, iterations=1).astype(np.float32), 1.5)
fg_full = np.zeros((PH, PW), np.float32); fg_full[OFF:] = fg

# windows in the valley (found by colour in k1a2): group A big house, B middle, C right
win = (r_ > 200) & (g_ > 170) & (b_ < 150)
win[:640] = False; win[800:] = False; win[:, 390:] = False
def grp(x0, x1):
    m = np.zeros_like(win); m[:, x0:x1] = win[:, x0:x1]
    return np.pad(ndi.binary_dilation(m, iterations=2), ((OFF, 0), (0, 0)))
WIN_A, WIN_BC = grp(90, 200), grp(200, 360)

# lantern paper mask and its centre (plate coords)
LX, LY = 495, OFF + 690
yy, xx = np.mgrid[0:PH, 0:PW]
ell = ((xx - LX) / 104.0) ** 2 + ((yy - LY) / 98.0) ** 2 < 1
paper = np.zeros((PH, PW), bool); paper[OFF:] = (r_ > 150) & (g_ > 90) & (b_ < 170)
paper &= ell
paper_f = ndi.gaussian_filter(paper.astype(np.float32), 1.0)
glow = np.exp(-(((xx - LX) ** 2 + (yy - LY) ** 2) / (2 * 110.0 ** 2))).astype(np.float32)
y_grade = np.clip(1 - (yy - (OFF + 760)) / 240.0, 0.35, 1.0).astype(np.float32)       # sky + valley take the grade fully

# ---------- timeline of events (seconds in the shot) ----------
T_BOLT1, T_BOLT2, T_SHEET3 = 0.54, 1.21, 2.30
T_OUT1, T_OUT2 = 2.00, 2.71
T_LIGHT = 3.15                                                                         # lantern ignites
T_DROP, T_HIT = 4.62, 4.88
FLASH = {  # frame -> intensity
    **{int(round(T_BOLT1 * FPS)) + i: v for i, v in enumerate([.8, .15, 1.0, .9, .5, .25])},
    **{int(round(T_BOLT2 * FPS)) + i: v for i, v in enumerate([.7, .2, .45])},
    **{int(round(T_SHEET3 * FPS)) + i: v for i, v in enumerate([.55, .15, .3])}}

def bolt(seed, x0, y0, x1, y1, depth=6, jitter=70):
    r = np.random.default_rng(seed); pts = [(x0, y0), (x1, y1)]
    for d in range(depth):
        out = []
        for a, b in zip(pts[:-1], pts[1:]):
            m = ((a[0] + b[0]) / 2 + r.normal(0, jitter / (1.6 ** d)), (a[1] + b[1]) / 2)
            out += [a, m]
        pts = out + [pts[-1]]
    return pts
BOLT1 = bolt(3, 700, 0, 640, 900)
BR = [bolt(11, BOLT1[len(BOLT1) // 3][0], BOLT1[len(BOLT1) // 3][1], 860, 640, 5, 50),
      bolt(12, BOLT1[len(BOLT1) // 2][0], BOLT1[len(BOLT1) // 2][1], 480, 720, 5, 50)]
BOLT2 = bolt(5, 330, 120, 380, 620, 5, 40)

# ---------- camera (plate coords: centre y, zoom; x centred on 561 until the push) ----------
_bx=np.zeros(base.shape[:2],bool)
for _x0,_y0,_x1,_y1 in ((620,340,830,540),(440,480,580,590),(590,770,720,850)): _bx[_y0:_y1,_x0:_x1]=True
_sk=_bx&(r_>215)&(g_>175)&(b_>130)
_sk=ndi.gaussian_filter(ndi.binary_dilation(_sk,iterations=2).astype(np.float32),1.5)
skin_full=np.zeros((PH,PW),np.float32); skin_full[OFF:]=_sk
def sm(a): a = min(max(a, 0.0), 1.0); return a * a * (3 - 2 * a)
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def cam(t):
    """(cx, cy, zoom) in plate coords. Holds drift a little so every one shows motion."""
    h1 = lambda t: lerp((561, 561, 1.25), (590, 640, 1.30), min(t / 1.6, 1))                      # top third: storm wall
    h2 = lambda t: lerp((340, 1560, 1.50), (385, 1585, 1.56), min(max((t - 1.5) / 1.6, 0), 1))   # two thirds: the valley
    h3 = lambda t: lerp((561, 1601, 1.00), (561, 1601, 1.07), min(max((t - 3.1) / 1.3, 0), 1))   # full: Mia, lantern, fox
    c = h1(t)
    c = lerp(c, h2(t), sm((t - 1.22) / 0.42))
    c = lerp(c, h3(t), sm((t - 2.86) / 0.40))
    k = sm((t - 4.35) / 0.75)                                          # push in on the lantern, ends at 2.2x
    z_end = 1.9 + 0.30 * min(max((t - 5.1) / 0.7, 0), 1)
    return lerp(c, (LX + 10, LY - 35, z_end), k) if t > 4.35 else c

def frame_plate(t, f):
    P = base_full.copy()
    # sunset sky darkens as the wall arrives (grade), warm porch stays lit
    gt = sm(t / 5.0)
    P[OFF:] *= (1 - gt * 0.55 * y_grade[OFF:, :, None] * (1-(0.9*skin_full[OFF:,:,None] if SK else 0)) * np.array([1.0, 0.95, 0.72], np.float32))
    fl = FLASH.get(f, 0.0)
    # storm layer, drifting against the plate (parallax)
    ox = int(150 - 9 * t)
    S = storm[:, ox:ox + PW].copy()
    S = S * (1 + 1.9 * fl) + fl * np.array([40, 46, 70], np.float32)
    enc = 230 * sm(t / 5.2)                                              # the wall creeps down
    ay = np.clip(1 - (yy[:1400] - (OFF + enc)) / 200.0, 0, 1)
    ay = ay * ay * (3 - 2 * ay)
    a = (ay * (1 - 0.9 * fg_full[:1400] * (1 - ay)))[..., None]
    P[:1400] = P[:1400] * (1 - a) + S * a
    if fl:                                                               # sheet light on the rest of the plate
        P[1400:] *= 1 + 0.45 * fl
        P[:1400] += (1 - a) * fl * 25
    # lights out in the valley
    for T0, M in ((T_OUT1, WIN_A), (T_OUT2, WIN_BC)):
        k = t - T0
        if k > -0.2:
            keep = 1.0 if k < 0 else [0.2, 1.0, 0.35, 0.8, 0.0][min(int(k * FPS / 1.5), 4)] if k < 0.30 else 0.0
            dark = np.array([34, 38, 74], np.float32)
            Mf = M[..., None].astype(np.float32)
            P = P * (1 - Mf) + (P * keep + dark * (1 - keep)) * Mf
    # lantern: dark paper until lit, then warm; flame dips on the drop
    if t >= T_LIGHT:
        on = sm((t - T_LIGHT) / 0.35)
        dip = 1.0
        if t >= T_HIT:
            u = t - T_HIT
            dip = 0.42 + 0.58 * sm(u / 1.0) + 0.06 * np.sin(u * 55) * np.exp(-u * 4)
        L = on * dip
        pf = paper_f[..., None]
        P = P * (1 - pf * 0.55 * L) + np.array([255, 190, 100], np.float32) * pf * 0.55 * L
        P += glow[..., None] * np.array([255, 150, 60], np.float32) * (0.4 * L)
    return np.clip(P, 0, 255)

def draw_overlay_plate(P, t, f):
    """lightning bolts and the drop, in plate space"""
    big = None
    def stroke(pts_list, wcore, alpha):
        ov = Image.new("RGBA", (PW, 1400), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for pts in pts_list:
            xy = [(x, y) for x, y in pts]
            d.line(xy, fill=(150, 170, 255, int(120 * alpha)), width=wcore * 6, joint="curve")
        ov = ov.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(ov)
        for pts in pts_list:
            xy = [(x, y) for x, y in pts]
            d.line(xy, fill=(190, 205, 255, int(230 * alpha)), width=wcore * 2, joint="curve")
            d.line(xy, fill=(255, 255, 255, int(255 * alpha)), width=wcore, joint="curve")
        return ov
    i1 = f - int(round(T_BOLT1 * FPS)); i2 = f - int(round(T_BOLT2 * FPS))
    ov = None
    if i1 in (0, 2, 3, 4): ov = stroke([BOLT1] + BR, 4 if i1 != 4 else 2, [1, 0, 1, .9, .5][i1])
    elif i2 in (0, 2): ov = stroke([BOLT2], 3, [1, 0, .5][i2])
    if ov is not None:
        base_rgba = Image.fromarray(P[:1400].astype(np.uint8)).convert("RGBA")
        base_rgba.alpha_composite(ov)
        P[:1400] = np.array(base_rgba.convert("RGB")).astype(np.float32)
    return P

def render(t, f):
    P = frame_plate(t, f)
    P = draw_overlay_plate(P, t, f)
    # drop + splash + steam, plate space
    img = Image.fromarray(P.astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    top = (LX + 6, LY - 92)
    if T_DROP <= t < T_HIT:
        u = (t - T_DROP) / (T_HIT - T_DROP); y = top[1] - 520 * (1 - u * u)
        d.line([(top[0] + 6, y - 90 * u - 20), (top[0], y)], fill=(205, 225, 255, 210), width=5)
        d.ellipse([top[0] - 5, y - 6, top[0] + 5, y + 7], fill=(225, 238, 255, 240))
    if t >= T_HIT:
        u = t - T_HIT
        rad = 8 + 20 * sm(u / 0.5)
        d.ellipse([top[0] - rad, top[1] - rad * .55 + 14, top[0] + rad, top[1] + rad * .55 + 14], fill=(70, 22, 8, int(150 * (1 - 0.4 * sm(u / 1.2)))))
        for i, ang in enumerate(np.linspace(-2.6, -0.5, 7)):
            if u < 0.4:
                px = top[0] + np.cos(ang) * 150 * u; py = top[1] + np.sin(ang) * 150 * u + 500 * u * u
                d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(215, 232, 255, int(255 * (1 - u / 0.4))))
        if u < 0.9:     # hiss: a short wisp of steam
            for k in range(3):
                sx = top[0] - 14 + 14 * k + 9 * np.sin(u * 9 + k * 2); sy = top[1] - 10 - 150 * u * (0.7 + 0.2 * k)
                d.ellipse([sx - 22, sy - 26, sx + 22, sy + 26], fill=(230, 235, 245, int(46 * (1 - u / 0.9))))
    P = np.array(img).astype(np.float32)
    # camera crop
    cx, cy, z = cam(t)
    w = PW / z; h = w * OH / OW
    x0 = min(max(cx - w / 2, 0), PW - w); y0 = min(max(cy - h / 2, 0), PH - h)
    out = Image.fromarray(np.clip(P, 0, 255).astype(np.uint8)).resize((OW, OH), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
    A = np.array(out).astype(np.float32)
    # drizzle starts: thin streaks in screen space
    if t > 2.9:
        dens = int(10 + 90 * sm((t - 2.9) / 2.8))
        ov = Image.new("RGBA", (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        r2 = np.random.default_rng(99); X = r2.uniform(-80, OW, 120); Yp = r2.uniform(0, OH, 120); V = r2.uniform(1500, 2300, 120); Ln = r2.uniform(40, 90, 120)
        for i in range(dens):
            y = (Yp[i] + t * V[i]) % (OH + 120) - 60; x = X[i] + (y) * 0.22
            d.line([(x, y), (x + Ln[i] * 0.22, y + Ln[i])], fill=(200, 215, 240, 95), width=2)
        out = Image.fromarray(A.astype(np.uint8)).convert("RGBA"); out.alpha_composite(ov); A = np.array(out.convert("RGB")).astype(np.float32)
    # vignette + 1% grain
    ys, xs = np.mgrid[0:OH, 0:OW]
    v = 1 - 0.38 * np.clip(((xs - OW / 2) / (OW * .62)) ** 2 + ((ys - OH / 2) / (OH * .62)) ** 2, 0, 1.5)
    A = A * v[..., None] + 0
    return np.clip(A, 0, 255).astype(np.uint8)

base_full = np.zeros((PH, PW, 3), np.float32)
base_full[OFF:] = base
base_full[:OFF] = base[0:1].mean(axis=0, keepdims=True)

if __name__ == "__main__":
    if os.path.isdir(TMP): shutil.rmtree(TMP)
    os.makedirs(TMP)
    os.makedirs("build/v4", exist_ok=True)
    fr_only = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else None
    for f in range(N):
        if fr_only is not None and f not in fr_only: continue
        Image.fromarray(render(f / FPS, f)).save(f"{TMP}/{f:04d}.png")
    if fr_only is None:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", f"{TMP}/%04d.png", "-c:v", "libx264", "-crf", "14",
                        "-preset", "slow", "-pix_fmt", "yuv420p", "-r", str(FPS), "build/v4/D_"+("mod" if SK else "orig")+".mp4"], check=True)
        shutil.rmtree(TMP)
