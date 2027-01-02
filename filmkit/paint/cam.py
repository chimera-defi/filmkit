"""Pinhole camera in right-handed metres (+X right, +Y forward, +Z up); flat UV panels warped onto planes by homography.
Pixel coordinates are continuous (a pixel i spans [i, i+1]), matching Pillow's transform convention."""
import numpy as np
from PIL import Image

class Camera:
    def __init__(s, eye, target, fov_deg, w, h, up=(0, 0, 1)):
        try: ok_fov = not isinstance(fov_deg, (bool, np.bool_)) and np.ndim(fov_deg) == 0 and np.asarray(fov_deg).dtype.kind != 'b' and bool(np.isfinite(fov_deg)) and 0 < float(fov_deg) < 180
        except (TypeError, ValueError): ok_fov = False
        if not ok_fov: raise ValueError(f"fov_deg must be a finite number in (0, 180), got {fov_deg!r}")
        s.eye = np.array(eye, float); s.w, s.h = w, h
        f = np.array(target, float) - s.eye; fn = np.linalg.norm(f)
        f = f / fn if fn > 1e-12 else np.array([0, 1, 0.])
        r = np.cross(f, up); rn = np.linalg.norm(r)
        if rn <= 1e-12:
            r = np.cross(f, np.array([0, 1, 0.]) if abs(f[0]) > .9 else np.array([1, 0, 0.])); rn = np.linalg.norm(r)
        r /= rn
        s.R = np.stack([r, np.cross(r, f), f]); s.fl = (w / 2) / np.tan(np.radians(fov_deg) / 2); s.c = (w / 2, h / 2)
        s.K = np.array([[s.fl, 0, s.c[0]], [0, -s.fl, s.c[1]], [0, 0, 1.0]])
    def cam(s, P): return (np.asarray(P, float) - s.eye) @ s.R.T        # x right, y up, z depth
    def project(s, P):
        q = s.cam(P); z = q[..., 2]; zz = np.where(np.abs(z) < 1e-6, 1e-6, z)
        return s.c[0] + s.fl * q[..., 0] / zz, s.c[1] - s.fl * q[..., 1] / zz, z
    def clip_seg(s, a, b, near=.05):
        """3D segment clipped to z_cam >= near (None if wholly behind the lens)."""
        a, b = np.asarray(a, float), np.asarray(b, float); za, zb = s.cam(a)[2], s.cam(b)[2]
        if za < near and zb < near: return None
        if za < near: a = a + (b - a) * (near - za) / (zb - za)
        if zb < near: b = b + (a - b) * (near - zb) / (za - zb)
        return a, b
    def plane_h(s, p0, e1, e2, uv_w, uv_h):
        """3x3 homography: panel pixel (u, v) -> screen, from p0 + e1 u/uv_w + e2 v/uv_h (e1, e2 span the whole panel)."""
        M = np.stack([s.R @ np.asarray(e1, float), s.R @ np.asarray(e2, float), s.R @ (np.asarray(p0, float) - s.eye)], 1)
        return s.K @ M @ np.diag([1 / uv_w, 1 / uv_h, 1.0])
    def ground(s, z0=0.0):
        """World (X, Y) under every pixel on the plane z = z0, plus a valid mask."""
        ys, xs = np.mgrid[0:s.h, 0:s.w].astype(np.float32) + .5
        d = np.stack([(xs - s.c[0]) / s.fl, -(ys - s.c[1]) / s.fl, np.ones_like(xs)], -1) @ s.R   # world ray directions
        t = (z0 - s.eye[2]) / np.where(np.abs(d[..., 2]) < 1e-6, 1e-6, d[..., 2]); ok = (t > 0) & (t < 2000)
        return s.eye[0] + t * d[..., 0], s.eye[1] + t * d[..., 1], ok

