"""Painterly stroke repaint: coarse-to-fine curved brush strokes that follow the forms of a guide image, with bristle streaks and
dry tails, optionally confined to label regions. Method: Hertzmann 1998 (curved brush strokes of multiple sizes)."""
import numpy as np
from PIL import Image
from .texture import gblur

def _blur(g, sigma, labels):                           # label-aware blur: colour never bleeds across a silhouette
    if labels is None: return gblur(g, sigma)
    out = np.empty_like(g); pad = int(3 * sigma) + 2
    for l in np.unique(labels):
        ys, xs = np.nonzero(labels == l); y0, y1, x0, x1 = max(ys.min() - pad, 0), ys.max() + pad + 1, max(xs.min() - pad, 0), xs.max() + pad + 1
        m = (labels[y0:y1, x0:x1] == l).astype(np.float32); b = gblur(g[y0:y1, x0:x1] * m[..., None], sigma) / np.maximum(gblur(m, sigma), 1e-4)[..., None]
        sel = labels[y0:y1, x0:x1] == l; out[y0:y1, x0:x1][sel] = b[sel]
    return out

def _field(blur, r, angle):                            # stroke direction (unit x, y): perpendicular to the smoothed gradient
    if angle is not None: a = np.broadcast_to(np.asarray(angle, np.float32), blur.shape[:2])
    else:
        L = blur @ np.array([.3, .59, .11], np.float32)
        gy, gx = np.gradient(L) if min(L.shape) >= 2 else (np.gradient(L, axis=0) if L.shape[0] > 1 else np.zeros_like(L), np.gradient(L, axis=1) if L.shape[1] > 1 else np.zeros_like(L))
        jxx, jxy, jyy = (gblur(v, max(r, 2.)) for v in (gx * gx, gx * gy, gy * gy)); a = .5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    return np.cos(a), np.sin(a)

def _trace(p, fx, fy, r, lab, labels, mask, sgn):
    h, w = fx.shape; pts, d0, step = [p], np.array([fx[int(p[1]), int(p[0])], fy[int(p[1]), int(p[0])]]) * sgn, max(1.5, r * .5)
    for _ in range(4):
        x, y = int(pts[-1][0]), int(pts[-1][1]); d = np.array([fx[y, x], fy[y, x]])
        if d @ d0 < 0: d = -d
        q = pts[-1] + d * step; qx, qy = int(q[0]), int(q[1])
        if not (0 <= qx < w and 0 <= qy < h) or (labels is not None and labels[qy, qx] != lab) or (mask is not None and mask[qy, qx] <= .5): break
        pts.append(q); d0 = d
    return pts

def _stroke(canvas, pts, r, col, rng, lab, labels, mask):
    if r <= 0 or len(pts) == 0: return
    h, w = canvas.shape[:2]; P = np.array(pts, np.float32); m = r + 2
    x0, x1 = min(max(int(P[:, 0].min() - m), 0), w), min(max(int(P[:, 0].max() + m) + 1, 0), w)
    y0, y1 = min(max(int(P[:, 1].min() - m), 0), h), min(max(int(P[:, 1].max() + m) + 1, 0), h)
    if x0 >= x1 or y0 >= y1: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); best = np.full(X.shape, 1e9, np.float32); s = np.zeros_like(X); sg = np.zeros_like(X)
    seg = np.hypot(*np.diff(P, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)]); total = max(cum[-1], 1e-3)
    for i in range(len(P) - 1):
        ab = P[i + 1] - P[i]; px, py = X - P[i, 0], Y - P[i, 1]; t = np.clip((px * ab[0] + py * ab[1]) / max(ab @ ab, 1e-6), 0, 1)
        d = np.hypot(px - t * ab[0], py - t * ab[1]); k = d < best; best = np.where(k, d, best)
        s = np.where(k, (cum[i] + t * seg[i]) / total, s); sg = np.where(k, np.sign(ab[0] * py - ab[1] * px) * d, sg)
    nb = max(4, int(r * .8)); bristle = np.convolve(rng.random(nb + 2), [.25, .5, .25], "valid")
    streak = np.interp((sg + r) / (2 * r) * (nb - 1), np.arange(nb), bristle); e = np.abs(s - .5) * 2
    dry = np.clip((.6 * streak + .4 * rng.random(X.shape) - (e - .6) * 2.5) * 5, 0, 1)
    a = np.clip(r - best, 0, 1) * (.55 + .45 * streak) * dry
    if labels is not None: a = a * (labels[y0:y1, x0:x1] == lab)
    if mask is not None: a = a * (mask[y0:y1, x0:x1] > .5)
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - a[..., None]) + col * a[..., None]

