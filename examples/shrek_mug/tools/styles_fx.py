# the 29 formats as code: each STYLE[slug](c) -> (bg, rgb, al, post)
# c: dict(t, ts (s since cut start), u (0..1 in cut), rgb, al (mug layer after camera), mouth, eyes, seed)
import math
import numpy as np
from PIL import Image, ImageDraw
from fx import *

def _pol(cx=W / 2, cy=H / 2):
    dx, dy = XX - cx, YY - cy
    return np.hypot(dx, dy), np.arctan2(dy, dx)

# ---------------- backgrounds / treatments ----------------
def s_photoreal(c):
    t = c["t"]; n = fbm(t, 3, 20)
    bg = vgrad((.02, .05, .04), (.05, .10, .07)) + (n[..., None] - .5) * .12 * np.array([.4, 1, .6])
    # fireflies
    r = rnd("ff"); im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    for i in range(40):
        x = (r.rand() * W + 30 * math.sin(t * .7 + i)) % W; y = (r.rand() * H + 20 * math.cos(t * .9 + i * 2)) % H
        b = int(255 * (.5 + .5 * math.sin(t * 3 + i * 1.7))); rad = 2 + r.rand() * 3
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=b)
    f = blur(np.asarray(im, np.float32) / 255, 3)
    bg = bg + f[..., None] * np.array([.5, 1, .3]) * 1.2
    return bg, c["rgb"], c["al"], lambda f: vignette(f, .6)

def s_claymation(c):
    t, u = c["t"], c["u"]
    bg = vgrad((.95, .62, .72), (.55, .85, .8)) * (.9 + .1 * nz(8, 5))[..., None]
    k = int(t * 8); r = rnd("clay", k); jx, jy = r.randn(2) * 3
    melt = ease(u) * 38 * (YY / H) ** 2.2 + 3 * np.sin(XX * .03 + k)
    rgba = np.dstack([c["rgb"], c["al"]])
    rgba = remap(rgba, XX - jx - 8 * ease(u) * np.sin(YY * .02) * (YY / H), YY - jy - melt)
    thumb = (nz(8, 11, k * 3, k * 5) - .5) * .12
    rgb = np.clip(rgba[..., :3] + thumb[..., None], 0, 1)
    return bg, rgb, rgba[..., 3], None

def s_vhs(c):
    t, u = c["t"], c["u"]
    bg = vgrad((.06, .06, .18), (.12, .05, .2)) + nz(4, 7, t * 400, 0)[..., None] * .12
    def post(f):
        k = int(t * 24); r = rnd("vhs", k)
        out = f.copy()
        for _ in range(7):
            y = r.randint(0, H - 40); h = r.randint(6, 60); s = int(r.randn() * 60 * (1 + 2 * (r.rand() > .7)))
            out[y:y + h] = np.roll(out[y:y + h], s, 1)
        out = shift_ch(out, 9, 0)
        out = sat(out, .8) * np.array([.9, 1.0, 1.15])
        yb = int(((t * 160) % (H + 100)) - 50)
        out[max(0, yb):yb + 40] += .35 * nz(4, 9, k * 200, 0)[max(0, yb):yb + 40, :, None]
        out *= (.8 + .2 * (YY % 4 < 2))[..., None]
        out += (np.random.RandomState(k).rand(H, W, 1).astype(np.float32) - .5) * .25
        out = text(out, "▶ PLAY", (70, 60), 38, (1, 1, 1), 3, anchor="lm", mono=True)
        out = text(out, "SP  0:%02d:%02d" % (int(t) % 60, int(t * 24) % 24), (W - 60, 60), 34, (1, 1, 1), 3, anchor="rm", mono=True)
        return out
    return bg, c["rgb"], c["al"], post

def s_bodyhorror(c):
    t = c["t"]; ts = c["ts"]
    n = fbm(t, 21, 15); pulse = 1 + .5 * math.sin(t * 9)
    bgv = np.clip(1 - 3.5 * np.abs(nz(40, 31, t * 15, 0) - .5), 0, 1)
    bg = solid((.25, .02, .04)) * (.6 + .6 * n[..., None]) + bgv[..., None] * np.array([.5, .05, .1]) * pulse
    dx = (nz(80, 41, t * 40, 0) - .5) * 38 * pulse; dy = (nz(80, 42, 0, t * 40) - .5) * 38 * pulse
    rgba = remap(np.dstack([c["rgb"], c["al"]]), XX + dx, YY + dy)
    rgb = hue(rgba[..., :3], -.5 * ease(ts / .4))
    veins = np.clip(1 - 6 * np.abs(nz(20, 51, t * 5, 0) - .5), 0, 1)
    rgb = np.clip(rgb + (veins * (nz(80, 52) > .45))[..., None] * np.array([.55, .0, .1]) * pulse * .6, 0, 1)
    return bg, rgb, rgba[..., 3], lambda f: vignette(f * np.array([1.1, .8, .8]), .7)

