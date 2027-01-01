"""Procedural paint textures. Every noise scale is square-celled (stretched cells stripe dark fills at 1:1)."""
import numbers
import numpy as np
from PIL import Image

def _dim(v, name):
    if isinstance(v, bool) or not isinstance(v, numbers.Integral): raise ValueError(f"{name} must be an integer, got {type(v).__name__}")
    if v < 0: raise ValueError(f"{name} must be >= 0, got {v}")
    return int(v)

def _real(v, name):
    if isinstance(v, bool) or not isinstance(v, numbers.Real) or not np.isfinite(v): raise ValueError(f"{name} must be a finite number, got {v!r}")
    return float(v)

def _res(a, size, how):
    return np.asarray(Image.fromarray(np.ascontiguousarray(a, np.float32), "F").resize(size, how))

def _box_down(a, rh, rw):
    def one(x, m, axis):
        n = x.shape[axis]
        if m == n: return x.astype(np.float32)
        y = np.arange(m + 1, dtype=np.float64) * (n / m); i = np.minimum(y.astype(int), n - 1); fr = y - i
        P = np.cumsum(x, axis=axis, dtype=np.float64)
        P = np.concatenate([np.zeros_like(np.take(P, [0], axis=axis)), P], axis=axis)
        sh = [1] * x.ndim; sh[axis] = m + 1; fr = fr.reshape(sh)
        Q = np.take(P, i, axis=axis) * (1 - fr) + np.take(P, i + 1, axis=axis) * fr
        return (np.diff(Q, axis=axis) * (m / n)).astype(np.float32)
    return one(one(a, rh, 0), rw, 1)

