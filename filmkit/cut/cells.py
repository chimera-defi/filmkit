"""Walk-cycle cell sheet -> aligned RGBA frames + stride. One gpt-image-2 prompt makes the sheet (see recipes/walk-cycle.md).
python -m filmkit.cut.cells sheet.png outdir name --cols 4 --rows 2 [--key ff00ff] [--tol 70] [--spill 40] [--ref walk_0.png]
Writes outdir/name_0.png .. name_N-1.png (same size, same registration, union-trimmed), ground line removed, and prints
a manifest 'cycles' entry: {"frames": [...], "fx": .., "fy": .., "stride": px per full cycle (front-paw to rear-paw travel x2)}."""
import os, sys, json, pathlib, tempfile
import numpy as np
from PIL import Image
from . import key as K
from ..safeio import atomic_replace

def _longest(m):                                   # longest unbroken True run of each row of a bool array
    m = np.asarray(m, dtype=bool); h, w = m.shape; out = np.zeros(h, np.int64)
    if not h or not w: return out
    p = np.zeros((h, w + 2), np.int8); p[:, 1:-1] = m; d = np.diff(p, axis=1)
    st, en = np.argwhere(d == 1), np.argwhere(d == -1)
    if len(st): np.maximum.at(out, st[:, 0], en[:, 1] - st[:, 1])
    return out

def ground_rows(m):
    """Rows of the thin ground line the model likes to draw under the feet (dark or light; feet are separate blobs): in the bottom
    6 % of the figure, rows whose longest run is > max(.35 cell width, 1.25 x the widest run above that band), so a wide hem or
    cape survives and a line sticking out past the figure goes."""
    m = np.asarray(m, dtype=bool); ys = np.where(m.any(1))[0]
    if not len(ys): return []
    y0, y1 = int(ys[0]), int(ys[-1]) + 1; b = int(y1 - 0.06 * (y1 - y0)); L = _longest(m[y0:y1]); above = L[:max(0, b - y0)]
    lim = max(.35 * m.shape[1], 1.25 * (above.max() if len(above) else 0)); lo = max(0, b - y0)
    return (np.nonzero(L[lo:] > lim)[0] + y0 + lo).tolist()

def _ground(im):
    a = im.getchannel("A"); m = np.array(a) > 20; rows = ground_rows(m)
    if rows: x = np.array(a); x[rows] = 0; a = Image.fromarray(x)
    im.putalpha(a); return im

def feet(im, frac=0.1):                             # x range of opaque pixels in the bottom `frac` of the sprite
    a = im.getchannel("A"); box = a.point(lambda v: 255 if v > 128 else 0).getbbox()
    if box is None: return 0, im.width
    h0 = int(box[3] - (box[3] - box[1]) * frac)
    cols = np.flatnonzero((np.asarray(a)[h0:box[3]] > 128).any(0))
    return int(cols[0]), int(cols[-1])

def contacts(im, frac=0.08, gap=6):
    """x centres (px) of the foot contact patches: runs of opaque columns in the bottom `frac` of the sprite, left to right."""
    import numpy as np
    a = np.array(im.getchannel("A")) > 128; ys = np.where(a.any(1))[0]
    if not len(ys): return []
    h = ys[-1] - ys[0] + 1
    cols = np.where(a[max(ys[0], ys[-1] - max(2, int(h * frac))):ys[-1] + 1].any(0))[0]
    runs = np.split(cols, np.where(np.diff(cols) > gap)[0] + 1)
    return [float(r.mean()) for r in runs if len(r)]

def align_dx(im, fx, ref, rfx, which=0):
    """Horizontal shift (px, + = right) that puts contact patch `which` (0 = hind paw, -1 = front) of `im` on the same anchor-relative
    x as in `ref`. A fox that stops keeps its hind paw planted, so the pose cells must not slide it."""
    ci, cr = contacts(im), contacts(ref)
    if not (ci and cr and -len(ci) <= which < len(ci) and -len(cr) <= which < len(cr)):
        raise ValueError("cannot align: missing foot contact patch in the sprite or align image")
    return round((cr[which] - rfx * ref.width) - (ci[which] - fx * im.width))

def _bb(im): return im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()