def s_vaporwave(c):
    t = c["t"]
    bg = vgrad((.1, .02, .3), (1, .3, .6)); hz = int(H * .62)
    # sun
    cx, cy, R = W * .5, H * .5, 230
    sun = (np.hypot(XX - cx, YY - cy) < R) & (YY < hz)
    bands = (((YY - cy) / 14 + t * 1.5) % 3 < (1 + 2 * ((YY - cy) / R + .6).clip(0, 1) ** .5 * 0 + ((YY - cy) / R).clip(0, 1) * 2))
    bg = over(bg, gmap(((YY - (cy - R)) / (2 * R)).clip(0, 1), [(0, (1, .9, .2)), (1, (1, .1, .6))]), (sun & ((YY < cy - 5) | bands)).astype(np.float32))
    floor = YY >= hz
    z = 1 / np.maximum((YY - hz) / (H - hz), 1e-3)
    gx = (XX - W / 2) * z / 300; gz = z + t * 3
    line = np.maximum(np.abs((gx % 1) - .5) < .02 * z, np.abs((gz % 1) - .5) < .03 * np.minimum(z, 5) * .4)
    fl = vgrad((.15, 0, .3), (.4, 0, .5)); fl = fl + line[..., None] * np.array([0, .9, 1]) * np.clip(1.2 / z ** .35, 0, 1)[..., None]
    bg = np.where(floor[..., None], fl, bg)
    rgb = c["rgb"]
    return bg, rgb, c["al"], lambda f: shift_ch(f, 5) * (.9 + .1 * (YY % 3 < 2))[..., None]

def s_deepfried(c):
    t = c["t"]; k = int(t * 24)
    ang = np.arctan2(YY - H / 2, XX - W / 2)
    bg = gmap(((np.sin(ang * 14 + t * 8) > 0)).astype(np.float32), [(0, (1, .85, 0)), (1, (1, .2, 0))])
    ex = c["eyes"]
    def post(f):
        f = np.clip((f - .5) * 2.2 + .5, 0, 1); f = sat(f, 2.4)
        f = jpeg(posterize(f, 7), 6)
        r = rnd("df", k)
        for (ex_, ey_) in ex:
            fl = np.exp(-((XX - ex_) ** 2 + (YY - ey_) ** 2) / (2 * (28 + 10 * r.rand()) ** 2))
            f = screen(f, fl[..., None] * np.array([1, .1, .1]) * 1.2)
            f = screen(f, (np.exp(-((YY - ey_) ** 2) / 8) * np.exp(-np.abs(XX - ex_) / 260))[..., None] * np.array([1, .3, .2]))
        f = text(f, "HAHA YES", (W * .72, H * .84), 84, (1, 1, 1), 6, f=font(84))
        for i in range(10):
            sx, sy = r.rand() * W, r.rand() * H
            f = text(f, "✦", (sx, sy), 40 + int(r.rand() * 40), (1, 1, .6), 0)
        return f
    return bg, c["rgb"], c["al"], post

def s_cosmic(c):
    t = c["t"]
    r_, a_ = _pol()
    n = fbm(t * .5, 61, 10); n2 = nz(16, 62, t * 4, 0)
    spiral = .5 + .5 * np.sin(a_ * 2 + np.log(r_ + 20) * 5 - t * 1.2)
    neb = np.clip(spiral * np.exp(-r_ / 500) * 1.6 + n * .5 - .2, 0, 1)
    bg = gmap(neb, [(0, (0, 0, .02)), (.4, (.2, .05, .4)), (.7, (.7, .2, .7)), (1, (.4, .9, 1))])
    rs = rnd("stars"); st = np.zeros((H, W), np.float32)
    xs = rs.randint(0, W, 500); ys = rs.randint(0, H, 500); st[ys, xs] = (.5 + .5 * np.sin(t * 5 + xs)) ** 2
    bg = np.clip(bg + blur(st, .8)[..., None] * 4, 0, 1)
    return bg, c["rgb"], c["al"], lambda f: screen(f, blur(f, 14) * .6)

PAL8 = np.array([[0, 0, 0], [29, 43, 83], [126, 37, 83], [0, 135, 81], [171, 82, 54], [95, 87, 79], [194, 195, 199], [255, 241, 232],
                 [255, 0, 77], [255, 163, 0], [255, 236, 39], [0, 228, 54], [41, 173, 255], [131, 118, 156], [255, 119, 168], [255, 204, 170]], np.float32) / 255
def quant(a, pal, dither=0.08):
    a = a + (BAYER[np.arange(a.shape[0])[:, None] % 4, np.arange(a.shape[1])[None] % 4] - .5)[..., None] * dither
    d = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1)
    return pal[d.argmin(-1)]
def s_pixel8(c):
    t = c["t"]
    bg = vgrad((.2, .5, 1), (.7, .9, 1))
    for i in range(5):
        x = ((i * 300 - t * 60 * (1 + i % 2)) % (W + 300)) - 150; y = 90 + i * 70
        bg = drawA(bg, lambda d: [d.ellipse([x - 90, y - 30, x + 90, y + 30], fill=(255, 255, 255, 255)), d.ellipse([x - 40, y - 55, x + 60, y + 20], fill=(255, 255, 255, 255))])
    bg[int(H * .88):] = np.array([.1, .6, .2])
    def post(f):
        small = np.asarray(pix(f, 5), np.float32) / 255
        q = quant(small, PAL8, .14)
        out = np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((W, H), Image.NEAREST), np.float32) / 255
        return out
    return bg, c["rgb"], c["al"], post

