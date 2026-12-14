"""Clay primitives and the deep-dream pass: numpy only, $0. Coordinates are in 1080x1350 film units; a Canvas scales them."""
from functools import lru_cache
import os
from pathlib import Path
import subprocess

import numpy as np
from scipy import ndimage as ndi

@lru_cache(maxsize=None)
def _font_path(font):
    from PIL import ImageFont

    for directory in (os.getenv('FILMKIT_FONT_DIR'), '/usr/share/fonts/opentype/inter'):
        if directory:
            path = Path(directory) / f'Inter-{font}.otf'
            if path.is_file():
                return str(path)
    try:
        path = subprocess.check_output(
            ['fc-match', '-f', '%{file}', f'Inter:style={font}'], text=True
        ).strip()
        # Fontconfig can substitute an unrelated face when Inter is missing.
        if path and ImageFont.truetype(path, 12).getname() == ('Inter', font):
            return path
    except (OSError, subprocess.CalledProcessError):
        pass
    raise FileNotFoundError(f'Inter {font} missing. Install fonts-inter or set FILMKIT_FONT_DIR to the directory containing Inter-{font}.otf.')

def _noise(n, seed, cells):
    r = np.random.default_rng(seed)
    a = r.random((cells, cells)).astype(np.float32)
    z = ndi.zoom(a, n / cells, order=3, mode='wrap')[:n, :n]
    return (z - z.mean()) / (z.std() + 1e-6)

