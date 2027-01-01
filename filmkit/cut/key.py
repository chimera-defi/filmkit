"""Chroma-key a generated sprite: opaque image on a flat key colour (ask the image model for 'plain flat solid magenta
#ff00ff background') -> trimmed RGBA PNG with soft edges and the key colour despilled. Pillow + numpy.
python -m filmkit.cut.key in.png out.png [--key ff00ff] [--tol 70] [--pad 8] [--spill 40]
--spill N also clears key-hued pixels in dark gaps (bike spokes, under an arm) that --tol cannot reach without eating
skin: a pixel whose key channels beat its other channel by more than N. Off by default: it thins purple paint on magenta."""
import numbers
import pathlib
import sys
import numpy as np
from PIL import Image, ImageFilter
from ..safeio import atomic_replace

def _check_dir(dst):
    p = pathlib.Path(dst).parent
    for q in (p, *p.parents):
        if q.is_symlink():
            raise ValueError(f"refusing a symlinked output dir: {q}")

def _rgb(key):
    if not isinstance(key, str) or len(key) != 6 or any(c not in "0123456789abcdefABCDEF" for c in key):
        raise ValueError(f"key must be 6 hex digits RRGGBB, got {key!r}")
    return tuple(int(key[i:i + 2], 16) for i in (0, 2, 4))

def _num(v, name, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, numbers.Real) or not np.isfinite(v):
        raise ValueError(f"{name} must be a finite number, got {v!r}")
    if (lo is not None and v < lo) or (hi is not None and v > hi):
        raise ValueError(f"{name} must be in [{lo if lo is not None else '-inf'}, {hi if hi is not None else 'inf'}], got {v!r}")

def _uint(v, name):
    if isinstance(v, bool) or not isinstance(v, numbers.Integral) or v < 0:
        raise ValueError(f"{name} must be a non-negative integer, got {v!r}")

def flat(src, key="ff00ff"):
    """Opaque RGB on the key colour. An image model given a keyed reference may answer with a transparent background;
    read as RGB that turns black, so transparent pixels become the key colour first."""
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, _rgb(key))
        bg.paste(im, mask=im.getchannel("A")); return bg
    return im.convert("RGB")

def on_key(src, key="ff00ff", tol=70):
    """Fraction of the image near the key colour (128 px grid). Sprites on the key score .7-.9; a painted scene
    in a magenta vignette scored .43 (v0.2 smoke run), so under .55 means: generate it again."""
    _num(tol, "tol", 0); im = flat(src, key).resize((128, 128)); kc = np.array(_rgb(key), np.int32)
    d = np.sqrt(((np.asarray(im, np.int32) - kc) ** 2).sum(2).astype(np.float64))
    return float((d < tol).mean())

def key(src, dst, key="ff00ff", tol=70, pad=8, trim=True, spill=0, require=0.02):
    """require: least fraction of the image that must key out; an image with no key-colour background raises."""
    _check_dir(dst)
    kc = _rgb(key); _num(tol, "tol", 0); _uint(pad, "pad"); _uint(spill, "spill"); _num(require, "require", 0, 1)
    im = flat(src, key)
    w, h = im.size; rgb = np.asarray(im, np.int32).copy(); alpha = np.full((h, w), 255, np.uint8)
    d = np.sqrt(((rgb - np.array(kc, np.int32)) ** 2).sum(2).astype(np.float64))
    key_m = d < tol; edge = (~key_m) & (d < tol * 2.2)
    alpha[key_m] = 0
    if edge.any():                                               # edge: partial alpha, unmix the key colour from the pixel
        al = np.maximum(0.02, (d[edge] - tol) / (tol * 1.2))
        alpha[edge] = (255 * al).astype(np.int32).astype(np.uint8)
        val = (rgb[edge].astype(np.float64) - (1 - al)[:, None] * np.array(kc, np.float64)) / al[:, None]
        rgb[edge] = np.clip(val, 0, 255).astype(np.int32)
    if spill:   # key colour mixed into a dark gap (between spokes, under an arm): far from the key, still its hue
        hi = [j for j, k in enumerate(kc) if k == max(kc)]; lo = [j for j, k in enumerate(kc) if k == min(kc)]
        m = (rgb[:, :, hi].min(2) - rgb[:, :, lo].max(2) if hi and lo and len(hi) + len(lo) == 3 else np.zeros((h, w), np.int32))
        sm = (~key_m) & (~edge) & (m > spill)
        if sm.any():
            ms = m[sm]
            alpha[sm] = (255 * np.maximum(0.0, 1 - (ms - spill) / 80)).astype(np.int32).astype(np.uint8)
            for j in hi: rgb[:, :, j][sm] -= ms - spill
    if require and int((alpha == 0).sum()) < require * w * h:
        raise ValueError(f"{src}: under {require:.0%} of it is near #{key}; not a sprite on the key colour, generate it again")
    a = Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(.7))
    im = Image.fromarray(rgb.astype(np.uint8), "RGB"); im.putalpha(a)
    box = (a.point(lambda v: 255 if v > 8 else 0).getbbox() if trim else None) or (0, 0, w, h)
    im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(w, box[2] + pad), min(h, box[3] + pad)))
    with atomic_replace(dst) as tmp: im.save(tmp, format="PNG")
    return im.size