def s_oilscream(c):
    t = c["t"]
    y = YY + 40 * np.sin(XX * .012 + t * 2.5) + 25 * np.sin(XX * .03 - t * 4)
    b = (y / H * 5.2)
    bg = gmap((b % 1), [(0, (.95, .25, .05)), (.35, (1, .65, .1)), (.6, (.75, .1, .08)), (1, (.1, .2, .5))])
    bg = bg * (.85 + .3 * nz(8, 71, 0, t * 10))[..., None]
    bg = np.where((YY > H * .78)[..., None] & ((XX * .3 + YY) % 140 < 90)[..., None] * 1, np.array([.1, .05, .08]), bg)
    sw = 14 * np.sin(YY * .03 - t * 6) * (YY / H)
    rgba = remap(np.dstack([c["rgb"], c["al"]]), XX + sw, YY / 1.0 - 6 * np.sin(t * 5) * (XX / W))
    return bg, rgba[..., :3], rgba[..., 3], lambda f: np.clip(blur(f, 1.2) * .6 + posterize(blur(f, 2), 9) * .4 + (nz(4, 72, 0, t * 20)[..., None] - .5) * .1, 0, 1)

def s_anime(c):
    t = c["t"]; ts = c["ts"]; k = int(t * 12)
    ang = np.arctan2(YY - H * .55, XX - W / 2)
    rr = np.hypot(XX - W / 2, YY - H * .55)
    r = rnd("an", k)
    rays = (np.sin(ang * 55 + r.rand() * 6) > .1) & (rr > 150)
    bg = gmap(rays.astype(np.float32), [(0, (1, 1, .85)), (1, (1, .35, .1))])
    # starburst
    pts = []
    for i in range(30):
        a = i / 30 * 6.2832; rad = (430 if i % 2 == 0 else 250) * (1 + .5 * ease(ts / .25)) * (1 + .08 * r.randn())
        pts.append((W / 2 + math.cos(a) * rad, H * .55 + math.sin(a) * rad * .8))
    bg = drawA(bg, lambda d: (d.polygon(pts, fill=(255, 230, 40, 255)), d.polygon([(W / 2 + (x - W / 2) * .6, H * .55 + (y - H * .55) * .6) for x, y in pts], fill=(255, 120, 20, 255))))
    def post(f):
        if ts < .09: f = 1 - f
        f = text(f, "ドン!", (W * .86, H * .2), 150, (1, .95, .1), 10, (.7, 0, 0), f=cjk(150)) if True else f
        return f
    return bg, c["rgb"], c["al"], post

def s_stopmotion(c):
    t = c["t"]; k = int(t * 6); r = rnd("sm", k)
    bg = vgrad((.12, .08, .06), (.2, .13, .09)) * (.85 + .25 * nz(4, 81, k * 50, 0))[..., None]
    cone = np.exp(-((XX - W / 2 - r.randn() * 20) ** 2) / (2 * 330 ** 2)) * np.clip(1.3 - YY / H, 0, 1)
    bg = bg + cone[..., None] * np.array([.5, .35, .2])
    ang = r.randn() * .015; dx, dy = r.randn(2) * 7
    ca, sa = math.cos(ang), math.sin(ang)
    mx = ca * (XX - W / 2) - sa * (YY - H / 2) + W / 2 - dx; my = sa * (XX - W / 2) + ca * (YY - H / 2) + H / 2 - dy
    rgba = remap(np.dstack([c["rgb"], c["al"]]), mx, my)
    felt = (np.random.RandomState(k).rand(H, W).astype(np.float32) - .5) * .22
    rgb = np.clip(sat(rgba[..., :3], .7) * (.85 + r.rand() * .3) + felt[..., None], 0, 1)
    return bg, rgb, rgba[..., 3], lambda f: vignette(f, .8)

def s_cubist(c):
    t = c["t"]; ts = c["ts"]
    r = rnd("cub"); n = 26
    sx, sy = r.rand(n) * W, r.rand(n) * H
    sx = sx + 40 * np.sin(t * 1.5 + np.arange(n)); sy = sy + 40 * np.cos(t * 1.3 + np.arange(n))
    d = (XX[..., None] - sx) ** 2 + (YY[..., None] - sy) ** 2
    lab = d.argmin(-1)
    pal = np.array([[.78, .6, .3], [.45, .35, .18], [.3, .4, .2], [.85, .75, .5], [.2, .2, .15], [.6, .25, .15]], np.float32)
    bg = pal[lab % 6] * (.8 + .2 * nz(16, 91)[..., None])
    ang = r.randn(n) * .25; off = r.randn(n, 2) * 45
    A = np.sin(t * 2.2 + np.arange(n)) * .5 + .5
    ox = (off[:, 0] * A)[lab]; oy = (off[:, 1] * A)[lab]
    rgba = remap(np.dstack([c["rgb"], c["al"]]), XX + ox, YY + oy)
    edge = ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1)))
    rgb = np.clip(rgba[..., :3] * .6 + pal[lab % 6] * .5, 0, 1)
    rgb = np.where(edge[..., None], .08, rgb)
    return bg, rgb, rgba[..., 3], None

