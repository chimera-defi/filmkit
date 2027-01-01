"""35mm optics plus a faint tape-transfer patina for ANY image. finish(img, seed, strength, halation=1, ca=1, tone=1, grain=1,
yiq=1, tape=1): each step takes a 0..1 multiplier on top of `strength` (0 = off); the product is capped at 1. PIL images and float arrays (0..1) in, same type out."""
import numpy as np
from PIL import Image
from .texture import gblur

LUM = np.array([.2126, .7152, .0722], np.float32)
NAMES = ("halation", "ca", "tone", "grain", "yiq", "tape")

def _amount(name, v):
    a = np.asarray(v)
    if a.ndim != 0 or a.dtype.kind not in "iuf" or not np.isfinite(a) or float(a) < 0:
        raise ValueError(f"{name} must be a finite non-negative number, got {v!r}")
    return float(a)

def _zoom(a, k):                                       # scale about the centre by k (k > 1: content moves outward)
    h, w = a.shape; cx, cy = w / 2, h / 2
    return np.asarray(Image.fromarray(np.ascontiguousarray(a), "F").transform((w, h), Image.AFFINE, (1 / k, 0, cx - cx / k, 0, 1 / k, cy - cy / k), Image.BICUBIC))

def _hblur(a, sigma):                                  # horizontal Gaussian, reflect padding: borders never streak
    r = max(1, int(3 * sigma + .5)); k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sigma ** 2)); k /= k.sum()
    p = np.pad(a, ((0, 0), (r, r)), mode="reflect"); return sum(k[i] * p[:, i:i + a.shape[1]] for i in range(2 * r + 1))

def finish(img, seed=0, strength=1.0, **opt):
    """Any PIL mode or uint8/float RGB, RGBA, gray (HxW or HxWx1) array. Modes are processed as RGB(A) and converted back: P keeps its
    own palette (nearest entry); images with a transparency key come back RGBA; La comes back LA; I and I;16 are taken as 16-bit full range (65535)."""
    strength = _amount("strength", strength)
    if strength <= 0: return img
    opt = {**opt, **{n: _amount(n, opt.get(n, 1)) for n in NAMES}}
    if isinstance(img, Image.Image):
        if img.mode == "La": img = img.convert("LA")
        m = img.mode
        if m == "I" or m.startswith("I;16"):
            g = np.asarray(img, np.float32) / 65535; o = np.round(_fin(np.stack([g] * 3, -1), seed, strength, opt)[..., 0] * 65535)
            if m == "I": return Image.fromarray(o.astype(np.int32))
            if m == "I;16": return Image.fromarray(o.astype(np.uint16))
            dt = {'I;16B': '>u2', 'I;16L': '<u2'}.get(m, '=u2')
            return Image.frombytes(m, img.size, o.astype(np.uint16).astype(dt).tobytes())
        im = img if m in ("RGB", "RGBA") and "transparency" not in img.info else img.convert("RGBA" if m in ("LA", "PA", "RGBa") or "transparency" in img.info else "RGB")
        r = Image.fromarray(np.round(_fin(np.asarray(im).astype(np.float32) / 255, seed, strength, opt) * 255).astype(np.uint8), im.mode)
        if m == "P" and im.mode == "RGB": return r.quantize(palette=img, dither=Image.Dither.NONE)
        return r if m == im.mode or m in ("P", "PA") or (im.mode == "RGBA" and "transparency" in img.info) else r.convert(m)
    src = np.asarray(img); sq = src.ndim == 3 and src.shape[-1] == 1
    if sq: src = src[..., 0]
    a = src.astype(np.float32) / (255 if src.dtype == np.uint8 else 1)
    o = _fin(a[..., None].repeat(3, -1) if a.ndim == 2 else a, seed, strength, opt); o = o[..., 0] if a.ndim == 2 else o
    o = np.round(o * 255).astype(np.uint8) if src.dtype == np.uint8 else o.astype(src.dtype if np.issubdtype(src.dtype, np.floating) else np.float32)
    return o[..., None] if sq else o

