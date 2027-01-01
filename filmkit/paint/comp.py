"""Scene helpers: straight-alpha compositing, box faces, prism floor shadows."""
import numbers
import numpy as np

def over(dst, src):                                   # straight-alpha RGBA over RGBA
    out_u8 = dst.dtype == np.uint8 and src.dtype == np.uint8
    if dst.dtype == np.uint8: dst = dst.astype(np.float32) / 255
    if src.dtype == np.uint8: src = src.astype(np.float32) / 255
    a = src[..., 3:] + dst[..., 3:] * (1 - src[..., 3:]); rgb = (src[..., :3] * src[..., 3:] + dst[..., :3] * dst[..., 3:] * (1 - src[..., 3:])) / np.where(a > 0, a, 1.0)
    out = np.concatenate([rgb, a], -1)
    return np.clip(np.round(out * 255), 0, 255).astype(np.uint8) if out_u8 else out
def lerp(a, b, t): t = np.asarray(t); return np.asarray(a, np.float32) * (1 - t[..., None]) + np.asarray(b, np.float32) * t[..., None]
def box_faces(cam, ink, x0, x1, y0, y1, z0, z1, col):          # the three faces a camera at x < x0, y < y0 sees; sun is behind, so tops catch it
    P = lambda *a: np.stack(cam.project(np.array(a, float))[:2], -1)
    col = np.asarray(col); ink.poly([P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1)], col * (.55, .6, .78))
    ink.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], col * (.62, .66, .8)); ink.poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], np.minimum(col * (1.5, 1.15, .8), 1))
def prism_shadow(cam, ink, rect, z0, z1, S):                      # floor shadow of a vertical prism: union of two shifted rects + 4 sweeps
    try: r = np.asarray(rect, float); s = np.asarray(S, float)
    except (TypeError, ValueError): raise ValueError("rect must be 4 finite numbers and S 3 finite numbers") from None
    if r.shape != (4,) or not np.isfinite(r).all(): raise ValueError("rect must be 4 finite numbers")
    if s.shape != (3,) or not np.isfinite(s).all(): raise ValueError("S must be 3 finite numbers")
    for label, v in (("z0", z0), ("z1", z1)):
        if isinstance(v, bool) or not isinstance(v, numbers.Real) or not np.isfinite(v): raise ValueError(f"{label} must be a finite number")
    if abs(s[2]) < 1e-12: return
    x0, x1, y0, y1 = r; sh = lambda z: s[:2] * z / -s[2]; c = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    def pj(pts):                                                  # clip the polygon at the near plane, then project
        q3 = np.c_[pts, np.zeros(len(pts))]; z = cam.cam(q3)[:, 2]; out = []
        for i in range(len(q3)):
            a, b, za, zb = q3[i], q3[(i + 1) % len(q3)], z[i], z[(i + 1) % len(q3)]
            if za >= .1: out.append(a)
            if (za >= .1) != (zb >= .1): out.append(a + (b - a) * (.1 - za) / (zb - za))
        return np.stack(cam.project(np.array(out))[:2], -1) if len(out) > 2 else None
    A, B = c + sh(z0), c + sh(z1)
    for poly in [A, B] + [np.array([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]) for i in range(4)]:
        q = pj(poly)
        if q is not None: ink.poly(q, (.1, .12, .24))

def roof(y): y = np.asarray(y); return ((y > 6) & (y < 34) & (((y - 6) % 3.3) < 2.6)).astype(np.float32)    # solid canopy boards vs open gaps