def s_psyswirl(c):
    t = c["t"]
    r_, a_ = _pol()
    fold = np.abs(((a_ * 6 / 6.2832 + t * .05) % 1) - .5)
    bg = rainbow(r_ / 260 - t * .6 + fold * 1.4) * (.7 + .3 * np.sin(r_ / 20 - t * 8))[..., None]
    r2, a2 = _pol(W / 2, H * .55)
    tw = (1.2 * np.exp(-r2 / 380)) * math.sin(t * 2.2)
    rgba = remap(np.dstack([c["rgb"], c["al"]]), W / 2 + r2 * np.cos(a2 + tw), H * .55 + r2 * np.sin(a2 + tw))
    rgb = hue(rgba[..., :3], t * 3)
    return bg, rgb, rgba[..., 3], lambda f: screen(f, blur(f, 10) * .5)

def s_noir(c):
    t = c["t"]
    g = lum(c["rgb"])
    rgb = np.dstack([g] * 3)
    # venetian-blind shadow bands that sweep
    band = ((YY * 1.0 + XX * .35 - t * 80) % 60) < 28
    sh = np.where(band, 1.0, .35)[..., None]
    rgb = np.clip((rgb - .5) * 1.5 + .62, 0, 1) * sh
    n = fbm(t, 101, 12)
    bg = np.clip(solid((.02, .02, .02)) + (np.exp(-((XX - W * .5 - 150 * math.sin(t)) ** 2) / (2 * 220 ** 2))[..., None] * n[..., None] * .45), 0, 1)
    bg = bg * np.where(band, 1, .25)[..., None]
    return bg, rgb, c["al"], lambda f: vignette(f + (np.random.RandomState(int(t * 24)).rand(H, W, 1).astype(np.float32) - .5) * .12, .6)

def s_cyberchrome(c):
    t = c["t"]; r = rnd("city")
    bg = vgrad((.08, 0, .2), (.5, .05, .4))
    for i in range(14):
        x = i * 100 - 20; h = 150 + r.rand() * 330; w = 80 + r.rand() * 20
        col = [(.05, .02, .12), (.1, .02, .16)][i % 2]
        bg = drawA(bg, lambda d: d.rectangle([x, H - h, x + w, H], fill=tuple(int(v * 255) for v in col) + (255,)))
        for j in range(int(h // 22)):
            if r.rand() > .55:
                cc = [(0, 255, 255), (255, 0, 200), (255, 190, 0)][int(r.rand() * 3)]
                bg = drawA(bg, lambda d: d.rectangle([x + 8 + (j % 3) * 22, H - h + 14 + j * 22, x + 20 + (j % 3) * 22, H - h + 24 + j * 22], fill=cc + (int(120 + 100 * math.sin(t * 3 + j + i)),)))
    rain = ((XX * 7 + YY * .9 + t * 900) % 37 < 2) & (nz(16, 111) > .45)
    bg = bg + rain[..., None] * .35
    def post(f):
        sw = np.clip(1 - np.abs(((XX + YY * .6 - t * 500) % 700) - 350) / 60, 0, 1)
        return np.clip(f + (sw * (lum(f) > .55))[..., None] * np.array([.9, .3, 1]) * .6, 0, 1)
    return bg, c["rgb"], c["al"], post

def s_baroque(c):
    t = c["t"]
    n = fbm(t * .3, 121, 8)
    fold = .5 + .5 * np.sin(XX * .03 + n * 9)
    bg = np.array([.35, 0, .05]) * (.5 + .8 * fold[..., None]) + .1
    fl = 1 + .15 * math.sin(t * 17) + .1 * math.sin(t * 29)
    bg = bg * (np.exp(-((XX - W / 2) ** 2 + (YY - H / 2) ** 2) / (2 * 500 ** 2)) * fl)[..., None]
    def frame_(d):
        gold = (255, 205, 80, 255); dk = (140, 90, 10, 255)
        d.rectangle([0, 0, W - 1, H - 1], outline=gold, width=26)
        d.rectangle([26, 26, W - 27, H - 27], outline=dk, width=8)
        for i in range(0, W, 46):
            for yy in (13, H - 14):
                d.ellipse([i + 6, yy - 18, i + 40, yy + 18], fill=gold, outline=dk, width=3)
        for j in range(0, H, 46):
            for xx in (13, W - 14):
                d.ellipse([xx - 18, j + 6, xx + 18, j + 40], fill=gold, outline=dk, width=3)
        for cx, cy in ((60, 60), (W - 60, 60), (60, H - 60), (W - 60, H - 60)):
            for k in range(12):
                a = k / 12 * 6.28 + t; d.line([cx, cy, cx + 55 * math.cos(a), cy + 55 * math.sin(a)], fill=gold, width=6)
            d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(220, 20, 60, 255), outline=gold, width=5)
    bg = drawA(bg, frame_)
    rgb = hue(c["rgb"], -.25) * np.array([1.08, 1, .85])
    def post(f):
        r = rnd("jw")
        for i in range(24):
            f = text(f, "✦", (r.rand() * W, r.rand() * H), 30, (1, .95, .6), 0) if math.sin(t * 6 + i) > .3 else f
        return f
    return bg, rgb, c["al"], post

def s_rupture(c):
    t = c["t"]; ts = c["ts"]; r = rnd("rup")
    bg = solid((.93, .9, .8))
    shapes = []
    def shp(d):
        for i in range(9):
            cx = (r.rand() * W + t * 40 * (i % 3 - 1)) % W; cy = r.rand() * H; s = 60 + r.rand() * 140
            col = [(220, 30, 30), (20, 60, 200), (250, 200, 20), (20, 20, 20)][i % 4] + (255,)
            if i % 3 == 0: d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=col)
            elif i % 3 == 1: d.polygon([(cx, cy - s), (cx + s, cy + s), (cx - s, cy + s)], fill=col)
            else: d.rectangle([cx - s * 1.5, cy - 8, cx + s * 1.5, cy + 8], fill=col)
    bg = drawA(bg, shp)
    sp = 55 * ease(ts / .5) + 8 * math.sin(t * 9)
    rr = rnd("jag"); jag = np.cumsum(rr.randn(H)) * 3; jag = jag - jag.mean()
    left = (XX < (W / 2 + 30 + jag[:, None]))
    rgba = np.dstack([c["rgb"], c["al"]])
    L = remap(rgba, XX + sp, YY + sp * .2 * 0); R_ = remap(rgba, XX - sp, YY - sp * .3)
    L = L * left[..., None]; R_ = R_ * (~left)[..., None]
    gap = (~(left & (XX < W / 2 + 30 + jag[:, None] - sp * 2)) * 0)
    both = np.where(left[..., None], L, R_)
    crack = np.abs(XX - (W / 2 + 30 + jag[:, None])) < sp * 1.0
    rgb = both[..., :3]; al = both[..., 3]
    rgb = np.where(crack[..., None] & (al[..., None] < .5), np.array([.85, .1, .1]), rgb)
    return bg, rgb, np.maximum(al, (crack * c["al"]).astype(np.float32) * 0), lambda f: posterize(f, 10)