def _fin(a, seed, strength, opt):                      # float32 HxWx3|4 in 0..1 -> same, clipped
    if a.shape[0] == 0 or a.shape[1] == 0: return np.clip(a, 0, 1).copy()
    alpha = a[..., 3:] if a.shape[-1] == 4 else None; x = a[..., :3].copy(); h, w, _ = x.shape; k = w / 2048
    o = {n: min(opt.get(n, 1) * strength, 1) for n in NAMES}; rng = np.random.default_rng(seed)
    if o["halation"] > 0:                                                                # 1 halation: warm bloom off highlights
        m = np.clip((x @ LUM - .72) / .28, 0, 1)[..., None]; hi = x * m; g = sum(wt * gblur(hi, s * k) for s, wt in ((6.5, .5), (24, .35), (72, .3)))
        x = 1 - (1 - x) * (1 - np.clip(g * np.array([1, .86, .62], np.float32) * .55 * o["halation"], 0, 1))
    if o["ca"] > 0:                                                                      # 2 corner fringing + vignette
        e = 1.5 * o["ca"] / (np.hypot(w, h) / 2); x[..., 0] = _zoom(x[..., 0], 1 + 2 * e); x[..., 1] = _zoom(x[..., 1], 1 + e)   # R out, B in; every channel zoomed in so no border is empty
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r2 = ((xx - w / 2) ** 2 + (yy - h / 2) ** 2) / ((w / 2) ** 2 + (h / 2) ** 2)
        x = x * (1 - .22 * o["ca"] * r2 ** 1.3)[..., None]
    if o["tone"] > 0:                                                                    # 3 black lift + C1 tanh shoulder
        lift = .02 * o["tone"]; x = lift * np.array([.9, 1, 1.25], np.float32) + (1 - lift) * x; kn, ce = .80, .965
        x = x + min(o["tone"], 1) * (np.where(x > kn, kn + (ce - kn) * np.tanh((x - kn) / (ce - kn)), x) - x)
    if o["grain"] > 0:                                                                   # 4 clumped grain, strongest in shadows
        n = gblur(rng.standard_normal((h, w)).astype(np.float32), .7); sd = n.std(); n = n / (sd + 1e-6) if sd > 0 else np.zeros_like(n); lum = np.clip(x @ LUM, 0, 1)
        env = np.clip(1.12 - .95 * lum ** 1.55, .12, 1.12); x = x + (n * env * .017 * o["grain"])[..., None] * np.array([1, 1, 1.1], np.float32)
    if o["yiq"] > 0:                                                                     # 5 chroma bleeds sideways more than luma
        M = np.array([[.299, .587, .114], [.596, -.274, -.322], [.211, -.523, .312]], np.float32); q = x @ M.T
        q[..., 0] = _hblur(q[..., 0], .4 * k + .05); q[..., 1:] = np.stack([_hblur(q[..., i], 1.4 * k + .1) for i in (1, 2)], -1)
        x = x + o["yiq"] * ((q @ np.linalg.inv(M).T) - x)
    if o["tape"] > 0:                                                                    # 6 sub-pixel row jitter + scanline hint
        s = np.clip(np.convolve(rng.standard_normal(h + 8), np.ones(5) / 5, "same")[4:-4] * .35, -.35, .35) * min(o["tape"], 1)
        left, right = np.roll(x, 1, 1), np.roll(x, -1, 1); left[:, 0], right[:, -1] = x[:, 0], x[:, -1]
        x = np.where((s > 0)[:, None, None], x + (left - x) * np.abs(s)[:, None, None], x + (right - x) * np.abs(s)[:, None, None])
        x = x * (1 - .008 * min(o["tape"], 1) * (np.arange(h) % 2))[:, None, None]
    x = np.clip(x, 0, 1); return x if alpha is None else np.concatenate([x, alpha], -1)