def gblur(a, sigma):
    """Gaussian blur of an HxW or HxWxC float array: reflect-padded FFT; big sigmas run on a reduced copy."""
    sigma = _real(sigma, "sigma")
    if sigma < 0: raise ValueError(f"sigma must be >= 0, got {sigma}")
    if sigma < .05: return a
    if a.shape[0] == 0 or a.shape[1] == 0: return np.zeros_like(a, dtype=np.float32)
    if a.ndim == 3: return np.stack([gblur(a[..., c], sigma) for c in range(a.shape[2])], -1)
    h, w = a.shape; f = max(1, int(sigma // 4))
    if min(h, w) < 8 * sigma: f = 1                 # a reduced copy this small folds boundary mass back into the frame
    if f > 1: a = _box_down(a, max(1, h // f), max(1, w // f)); sigma /= f
    pad = min(int(3 * sigma) + 1, min(a.shape) - 1); p = np.pad(a, pad, mode="reflect")
    g = np.exp(-2 * np.pi ** 2 * sigma ** 2 * (np.fft.fftfreq(p.shape[0])[:, None] ** 2 + np.fft.rfftfreq(p.shape[1])[None] ** 2))
    o = np.fft.irfft2(np.fft.rfft2(p) * g, s=p.shape)[pad:p.shape[0] - pad, pad:p.shape[1] - pad]
    return (_res(o, (w, h), Image.BICUBIC) if f > 1 else o).astype(np.float32)

def fbm(h, w, scales, seed):
    """scales: ((cell_px, weight), ...) -> h x w noise, zero mean, unit variance, bicubic-upsampled square cells."""
    h, w = _dim(h, "h"), _dim(w, "w"); sc = []
    for cell, wt in scales:
        cell, wt = _real(cell, "cell_px"), _real(wt, "weight")
        if cell <= 0: raise ValueError(f"cell_px must be > 0, got {cell}")
        sc.append((cell, wt))
    if h == 0 or w == 0: return np.zeros((h, w), np.float32)
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for cell, wt in sc:
        gh, gw = int(h / cell) + 4, int(w / cell) + 4
        out += wt * _res(rng.standard_normal((gh, gw)), (max(w, int(gw * cell)), max(h, int(gh * cell))), Image.BICUBIC)[:h, :w]
    return ((out - out.mean()) / (out.std() + 1e-6)).astype(np.float32)

def paper_tooth(h, w, seed):
    return fbm(h, w, ((1.6, 1.0), (3.2, .5)), seed)

def voronoi_flagstones(w, h, cell_px, seed, mortar_px):
    """Irregular flagstones: jittered seeds, lookups wobbled by smooth noise, 3x3 neighbourhood d1/d2.
    Returns (stone_id int32, edge float32: 1 in the mortar joint, 0 inside a stone)."""
    w, h = _dim(w, "w"), _dim(h, "h")
    cell_px = _real(cell_px, "cell_px"); mortar_px = _real(mortar_px, "mortar_px")
    if cell_px <= 0: raise ValueError(f"cell_px must be > 0, got {cell_px}")
    if w == 0 or h == 0: return np.zeros((h, w), np.int32), np.zeros((h, w), np.float32)
    rng = np.random.default_rng(seed); gw, gh = int(w / cell_px) + 3, int(h / cell_px) + 3
    sd = rng.uniform(.15, .85, (gh + 2, gw + 2, 2)).astype(np.float32)
    amp = cell_px * .07; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    px = x + amp * fbm(h, w, ((cell_px, 1), (cell_px * .3, .4)), seed + 1); py = y + amp * fbm(h, w, ((cell_px, 1), (cell_px * .3, .4)), seed + 2)
    ci = np.clip((px // cell_px).astype(int), 0, gw - 1); cj = np.clip((py // cell_px).astype(int), 0, gh - 1)
    d1 = np.full((h, w), 1e9, np.float32); d2 = d1.copy(); ids = np.zeros((h, w), np.int32)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            sj, si = cj + dj + 1, ci + di + 1; s = sd[sj, si]
            d = np.hypot(px - (si - 1 + s[..., 0]) * cell_px, py - (sj - 1 + s[..., 1]) * cell_px)
            new = d < d1; d2 = np.where(new, d1, np.minimum(d2, d)); ids = np.where(new, sj * (gw + 2) + si, ids); d1 = np.minimum(d1, d)
    if mortar_px <= 0: return ids.astype(np.int32), np.zeros((h, w), np.float32)
    t = np.clip(((d2 - d1) / 2 - mortar_px * .35) / (mortar_px * .65), 0, 1)
    return ids.astype(np.int32), (1 - t * t * (3 - 2 * t)).astype(np.float32)

def gouache(rgb, mask, seed, strength=.065, dabs=90):
    """Opaque-paint look on an h x w x 3 float image where mask (h x w, 0..1) is: 4-scale mottling, soft angled flat-brush
    dabs drawn at 1/4 res, a warm/cool shift in opposite R/B directions, warm bounce where luminance < .28."""
    rgb, mask = np.asarray(rgb, np.float32), np.asarray(mask, np.float32)
    if mask.ndim != 2: raise ValueError(f"mask must be HxW, got shape {mask.shape}")
    h, w = mask.shape
    if rgb.ndim != 3 or rgb.shape != (h, w, 3): raise ValueError(f"rgb must be {h}x{w}x3, got shape {rgb.shape}")
    strength = _real(strength, "strength")
    if isinstance(dabs, bool) or not isinstance(dabs, numbers.Integral) or dabs < 0: raise ValueError(f"dabs must be a non-negative integer, got {dabs!r}")
    if h == 0 or w == 0: return np.zeros((h, w, 3), np.float32)
    if not np.isfinite(rgb).all(): raise ValueError("rgb must be finite")
    if not np.isfinite(mask).all(): raise ValueError("mask must be finite")
    rng = np.random.default_rng(seed); k = w / 2048
    mot = fbm(h, w, ((72 * k, .45), (26 * k, .32), (10.5 * k, .16), (4.5 * k, .07)), seed)
    sh, sw = max(16, h // 4), max(16, w // 4); val, tmp = np.zeros((sh, sw), np.float32), np.zeros((sh, sw), np.float32)
    for _ in range(dabs):
        ang, hx, hy = rng.uniform(0, np.pi), rng.uniform(12, 38) * k, rng.uniform(4, 13) * k
        cx, cy, al = rng.uniform(0, sw), rng.uniform(0, sh), rng.uniform(.18, .36); r = int(hx + hy) + 3
        x0, x1, y0, y1 = max(0, int(cx) - r), min(sw, int(cx) + r), max(0, int(cy) - r), min(sh, int(cy) + r)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); ca, sa = np.cos(ang), np.sin(ang)
        u, v = ((xx - cx) * ca + (yy - cy) * sa) / hx, (-(xx - cx) * sa + (yy - cy) * ca) / hy
        a = np.clip((1 - np.maximum(abs(u), abs(v))) / .25, 0, 1) * al
        val[y0:y1, x0:x1] = val[y0:y1, x0:x1] * (1 - a) + rng.normal(0, .45) * a; tmp[y0:y1, x0:x1] = tmp[y0:y1, x0:x1] * (1 - a) + rng.normal(0, .55) * a
    dv, dt = _res(val, (w, h), Image.BICUBIC), _res(tmp, (w, h), Image.BICUBIC)
    d = strength * (.55 * mot + .45 * dv) + .022 * paper_tooth(h, w, seed + 7); ws = .022 * (.5 * mot + .5 * dt); m = mask[..., None]
    out = rgb + m * np.stack([d + ws, d + .3 * ws, d - ws], -1)
    lum = out @ np.array([.2126, .7152, .0722], np.float32)
    b = (np.clip((.28 - lum) / .28, 0, 1) * mask * np.clip(.5 + .5 * dt, 0, 1) * .022)[..., None]
    return np.clip(out + b * np.array([1.15, .72, .32], np.float32), 0, 1).astype(np.float32)