def _to_ref(cells, outdir, name, ref, scale=None, align=None, alignfx=0.5):
    """Pose cells (head dip, turn) registered to an existing cycle: cell 0 is scaled to the reference frame's width (or by `scale`, e.g. the `scale` a sibling sheet printed, when cell 0 is not a full-body pose) and put on
    its bottom-left, every other cell keeps its place relative to cell 0 (the model keeps hind legs fixed), one shared canvas."""
    if scale is not None:
        K._num(scale, "scale", 0)
        if scale <= 0: raise ValueError(f"scale must be > 0, got {scale!r}")
    K._num(alignfx, "alignfx", 0, 1)
    b0 = _bb(cells[0])
    if b0 is None: raise ValueError("cell 0 is empty")
    sc = scale or ref.width / (b0[2] - b0[0]); rw, rh = ref.size
    cells = [c.resize((round(c.width * sc), round(c.height * sc)), Image.LANCZOS) for c in cells]
    b0 = _bb(cells[0]); ox, oy = -b0[0], rh - b0[3]                      # shift that puts cell 0's bbox bottom-left at (0, rh)
    bs = [_bb(c) for c in cells]
    dxs = [0] * len(cells)
    if align is not None:                                                 # per-cell x shift so planted paws coincide with the align image's
        for i, c in enumerate(cells):
            if bs[i] is None: continue
            cv = Image.new("RGBA", (rw + 2 * c.width, c.height)); cv.paste(c, (ox + c.width, 0), c)   # cell on a canvas with its anchor at rw/2 + width
            dxs[i] = align_dx(cv, (rw / 2 + c.width) / cv.width, align, alignfx)
    real = [(b, i) for i, b in enumerate(bs) if b is not None]
    x0 = min(0, min(b[0] + ox + dxs[i] for b, i in real)); y0 = min(0, min(b[1] + oy for b, i in real))
    x1 = max(rw, max(b[2] + ox + dxs[i] for b, i in real)); y1 = max(rh, max(b[3] + oy for b, i in real)); files = []
    for i, c in enumerate(cells):
        cv = Image.new("RGBA", (x1 - x0, y1 - y0)); cv.paste(c, (ox + dxs[i] - x0, oy - y0), c)
        f = pathlib.Path(outdir) / f"{name}_{i}.png"
        with atomic_replace(f) as tmp: cv.save(tmp, format="PNG")
        files.append(str(f))
    (pathlib.Path(outdir) / "_c.png").unlink(missing_ok=True)
    return {"frames": files, "fx": (rw / 2 - x0) / (x1 - x0), "fy": (rh - y0) / (y1 - y0), "w": x1 - x0, "scale": sc, "align_dx": dxs}

def _runs(v, gap):   # widths of the True runs of a 1-D bool array after merging runs less than `gap` apart; runs under 1 % of the length are noise
    idx = np.where(v)[0]
    if not len(idx): return []
    cuts = np.where(np.diff(idx) > gap)[0]; starts, ends = np.r_[idx[0], idx[cuts + 1]], np.r_[idx[cuts], idx[-1]]
    return [int(e - s + 1) for s, e in zip(starts, ends) if e - s + 1 >= max(2, .01 * len(v))]

def _off_key(a, tol, key=(255, 0, 255)):           # distance from the key colour, exact integer squares up to the sqrt
    return np.sqrt(((a - np.array(key, np.int32)) ** 2).sum(2)) > tol

def _check_grid(cols, rows, w, h):
    if not isinstance(cols, int) or not isinstance(rows, int) or isinstance(cols, bool) or isinstance(rows, bool) or cols < 1 or rows < 1:
        raise ValueError("cols and rows must be positive integers")
    if cols > w or rows > h: raise ValueError(f"grid {cols}x{rows} does not fit a {w}x{h} sheet")

def _mismatch(fm, cols, rows):
    fm = np.array(fm, dtype=bool, copy=True); H, W = fm.shape; _check_grid(cols, rows, W, H); cw, ch = W // cols, H // rows
    for r in range(rows):
        for c in range(cols): sub = fm[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]; sub[ground_rows(sub)] = False   # ground lines are not figures
    wc, wr = _runs(fm.any(0), .03 * W), _runs(fm.any(1), .03 * H); why = []
    for name, ws, req, edge, gut in (("columns", wc, cols, [fm[:, max(0, k * cw - 2):k * cw + 2].sum() for k in range(1, cols)], not fm.any(0).all()),
                                     ("rows", wr, rows, [fm[max(0, k * ch - 2):k * ch + 2].sum() for k in range(1, rows)], not fm.any(1).all())):
        if gut and any(e > 6 for e in edge): why.append(f"a {name[:-1]} cut crosses a figure")
        elif 2 <= len(ws) <= 8 and len(ws) % req == 0 and len(ws) >= 2 * req and max(ws) <= 1.5 * min(ws): why.append(f"{len(ws)} {name} of figures, {req} requested")
    if not why: return ""
    dc, dr = len(wc) if len(wc) > 1 else "?", len(wr) if len(wr) > 1 else "?"
    if (dc, dr) in ((cols, rows), ("?", "?")): return f"a figure crosses a {cols}x{rows} cut line ({'; '.join(why)})"   # nothing says the grid is wrong
    return f"sheet looks {dc}x{dr}, sliced as {cols}x{rows} ({'; '.join(why)})"

def grid_mismatch(sheet, cols=4, rows=2, tol=70):
    """'' when the requested grid fits the sheet, else why not. Refused only on evidence: a requested cut line crosses a figure (a 2x2 sheet
    sliced 4x1 cuts figures in half), or the gutters show a whole multiple (>= 2x) of similar-sized runs (a 4x2 sheet sliced 4x1). Fewer runs
    than requested, an axis with no key-colour gutter, or noise never refuse."""
    return _mismatch(_off_key(np.asarray(K.flat(sheet), np.int32), tol), cols, rows)

