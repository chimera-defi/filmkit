"""One sun for the whole scene: floor shadows and light shafts share its vector, so they cannot disagree."""
import numpy as np
from PIL import Image, ImageDraw, ImageChops
from .texture import gblur

def sun(az_deg, el_deg):
    """Unit light TRAVEL vector (z < 0). az: compass direction the light moves toward (0 = +Y, 90 = +X); el: sun height."""
    a, e = np.radians(az_deg), np.radians(el_deg); return np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])

def shadow_on_floor(cam, occ, s, z_occ, z_floor=0.0, soft=2.0):
    """h x w shadow mask (1 = shadowed) on the plane z_floor: each floor point is traced back along -s to height z_occ and
    tested against occ(x, y) -> 0..1 (a window grid, an awning), then Gaussian-softened."""
    if abs(s[2]) < 1e-12: return np.zeros((max(cam.h, 0), max(cam.w, 0)), np.float32)
    X, Y, ok = cam.ground(z_floor); t = (z_occ - z_floor) / -s[2]
    return gblur((occ(X - s[0] * t, Y - s[1] * t) * ok).astype(np.float32), soft)

def beam(cam, quad, s, length, n=20):
    """Soft h x w light-shaft mask: the aperture quad (4 x 3 metres) swept along the sun vector, fading with distance."""
    if cam.w <= 0 or cam.h <= 0: return np.zeros((max(cam.h, 0), max(cam.w, 0)), np.float32)
    q = np.asarray(quad, float); m = Image.new("L", (cam.w, cam.h), 0)
    for i in range(n):
        a, b = q + s * length * i / n, q + s * length * (i + 1) / n; lay = Image.new("L", m.size, 0); d = ImageDraw.Draw(lay)
        pa, pb = [np.stack(cam.project(v)[:2], -1) for v in (a, b)]
        if np.any(cam.cam(a)[:, 2] < .1) or np.any(cam.cam(b)[:, 2] < .1): continue
        for j in range(4):
            k = (j + 1) % 4; d.polygon([tuple(pa[j]), tuple(pa[k]), tuple(pb[k]), tuple(pb[j])], fill=int(255 * (1 - i / n) ** 1.3))
        m = ImageChops.lighter(m, lay)
    return gblur(np.asarray(m, np.float32) / 255, 3)