def warp(panel, H, w, h, fl=None, levels=5):
    """Straight-alpha RGBA float panel -> (RGBA float32 h x w x 4, ray distance h x w; pass the camera's `fl` for true ray
    distance, else depth z_cam). Premultiplied 8-bit Pillow bicubic transform of a mip chain, blended by local
    minification so far floors do not shimmer, only over the plane's screen box; alpha is 0 where z_cam <= .05."""
    panel = np.asarray(panel)
    if w <= 0 or h <= 0: return np.zeros((max(h, 0), max(w, 0), 4), np.float32), np.zeros((max(h, 0), max(w, 0)), np.float32)
    if panel.shape[0] == 0 or panel.shape[1] == 0: return np.zeros((h, w, 4), np.float32), np.zeros((h, w), np.float32)
    Hi = np.linalg.inv(H); st = 8; xs = np.arange(0, w + 2 * st, st, float) + .5; ys = np.arange(0, h + 2 * st, st, float) + .5
    cq = np.einsum("ij,jhw->ihw", Hi, np.stack(np.broadcast_arrays(xs[None], ys[:, None], np.ones((1, 1)))))
    q = Hi[2, 0] * (np.arange(w) + .5)[None] + Hi[2, 1] * (np.arange(h) + .5)[:, None] + Hi[2, 2]       # 1 / z_cam, full res
    ok = (q > 0) & (1 / np.where(q > 0, q, 1) > .05); out = np.zeros((h, w, 4), np.float32); dist = np.zeros((h, w), np.float32)
    cz = np.where(cq[2] == 0, 1, cq[2]); cu, cv = cq[0] / cz, cq[1] / cz; cok = cq[2] > 0; ph, pw = panel.shape[:2]
    hit = cok & (cu > -st * 4) & (cu < pw + st * 4) & (cv > -st * 4) & (cv < ph + st * 4)       # panel inside the screen
    Xf = (np.arange(w) + .5)[None]; Yf = (np.arange(h) + .5)[:, None]; qz = np.where(q == 0, 1., q)
    uf = (Hi[0, 0] * Xf + Hi[0, 1] * Yf + Hi[0, 2]) / qz; vf = (Hi[1, 0] * Xf + Hi[1, 1] * Yf + Hi[1, 2]) / qz
    vis = ok & (uf > -st * 4) & (uf < pw + st * 4) & (vf > -st * 4) & (vf < ph + st * 4)       # full-res panel margin
    if not (hit.any() or vis.any()): return out, dist
    if hit.any():
        gy, gx = np.nonzero(hit); x0, x1 = max(0, int(xs[gx.min()]) - 2 * st), min(w, int(xs[gx.max()]) + 2 * st)
        y0, y1 = max(0, int(ys[gy.min()]) - 2 * st), min(h, int(ys[gy.max()]) + 2 * st)
    if vis.any():
        vy, vx = np.nonzero(vis)
        xa, xb = max(0, int(vx.min()) - 2 * st), min(w, int(vx.max()) + 2 * st)
        ya, yb = max(0, int(vy.min()) - 2 * st), min(h, int(vy.max()) + 2 * st)
        if hit.any(): x0, x1, y0, y1 = min(x0, xa), max(x1, xb), min(y0, ya), max(y1, yb)
        else: x0, x1, y0, y1 = xa, xb, ya, yb
    def footprint(axis):
        if uf.shape[axis] > 1:
            return np.hypot(np.gradient(uf, axis=axis), np.gradient(vf, axis=axis))
        # A single row or column has no neighbour. Differentiate the inverse projection directly.
        du, dv, dq = Hi[:, 1 - axis]
        return np.hypot(du - uf * dq, dv - vf * dq) / np.abs(qz)
    ax, ay = footprint(1), footprint(0)
    m = np.sqrt(ax * ay) * (np.maximum(ax, ay) / np.maximum(np.minimum(ax, ay), 1e-6)) ** .25
    lod_full = np.where(ok, np.clip(np.log2(np.maximum(m, 1)), 0, levels - 1), 0).astype(np.float32)
    # A homography is encoded with its bottom-right entry normalised to 1, so the box origin
    # cannot lie on the plane's vanishing line (q == 0); expand the box up/left by a pixel if it does.
    q0 = Hi[2, 0] * x0 + Hi[2, 1] * y0 + Hi[2, 2]
    scale = max(1.0, abs(Hi[2, 0]) * w, abs(Hi[2, 1]) * h, abs(Hi[2, 2]))
    dx = dy = 0
    if abs(q0) <= 1e-12 * scale:
        dx, dy = max(((-1, 0), (0, -1), (-1, -1)), key=lambda d: abs(Hi[2, 0] * (x0 + d[0]) + Hi[2, 1] * (y0 + d[1]) + Hi[2, 2]))
    x0n, y0n = x0 + dx, y0 + dy; bw, bh = x1 - x0n, y1 - y0n
    ix0, ix1, iy0, iy1 = max(0, x0n), min(w, x1), max(0, y0n), min(h, y1)
    lod = np.zeros((bh, bw), np.float32); okb = np.zeros((bh, bw), bool)
    lod[iy0 - y0n:iy1 - y0n, ix0 - x0n:ix1 - x0n] = lod_full[iy0:iy1, ix0:ix1]
    okb[iy0 - y0n:iy1 - y0n, ix0 - x0n:ix1 - x0n] = ok[iy0:iy1, ix0:ix1]
    pa = panel if panel.dtype == np.uint8 else (np.clip(panel, 0, 1) * 255 + .5).astype(np.uint8)
    base = Image.fromarray(pa, "RGBA").convert("RGBa"); T = np.array([[1, 0, x0n], [0, 1, y0n], [0, 0, 1.0]]); acc = None
    for k in range(int(np.ceil(lod.max())) + 1):
        Hk = np.linalg.inv(H @ np.diag([2.0 ** k, 2.0 ** k, 1])) @ T; Hk = Hk / Hk[2, 2]
        im = (base.reduce(2 ** k) if k else base).transform((bw, bh), Image.PERSPECTIVE, (*Hk[0], *Hk[1], Hk[2, 0], Hk[2, 1]), Image.BICUBIC)
        acc = im if acc is None else Image.composite(im, acc, Image.fromarray((np.clip(lod - (k - 1), 0, 1) * 255).astype(np.uint8)))
    acc = np.asarray(Image.frombuffer("RGBa", acc.size, acc.tobytes()).convert("RGBA"), np.float32) / 255
    acc[~okb] = 0; out[iy0:iy1, ix0:ix1] = acc[iy0 - y0n:iy1 - y0n, ix0 - x0n:ix1 - x0n]
    z = 1 / np.where(ok, q, 1); xx, yy = np.arange(w) + .5 - w / 2, np.arange(h) + .5 - h / 2
    dist = (z * np.sqrt(1 + (xx[None] ** 2 + yy[:, None] ** 2) / fl ** 2) if fl else z) * ok
    return out, dist.astype(np.float32)

def fog(rgb, dist, color, start, density):
    f = (1 - np.exp(-np.maximum(0, dist - start) * density))[..., None]
    return rgb * (1 - f) + np.asarray(color, np.float32) * f
