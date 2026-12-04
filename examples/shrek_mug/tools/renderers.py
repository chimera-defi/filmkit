# code "printers" for the mug: halftone, ASCII raster, 1-bit dither. Inputs rgb (HxWx3 float), al (HxW); output full frame.
import math, functools
import numpy as np
from PIL import Image, ImageDraw
from fx import *
RAMP = " .'`,:;-~=+*ixtfLCGO08#@"
@functools.lru_cache(None)
def atlas(cw, ch):
    out = []
    for c in RAMP:
        im = Image.new("L", (cw, ch), 0); ImageDraw.Draw(im).text((cw / 2, ch / 2), c, font=font(int(ch * .95), True, True), fill=255, anchor="mm")
        out.append(np.asarray(im, np.float32) / 255)
    return np.stack(out)
def ascii_print(rgb, al, t, cw=7, ch=12, tint=.55, chaos=0.0, bg=(0, .03, .012)):
    h, w = al.shape; R, C = h // ch, w // cw
    a = al[:R * ch, :C * cw].reshape(R, ch, C, cw).mean((1, 3)); a3 = a[..., None] + 1e-4
    col = (rgb[:R * ch, :C * cw] * al[:R * ch, :C * cw, None]).reshape(R, ch, C, cw, 3).mean((1, 3)) / a3
    l = np.clip(lum(col) ** .4 * 1.9, 0, 1) + .12 * (nz(16, 5, t * 40, t * 25)[:R, :C] - .5)
    idx = np.clip(l * (len(RAMP) - 1) + 2 * chaos * (np.random.RandomState(int(t * 24)).rand(R, C) - .5) * len(RAMP) * .6, 1, len(RAMP) - 1).astype(int)
    idx = np.where(a > .35, idx, 0)
    A = atlas(cw, ch)[idx]                                   # R,C,ch,cw
    m = A.transpose(0, 2, 1, 3).reshape(R * ch, C * cw)
    cc = np.clip(col * 1.35, 0, 1) * (1 - tint) + np.array([.15, 1, .45], np.float32) * tint * np.clip(l[..., None] * 1.5 + .3, 0, 1)
    cc = np.repeat(np.repeat(cc, ch, 0), cw, 1)
    f = np.ones((h, w, 3), np.float32) * np.array(bg, np.float32)
    f[:R * ch, :C * cw] = f[:R * ch, :C * cw] * (1 - m[..., None]) + cc * m[..., None]
    return f
def halftone(rgb, al, t, p=8.0, paper=(.94, .91, .82)):
    f = np.ones((H, W, 3), np.float32) * np.array(paper, np.float32)
    f = f * (.96 + .04 * nz(4, 9))[..., None]
    inks = [(15, (0, .62, .82)), (75, (.9, .05, .55)), (0, (1, .88, 0))]
    for c, (ang, ink) in enumerate(inks):
        th = math.radians(ang + 3 * math.sin(t * 5)); u = XX * math.cos(th) + YY * math.sin(th); v = -XX * math.sin(th) + YY * math.cos(th)
        du = (u / p) % 1 - .5; dv = (v / p) % 1 - .5; d = np.sqrt(du * du + dv * dv)
        dens = np.clip((1 - rgb[..., [0, 1, 2][c]]) * al, 0, 1)
        dots = (d < np.sqrt(dens) * .62).astype(np.float32)
        f = f * (1 - dots[..., None] * (1 - np.array(ink, np.float32)) * .95)
    dark = np.clip((.28 - lum(rgb)) * 4, 0, 1) * al
    f = f * (1 - dark[..., None] * .8)
    return f
def dither(rgb, al, t, px=3, paper=(.9, .94, .86), ink=(.04, .08, .05)):
    l = lum(rgb) * al + (1 - al) * 1.0
    l = np.clip(l * 1.15 + .06, 0, 1)
    sm = np.asarray(Image.fromarray((l * 255).astype(np.uint8)).resize((W // px, H // px), Image.BOX), np.float32) / 255
    b8 = np.array([[0, 2], [3, 1]], np.float32)
    for _ in range(2): b8 = np.block([[4 * b8, 4 * b8 + 2], [4 * b8 + 3, 4 * b8 + 1]])
    b8 = (b8 + .5) / 64.
    th = np.tile(b8, (sm.shape[0] // 8 + 1, sm.shape[1] // 8 + 1))[:sm.shape[0], :sm.shape[1]]
    bit = (sm > th + .02 * math.sin(t * 9)).astype(np.float32)
    big = np.asarray(Image.fromarray((bit * 255).astype(np.uint8)).resize((W, H), Image.NEAREST), np.float32) / 255
    big = np.pad(big, ((0, 0), (0, 0)))[:H, :W]
    return np.array(ink, np.float32) * (1 - big[..., None]) + np.array(paper, np.float32) * big[..., None]