def grid_ok(sheet, cols=4, rows=2, tol=70):
    """Problems of a pose sheet (empty list = fine): a keyed figure touching its cell's left or right edge (cut by the grid), an
    empty cell, or figure heights more than 25 % off the median (one pose drawn at another scale)."""
    im = np.asarray(K.flat(sheet), np.int32); _check_grid(cols, rows, im.shape[1], im.shape[0]); cw, ch = im.shape[1] // cols, im.shape[0] // rows; out, hs = [], []
    fig = _off_key(im, tol)
    if (g := _mismatch(fig, cols, rows)): out.append(g)
    for r in range(rows):
        for c in range(cols):
            m = fig[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw].copy(); n = f"cell {r * cols + c}"; m[ground_rows(m)] = False   # the line goes first
            ys = np.where(m.any(1))[0]
            if m.sum() < 0.002 * m.size: out.append(f"{n} is empty"); hs.append(0); continue
            hs.append(ys[-1] - ys[0] + 1)
            if m[:, :2].sum() > 2 or m[:, -2:].sum() > 2 or m[:2].sum() > 2 or m[-2:].sum() > 2:
                out.append(f"{n}: figure touches the cell edge (cut by the grid)")
    med = float(np.median([h for h in hs if h] or [0]))
    return out + [f"cell {i}: height {h} vs median {med:.0f}" for i, h in enumerate(hs) if h and abs(h - med) > .25 * med]

def build(sheet, outdir, name, cols=4, rows=2, keyhex="ff00ff", tol=70, ref=None, scale=None, align=None, alignfx=0.5,
          spill=0, check=True):
    from ..gen.collect import out_name
    name = out_name(name)
    if check and keyhex.lower() == "ff00ff" and (g := grid_mismatch(sheet, cols, rows, tol)): raise ValueError(g)   # gutters are key-coloured only on a magenta sheet
    sh = Image.open(sheet).convert("RGB"); _check_grid(cols, rows, sh.width, sh.height); cw, ch = sh.width // cols, sh.height // rows; cells = []
    outdir = pathlib.Path(outdir)
    for q in (outdir, *outdir.parents):
        if q.is_symlink(): raise ValueError(f"refusing a symlinked outdir: {q}")
    outdir.mkdir(parents=True, exist_ok=True)
    for r in range(rows):
        for c in range(cols):
            fd, tmpname = tempfile.mkstemp(prefix="._c.", suffix=".png", dir=outdir); os.close(fd)
            t = pathlib.Path(tmpname)
            try:
                sh.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)).save(t); K.key(t, t, keyhex, tol, pad=0, trim=False, spill=spill, require=0)
                cells.append(_ground(Image.open(t).convert("RGBA")))
            finally:
                t.unlink(missing_ok=True)
    if ref:
        return _to_ref(cells, outdir, name, Image.open(ref).convert("RGBA"), scale,
                       Image.open(align).convert("RGBA") if align else None, alignfx)
    box, bs = None, []
    for im in cells:
        b = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(); bs.append(b)
        if b is not None: box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    if box is None: raise ValueError("sheet has no figures")
    files = []
    for i, im in enumerate(cells):
        f = pathlib.Path(outdir) / f"{name}_{i}.png"
        with atomic_replace(f) as tmp: im.crop(box).save(tmp, format="PNG")
        files.append(str(f))
    (pathlib.Path(outdir) / "_c.png").unlink(missing_ok=True)
    fr = [feet(Image.open(f)) for f, b in zip(files, bs) if b is not None]
    spread = max(b for a, b in fr) - min(a for a, b in fr)     # planted front paw to planted rear paw; stride = 2 x that
    return {"frames": files, "fx": 0.5, "fy": 1.0, "stride": 2 * spread, "w": box[2] - box[0]}

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3 or a[0].startswith("-"):
        sys.exit("usage: python -m filmkit.cut.cells sheet.png outdir name [--cols 4 --rows 2 ...]")
    try:
        kw = {k[2:]: v for k, v in zip(a[3::2], a[4::2])}
        print(json.dumps(build(a[0], a[1], a[2], int(kw.get("cols", 4)), int(kw.get("rows", 2)), kw.get("key", "ff00ff"),
                               float(kw.get("tol", 70)), ref=kw.get("ref"), scale=float(kw["scale"]) if "scale" in kw else None,
                               align=kw.get("align"), alignfx=float(kw.get("alignfx", 0.5)), spill=int(kw.get("spill", 0)), check=bool(int(kw.get("check", 1)))), indent=1))
    except (OSError, ValueError, TypeError, KeyError, IndexError) as e: sys.exit(f"cells: {e}")
