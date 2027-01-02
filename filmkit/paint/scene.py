"""Code-painted scenes: every plane is painted flat in a panel, then warped through ONE metric camera; one sun vector
drives the floor shadows, wall light bars, post/bench shadows and light shafts. Layers (far / mid / fg) are kept as RGBA.

Technique credit: fofr.ai, "Painting 1990s anime scenes in Python" (2026-11-20): paint flat then warp in 3D, one sun
vector, depth bands with tapered ink, gouache dabs, 35mm finish, crop-audit loop. This is our own implementation."""
import numbers
import time
import numpy as np
from types import SimpleNamespace
from PIL import Image, ImageDraw, ImageFont
from .cam import Camera, warp, fog
from .comp import over, lerp, box_faces, prism_shadow, roof
from .light import sun, shadow_on_floor, beam
from .texture import fbm, gblur, gouache, voronoi_flagstones, paper_tooth
from .ink import Ink, stroke, bokeh
from .finish import finish

MIST = np.array([.84, .74, .72], np.float32); SCENES = {}; MAX_DIM = 65535
def scene(f): SCENES[f.__name__] = f; return f
def paint_scene(name="platform", w=2048, h=1152, seed=1):
    """-> SimpleNamespace(image=PIL RGB, array=float32 HxWx3, layers={'far','mid','fg'} RGBA, seconds)."""
    if not isinstance(name, str) or name not in SCENES: raise KeyError(f"unknown scene {name!r}; have {sorted(SCENES)}")
    for label, v in (("w", w), ("h", h)):
        if isinstance(v, bool) or not isinstance(v, numbers.Integral): raise ValueError(f"{label} must be an integer, got {type(v).__name__}")
        if v < 0: raise ValueError(f"{label} must be >= 0, got {v}")
        if v > MAX_DIM: raise ValueError(f"{label} must be <= {MAX_DIM}, got {v}")
    if int(w) * int(h) > (Image.MAX_IMAGE_PIXELS or 89_478_485):
        raise ValueError(f"w*h must be <= {Image.MAX_IMAGE_PIXELS or 89_478_485} pixels, got {w}x{h}")
    if isinstance(seed, bool) or not isinstance(seed, numbers.Integral): raise ValueError(f"seed must be an integer, got {type(seed).__name__}")
    if seed < 0: raise ValueError(f"seed must be >= 0, got {seed}")
    w, h, seed = int(w), int(h), int(seed)
    if w == 0 or h == 0:
        a = np.zeros((h, w, 3), np.float32)
        return SimpleNamespace(array=a, image=Image.fromarray(np.zeros((h, w, 3), np.uint8)), layers={n: np.zeros((h, w, 4), np.float32) for n in ("far", "mid", "fg")}, seconds=0.0)
    t0 = time.time(); r = SCENES[name](w, h, seed); r.seconds = time.time() - t0; return r

