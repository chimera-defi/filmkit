import sys, os, math, json, colorsys, functools
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__))
from fx import *
from styles import S
import styles_fx, intro
FPS = 24
ROOT = "."
# ---------------- timeline (single source of truth; audio + sheet read timeline.json) ----------------
def build_timeline():
    seg = []; t = 0.0
    for i, (slug, name, _) in enumerate(S):
        d = 1.4 if i < 10 else 1.25 if i < 20 else 1.05 if i < 28 else 1.8
        seg.append(dict(kind="cut", n=i + 1, slug=slug, name=name, t0=round(t, 4), t1=round(t + d, 4))); t += d
    for kind, d in (("devour", 4.6), ("card", 2.4)):
        seg.append(dict(kind=kind, t0=round(t, 4), t1=round(t + d, 4))); t += d
    return seg, t
SEG, TOTAL = build_timeline()
MT = TOTAL; OFF = 12.5; KI = intro.OFF / OFF; NF = int(round((TOTAL + OFF) * FPS))
CURSE = {1: "GLORP.", 4: "BOG-WRATH!", 6: "ROT-MOUTH!!", 9: "AAAUGHHH!", 12: "MUCK AND RUIN!", 15: "HUNGRY!",
         18: "SLIME-BORN!", 21: "CURSE YE, SWAMP!", 23: "RRRRRGGGH!!", 25: "SOMETHING'S IN THE BOG", 27: "SWAMP SWAMP SWAMP", 29: "I SEE EVERYTHING"}

@functools.lru_cache(None)
def mug(slug_idx):
    if slug_idx == 0 or slug_idx == 14 - 1 + 0 and False: pass
    name = "00_base.png" if slug_idx == 1 else None
    if name is None:
        name = "%02d_%s.png" % (slug_idx, S[slug_idx - 1][0])
    return Image.open(ROOT + "/art/k2/" + name).convert("RGBA")

def cam(t):
    I = min(t / 46.6, 1.0)
    s = 1.0 + .10 * I + .035 * math.sin(2 * math.pi * t / 5.3)
    th = (.03 + .07 * I) * math.sin(2 * math.pi * t / 3.7)
    sh = 1.5 + 9 * I * I
    tx = sh * math.sin(t * 31) + 18 * math.sin(t * .9); ty = sh * math.cos(t * 27) + 10 * math.sin(t * 1.3)
    return s, th, tx, ty
def camp(p, s, th, tx, ty, cx=W / 2, cy=H * .55):
    x, y = p[0] - cx - tx, p[1] - cy - ty   # inverse of the above
    x, y = (math.cos(-th) * x - math.sin(-th) * y), (math.sin(-th) * x + math.cos(-th) * y)
    return cx + (p[0] - cx) * 0 + 0, 0
def place(p, s, th, tx, ty, cx=W / 2, cy=H * .55):
    x, y = (p[0] - cx) * s, (p[1] - cy) * s
    x, y = math.cos(th) * x - math.sin(th) * y, math.sin(th) * x + math.cos(th) * y
    return cx + x + tx, cy + y + ty
def layer(im, s, th, tx, ty, cx=W / 2, cy=H * .55):
    a, b = math.cos(th) / s, math.sin(th) / s
    d, e = -b, a
    c = cx - (a * (cx + tx) + b * (cy + ty)); f = cy - (d * (cx + tx) + e * (cy + ty))
    out = im.convert("RGBa").transform((W, H), Image.AFFINE, (a, b, c, d, e, f), Image.BICUBIC).convert("RGBA")
    arr = np.asarray(out, np.float32) / 255
    return arr[..., :3].copy(), arr[..., 3].copy()