def s_surreal(c):
    t = c["t"]
    bg = vgrad((.95, .6, .4), (.2, .35, .7))
    hz = int(H * .66); bg[hz:] = vgrad((.85, .55, .25), (.4, .22, .1))[hz:] * 1.0
    sh = np.exp(-((XX - (W / 2 + 200)) ** 2 / (2 * 260 ** 2) + (YY - H * .88) ** 2 / (2 * 30 ** 2)))
    bg[hz:] *= (1 - .6 * sh[hz:, :, None])
    base = np.dstack([c["rgb"], c["al"]]); out_rgb = c["rgb"]; out_al = c["al"]
    mx, my = c["mouth"]
    layer = base
    comp = base.copy()
    for lv in range(1, 5):
        s = .5 ** lv; rot = .12 * lv * math.sin(t * 1.5 + lv)
        cx, cy = mx - 8 * lv, my - 52 * lv * 0 - 25
        ca, sa = math.cos(rot), math.sin(rot)
        u_ = (XX - cx) / s; v_ = (YY - cy) / s
        sx_ = ca * u_ + sa * v_ + W / 2 * 1 + 0; sy_ = -sa * u_ + ca * v_ + H * .55
        sm = remap(base, sx_, sy_)
        sm[..., :3] = hue(sm[..., :3], lv * .8)
        in_ = (np.abs(XX - cx) < W * s * .6) & (np.abs(YY - cy) < H * s * .6)
        a = sm[..., 3:] * in_[..., None]
        comp[..., :3] = comp[..., :3] * (1 - a) + sm[..., :3] * a; comp[..., 3] = np.maximum(comp[..., 3], a[..., 0])
    return bg, comp[..., :3], comp[..., 3], None

def s_impressionist(c):
    t = c["t"]
    n = fbm(t * .4, 131, 12)
    bg = gmap(n, [(0, (.3, .5, .75)), (.5, (.6, .55, .75)), (1, (.85, .7, .45))])
    for i, col in enumerate([(.3, .7, .5), (.8, .5, .7), (.9, .9, .6)]):
        m = nz(16, 140 + i, t * 20 * (i + 1), 0) > .62
        bg = bg * (1 - m[..., None] * .5) + m[..., None] * np.array(col) * .5
    d = ((nz(20, 150, t * 10, 0) - .5) * 28, (nz(20, 151, 0, t * 10) - .5) * 28)
    rgba = remap(np.dstack([c["rgb"], c["al"]]), XX + d[0], YY + d[1])
    rgb = blur(rgba[..., :3], 1.6); al = np.clip(blur(rgba[..., 3], 2) * 1.2, 0, 1)
    rgb = rgb * 1.0
    return bg, rgb, al, lambda f: blur(f, 1.3) * .9 + .1 * blur(f, 9)