def feather(src, dst, keep=("bottom",), frac=0.08, cut=30):
    """Fade a sprite's alpha to 0 at each border where its content was cut (mean alpha over `cut`), except the borders
    in `keep` (the ones that sit off-screen). A foreground plant cut flat at the image edge otherwise shows a hard line."""
    _check_dir(dst)
    im = Image.open(src).convert("RGBA"); w, h = im.size; a = im.getchannel("A"); n = max(2, int(frac * min(w, h)))
    al = np.asarray(a, np.int32)
    edge = {"top": al[0, :], "bottom": al[h - 1, :], "left": al[:, 0], "right": al[:, w - 1]}
    cuts = [s for s, v in edge.items() if s not in keep and int(v.sum()) / len(v) > cut]
    if cuts:
        ys, xs = np.arange(h, dtype=np.int32)[:, None], np.arange(w, dtype=np.int32)[None, :]
        dists = {"top": ys, "bottom": h - 1 - ys, "left": xs, "right": w - 1 - xs}
        d = np.full((h, w), n, np.int32)
        for s in cuts: d = np.minimum(d, dists[s])
        upd = d < n
        al = al.copy(); al[upd] = (al[upd] * d[upd] / n).astype(np.int32)
        a = Image.fromarray(al.astype(np.uint8), "L")
    im.putalpha(a)
    with atomic_replace(dst) as tmp: im.save(tmp, format="PNG")
    return cuts

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0].startswith("-") or a[1].startswith("-"):
        sys.exit("usage: python -m filmkit.cut.key in.png out.png [--key ff00ff] [--tol 70] [--pad 8] [--spill 40]")
    try:
        kw = {k[2:]: v for k, v in zip(a[2::2], a[3::2])}
        if "tol" in kw: kw["tol"] = float(kw["tol"])
        if "pad" in kw: kw["pad"] = int(kw["pad"])
        if "spill" in kw: kw["spill"] = int(kw["spill"])
        print(key(a[0], a[1], **kw))
    except (OSError, ValueError, TypeError, IndexError) as e: sys.exit(f"key: {e}")

def fade_alpha(src, dst, y0, y1, keep_x=None):
    """Make the top of an opaque plate transparent (alpha 0 above y0, ramp to 1 at y1, fractions of height) so a farther
    plate shows through: how a one-image keyframe is split into depth layers. keep_x=(x0,x1) fractions stay opaque."""
    _check_dir(dst)
    _num(y0, "y0"); _num(y1, "y1")
    if keep_x is not None:
        if not isinstance(keep_x, (tuple, list)) or len(keep_x) != 2: raise ValueError(f"keep_x must be a pair of finite numbers, got {keep_x!r}")
        _num(keep_x[0], "keep_x[0]"); _num(keep_x[1], "keep_x[1]")
    im = Image.open(src).convert("RGBA"); w, h = im.size
    if y1 == y0 or (keep_x and keep_x[1] == keep_x[0]): raise ZeroDivisionError("fade_alpha: zero-width gradient")
    v = np.clip((np.arange(h) / h - y0) / (y1 - y0), 0, 1)
    k = np.zeros(w) if not keep_x else 1 - np.clip((np.arange(w) / w - keep_x[0]) / (keep_x[1] - keep_x[0]), 0, 1)
    aa = (255 * np.maximum(v[:, None], k[None, :])).astype(np.int32).astype(np.uint8)
    im.putalpha(Image.fromarray(aa, "L"))
    with atomic_replace(dst) as tmp: im.save(tmp, format="PNG")
