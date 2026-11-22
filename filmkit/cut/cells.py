"""Walk-cycle cell sheet -> aligned RGBA frames + stride. One gpt-image-2 prompt makes the sheet (see recipes/walk-cycle.md).
python -m filmkit.cut.cells sheet.png outdir name --cols 4 --rows 2 [--key ff00ff]
Writes outdir/name_0.png .. name_N-1.png (same size, same registration, union-trimmed), ground line removed, and prints
a manifest 'cycles' entry: {"frames": [...], "fx": .., "fy": .., "stride": px per full cycle (front-paw to rear-paw travel x2)}."""
import sys, json, pathlib
from PIL import Image
from . import key as K

def _ground(im):                                   # erase the thin dark ground line the model likes to draw under the feet
    a = im.getchannel("A"); w, h = im.size; px = im.load(); ap = a.load()
    b = a.point(lambda v: 255 if v > 20 else 0).getbbox()
    for y in range(int(b[3] - 0.06 * (b[3] - b[1])), b[3]):   # bottom rows only: a body row can be as wide as the line
        row = [x for x in range(w) if ap[x, y] > 20]
        if len(row) > 0.6 * w and sum(sum(px[x, y][:3]) / 3 for x in row) / len(row) < 150:
            for x in range(w): ap[x, y] = 0
    im.putalpha(a); return im

def feet(im, frac=0.1):                             # x range of opaque pixels in the bottom `frac` of the sprite
    a = im.getchannel("A"); box = a.getbbox(); h0 = int(box[3] - (box[3] - box[1]) * frac)
    xs = [x for y in range(h0, box[3]) for x in range(im.width) if a.getpixel((x, y)) > 128]
    return min(xs), max(xs)

def build(sheet, outdir, name, cols=4, rows=2, keyhex="ff00ff", tol=70):
    sh = Image.open(sheet).convert("RGB"); cw, ch = sh.width // cols, sh.height // rows; cells = []
    for r in range(rows):
        for c in range(cols):
            t = pathlib.Path(outdir) / "_c.png"; pathlib.Path(outdir).mkdir(parents=True, exist_ok=True)
            sh.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)).save(t); K.key(t, t, keyhex, tol, pad=0, trim=False)
            cells.append(_ground(Image.open(t).convert("RGBA")))
    box = None
    for im in cells:
        b = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    files = []
    for i, im in enumerate(cells):
        f = pathlib.Path(outdir) / f"{name}_{i}.png"; im.crop(box).save(f); files.append(str(f))
    (pathlib.Path(outdir) / "_c.png").unlink(missing_ok=True)
    fr = [feet(Image.open(f)) for f in files]
    spread = max(b for a, b in fr) - min(a for a, b in fr)     # planted front paw to planted rear paw; stride = 2 x that
    return {"frames": files, "fx": 0.5, "fy": 1.0, "stride": 2 * spread, "w": box[2] - box[0]}

if __name__ == "__main__":
    a = sys.argv[1:]; kw = {k[2:]: v for k, v in zip(a[3::2], a[4::2])}
    print(json.dumps(build(a[0], a[1], a[2], int(kw.get("cols", 4)), int(kw.get("rows", 2)), kw.get("key", "ff00ff")), indent=1))
