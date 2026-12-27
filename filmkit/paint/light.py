"""One sun for the whole scene: floor shadows and light shafts share its vector, so they cannot disagree."""
import numpy as np
from PIL import Image, ImageDraw, ImageChops
from .texture import gblur, _dim, _real

def _vec3(v, name):
    try: a = np.asarray(v, float)
    except (TypeError, ValueError): raise ValueError(f"{name} must be 3 finite numbers") from None
    if a.shape != (3,) or not np.isfinite(a).all(): raise ValueError(f"{name} must be 3 finite numbers")
    return a

def sun(az_deg, el_deg):
    """Unit light TRAVEL vector (z < 0). az: compass direction the light moves toward (0 = +Y, 90 = +X); el: sun height."""
    az, el = _real(az_deg, "az_deg"), _real(el_deg, "el_deg")
    if not -90 <= el <= 90: raise ValueError(f"el_deg must be in [-90, 90], got {el!r}")
    a, e = np.radians(az), np.radians(el); return np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])

def shadow_on_floor(cam, occ, s, z_occ, z_floor=0.0, soft=2.0):
    """h x w shadow mask (1 = shadowed) on the plane z_floor: each floor point is traced back along -s to height z_occ and
    tested against occ(x, y) -> 0..1 (a window grid, an awning), then Gaussian-softened."""
    s = _vec3(s, "s"); z_occ, z_floor = _real(z_occ, "z_occ"), _real(z_floor, "z_floor")
    if abs(s[2]) < 1e-12: return np.zeros((max(cam.h, 0), max(cam.w, 0)), np.float32)
    X, Y, ok = cam.ground(z_floor); t = (z_occ - z_floor) / -s[2]
    return gblur((occ(X - s[0] * t, Y - s[1] * t) * ok).astype(np.float32), soft)

def beam(cam, quad, s, length, n=20):
    """Soft h x w light-shaft mask: the aperture quad (4 x 3 metres) swept along the sun vector, fading with distance."""
    n = _dim(n, "n")
    if n <= 0: raise ValueError(f"n must be > 0, got {n}")
    length = _real(length, "length")
    if length < 0: raise ValueError(f"length must be >= 0, got {length}")
    try: q = np.asarray(quad, float)
    except (TypeError, ValueError): raise ValueError("quad must be 4x3 finite points") from None
    if q.shape != (4, 3) or not np.isfinite(q).all(): raise ValueError("quad must be 4x3 finite points")
    s = _vec3(s, "s")
    if cam.w <= 0 or cam.h <= 0: return np.zeros((max(cam.h, 0), max(cam.w, 0)), np.float32)
    m = Image.new("L", (cam.w, cam.h), 0)
    for i in range(n):
        a, b = q + s * length * i / n, q + s * length * (i + 1) / n; lay = Image.new("L", m.size, 0); d = ImageDraw.Draw(lay)
        pa, pb = [np.stack(cam.project(v)[:2], -1) for v in (a, b)]
        if np.any(cam.cam(a)[:, 2] < .1) or np.any(cam.cam(b)[:, 2] < .1): continue
        for j in range(4):
            k = (j + 1) % 4; d.polygon([tuple(pa[j]), tuple(pa[k]), tuple(pb[k]), tuple(pb[j])], fill=int(255 * (1 - i / n) ** 1.3))
        m = ImageChops.lighter(m, lay)
    return gblur(np.asarray(m, np.float32) / 255, 3)
