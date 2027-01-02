"""Tapered cel ink (drawn at 2x, Lanczos-reduced) and disc bokeh."""
import numbers
import numpy as np
from PIL import Image, ImageDraw

def catmull_rom(pts, n=10):
    p = np.asarray(pts, float)
    if len(p) == 0: return np.empty((0, 2), float)
    if len(p) < 3: return np.linspace(p[0], p[-1], n)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        out.append(.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (-a + 3 * b - 3 * c + d) * t ** 3))
    return np.vstack(out + [p[-1:]])

class Ink:
    """Opaque shapes on a 2x RGBA canvas (no blending, so colours stay clean); result() = float32 straight RGBA."""
    def __init__(s, w, h, ss=2):
        for label, v, lo in (("w", w, 0), ("h", h, 0), ("ss", ss, 1)):
            if isinstance(v, bool) or not isinstance(v, numbers.Integral): raise ValueError(f"{label} must be an integer, got {type(v).__name__}")
            if v < lo: raise ValueError(f"{label} must be >= {lo}, got {v}")
        w, h, ss = int(w), int(h), int(ss)
        if w * ss > 65535 or h * ss > 65535: raise ValueError(f"canvas {w * ss}x{h * ss} exceeds 65535px")
        if w * ss * h * ss > (Image.MAX_IMAGE_PIXELS or 89_478_485): raise ValueError(f"canvas {w * ss}x{h * ss} exceeds pixel limit")
        s.w, s.h, s.ss = w, h, ss
        if w > 0 and h > 0: s.im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
        else: s.im = s.d = None
    def poly(s, pts, color):
        if s.im is None or len(pts) == 0: return
        s.d.polygon([tuple(p) for p in (np.asarray(pts, float) * s.ss)], fill=tuple(int(min(max(c, 0), 1) * 255) for c in color) + (255,))
    def result(s):
        if s.im is None: return np.zeros((max(s.h, 0), max(s.w, 0), 4), np.float32)
        return np.asarray(s.im.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255

def stroke(ink, pts, w0, w1, color, seed=0, tremor=.5, taper=.2):
    """Catmull-Rom stroke, width w0 -> w1 (or a per-point list as w0), tapered at both ends, with hand tremor."""
    c = catmull_rom(pts)
    if len(c) == 0 or (np.ndim(w0) and len(w0) == 0): return
    m = len(c); t = np.linspace(0, 1, m); rng = np.random.default_rng(seed)
    wd = np.interp(t, np.linspace(0, 1, len(w0)), w0) if np.ndim(w0) else w0 + (w1 - w0) * t
    if taper: wd = wd * np.clip(np.minimum(t, 1 - t) / taper, .12, 1)
    d = np.gradient(c, axis=0); nr = np.stack([-d[:, 1], d[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
    if tremor: c = c + nr * (np.convolve(rng.standard_normal(m), np.ones(9) / 3, "same") * tremor)[:, None]
    ink.poly(np.vstack([c + nr * wd[:, None] / 2, (c - nr * wd[:, None] / 2)[::-1]]), color)

def _real(v, name):
    if isinstance(v, bool) or not isinstance(v, numbers.Real) or not np.isfinite(v): raise ValueError(f"{name} must be a finite number, got {v!r}")
    return float(v)

def disc_kernel(r):
    r = _real(r, "r")
    if r <= 0: raise ValueError(f"r must be > 0, got {r}")
    if r > 1024: raise ValueError(f"r must be <= 1024, got {r}")
    rad = max(1, int(np.ceil(1.04 * max(r, 1.0)))); y, x = np.mgrid[-rad:rad + 1, -rad:rad + 1].astype(np.float32); kr = np.hypot(x, y) / max(r, 1)
    k = np.clip((1.04 - kr) / .16, 0, 1) * (.86 + .24 * np.exp(-(kr - .84) ** 2 / .016)); return (k / k.sum()).astype(np.float32)

def _shift(a, dx):
    a = np.asarray(a, np.float32); w = a.shape[1]; x = np.clip(np.arange(w) - dx, 0, w - 1)
    x0 = np.floor(x).astype(int); x1 = np.minimum(x0 + 1, w - 1); f = (x - x0).astype(np.float32)
    return (a[:, x0] * (1 - f) + a[:, x1] * f).astype(np.float32)

def bokeh(rgba, r, fringe=1.0):
    """Straight RGBA -> out-of-focus straight RGBA: premultiplied FFT convolution with a disc, then R/B pushed ~1 px apart."""
    r = _real(r, "r")
    if r <= 0: raise ValueError(f"r must be > 0, got {r}")
    fringe = _real(fringe, "fringe")
    rgba = np.asarray(rgba)
    if rgba.ndim != 3 or rgba.shape[2] != 4: raise ValueError(f"rgba must be HxWx4, got shape {rgba.shape}")
    if rgba.shape[0] == 0 or rgba.shape[1] == 0: return np.zeros(rgba.shape, np.float32)
    k = disc_kernel(r); rad = k.shape[0] // 2; a = np.asarray(rgba, np.float32).copy(); a[..., :3] *= a[..., 3:]
    p = np.pad(a, ((rad, rad), (rad, rad), (0, 0)), mode="reflect"); K = np.zeros(p.shape[:2], np.float32); K[:k.shape[0], :k.shape[1]] = k
    K = np.roll(K, (-rad, -rad), (0, 1)); F = np.fft.rfft2(K)
    o = np.stack([np.fft.irfft2(np.fft.rfft2(p[..., c]) * F, s=p.shape[:2]) for c in range(4)], -1)[rad:-rad, rad:-rad]
    o[..., 0] = _shift(o[..., 0], fringe / 2); o[..., 2] = _shift(o[..., 2], -fringe / 2); al = np.clip(o[..., 3:], 0, 1)
    return np.concatenate([np.clip(o[..., :3] / np.maximum(al, 1e-4), 0, 1), al], -1).astype(np.float32)
