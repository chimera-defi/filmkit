"""Chroma-key a generated sprite: opaque image on a flat key colour (ask the image model for 'plain flat solid magenta
#ff00ff background') -> trimmed RGBA PNG with soft edges and the key colour despilled. Pillow only.
python -m filmkit.cut.key in.png out.png [--key ff00ff] [--tol 70] [--pad 8]"""
import sys
from PIL import Image, ImageFilter

def key(src, dst, key="ff00ff", tol=70, pad=8, trim=True):
    im = Image.open(src).convert("RGB"); kr, kg, kb = (int(key[i:i + 2], 16) for i in (0, 2, 4))
    px = im.load(); w, h = im.size; a = Image.new("L", im.size, 255); ap = a.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]; d = ((r - kr) ** 2 + (g - kg) ** 2 + (b - kb) ** 2) ** .5
            if d < tol: ap[x, y] = 0
            elif d < tol * 2.2:                                  # edge: partial alpha, unmix the key colour from the pixel
                al = max(0.02, (d - tol) / (tol * 1.2)); ap[x, y] = int(255 * al)
                px[x, y] = tuple(int(max(0, min(255, (c - (1 - al) * k) / al))) for c, k in zip((r, g, b), (kr, kg, kb)))
    a = a.filter(ImageFilter.GaussianBlur(.7)); im.putalpha(a)
    box = (a.point(lambda v: 255 if v > 8 else 0).getbbox() if trim else None) or (0, 0, w, h)
    im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(w, box[2] + pad), min(h, box[3] + pad)))
    im.save(dst); return im.size

if __name__ == "__main__":
    a = sys.argv[1:]; kw = {k[2:]: v for k, v in zip(a[2::2], a[3::2])}
    if "tol" in kw: kw["tol"] = float(kw["tol"])
    if "pad" in kw: kw["pad"] = int(kw["pad"])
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