def s_expressionist(c):
    t = c["t"]
    d = (XX * .7 - YY * 1.0 + 40 * np.sin(XX * .02 + t * 4))
    bg = gmap(((d / 160) % 1), [(0, (.95, .45, .05)), (.5, (.1, .2, .75)), (1, (.95, .45, .05))])
    bg = bg * (.8 + .4 * nz(4, 161, 0, 0))[..., None]
    sw = 18 * np.sin(YY * .02 + t * 7)
    rgba = remap(np.dstack([c["rgb"], c["al"]]), XX + sw, YY)
    rgb = posterize(rgba[..., :3], 6)
    al = rgba[..., 3]
    out = ndi_dilate(al > .5, 7)
    rgb = np.where((out & (al < .5))[..., None], np.array([.04, .02, .06]), rgb)
    al = np.maximum(al, out.astype(np.float32))
    return bg, rgb, al, None

def ndi_dilate(m, it):
    return ndi.binary_dilation(m, iterations=it)

def s_futurist(c):
    t = c["t"]; r = rnd("fut")
    bg = solid((.9, .85, .7))
    def pl(d):
        for i in range(14):
            y = r.rand() * H; a = r.rand() * 300 + 100
            col = [(210, 30, 30), (20, 20, 20), (230, 150, 30), (40, 80, 160)][i % 4] + (255,)
            x0 = (r.rand() * W + t * 900 * (.5 + r.rand())) % (W + 400) - 400
            d.polygon([(x0, y), (x0 + a * 3, y - 40), (x0 + a * 3, y + 40 + r.rand() * 80), (x0, y + 60)], fill=col)
    bg = drawA(bg, pl)
    base = np.dstack([c["rgb"], c["al"]]); comp = np.zeros_like(base)
    for i in range(7, -1, -1):
        off = i * 46 + 12 * math.sin(t * 6 + i)
        tr = remap(base, XX + off, YY + 4 * i * math.sin(t * 8))
        tr = ndi.uniform_filter1d(tr, 30 if i else 1, axis=1)
        tr[..., :3] = hue(tr[..., :3], i * .35)
        a = tr[..., 3:] * (1 - i * .1)
        comp[..., :3] = comp[..., :3] * (1 - a) + tr[..., :3] * a; comp[..., 3] = np.maximum(comp[..., 3], a[..., 0])
    return bg, comp[..., :3], comp[..., 3], None

def s_dada(c):
    t = c["t"]; k = int(t * 8); r = rnd("dada", k)
    bg = solid((.88, .84, .74)) * (.95 + .05 * nz(4, 171))[..., None]
    syll = ["GLORP", "ROT", "BOG", "MUCK", "SLOP", "NO", "YES", "WHY", "ZORB", "SWAMP", "DADA", "ECHO", "HOLE", "FLUX"]
    def txt(d):
        for i in range(26):
            d.text((r.rand() * W - 50, r.rand() * H), r.choice(syll) + " " + r.choice(syll), font=font(int(18 + r.rand() * 40), True), fill=(20, 20, 20, 190))
    bg = drawA(bg, txt)
    dots = (((XX % 14) - 7) ** 2 + ((YY % 14) - 7) ** 2) < (3 + 3 * np.sin(XX * .01)) ** 2
    bg = bg * (1 - .25 * (dots & (nz(80, 172) > .5))[..., None])
    n = 9; sx, sy = rnd("dsd").rand(n) * W * .8 + 150, rnd("dsd2").rand(n) * H * .7 + 100
    lab = ((XX[..., None] - sx) ** 2 + (YY[..., None] - sy) ** 2).argmin(-1)
    base = Image.fromarray((np.dstack([c["rgb"], c["al"]]) * 255).astype(np.uint8), "RGBA")
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i in range(n):
        m = (lab == i)
        mi = Image.fromarray((m * 255).astype(np.uint8))
        piece = Image.composite(base, Image.new("RGBA", (W, H), (0, 0, 0, 0)), mi)
        border = Image.fromarray((ndi_dilate(m & (np.asarray(base)[..., 3] > 20), 5) * 255).astype(np.uint8))
        paper = Image.new("RGBA", (W, H), (245, 240, 225, 255)); paper.putalpha(border)
        paper.alpha_composite(piece)
        ang = r.randn() * 14; dx, dy = r.randn(2) * 90
        cx, cy = sx[i], sy[i]
        out.alpha_composite(paper.rotate(ang, center=(cx, cy), translate=(dx, dy), resample=Image.BICUBIC))
    arr = np.asarray(out, np.float32) / 255
    # ransom letters
    rgb = arr[..., :3]; al = arr[..., 3]
    def post(f):
        rr = rnd("rl", k)
        for i, ch in enumerate("SWAMP"):
            x = 150 + i * 90 + rr.randn() * 8; y = 600 + rr.randn() * 14
            col = [(1, .9, .3), (.2, .2, .2), (.9, .2, .2), (.2, .6, .9), (1, 1, 1)][i]
            f = draw(f, lambda d: d.rectangle([x - 36, y - 40, x + 36, y + 40], fill=tuple(int(v * 255) for v in col)))
            f = text(f, ch, (x, y), 62, (0, 0, 0) if sum(col) > 2 else (1, 1, 1), 0, f=font(int(56 + rr.rand() * 14), True))
        return f
    return bg, rgb, al, post

