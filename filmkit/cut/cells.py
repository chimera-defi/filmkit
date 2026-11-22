"""Walk-cycle cell sheet -> aligned RGBA frames + stride. One gpt-image-2 prompt makes the sheet (see recipes/walk-cycle.md).
python -m filmkit.cut.cells sheet.png outdir name --cols 4 --rows 2 [--key ff00ff] [--ref walk_0.png]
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

def _bb(im): return im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()

def _to_ref(cells, outdir, name, ref, scale=None):
    """Pose cells (head dip, turn) registered to an existing cycle: cell 0 is scaled to the reference frame's width (or by `scale`, e.g. the `scale` a sibling sheet printed, when cell 0 is not a full-body pose) and put on
    its bottom-left, every other cell keeps its place relative to cell 0 (the model keeps hind legs fixed), one shared canvas."""
    b0 = _bb(cells[0]); sc = scale or ref.width / (b0[2] - b0[0]); rw, rh = ref.size
    cells = [c.resize((round(c.width * sc), round(c.height * sc)), Image.LANCZOS) for c in cells]
    b0 = _bb(cells[0]); ox, oy = -b0[0], rh - b0[3]                      # shift that puts cell 0's bbox bottom-left at (0, rh)
    bs = [_bb(c) for c in cells]
    x0 = min(0, min(b[0] + ox for b in bs)); y0 = min(0, min(b[1] + oy for b in bs))
    x1 = max(rw, max(b[2] + ox for b in bs)); y1 = max(rh, max(b[3] + oy for b in bs)); files = []
    for i, c in enumerate(cells):
        cv = Image.new("RGBA", (x1 - x0, y1 - y0)); cv.paste(c, (ox - x0, oy - y0), c)
        f = pathlib.Path(outdir) / f"{name}_{i}.png"; cv.save(f); files.append(str(f))
    (pathlib.Path(outdir) / "_c.png").unlink(missing_ok=True)
    return {"frames": files, "fx": (rw / 2 - x0) / (x1 - x0), "fy": (rh - y0) / (y1 - y0), "w": x1 - x0, "scale": sc}

def build(sheet, outdir, name, cols=4, rows=2, keyhex="ff00ff", tol=70, ref=None, scale=None):
    sh = Image.open(sheet).convert("RGB"); cw, ch = sh.width // cols, sh.height // rows; cells = []
    for r in range(rows):
        for c in range(cols):
            t = pathlib.Path(outdir) / "_c.png"; pathlib.Path(outdir).mkdir(parents=True, exist_ok=True)
            sh.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)).save(t); K.key(t, t, keyhex, tol, pad=0, trim=False)
            cells.append(_ground(Image.open(t).convert("RGBA")))
    if ref:
        return _to_ref(cells, outdir, name, Image.open(ref).convert("RGBA"), scale)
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
    print(json.dumps(build(a[0], a[1], a[2], int(kw.get("cols", 4)), int(kw.get("rows", 2)), kw.get("key", "ff00ff"), ref=kw.get("ref"), scale=float(kw["scale"]) if "scale" in kw else None), indent=1))