def repaint(guide, labels=None, mask=None, radii=(16, 8, 4), seed=0, angle=None):
    """Repaint guide (HxWx3 float 0..1 or PIL image) as strokes, largest radius first; returns float32 HxWx3 in 0..1."""
    if isinstance(guide, Image.Image):
        raw = np.asarray(guide.convert("RGB"), np.float32) / 255
    else:
        raw = np.asarray(guide)
        if raw.dtype.kind == "c": raise ValueError("guide must be real, not complex")
        raw = np.asarray(raw, np.float32)
    if raw.ndim != 3 or raw.shape[2] < 3: raise ValueError(f"guide must be HxWx3, got {raw.shape}")
    g = raw[..., :3]; h, w = g.shape[:2]; rng = np.random.default_rng(seed)
    if not np.isfinite(g).all(): raise ValueError("guide must be finite")
    labels = None if labels is None else np.asarray(labels)
    if labels is not None:
        if labels.shape != (h, w): raise ValueError(f"labels must be {h}x{w}, got {labels.shape}")
        if labels.dtype.kind in "fc" and not np.isfinite(labels).all(): raise ValueError("labels must be finite")
    mask = None if mask is None else np.asarray(mask)
    if mask is not None:
        if mask.dtype.kind == "c": raise ValueError("mask must be real, not complex")
        mask = np.asarray(mask, np.float32)
        if mask.shape != (h, w): raise ValueError(f"mask must be {h}x{w}, got {mask.shape}")
        if not np.isfinite(mask).all(): raise ValueError("mask must be finite")
    if angle is not None:
        a = np.asarray(angle)
        if a.dtype.kind == "c": raise ValueError("angle must be real, not complex")
        a = np.asarray(a, np.float32)
        try: np.broadcast_to(a, (h, w))
        except ValueError: raise ValueError(f"angle must broadcast to {h}x{w}, got {a.shape}") from None
        if not np.isfinite(a).all(): raise ValueError("angle must be finite")
    radii = list(radii)
    if any(not np.isfinite(r) for r in radii): raise ValueError("radii must be finite")
    radii = sorted((r for r in radii if r > 0), reverse=True)
    if h == 0 or w == 0 or not radii:
        out = np.clip(g, 0, 1).astype(np.float32)
        return out if mask is None else np.where(mask[..., None] > .5, out, np.clip(g, 0, 1)).astype(np.float32)
    base = _blur(g, radii[0] * .5, labels); canvas = base.copy()
    for pass_i, r in enumerate(radii):
        blur = base if pass_i == 0 else _blur(g, r * .5, labels); fx, fy = _field(blur, r, angle)
        sp = max(1.0, r if r >= 8 else 1.5 * r); D = gblur(np.abs(canvas - blur).sum(-1), r * .5)
        xs, ys = np.arange(sp / 2, w, sp), np.arange(sp / 2, h, sp)
        if xs.size == 0: xs = np.array([(w - 1) / 2])
        if ys.size == 0: ys = np.array([(h - 1) / 2])
        gx, gy = np.meshgrid(xs, ys); jit = rng.uniform(-.5, .5, (2, *gx.shape)) * sp
        sx, sy = np.clip(gx + jit[0], 0, w - 1).ravel(), np.clip(gy + jit[1], 0, h - 1).ravel()
        keep = np.ones(sx.shape, bool) if pass_i == 0 else D[sy.astype(int), sx.astype(int)] > .12
        if mask is not None: keep &= mask[sy.astype(int), sx.astype(int)] > .5
        order = rng.permutation(np.nonzero(keep)[0])
        for i in order:
            p = np.array([sx[i], sy[i]], np.float32); lab = None if labels is None else labels[int(p[1]), int(p[0])]
            pts = _trace(p, fx, fy, r, lab, labels, mask, -1)[:0:-1] + _trace(p, fx, fy, r, lab, labels, mask, 1)
            col = blur[int(p[1]), int(p[0])] + rng.normal(0, .025) + np.array([1, 0, -1], np.float32) * rng.normal(0, .02)
            if len(pts) > 1: _stroke(canvas, pts, r, np.clip(col, 0, 1), rng, lab, labels, mask)
    out = np.clip(canvas, 0, 1).astype(np.float32)
    return out if mask is None else np.where(mask[..., None] > .5, out, np.clip(g, 0, 1)).astype(np.float32)