@scene
def platform(w, h, seed):
    rng = np.random.default_rng(seed); k = w / 2048; q = max(.25, min(1.0, k)); cam = Camera((1.2, -6, 1.6), (.15, 3.95, 1.0), 55, w, h); S = sun(184, 11)
    yh = cam.project(cam.eye + np.array([-.1, .995, 0]) * 1e5)[1]; sx, sy, _ = cam.project(cam.eye - S * 1e3)
    X, Y = np.meshgrid(np.arange(w), np.arange(h)); rowd = lambda z0: (cam.eye[2] - z0) * cam.fl / np.maximum(np.arange(h) - yh, 1.0)[:, None] * np.ones((1, w))
    pl = lambda p0, e1, e2, pw, ph, img: warp(img, cam.plane_h(p0, e1, e2, pw, ph), w, h, cam.fl)
    # ---- far band: sky, sun glow, three hill ridges, meadow, ballast with sleepers, rails
    t = np.clip(Y / yh, 0, 1) ** .8; sky = lerp(lerp((.36, .40, .60), (.78, .60, .62), np.clip(t * 1.6, 0, 1)), (.93, .80, .72), np.clip(t * 1.6 - .6, 0, 1))
    cl = np.asarray(Image.fromarray(fbm(h // 2, w // 8, ((18, 1), (7, .5)), seed), "F").resize((w, h))); sky += (.05 * cl * np.clip(1 - np.abs(t - .45) * 2.2, 0, 1))[..., None]
    r = np.hypot(X - sx, Y - sy) / w; sky = 1 - (1 - sky) * (1 - (np.exp(-(r / .3) ** 2)[..., None] * .55 * np.array([1, .78, .5]) + np.exp(-(r / .035) ** 2)[..., None] * np.array([1, .95, .8])).clip(0, 1))
    for i, (base, amp, mist, fq) in enumerate(((-30, 26, .75, .1), (-6, 34, .5, .07), (10, 26, .3, .03))):
        n = fbm(4, w, ((w * fq, 1), (w * fq * .3, .5), (w * .006, .15 * i)), seed + 10 + i)[0]; edge = yh + base * k - amp * k * (.5 + .5 * np.clip(n / 2, -1, 1))
        m = np.clip(Y - edge[None], 0, 1)[..., None]; sky = sky * (1 - m) + lerp((.40, .42, .56), (.18, .24, .28), np.full((h, w), i / 2.0))[..., :] * (1 - mist) * m + MIST * mist * m
    far = np.concatenate([sky, np.ones((h, w, 1))], -1).astype(np.float32); MW, MH = int(1000 * q), int(2040 * q); gy = fbm(MH, MW, ((60 * q, 1), (18 * q, .6)), seed + 4)
    mea = np.concatenate([lerp((.20, .28, .20), (.50, .48, .26), np.clip(.5 + .4 * gy, 0, 1)), np.ones((MH, MW, 1))], -1).astype(np.float32)
    o, d = pl((-40, 200, -.9), (100, 0, 0), (0, -204, 0), MW, MH, mea); o[..., :3] = fog(o[..., :3] * (1.1, 1, .85), d, MIST, 4, .018); far = over(far, o)
    PM = 50 * q; TH, TW = int(84 * PM), int(6 * PM); tb = np.zeros((TH, TW, 4), np.float32); yy, xx = np.arange(TH)[:, None] / PM - 4, np.arange(TW)[None] / PM + 3.5; bn = fbm(TH, TW, ((2.5 * q, .6), (8 * q, .4)), seed + 5)
    tb[..., :3] = lerp((.34, .32, .30), (.50, .47, .42), np.clip(.5 + .3 * bn, 0, 1)); g = np.clip((xx - 7.0) / 1.0, 0, 1) * np.ones_like(yy); tb[..., :3] = lerp(tb[..., :3], (.34, .40, .27), g)
    for yc in np.arange(-4, 80, .62):
        r0, r1 = int((yc + 4) * PM), int((yc + 4.26) * PM); tb[r0:r1, int(.72 * PM):int(3.32 * PM), :3] = np.array((.26, .20, .17)) * (.8 + .4 * rng.random())
    tb[..., 3] = np.clip((9.5 - xx) / .9, 0, 1) * np.clip((80 - yy) / 12, 0, 1) * np.ones_like(yy)
    o, d = pl((3.5, 80, -.8), (6, 0, 0), (0, -84, 0), TW, TH, tb); o[..., :3] = fog(o[..., :3] * (1.1, .98, .85), d, MIST, 4, .018); far = over(far, o)
    rk = Ink(w, h); ysm = np.r_[np.linspace(-5, 20, 30), np.linspace(21, 150, 40)]
    for xr in (4.8, 6.235):
        sg = cam.clip_seg((xr, -5, -.68), (xr, 150, -.68), .2)                                   # rail = one 3D segment clipped at the lens, then projected
        if sg is None: continue
        P = np.stack(cam.project(sg[0] + (sg[1] - sg[0]) * (ysm - ysm[0])[:, None] / (ysm[-1] - ysm[0]))); px = P[:2].T; zz = P[2]
        stroke(rk, px, .09 * cam.fl / zz, 0, (.20, .19, .22), seed, 0, .05); stroke(rk, px + (.25 * k, -.4 * k), .035 * cam.fl / zz, 0, (.95, .72, .5), seed, 0, .05)
    ro = rk.result(); ro[..., :3] = fog(ro[..., :3], rowd(-.7), MIST, 4, .018); far = over(far, ro)
    far[..., :3] = lerp(far[..., :3], MIST, (np.exp(-((Y - yh) / (28 * k)) ** 2) * .65).astype(np.float32))     # horizon mist hides the ground panels' far edge
    far[..., :3] = gouache(far[..., :3], np.ones((h, w), np.float32), seed + 1, .03, 60)
    # ---- mid band: platform floor (Voronoi flags), station wall, canopy underside, posts, bench, lamp
    FW, FH, D = 5, 55, max(8, round(110 * q)); ids, edge = voronoi_flagstones(FW * D, FH * D, .85 * D, seed + 2, 5 * D / 110)
    tone = rng.random(ids.max() + 1).astype(np.float32)[ids]; moss = fbm(FH * D, FW * D, ((90 * q, 1), (25 * q, .5)), seed + 3)
    fl = np.zeros((FH * D, FW * D, 4), np.float32); fl[..., 3] = 1; stone = lerp((.50, .46, .44), (.64, .58, .52), tone) * (.96 + .04 * fbm(FH * D, FW * D, ((9 * q, .6), (3 * q, .4)), seed + 6))[..., None]
    gx = np.arange(FW * D)[None] / D - 1.5; ones = np.ones((FH * D, FW * D), np.float32); line = ((gx > 2.95) & (gx < 3.1) & (moss > -.5)) * 1.0
    stone = lerp(stone, (.30, .28, .27), (gx > 3.1) * ones); nm = np.clip(moss * .5 + .5, 0, 1); mortar = lerp((.17, .16, .16), (.22, .21, .19), nm)
    mortar = mortar + ((moss > .6) * edge)[..., None] * np.array([-.04, .08, -.06]); fl[..., :3] = lerp(stone, mortar, edge)
    fl[..., :3] = lerp(fl[..., :3], (.86, .72, .28), line * .85 * ones); fl[..., 3] = np.clip(np.arange(FH * D)[:, None] / D / 8, 0, 1) * np.ones((1, FW * D))
    o, d = pl((-1.5, 52, 0), (5, 0, 0), (0, -55, 0), FW * D, FH * D, fl)
    sh = shadow_on_floor(cam, lambda x, y: ((x > -1.5) & (x < 2.6)) * roof(y), S, 3.1, 0, 2.0 * k); lit = np.clip(1 - sh, 0, 1)[..., None]
    o[..., :3] = o[..., :3] * (np.array([.40, .46, .66]) * (1 - lit) + np.array([1.45, 1.1, .75]) * lit); o[..., :3] = fog(o[..., :3], d, MIST, 4, .018); mid = o
    WD = max(8, round(140 * q)); Wp, Hp = 40 * WD, int(3.6 * WD); wy, wz = (np.arange(Wp) / WD - 3)[None], (3.6 - np.arange(Hp) / WD)[:, None]
    wl = np.ones((Hp, Wp, 4), np.float32); low = (wz < 1.15) * np.ones((1, Wp)); wl[..., :3] = lerp((.80, .72, .58), (.20, .36, .32), low) * (1 - .12 * fbm(Hp, Wp, ((30 * q, 1), (9 * q, .5)), seed + 8)[..., None] * .3)
    wl[..., :3] *= (1 - .35 * (((wy % .14) < .012) * (wz < 1.15)))[..., None]; wl[..., :3] = lerp(wl[..., :3], (.88, .82, .68), ((np.abs(wz - 1.15) < .05) * np.ones((1, Wp))))
    for i, yc in enumerate((2.0, 7.5, 13, 24, 29.5, 35)):
        c0, c1 = int((yc - .8 + 3) * WD), int((yc + .8 + 3) * WD); r0, r1 = int((3.6 - 2.85) * WD), int((3.6 - 1.55) * WD); e = max(1, round(8 * q)); wl[r0 - e:r1 + e, c0 - e:c1 + e, :3] = (.88, .82, .68)
        gl = np.linspace(0, 1, r1 - r0)[:, None] * np.ones((1, c1 - c0)); wl[r0:r1, c0:c1, :3] = lerp((.48, .52, .62), (.10, .13, .18), gl) if i != 2 else lerp((1, .86, .52), (.80, .50, .22), gl)
        m4, m3 = max(1, round(4 * q)), max(1, round(3 * q)); wl[r0:r1, (c0 + c1) // 2 - m4:(c0 + c1) // 2 + m4, :3] = (.88, .82, .68); wl[r0 + (r1 - r0) // 3 - m3:r0 + (r1 - r0) // 3 + m3, c0:c1, :3] = (.88, .82, .68)
    d0, d1 = int((18.5 - .55 + 3) * WD), int((18.5 + .55 + 3) * WD); wl[int(1.3 * WD):Hp - 2, d0:d1, :3] = (.34, .19, .15); wl[int(1.45 * WD):int(2.05 * WD), d0 + round(12 * q):d1 - round(12 * q), :3] = (.26, .14, .12)
    bw, bh = round(310 * q), round(70 * q); bd = Image.new("RGB", (bw, bh), (30, 60, 52)); dr = ImageDraw.Draw(bd); dr.rectangle([4 * q, 4 * q, bw - 5 * q, bh - 5 * q], outline=(225, 215, 185), width=max(1, round(3 * q)))
    try: dr.text((22 * q, 12 * q), "HOLLOWAY", fill=(235, 225, 195), font=ImageFont.load_default(40 * q))
    except Exception: dr.rectangle([40 * q, 25 * q, 270 * q, 45 * q], fill=(235, 225, 195))
    wl[int(.8 * WD):int(.8 * WD) + bh, int((9.1 + 3) * WD):int((9.1 + 3) * WD) + bw, :3] = np.asarray(bd, np.float32) / 255
    yhit = wy + np.maximum(3.1 - wz, 0) * (S[1] / S[2])   # trace each wall point back along -sun to the canopy height
    wlit = np.where(wz >= 3.1, 1.0, 1 - roof(yhit)); wlit = gblur(wlit.astype(np.float32), 3 * q)[..., None]
    wl[..., :3] = wl[..., :3] * (np.array([.46, .52, .70]) * (1 - wlit) + np.array([.95, .8, .62]) * wlit) * (.7 + .3 * np.clip(wz / .8, 0, 1))[..., None]
    o, d = pl((-1.5, -3, 3.6), (0, 40, 0), (0, 0, -3.6), Wp, Hp, wl); o[..., :3] = fog(o[..., :3], d, MIST, 4, .018); mid = over(mid, o)
    CP = max(8, round(100 * q)); cp = np.ones((int(4.1 * CP), 28 * CP, 4), np.float32); cy = (np.arange(28 * CP) / CP)[None]; cx = (np.arange(int(4.1 * CP)) / CP)[:, None]
    cp[..., :3] = np.array([.34, .25, .19]) * (1 - .35 * ((cx % .13) < .012)[..., None] * np.ones((1, 1, 1))) * (.5 + .55 * cx / 4.1)[..., None]; qc = (cy % 3.3)
    cp[..., :3] = lerp(cp[..., :3], (.18, .13, .10) * np.ones(3), ((qc > 2.35) * np.ones_like(cx)).astype(np.float32)); cp[..., 3] = (qc < 2.6) * np.ones_like(cx)
    cp[..., :3] *= np.array([1, .9, .8], np.float32)                                          # warm canopy tint
    o, d = pl((-1.5, 6, 3.1), (0, 28, 0), (4.1, 0, 0), 28 * CP, int(4.1 * CP), cp); o[..., :3] = fog(o[..., :3], d, MIST, 4, .018); mid = over(mid, o)
    ik, sk = Ink(w, h), Ink(w, h); PO = [6 + 6.6 * i for i in range(5)]
    for yp in PO: prism_shadow(cam, sk, (2.43, 2.57, yp - .07, yp + .07), 0, 3.1, S)
    prism_shadow(cam, sk, (1.85, 2.35, 16.2, 18.6), .42, .47, S); prism_shadow(cam, sk, (1.85, 1.9, 16.2, 18.6), .47, .95, S)
    for yl in (16.3, 18.45):
        for xl in (1.9, 2.3): prism_shadow(cam, sk, (xl, xl + .05, yl, yl + .05), 0, .42, S)
    so = sk.result(); so[..., 3] *= .6 * lit[..., 0]; so[..., :3] = fog(so[..., :3], rowd(0), MIST, 4, .018); mid = over(mid, so)
    for yp in PO:
        a, b = (2.5, yp, 0), (2.5, yp, 3.1); pa, pb = np.stack(cam.project(np.array(a))[:2]), np.stack(cam.project(np.array(b))[:2]); za = cam.cam(np.array(a))[2]
        stroke(ik, [pa, pb], .16 * cam.fl / za, .16 * cam.fl / za, (.12, .20, .19), seed, 0, 0); stroke(ik, [pa + (.05 * cam.fl / za, 0), pb + (.05 * cam.fl / za, 0)], .035 * cam.fl / za, .035 * cam.fl / za, (.9, .62, .35), seed, 0, 0)
    for (x0, x1, y0, y1, z0, z1, col) in ((1.85, 1.9, 16.2, 18.6, .47, .95, (.40, .30, .20)), (1.85, 2.35, 16.2, 18.6, .42, .47, (.46, .34, .22))): box_faces(cam, ik, x0, x1, y0, y1, z0, z1, col)
    for yl in (16.3, 18.45):
        for xl in (1.9, 2.3): box_faces(cam, ik, xl, xl + .05, yl, yl + .05, 0, .42, (.12, .14, .15))
    lp = np.array([2.2, 20.7, 2.55]); lx, ly, lz = cam.project(lp); stroke(ik, [np.stack(cam.project(np.array([2.5, 20.7, 2.9]))[:2]), np.stack([lx, ly - .1 * cam.fl / lz])], .04 * cam.fl / lz, .03 * cam.fl / lz, (.12, .2, .19), seed, 0, 0)
    ik.poly([(lx + np.cos(a) * .13 * cam.fl / lz, ly + np.sin(a) * .13 * cam.fl / lz) for a in np.linspace(0, 6.3, 20)], (1, .86, .5))
    mo = ik.result(); mo[..., :3] = fog(mo[..., :3], np.minimum(rowd(0) * .6, 22), MIST, 4, .018); mid = over(mid, mo); mid[..., :3] = gouache(mid[..., :3], mid[..., 3], seed + 9, .04)
    # ---- fg band: out-of-focus branch top right (disc bokeh)
    fk = Ink(w, h); br = np.array([(w * 1.03, h * .0), (w * .93, h * .09), (w * .80, h * .12), (w * .66, h * .22)]); stroke(fk, br, 22 * k, 6 * k, (.09, .13, .12), seed, 1, .1)
    for i in range(44):
        p = br[min(int(i / 44 * 3.5), 3)] + rng.normal(0, 45 * k, 2); a = rng.uniform(0, 6.3); L, Wd = rng.uniform(90, 180) * k, rng.uniform(25, 50) * k
        u = np.linspace(0, 1, 14); pts = np.r_[np.c_[u * L, Wd * np.sin(np.pi * u) ** .8], np.c_[(u * L)[::-1], -Wd * np.sin(np.pi * u[::-1]) ** .8]]; R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        fk.poly(pts @ R.T + p, lerp((.08, .17, .15), (.42, .40, .14), np.array([rng.random() ** 3]))[0])
    fg = bokeh(fk.result(), 12 * k); fg[..., :3] = gouache(fg[..., :3], fg[..., 3], seed + 11, .03, 20) 
    # ---- composite, shafts, finish
    img = over(far, mid); rgb = img[..., :3]; lampg = np.exp(-(np.hypot(X - lx, Y - ly) / (.08 * w)) ** 2)[..., None] * np.array([1, .7, .4]) * .5; rgb = 1 - (1 - rgb) * (1 - lampg)
    bm = np.zeros((h, w), np.float32)
    for g0 in np.arange(6 + 2.6, 34, 3.3): bm = np.maximum(bm, beam(cam, [(-1.5, g0, 3.1), (2.6, g0, 3.1), (2.6, g0 + .7, 3.1), (-1.5, g0 + .7, 3.1)], S, 16, 10))
    rgb = 1 - (1 - rgb) * (1 - bm[..., None] * np.array([.30, .20, .09]))
    rgb = over(np.concatenate([rgb, np.ones((h, w, 1))], -1), fg)[..., :3]; rgb = np.clip(rgb + .012 * paper_tooth(h, w, seed + 12)[..., None], 0, 1).astype(np.float32)
    out = finish(rgb, seed=seed); L = {"far": far, "mid": mid, "fg": fg}
    return SimpleNamespace(array=out, image=Image.fromarray(np.round(out * 255).astype(np.uint8)), layers=L)
