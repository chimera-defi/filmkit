"""art/paper.png: seeded 1920x1080 multiply texture (cloud noise, fibres, creases, grain, vignette); mean ~0.93.
python -m filmkit.styles.vox_map.paper OUT.png [seed]. Multiplied over the board it shifts colours by design."""
import numbers
import sys
import numpy as np
from PIL import Image
from ...safeio import atomic_replace

def gaussian_filter(a, s):
    """FFT gaussian blur with wrap-around (fine for a texture); numpy only, no scipy"""
    h, w = a.shape; fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2)), s=(h, w))

def _dim(v, name):
    if isinstance(v, bool) or not isinstance(v, numbers.Integral):
        raise ValueError(f"{name} must be an integer, got {type(v).__name__}")
    if v <= 0:
        raise ValueError(f"{name} must be > 0, got {v}")
    return int(v)

def _seed(v):
    if isinstance(v, bool) or not isinstance(v, numbers.Integral):
        raise ValueError(f"seed must be an integer, got {type(v).__name__}")
    if v < 0:
        raise ValueError(f"seed must be >= 0, got {v}")
    return int(v)

def paper(w=1920, h=1080, seed=7, mean=0.93):
    w, h, seed = _dim(w, "w"), _dim(h, "h"), _seed(seed)
    if isinstance(mean, bool) or not isinstance(mean, numbers.Real) or not (0 <= mean <= 1):
        raise ValueError(f"mean must be between 0 and 1, got {mean!r}")
    r = np.random.default_rng(seed)
    cloud = sum(gaussian_filter(r.standard_normal((h, w)), s) * s ** .5 * k for s, k in ((60, 1), (18, .6), (5, .3)))
    cloud /= np.abs(cloud).max()
    fib = np.zeros((h, w))
    for _ in range(900):                                    # short, faint fibres
        x, y, a, n = r.uniform(0, w), r.uniform(0, h), r.uniform(0, np.pi), int(r.uniform(12, 50))
        t = np.arange(n); xs = (x + t * np.cos(a)).astype(int); ys = (y + t * np.sin(a)).astype(int)
        ok = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h); fib[ys[ok], xs[ok]] = r.uniform(-1, .6)
    fib = gaussian_filter(fib, .7)
    crease = np.zeros((h, w))
    for _ in range(3):                                      # a few soft fold lines
        a = r.uniform(0, np.pi); d = (np.arange(w)[None] * np.cos(a) + np.arange(h)[:, None] * np.sin(a))
        crease += np.exp(-((d - r.uniform(d.min(), d.max())) / 2.5) ** 2) * r.uniform(.3, .7)
    yy, xx = np.mgrid[0:h, 0:w]; vig = ((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2
    v = 1 + .035 * cloud + .5 * .03 * fib - .035 * crease - .05 * vig + .012 * r.standard_normal((h, w))
    if mean in (0, 1):
        v = np.full_like(v, mean)
    else:
        lo, hi = 0.0, mean / v.mean()
        while np.clip(hi * v, 0, 1).mean() < mean:
            hi *= 2
        for _ in range(40):
            mid = (lo + hi) / 2
            if np.clip(mid * v, 0, 1).mean() < mean:
                lo = mid
            else:
                hi = mid
        v = np.clip((lo + hi) / 2 * v, 0, 1)
    return Image.fromarray((v * 255 + .5).astype(np.uint8)).convert("RGB")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "paper.png"
    with atomic_replace(out) as tmp: paper(seed=int(sys.argv[2]) if len(sys.argv) > 2 else 7).save(tmp, format="PNG")