def s_maximalist(c):
    t = c["t"]
    base = np.dstack([c["rgb"], c["al"]]); bg = solid((.1, .0, .2))
    st = (np.sin((XX + YY) * .06 + t * 6) > 0).astype(np.float32)
    bg = np.where(st[..., None] > 0, rainbow(XX / 400 + t * .5), rainbow(YY / 300 - t * .4))
    dot = (((XX % 40) - 20) ** 2 + ((YY % 40) - 20) ** 2) < 90
    bg = bg * (1 - .7 * dot[..., None])
    sm = []
    for i in range(12):
        gx, gy = i % 4, i // 4
        s = .26
        cx = (gx * 340 + 170 + t * 40 * (1 if gy % 2 else -1)) % (W + 200) - 100; cy = gy * 250 + 110
        tile = remap(base, (XX - cx) / s + W / 2, (YY - cy) / s + H * .55)
        tile[..., :3] = hue(tile[..., :3], i * .55 + t * 2)
        a = tile[..., 3:] * ((np.abs(XX - cx) < 190) & (np.abs(YY - cy) < 110))[..., None]
        bg = bg * (1 - a) + tile[..., :3] * a
    r = rnd("mx", int(t * 12))
    def post(f):
        f = sat(f, 1.5)
        for i in range(30):
            f = text(f, "✺", (r.rand() * W, r.rand() * H), int(20 + r.rand() * 40), tuple(r.rand(3) * .5 + .5), 0)
        return f
    return bg, hue(c["rgb"], math.sin(t * 5)), c["al"], post

def s_minimalist(c):
    t = c["t"]; ts = c["ts"]
    bg = solid((.98, .98, .97))
    al = c["al"]
    # mug becomes a flat silhouette, small and still
    s = .5; rgba = remap(np.dstack([c["rgb"], c["al"]]), (XX - W / 2) / s + W / 2, (YY - H * .6) / s + H * .55)
    flat = np.ones((H, W, 3), np.float32) * np.array([.16, .42, .22])
    bg[int(H * .85):int(H * .85) + 3] = .1
    dy = (ts - .4) ** 2 * 700 if ts > .4 else 0
    drop = np.hypot(XX - 655, YY - (H * .78 + dy + 20)) < 8
    if ts > .4: bg = np.where(drop[..., None], flat, bg)
    return bg, flat, rgba[..., 3], None

def s_found(c):
    t = c["t"]; k = int(t * 24)
    bg = solid((.01, .02, .01))
    foc = 1 + 7 * abs(math.sin(t * 2.6))
    def post(f):
        r = rnd("ff2", k)
        f = blur(f, foc * .3)
        g = lum(f)
        beam = np.exp(-(((XX - W * (.5 + .08 * math.sin(t * 3))) / 480) ** 2 + ((YY - H * .5) / 330) ** 2))
        g = np.clip(g * .85 * (.2 + beam), 0, 1.0)
        out = np.dstack([g * .35, g, g * .4]) + (r.rand(H, W, 1).astype(np.float32) - .5) * .3
        if k % 24 < 12: out = draw(out, lambda d: d.ellipse([W - 150, 40, W - 118, 72], fill=(255, 30, 30)))
        out = text(out, "REC", (W - 100, 56), 34, (1, .15, .15), 2, anchor="lm", mono=True)
        out = text(out, "11:%02d:%02d" % (int(t) % 60, k % 60), (W - 60, H - 90), 30, (.7, 1, .7), 2, anchor="rm", mono=True)
        out = text(out, "▮▮▯", (70, 60), 30, (.7, 1, .7), 2, anchor="lm", mono=True)
        return np.clip(out, 0, 1)
    return bg, c["rgb"], c["al"], post

def s_mecha(c):
    t = c["t"]
    bg = vgrad((.02, .06, .1), (.04, .12, .2))
    hexg = (np.sin(XX * .07) * np.sin((YY + XX * .5) * .07) > .85)
    bg = bg + hexg[..., None] * np.array([0, .25, .35]) * .5
    cx, cy = W / 2, H * .55
    def hud(d):
        for i, R in enumerate((330, 380, 440)):
            a0 = t * 60 * (1 if i % 2 else -1)
            d.arc([cx - R, cy - R, cx + R, cy + R], a0, a0 + 240, fill=(0, 230, 255, 220), width=5)
            for j in range(24):
                a = math.radians(a0 + j * 15 + 7); d.line([cx + (R - 12) * math.cos(a), cy + (R - 12) * math.sin(a), cx + (R + 8) * math.cos(a), cy + (R + 8) * math.sin(a)], fill=(255, 150, 0, 220), width=3)
        y = (t * 400) % H; d.rectangle([0, y, W, y + 4], fill=(0, 255, 255, 140))
    bg = drawA(bg, hud)
    def post(f):
        f = text(f, "SYNC %d%%" % min(100, 40 + int(c["u"] * 60)), (W - 150, H - 80), 44, (1, .7, .1), 3, anchor="rm", mono=True)
        r = rnd("sp", int(t * 24))
        for i in range(16):
            x = cx + r.randn() * 330; y = cy + r.randn() * 200
            f = draw(f, lambda d: d.line([x, y, x + r.randn() * 40, y + r.randn() * 40], fill=(255, 220, 100), width=2))
        return f
    return bg, c["rgb"], c["al"], post