def cam2(t, ts, d, n):
    """per-cut camera move: push, pull, whip-pan, roll, punch, orbit; shake grows over the film"""
    e = ease(ts / d); I = min(t / 37.0, 1.0); sg = 1 if n % 2 else -1
    sh = 3 + 11 * I
    shx = sh * math.sin(t * 37 + n) ; shy = sh * math.cos(t * 29 + 2 * n)
    mv = (n - 1) % 6; s = 1.1; th = 0.0; tx = 0.0; ty = 0.0
    if mv == 0: s = 1.08 + .5 * e; th = sg * .05 * e
    elif mv == 1: s = 1.65 - .6 * e; th = -sg * .12 * (1 - e)
    elif mv == 2: s = 1.15 + .1 * e; tx = sg * 460 * (1 - ease(ts / .4)) ** 2; th = sg * .05 * (1 - e)
    elif mv == 3: s = 1.3 - .15 * e; th = sg * (.6 * (1 - ease(ts / .7)) + .04)
    elif mv == 4: s = 1.12 + .55 * math.exp(-ts * 6) + .12 * e; ty = 30 * math.sin(ts * 15) * math.exp(-ts * 4)
    else: s = 1.2 + .06 * math.sin(ts * 5); tx = sg * 200 * math.sin(ts / d * 3.0); th = sg * .14 * math.sin(ts / d * 3.0 + 1)
    return s, th, tx + shx, ty + shy

MOUTH0 = (634, 497); EYES0 = [(495, 271), (746, 271)]

# ---------------- slime: ooze (varying thickness, stretch, gravity, pooling) ----------------
GRAV = 2600.0
DRIPS = [(-120, 36, 2.6, 0.0, 250, 20), (-45, 44, 3.3, 1.1, 330, 26), (35, 46, 2.9, 1.9, 200, 18), (105, 38, 3.5, .5, 290, 22),
         (150, 30, 2.3, 2.4, 150, 14), (-139, -190, 4.0, .7, 120, 9), (112, -190, 3.7, 2.8, 140, 10)]