class Canvas:
    LIGHT = np.array([-0.45, -0.6, 0.66], np.float32)
    def __init__(self, W, H, s, frame):
        self.W, self.H, self.s, self.f = int(W * s), int(H * s), s, frame
        self.img = np.zeros((self.H, self.W, 3), np.float32)
        self.rng = np.random.default_rng(frame * 7919 + 13); self.z, self.ox, self.oy = 1.0, 0.0, 0.0
        if not hasattr(Canvas, '_tex'):
            Canvas._tex = _noise(512, 1, 48) * 0.6 + _noise(512, 2, 160) * 0.4
        self.tex = Canvas._tex
    def fill(self, top, bot):
        t = np.linspace(0, 1, self.H, dtype=np.float32)[:, None, None]
        self.img[:] = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    def blob(self, cx, cy, rx, ry, col, rot=0.0, p=2.0, boil=0.012, alpha=1.0, gloss=0.35, ring=None, uid=0, shade=1.0, flat=False):
        """Lit clay ellipse/superellipse. col rgb 0..1. ring=(inner frac) makes a ring. boil jitters it every frame (claymation)."""
        s = self.s; r = np.random.default_rng(self.f * 1000 + uid * 37 + int(cx * 3 + cy * 5) % 997)
        cx, cy, rx, ry = cx * self.z + self.ox, cy * self.z + self.oy, rx * self.z, ry * self.z
        j = r.normal(0, boil, 4)
        cx, cy = cx * s + j[0] * rx * s, cy * s + j[1] * ry * s
        rx, ry = rx * s * (1 + j[2]), ry * s * (1 + j[3])
        ext = max(rx, ry) * (1.5 if rot else 1.1) + 3
        x0, x1 = max(0, int(cx - ext)), min(self.W, int(cx + ext)); y0, y1 = max(0, int(cy - ext)), min(self.H, int(cy + ext))
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        dx, dy = xx - cx, yy - cy; c, sn = np.cos(rot), np.sin(rot)
        u = (dx * c + dy * sn) / max(rx, 1); v = (-dx * sn + dy * c) / max(ry, 1)
        rr = (np.abs(u) ** p + np.abs(v) ** p) ** (1 / p)
        edge = 1.5 / max(min(rx, ry), 1)
        a = np.clip((1 - rr) / edge, 0, 1)
        if ring is not None: a = a * np.clip((rr - ring) / edge, 0, 1)
        if a.max() <= 0: return
        z = np.sqrt(np.clip(1 - np.minimum(rr, 1) ** 2, 0, 1))
        if flat: z = np.ones_like(z) * 0.85
        # thumbprint bump from texture, boiled per frame
        ox, oy = int(r.integers(0, 512)), int(r.integers(0, 512)); ts = max(1, int(round(1.0 / s)))
        n = self.tex[(np.arange(y0, y1)[:, None] * ts + oy) % 512, (np.arange(x0, x1)[None, :] * ts + ox) % 512]
        zx = u * 0.0; # normal from dome
        nu, nv = -u / np.maximum(z, 0.25) * 0.55, -v / np.maximum(z, 0.25) * 0.55
        if flat: nu, nv = nu * 0.15, nv * 0.15
        nx, ny = nu * c - nv * sn, nu * sn + nv * c
        gx, gy = np.gradient(n); nx = nx + gx * 0.35; ny = ny + gy * 0.35
        nz = np.ones_like(nx); L = np.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = -nx / L * -1, -ny / L * -1, nz / L  # keep sign convention: dome facing out
        nx, ny = -nx, -ny
        # after sign cleanup the dome normal is (u,v)-ish; light from upper-left
        Lx, Ly, Lz = self.LIGHT / np.linalg.norm(self.LIGHT)
        nxd, nyd = (u * c - v * sn) * 0.7 * (0.2 if flat else 1.0) + gx * 0.35, (u * sn + v * c) * 0.7 * (0.2 if flat else 1.0) + gy * 0.35
        nzd = np.sqrt(np.clip(1 - nxd ** 2 - nyd ** 2, 0.05, 1))
        d = np.clip(nxd * Lx + nyd * Ly + nzd * Lz, 0, 1)
        lit = (0.42 + 0.78 * d) * shade
        spec = gloss * np.clip((nxd * Lx + nyd * Ly + nzd * Lz) - 0.82, 0, 1) ** 2 * 18 * (0.6 + 0.4 * np.clip(n, -1, 1))
        rim = 0.22 * np.clip(rr ** 4, 0, 1)
        col = np.array(col, np.float32)
        rgb = col[None, None, :] * lit[..., None] * (1 - rim[..., None]) + spec[..., None] * 0.9
        rgb = rgb * (1 + 0.05 * n[..., None])
        a = (a * alpha)[..., None]
        reg = self.img[y0:y1, x0:x1]
        reg[:] = reg * (1 - a) + rgb * a
    def shadow(self, cx, cy, rx, ry, k=0.35):
        cx, cy, rx, ry = cx * self.z + self.ox, cy * self.z + self.oy, rx * self.z, ry * self.z
        s = self.s; ext = int(max(rx, ry) * s * 1.6)
        x0, x1 = max(0, int(cx * s - ext)), min(self.W, int(cx * s + ext)); y0, y1 = max(0, int(cy * s - ext)), min(self.H, int(cy * s + ext))
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        r2 = ((xx - cx * s) / (rx * s)) ** 2 + ((yy - cy * s) / (ry * s)) ** 2
        a = np.clip(1 - r2, 0, 1) ** 1.2 * k
        self.img[y0:y1, x0:x1] *= (1 - a)[..., None]
    def line(self, pts, w, col):
        """jagged polyline in film units, drawn flat (cracks, tape, scribbles)."""
        from PIL import Image, ImageDraw
        im = Image.new('L', (self.W, self.H), 0); d = ImageDraw.Draw(im)
        d.line([((x * self.z + self.ox) * self.s, (y * self.z + self.oy) * self.s) for x, y in pts], fill=255, width=max(1, int(w * self.z * self.s)), joint='curve')
        a = (np.asarray(im, np.float32) / 255)[..., None]
        self.img[:] = self.img * (1 - a) + np.array(col, np.float32) * a
    def text(self, txt, x, y, px, col=(1, 1, 1), stroke=(0.08, 0.05, 0.1), sw=0.09, anchor='mm', rot=0, font='Black'):
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(_font_path(font), max(6, int(px * self.s)))
        sw = int(px * self.s * sw)
        big = 1.0
        bb = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), txt, font=f, stroke_width=sw)
        w, h = bb[2] - bb[0] + 4 * sw + 8, bb[3] - bb[1] + 4 * sw + 8
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        c8 = tuple(int(255 * v) for v in col); s8 = tuple(int(255 * v) for v in stroke)
        d.text((2 * sw + 4 - bb[0], 2 * sw + 4 - bb[1]), txt, font=f, fill=c8 + (255,), stroke_width=sw, stroke_fill=s8 + (255,))
        if rot: im = im.rotate(-np.degrees(rot), expand=True, resample=Image.BICUBIC)
        a = np.asarray(im, np.float32) / 255; hh, ww = a.shape[:2]
        px0, py0 = int(x * self.s - ww / 2), int(y * self.s - hh / 2)
        x0, y0 = max(0, px0), max(0, py0); x1, y1 = min(self.W, px0 + ww), min(self.H, py0 + hh)
        if x1 <= x0 or y1 <= y0: return
        sub = a[y0 - py0:y1 - py0, x0 - px0:x1 - px0]
        al = sub[..., 3:4]; self.img[y0:y1, x0:x1] = self.img[y0:y1, x0:x1] * (1 - al) + sub[..., :3] * al
        return ww / self.s