def s_holo(c):
    t = c["t"]; k = int(t * 24); r = rnd("holo", k)
    bg = solid((.0, .02, .05)) + (np.sin(XX * .05) * np.sin(YY * .05) > .97)[..., None] * np.array([0, .4, .6])
    rgb = c["rgb"]
    iri = rainbow(lum(rgb) * 1.5 + YY / 500 - t * .5)
    rgb = np.clip(iri * (.4 + lum(rgb)[..., None]) * 1.0 + edges(rgb)[..., None] * .02 * np.array([0, 1, 1]), 0, 1)
    al = c["al"] * (.78 + .15 * math.sin(t * 40) + (r.rand() > .9) * -.4)
    out = np.dstack([rgb, al])
    for _ in range(6):
        y = r.randint(0, H - 50); h = r.randint(8, 50); s = int(r.randn() * 45)
        out[y:y + h] = np.roll(out[y:y + h], s, 1)
    def post(f):
        f = f * (.7 + .3 * (YY % 3 < 1.5))[..., None]
        return screen(f, blur(f, 6) * .6)
    return bg, out[..., :3], np.clip(out[..., 3], 0, 1), post

FIRE = [(0, (0, 0, 0)), (.2, (.45, 0, 0)), (.5, (.9, .25, 0)), (.8, (1, .75, .1)), (1, (1, 1, .8))]
def s_pixeldoom(c):
    t = c["t"]
    heat = np.clip(1.5 * (YY / H) ** 1.4 + (nz(16, 181, 0, -t * 260) - .5) * 1.1 + (nz(8, 182, t * 20, -t * 400) - .5) * .5 - .25, 0, 1)
    bg = gmap(heat, FIRE)
    rgb = c["rgb"] * np.array([1.2, .6, .5])
    def post(f):
        small = np.asarray(pix(f, 4), np.float32) / 255
        pal = np.array([[0, 0, 0], [.2, .05, .02], [.4, .1, .05], [.6, .15, .08], [.8, .2, .1], [1, .35, .1], [1, .6, .1], [1, .9, .3], [.35, .25, .15], [.55, .42, .25], [.9, .8, .6], [.1, .3, .1]], np.float32)
        q = quant(small, pal, .12)
        out = np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((W, H), Image.NEAREST), np.float32) / 255
        out[int(H * .86):] = np.array([.25, .2, .18]); out[int(H * .86):int(H * .86) + 4] = .05
        out = text(out, "HEALTH 666%", (W * .5, H * .93), 38, (.9, .15, .1), 3, anchor="lm", mono=True)
        out = text(out, "AMMO ∞", (W - 130, H * .93), 38, (1, .8, .2), 3, anchor="rm", mono=True)
        return out
    return bg, rgb, c["al"], post

def s_terror(c):
    t = c["t"]; ts = c["ts"]; u = c["u"]
    bg = solid((0, 0, 0))
    r = rnd("eyes")
    def eyes(d):
        for i in range(int(260 * ease(u * 1.3))):
            x, y = r.rand() * W, r.rand() * H; s = 5 + r.rand() * 12
            if abs(x - W / 2) < 400 and abs(y - H / 2) < 250 and r.rand() > .3: continue
            op = 255 if math.sin(t * 5 + i) > -.3 else 0
            d.ellipse([x - s * 1.6, y - s, x + s * 1.6, y + s], fill=(240, 240, 235, op)); d.ellipse([x - s * .5, y - s * .5, x + s * .5, y + s * .5], fill=(0, 0, 0, op))
    bg = drawA(bg, eyes)
    rr, aa = _pol(W / 2, H * .5)
    k = 1 + .10 * ease(u)
    fish = (rr / 560) ** 2 * .22 * ease(u)
    rgba = remap(np.dstack([c["rgb"], c["al"]]), W / 2 + (XX - W / 2) / (1 + fish), H * .5 + (YY - H * .5) / (1 + fish))
    rgb = sat(rgba[..., :3], .35) * (1 - .25 * ease(u))
    def post(f):
        q = np.random.RandomState(int(t * 24))
        f = f + (q.rand(H, W, 1).astype(np.float32) - .5) * .12
        return vignette(f, .55 + .8 * ease(u), 1.6)
    return bg, rgb, rgba[..., 3], post

STYLES = {}
for _s in ["photoreal", "claymation", "vhs", "bodyhorror", "vaporwave", "deepfried", "cosmic", "pixel8", "oilscream", "anime", "stopmotion",
           "cubist", "psyswirl", "noir", "cyberchrome", "baroque", "rupture", "surreal", "impressionist", "expressionist", "futurist",
           "dada", "maximalist", "minimalist", "found", "mecha", "holo", "pixeldoom", "terror"]:
    STYLES[_s] = globals()["s_" + _s]