def _drip(t, i, spec, mx, my, sc):
    dx, dy, P, ph, Lm, wt = spec
    k = int((t + ph) // P); cyc = ((t + ph) % P) / P
    r = rnd("sl", i, k)
    Lm = Lm * (.7 + .6 * r.rand()) * sc; wt = wt * (.85 + .3 * r.rand()) * sc; fdet = .55 + .15 * r.rand()
    x0 = mx + (dx + 10 * (r.rand() - .5)) * sc; y0 = my + dy * sc
    return k, cyc, Lm, wt, fdet, x0, y0
def slime(f, t, mouth, mode="normal", pool=True, sc=1.0):
    if mode == "none": return f
    hh = (.27 + .22 * math.sin(t * .8)) % 1
    col = np.array(colorsys.hsv_to_rgb(hh, .8, 1.0), np.float32); dark = np.array(colorsys.hsv_to_rgb(hh, 1, .35), np.float32)
    if mode == "gray": col = np.array([.78, .78, .78], np.float32); dark = np.array([.12, .12, .12], np.float32)
    if mode == "flat": col = dark = np.array([.16, .43, .24], np.float32)
    mx, my = mouth
    cv = Image.new("L", (W, H), 0); d = ImageDraw.Draw(cv)
    def C(x, y, r):
        r = max(r, 1.4); d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    # lip body: thick slime lying along the lower lip, thickness wobbling
    for x in range(int(mx - 175 * sc), int(mx + 175 * sc), 5):
        q = (x - mx) / (175 * sc)
        C(x, my + 30 * sc + 5 * math.sin(x * .05 + t * 2.1) , (11 + 7 * math.cos(q * 1.4) ** 2 + 4 * math.sin(x * .11 - t * 1.7)) * sc)
    bumps = []
    floor = H + 4
    for i, spec in enumerate(DRIPS):
        k, cyc, Lm, wt, fdet, x0, y0 = _drip(t, i, spec, mx, my, sc)
        sway = lambda s: (7 * math.sin(t * 1.6 + i * 1.7) + 3 * math.sin(t * 4.1 + i)) * s * sc
        C(x0, y0, wt * .55)                                     # bead on the lip
        if cyc < fdet:                                          # grow: stretches under its own weight
            g = cyc / fdet; L = Lm * g ** 1.7; wn = wt + (2.4 * sc - wt) * g ** .6
            n = max(2, int(L / 4))
            for j in range(n + 1):
                s = j / n; w = wn + (wt - wn) * (1 - s) ** 3 + 1.4 * sc * math.sin(s * 9 + t * 2 + i)
                C(x0 + sway(s), y0 + L * s, w * .5)
            rb = (6 + 9 * g ** 1.2) * sc * (.9 + .1 * math.sin(t * 9 + i))
            xe, ye = x0 + sway(1), y0 + L
            C(xe, ye + rb * .35, rb); C(xe, ye - rb * .5, rb * .72)
        else:                                                   # detach: bulb falls, string snaps back up
            c2 = (cyc - fdet) / (1 - fdet); tau = c2 * P_of(spec) * (1 - fdet)
            ys = y0 + Lm; yb = ys + .5 * GRAV * tau * tau; vy = GRAV * tau
            xe = x0 + sway(1) * max(0, 1 - tau * 3)
            ret = max(0.0, 1 - ease(c2 / .35))                      # retracting string
            L2 = Lm * ret
            if L2 > 3:
                n = max(2, int(L2 / 4))
                for j in range(n + 1):
                    s = j / n; C(x0 + sway(s), y0 + L2 * s, (2.2 + (wt - 2.2 * sc) * (1 - s) ** 3 * ret) * sc * .5 + .3)
                C(x0 + sway(1), y0 + L2, 3.5 * sc * ret + 1.5)
            fl = H - 8
            if yb < fl:
                rb = 12 * sc * (1 - .25 * min(1, vy / 1600)); st = 1 + .9 * min(1, vy / 1400)
                C(xe, yb, rb); C(xe, yb - rb * (st - 1) * 1.6, rb * .8); C(xe, yb - rb * (st - 1) * 3.2, rb * .5)
                if vy > 500: C(xe, yb - rb * (st - 1) * 4.6, 2.2)     # thin trailing thread
            else:
                tl = math.sqrt(max(0, 2 * (fl - ys) / GRAV)); bumps.append((xe, tau - tl))
    # pooling: surface wobbles and kicks up where drops land
    if pool:
        xs = np.arange(0, W + 8, 8, dtype=np.float32)
        base = 20 + 7 * np.sin(xs * .02 + t * 1.3) + 5 * np.sin(xs * .057 - t * 2.1)
        for bx, dt in bumps:
            if 0 <= dt < 1.6: base = base + 26 * math.exp(-dt * 3.2) * (1 + .5 * np.cos(dt * 16 + np.abs(xs - bx) * .06)) * np.exp(-((xs - bx) / 55) ** 2)
        pts = [(float(x), float(H - h)) for x, h in zip(xs, base)] + [(W + 8, H + 4), (0, H + 4)]
        d.polygon(pts, fill=255)
    F = ndi.gaussian_filter(np.asarray(cv, np.float32) / 255, 2.3)
    a = smooth(F, .36, .5)
    if a.max() <= 0: return f
    Hh = ndi.gaussian_filter(F, 4.0); gy, gx = np.gradient(Hh)
    lit = np.clip(.62 - (gx * .8 + gy * 1.0) * 5.5, 0, 1)
    spec = np.clip(-(gx * .7 + gy * .9) * 9 - .35, 0, 1) ** 1.5
    thick = np.clip((Hh - .25) * 2.0, 0, 1)
    body = (dark * (1 - lit[..., None] * .8 - thick[..., None] * .15) + col * (lit[..., None] * .8 + thick[..., None] * .15)) * 1.0
    body = body + spec[..., None] * .9 + .12 * a[..., None] * col
    return np.clip(f * (1 - .94 * a[..., None]) + np.clip(body, 0, 1) * .94 * a[..., None], 0, 1)
def P_of(spec): return spec[2]

# ---------------- global passes ----------------
def psy(f, t, amt, beat):
    if amt <= 0: return f
    px = int(2 + 5 * beat * amt)
    f = shift_ch(f, px, 0) if px > 1 else f
    bl = blur(np.clip(f - .55, 0, 1), 12)
    tint = rainbow(t * .25 + XX / 1500)
    f = np.clip(f + bl * (.5 + .5 * tint) * 1.2 * amt, 0, 1)
    return f

def counter(f, n, name):
    tag = "%02d/29" % n
    f = text(f, tag, (28, H - 56), 44, (1, 1, 1), 5, anchor="lm", f=font(44))
    f = text(f, name.upper(), (28 + 150, H - 56), 28, (1, 1, 1), 4, anchor="lm", f=font(28))
    return f

# ---------------- ending ----------------
def orb(f, p, r, t, k=1.0):
    x, y = p
    g = np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (2 * r ** 2))
    f = screen(f, g[..., None] * np.array([1, .85, .3]) * 1.3 * k)
    def dr(d):
        rr = rnd("orb"); n = 18; pts = []
        for i in range(n):
            a = rr.rand() * 6.28 + t * (.8 + rr.rand()); rad = r * (.3 + .75 * rr.rand())
            pts.append((x + rad * math.cos(a), y + rad * math.sin(a) * .9))
        for i in range(n):
            for j in range(i + 1, n):
                if (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2 < (r * .75) ** 2:
                    d.line([pts[i], pts[j]], fill=(255, 255, 220, int(200 * k)), width=2)
        for pt in pts: d.ellipse([pt[0] - 4, pt[1] - 4, pt[0] + 4, pt[1] + 4], fill=(255, 255, 255, int(255 * k)))
    return drawA(f, dr)

SW = 1.1
def devour(t, ts, u):
    base = mug(29)
    s, th, tx, ty = cam(t)
    s0 = s * (1 + .15 * ease((ts - .5) / .5)) * (1 + .4 * ease((ts - 1.3) / 3.2))
    th0 = th * (1 - ease(ts / 1)); tx0, ty0 = tx * 1.5, ty * 1.5
    rgb, al = layer(base, s0, th0, tx0, ty0)
    mouth = place(MOUTH0, s0, th0, tx0, ty0)
    bg = styles_fx.s_photoreal(dict(t=t, ts=ts, u=u, rgb=rgb, al=al, mouth=mouth, eyes=[]))[0]
    f = over(bg, rgb, al)
    sw = ts - SW
    if sw > 0:
        k = ease(sw / .5)
        cr = np.clip(1 - 7 * np.abs(nz(20, 201, 0, 0) - .5), 0, 1) * (nz(80, 202) > .35) * al
        pulse = .6 + .4 * math.sin(sw * 14)
        eyeg = sum(np.exp(-((XX - ex) ** 2 + (YY - ey) ** 2) / (2 * 35 ** 2)) for ex, ey in [place(e, s0, th0, tx0, ty0) for e in EYES0])
        f = f + (cr * k * pulse)[..., None] * np.array([.5, .95, 1]) * 1.2 + (eyeg * k)[..., None] * np.array([.6, 1, 1]) * 1.2
        f = f + (al * k * .25 * pulse)[..., None] * np.array([.2, .5, .6])
    f = slime(f, t, mouth, sc=s0)
    if ts < SW + .1:
        a = ease(ts / SW)
        p0 = (W * .88, H * .1); p1 = mouth; ctrl = (W * .85, H * .55)
        x = (1 - a) ** 2 * p0[0] + 2 * (1 - a) * a * ctrl[0] + a * a * p1[0]; y = (1 - a) ** 2 * p0[1] + 2 * (1 - a) * a * ctrl[1] + a * a * p1[1]
        rad = 90 * (1 - .75 * a ** 2) * (1 + .1 * math.sin(t * 20))
        f = orb(f, (x, y), rad, t)
        if ts > .5:
            r_ = np.hypot(XX - mouth[0], YY - mouth[1]); an = np.arctan2(YY - mouth[1], XX - mouth[0])
            f = f + ((np.sin(an * 40 + t * 30) > .6) * np.exp(-r_ / 300) * ease((ts - .5) / .6))[..., None] * .35
    if SW < ts < SW + .22: f = screen(f, np.ones_like(f) * (1 - (ts - SW) / .22))
    f = f * (1 + .15 * math.sin(t * 50))
    return np.clip(f, 0, 1), mouth

def endcard(t, ts):
    dv = next(g for g in SEG if g["kind"] == "devour")
    f, _ = devour(t, dv["t1"] - dv["t0"] + ts, 1.0)
    f = f * (.32 + .08 * math.sin(t * 6)) * ease(ts / .3 + .0001) if False else f * .3
    k = ease(ts / .5)
    for y, line in ((300, "Images: GPT Image 2"), (370, "Film, motion, sound: Claude Sonnet 5.5"), (440, "FilmKit")):
        f = text(f, line, (W / 2, y), 40, (.92, .92, .92), 4, (0, 0, 0))
    return f * (.5 + .5 * k)

intro.HOOKS.update(slime=slime, psy=psy)
# ---------------- frame ----------------
def frame(fi):
    t = fi / FPS
    if t < OFF: return intro.frame_u8(t * KI)
    t -= OFF
    sg = next((g for g in SEG if g["t0"] <= t < g["t1"]), SEG[-1])
    ts = t - sg["t0"]; u = ts / (sg["t1"] - sg["t0"])
    beat = max(0, 1 - ((t % .4) / .12))
    if sg["kind"] == "devour": f, _ = devour(t, ts, u)
    elif sg["kind"] == "card": f = endcard(t, ts)
    else:
        n = sg["n"]; slug = sg["slug"]
        if slug == "minimalist": s, th, tx, ty = 1, 0, 0, 0
        else:
            s, th, tx, ty = cam2(t, ts, sg["t1"] - sg["t0"], n)
        rgb, al = layer(mug(n), s, th, tx, ty)
        mouth = place(MOUTH0, s, th, tx, ty); eyes = [place(e, s, th, tx, ty) for e in EYES0]
        c = dict(t=t, ts=ts, u=u, rgb=rgb, al=al, mouth=mouth, eyes=eyes)
        bg, rgb2, al2, post = styles_fx.STYLES[slug](c)
        f = over(bg, rgb2, al2)
        mode = "gray" if slug == "noir" else "flat" if slug == "minimalist" else "normal"
        if slug == "minimalist": mode = "none"
        f = slime(f, t, mouth, mode, sc=s)
        if post: f = post(f)
        f = psy(f, t, 0.0 if slug in ("minimalist",) else .35 if slug == "noir" else 1.0, beat)
        if n in CURSE:
            jx, jy = np.random.RandomState(int(t * 24)).randn(2) * 4
            f = text(f, CURSE[n], (W / 2 + jx, 70 + jy), 68, (1, 1, 1) if slug != "minimalist" else (0, 0, 0), 7 if slug != "minimalist" else 0, (0, 0, 0))
        f = counter(f, n, sg["name"])
        # transition: flash + chroma tear in the first frames of the cut
        if ts < .1 and slug != "minimalist":
            k = 1 - ts / .1
            f = shift_ch(f, int(44 * k * k), 0)
        if slug != "minimalist":
            dtx = tx - cam2(t - 1 / FPS, max(ts - 1 / FPS, 0), sg["t1"] - sg["t0"], n)[2] if ts > 1 / FPS else 0
            if abs(dtx) > 14:
                m = int(min(abs(dtx), 140) / 3); f = (f + np.roll(f, m, 1) + np.roll(f, -m, 1) + np.roll(f, 2 * m, 1) * .5 + np.roll(f, -2 * m, 1) * .5) / 4
    return (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)

def main():
    a, b = int(sys.argv[1]), int(sys.argv[2]); out = sys.argv[3]
    os.makedirs(out, exist_ok=True)
    for fi in range(a, b):
        Image.fromarray(frame(fi)).save("%s/f%05d.png" % (out, fi), compress_level=1)

if __name__ == "__main__":
    if sys.argv[1] == "tl":
        json.dump(dict(seg=SEG, total=TOTAL, nf=NF, fps=FPS, off=OFF), open(ROOT + "/timeline.json", "w"), indent=1); print(TOTAL, NF)
    else: main()