def hue(img, deg):
    a = np.deg2rad(deg); c, s = np.cos(a), np.sin(a)
    M = np.array([[0.299, 0.587, 0.114], [0.596, -0.274, -0.322], [0.211, -0.523, 0.312]], np.float32)
    R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]], np.float32)
    T = np.linalg.inv(M) @ R @ M
    return img @ T.T

def zoom_rot(img, z, ang, cx, cy):
    """sample img scaled by z (>1 = zoom in) and rotated by ang about (cx,cy) in pixel units, edge-mirrored."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (xx - cx) / z, (yy - cy) / z; c, s = np.cos(ang), np.sin(ang)
    sx, sy = cx + dx * c - dy * s, cy + dx * s + dy * c
    out = np.empty_like(img)
    for k in range(3): out[..., k] = ndi.map_coordinates(img[..., k], [sy, sx], order=1, mode='mirror')
    return out

def deepdream(img, t, k):
    """feedback-zoom echoes, hue spin, sine warp and neon edge crawl. k 0..1 strength. Pure numpy."""
    if k <= 0.01: return img
    H, W = img.shape[:2]; cx, cy = W * (0.5 + 0.06 * np.sin(t * 0.9)), H * (0.5 + 0.05 * np.cos(t * 1.3))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    amp = 9 * k * W / 1080
    wx = xx + amp * np.sin(yy / (60 * W / 1080) + t * 2.1); wy = yy + amp * np.sin(xx / (70 * W / 1080) + t * 1.7)
    base = np.empty_like(img)
    for c in range(3): base[..., c] = ndi.map_coordinates(img[..., c], [wy, wx], order=1, mode='mirror')
    acc = base.copy(); cur = base
    for i in range(1, 4):
        cur = zoom_rot(cur, 1.16, 0.05 * np.sin(t + i), cx, cy)
        cur = hue(cur, 55 + 20 * np.sin(t * 0.7))
        acc = acc * (1 - 0.34 * k) + np.clip(cur, 0, 1.4) * 0.34 * k * 1.15
    lum = acc @ np.array([0.3, 0.59, 0.11], np.float32)
    blur = ndi.gaussian_filter(lum, 1.6 * W / 1080)
    hp = lum - blur
    edge = np.clip(np.abs(hp) * 9, 0, 1)[..., None] * k
    neon = hue(np.ones_like(acc) * np.array([1.0, 0.25, 0.7], np.float32), t * 120 + 40 * (xx / W)[..., None].mean())
    out = acc + edge * np.clip(neon, 0, 1) * 0.9
    out = hue(out, t * 40 * k)
    m = out.mean(axis=2, keepdims=True); out = m + (out - m) * (1 + 0.8 * k)       # saturate
    out = np.clip(out, 0, 1)
    out = np.round(out * (7 + (1 - k) * 25)) / (7 + (1 - k) * 25)                 # posterize
    return img * (1 - k) + out * k
