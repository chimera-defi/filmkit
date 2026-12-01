"""Chroma-key a generated sprite: opaque image on a flat key colour (ask the image model for 'plain flat solid magenta
#ff00ff background') -> trimmed RGBA PNG with soft edges and the key colour despilled. Pillow only.
python -m filmkit.cut.key in.png out.png [--key ff00ff] [--tol 70] [--pad 8] [--spill 40]
--spill N also clears key-hued pixels in dark gaps (bike spokes, under an arm) that --tol cannot reach without eating
skin: a pixel whose key channels beat its other channel by more than N. Off by default: it thins purple paint on magenta."""
import sys
from PIL import Image, ImageFilter

def flat(src, key="ff00ff"):
    """Opaque RGB on the key colour. An image model given a keyed reference may answer with a transparent background;
    read as RGB that turns black, so transparent pixels become the key colour first."""
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, tuple(int(key[i:i + 2], 16) for i in (0, 2, 4)))
        bg.paste(im, mask=im.getchannel("A")); return bg
    return im.convert("RGB")

def on_key(src, key="ff00ff", tol=70):
    """Fraction of the image near the key colour (128 px grid). Sprites on the key score .7-.9; a painted scene
    in a magenta vignette scored .43 (v0.2 smoke run), so under .55 means: generate it again."""
    im = flat(src, key).resize((128, 128)); kc = [int(key[i:i + 2], 16) for i in (0, 2, 4)]
    px = [im.getpixel((x, y)) for x in range(128) for y in range(128)]
    return sum(sum((a - b) ** 2 for a, b in zip(p, kc)) ** .5 < tol for p in px) / len(px)

def key(src, dst, key="ff00ff", tol=70, pad=8, trim=True, spill=0, require=0.02):
    """require: least fraction of the image that must key out; an image with no key-colour background raises."""
    im = flat(src, key); kc = kr, kg, kb = [int(key[i:i + 2], 16) for i in (0, 2, 4)]
    px = im.load(); w, h = im.size; a = Image.new("L", im.size, 255); ap = a.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]; d = ((r - kr) ** 2 + (g - kg) ** 2 + (b - kb) ** 2) ** .5
            if d < tol: ap[x, y] = 0
            elif d < tol * 2.2:                                  # edge: partial alpha, unmix the key colour from the pixel
                al = max(0.02, (d - tol) / (tol * 1.2)); ap[x, y] = int(255 * al)
                px[x, y] = tuple(int(max(0, min(255, (c - (1 - al) * k) / al))) for c, k in zip((r, g, b), (kr, kg, kb)))
            elif spill:   # key colour mixed into a dark gap (between spokes, under an arm): far from the key, still its hue
                hi = [c for c, k in zip((r, g, b), kc) if k > 200]; lo = [c for c, k in zip((r, g, b), kc) if k < 55]
                m = min(hi) - max(lo) if hi and lo and len(hi) + len(lo) == 3 else 0      # how much purer than any paint
                if m > spill:
                    ap[x, y] = int(255 * max(0.0, 1 - (m - spill) / 80))
                    px[x, y] = tuple(c - (m - spill) if k > 200 else c for c, k in zip((r, g, b), kc))
    if require and sum(1 for v in a.getdata() if v == 0) < require * w * h:
        raise ValueError(f"{src}: under {require:.0%} of it is near #{key}; not a sprite on the key colour, generate it again")
    a = a.filter(ImageFilter.GaussianBlur(.7)); im.putalpha(a)
    box = (a.point(lambda v: 255 if v > 8 else 0).getbbox() if trim else None) or (0, 0, w, h)
    im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(w, box[2] + pad), min(h, box[3] + pad)))
    im.save(dst); return im.size

def feather(src, dst, keep=("bottom",), frac=0.08, cut=30):
    """Fade a sprite's alpha to 0 at each border where its content was cut (mean alpha over `cut`), except the borders
    in `keep` (the ones that sit off-screen). A foreground plant cut flat at the image edge otherwise shows a hard line."""
    im = Image.open(src).convert("RGBA"); w, h = im.size; a = im.getchannel("A"); ap = a.load(); n = max(2, int(frac * min(w, h)))
    edge = {"top": [ap[x, 0] for x in range(w)], "bottom": [ap[x, h - 1] for x in range(w)],
            "left": [ap[0, y] for y in range(h)], "right": [ap[w - 1, y] for y in range(h)]}
    cuts = [s for s, v in edge.items() if s not in keep and sum(v) / len(v) > cut]
    for y in range(h):
        for x in range(w):
            d = min([{"top": y, "bottom": h - 1 - y, "left": x, "right": w - 1 - x}[s] for s in cuts] or [n])
            if d < n: ap[x, y] = int(ap[x, y] * d / n)
    im.putalpha(a); im.save(dst); return cuts

if __name__ == "__main__":
    a = sys.argv[1:]; kw = {k[2:]: v for k, v in zip(a[2::2], a[3::2])}
    if "tol" in kw: kw["tol"] = float(kw["tol"])
    if "pad" in kw: kw["pad"] = int(kw["pad"])
    if "spill" in kw: kw["spill"] = int(kw["spill"])
    print(key(a[0], a[1], **kw))

def fade_alpha(src, dst, y0, y1, keep_x=None):
    """Make the top of an opaque plate transparent (alpha 0 above y0, ramp to 1 at y1, fractions of height) so a farther
    plate shows through: how a one-image keyframe is split into depth layers. keep_x=(x0,x1) fractions stay opaque."""
    im = Image.open(src).convert("RGBA"); w, h = im.size; a = Image.new("L", im.size); ap = a.load()
    for y in range(h):
        v = min(1, max(0, (y / h - y0) / (y1 - y0)))
        for x in range(w):
            k = 0 if not keep_x else 1 - min(1, max(0, (x / w - keep_x[0]) / (keep_x[1] - keep_x[0])))
            ap[x, y] = int(255 * max(v, k))
    im.putalpha(a); im.save(dst)
