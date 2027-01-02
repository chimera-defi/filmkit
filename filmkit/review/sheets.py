"""Contact sheets for the Catchy Pass (`filmkit sheet`) and recut comparison (`filmkit ratchet`)."""
import argparse, io, math, pathlib, subprocess, sys
from PIL import Image, ImageDraw
from .. import env
from ..safeio import atomic_replace

DEFAULT_RATCHET = "0,0.5,1,1.5,2,2.5,3"
MAX_SHEET_PX = 16384

def _check_px(**kw):
    for name, value in kw.items():
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0 or value > MAX_SHEET_PX:
            raise ValueError(f"--{name} must be a positive integer up to {MAX_SHEET_PX}")

def _probe_duration(video):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(video)],
        capture_output=True, text=True, env=env.clean_env(),
    )
    try:
        if r.returncode != 0: raise ValueError
        dur = float((r.stdout or "").strip())
        if not math.isfinite(dur) or dur <= 0: raise ValueError
        return dur
    except ValueError:
        raise RuntimeError(f"ffprobe failed reading duration of {video}: {(r.stderr or '').strip()}") from None

def _probe_dims(video):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:stream_side_data=rotation:stream_tags=rotate", "-of", "default=nw=1", str(video)],
        capture_output=True, text=True, env=env.clean_env(),
    )
    try:
        if r.returncode != 0: raise ValueError
        vals = dict(line.split("=", 1) for line in (r.stdout or "").splitlines() if "=" in line)
        w, h = int(vals["width"]), int(vals["height"])
        rot = float(vals.get("rotation", vals.get("TAG:rotate", 0)))
        if not math.isfinite(rot): raise ValueError
        if abs(round(rot)) % 180 == 90:
            w, h = h, w
        if w <= 0 or h <= 0: raise ValueError
        return w, h
    except (ValueError, TypeError, KeyError, AttributeError):
        raise RuntimeError(f"ffprobe failed reading dimensions of {video}: {(r.stderr or '').strip()}") from None

def make_sheet(video, out_dir=None, width=390):
    """Cut phone-width Catchy Pass sheets (`first3.png` and `all.png`) from `video`."""
    _check_px(w=width)
    if 8 * width > MAX_SHEET_PX:
        raise ValueError(f"--w {width} makes a {8 * width}px-wide all.png (max {MAX_SHEET_PX}px; use --w <= {MAX_SHEET_PX // 8})")
    vp = pathlib.Path(video)
    if not vp.is_file():
        raise FileNotFoundError(f"video not found: {vp}")
    out = pathlib.Path(out_dir) if out_dir else vp.parent
    if out.is_symlink(): raise ValueError(f"refusing a symlinked out dir: {out}")
    out.mkdir(parents=True, exist_ok=True)
    first3, all_png = out / "first3.png", out / "all.png"
    dur = _probe_duration(vp)
    step = 2.999 if dur > 80.0 else 1.999
    rows = max(5, math.ceil((dur / step + 1) / 8))
    vw, vh = _probe_dims(vp)
    tile_h = max(2, ((width * vh + vw) // (2 * vw)) * 2)
    if rows * tile_h > MAX_SHEET_PX:
        raise ValueError(f"all.png would be {rows * tile_h}px tall (max {MAX_SHEET_PX}px)")
    tile = f"8x{rows}"
    cmds = [
        (["ffmpeg", "-y", "-v", "error", "-t", "3.05", "-i", str(vp),
          "-vf", f"select='isnan(prev_selected_t)+gte(t\\,floor(prev_selected_t*2+1)/2)',scale={width}:-2,tile=7x1",
          "-frames:v", "1"], first3),
        (["ffmpeg", "-y", "-v", "error", "-i", str(vp),
          "-vf", f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{step})',scale={width}:-2,tile={tile}",
          "-frames:v", "1"], all_png),
    ]
    for cmd, target in cmds:
        with atomic_replace(target) as tmp:
            r = subprocess.run([*cmd, str(tmp)], capture_output=True, text=True, env=env.clean_env())
            if r.returncode != 0 or not tmp.is_file() or tmp.stat().st_size == 0:
                raise RuntimeError(f"ffmpeg failed for {target.name}: {(r.stderr.strip().splitlines() or ['ffmpeg error'])[0]}")
    return first3, all_png

def _grab_frame(video, t, width):
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(video),
         "-frames:v", "1", "-vf", f"scale={width}:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
        capture_output=True, env=env.clean_env(),
    )
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f"ffmpeg failed extracting {video} at {t}s: {(r.stderr.decode(errors='replace').strip().splitlines() or ['ffmpeg error'])[0]}")
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")

def _times(spec):
    if spec is None: spec = DEFAULT_RATCHET
    return [float(x) for x in spec.split(",")] if spec else []

def make_ratchet(old_f, new_f, out, old_times=None, new_times=None, width=320):
    """Side-by-side OLD vs NEW frame sheet for recut review."""
    _check_px(w=width)
    if 2 * width + 6 > MAX_SHEET_PX:
        raise ValueError(f"--w {width} makes a {2 * width + 6}px-wide sheet (max {MAX_SHEET_PX}px; use --w <= {(MAX_SHEET_PX - 6) // 2})")
    to, tn = _times(old_times), _times(new_times)
    if len(to) != len(tn) or not to:
        raise ValueError("same non-zero number of --old and --new times required")
    rows = [(_grab_frame(old_f, x, width), _grab_frame(new_f, y, width), x, y) for x, y in zip(to, tn)]
    h = max(max(o.height, n.height) for o, n, _, _ in rows)
    sheet_h = len(rows) * (h + 4)
    if sheet_h > MAX_SHEET_PX:
        raise ValueError(f"{len(rows)} rows at --w {width} make a {sheet_h}px-tall sheet (max {MAX_SHEET_PX}px)")
    sheet = Image.new("RGB", (2 * width + 6, sheet_h), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, (o, n, x, y) in enumerate(rows):
        y0 = i * (h + 4)
        sheet.paste(o, (0, y0)); sheet.paste(n, (width + 6, y0))
        d.text((4, y0 + 3), f"OLD {x:g}s", fill=(255, 255, 0))
        d.text((width + 10, y0 + 3), f"NEW {y:g}s", fill=(0, 255, 255))
    out_p = pathlib.Path(out); out_p.parent.mkdir(parents=True, exist_ok=True)
    with atomic_replace(out_p) as tmp: sheet.save(tmp)
    return out_p, sheet.size

def main_sheet(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit sheet", description="Cut phone-width Catchy Pass sheets (first3.png, all.png).")
    ap.add_argument("video"); ap.add_argument("--out", default=None, help="output directory (default: beside video)")
    ap.add_argument("--w", type=int, default=390, help="tile width in px (default: 390)")
    a = ap.parse_args(argv)
    try: f3, fa = make_sheet(a.video, a.out, a.w)
    except (OSError, RuntimeError, ValueError) as e:
        print(f"sheet: {e}", file=sys.stderr); return 2
    print(f"wrote {f3} and {fa}")
    return 0

def main_ratchet(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit ratchet", description="Side-by-side OLD vs NEW frame sheet for recuts.")
    ap.add_argument("old"); ap.add_argument("new"); ap.add_argument("out")
    ap.add_argument("--old", dest="old_times", default=DEFAULT_RATCHET, help="comma-separated seconds for OLD")
    ap.add_argument("--new", dest="new_times", default=DEFAULT_RATCHET, help="comma-separated seconds for NEW")
    ap.add_argument("--w", type=int, default=320, help="per-frame width in px (default: 320)")
    a = ap.parse_args(argv)
    try: out_p, sz = make_ratchet(a.old, a.new, a.out, a.old_times, a.new_times, a.w)
    except (OSError, RuntimeError, ValueError) as e:
        print(f"ratchet: {e}", file=sys.stderr); return 2
    print("wrote", out_p, sz)
    return 0

def make_frames(video, times, out=None, width=390, cols=4):
    """Contact sheet of the frames at `times` seconds, each labelled with its time."""
    vp = pathlib.Path(video)
    if not vp.is_file(): raise FileNotFoundError(f"video not found: {vp}")
    if not times: raise ValueError("at least one time required")
    _check_px(w=width, cols=cols)
    pad, gap = 4, 2
    if cols * (width + gap) - gap > MAX_SHEET_PX:
        raise ValueError(f"{cols} columns at --w {width} make a {cols * (width + gap) - gap}px-wide sheet (max {MAX_SHEET_PX}px)")
    imgs = [_grab_frame(vp, float(t), width) for t in times]
    h = max(im.height for im in imgs)
    rows = math.ceil(len(imgs) / cols)
    sheet_h = rows * (h + gap) - gap
    if sheet_h > MAX_SHEET_PX:
        raise ValueError(f"{rows} rows at --w {width} make a {sheet_h}px-tall sheet (max {MAX_SHEET_PX}px)")
    sheet = Image.new("RGB", (cols * (width + gap) - gap, sheet_h), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, (im, t) in enumerate(zip(imgs, times)):
        x, y = (i % cols) * (width + gap), (i // cols) * (h + gap)
        sheet.paste(im, (x, y))
        label = f"{float(t):g}s"
        d.rectangle((x, y, x + 7 * len(label) + pad, y + 13), fill=(0, 0, 0))
        d.text((x + pad, y + 2), label, fill=(255, 255, 0))
    out_p = pathlib.Path(out) if out else vp.with_name(vp.stem + "_frames.jpg")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with atomic_replace(out_p) as tmp: sheet.save(tmp)
    return out_p, sheet.size

def main_frames(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit frames", description="Contact sheet of frames at given seconds, each labelled with its time.")
    ap.add_argument("video"); ap.add_argument("times", nargs="+", type=float, help="seconds")
    ap.add_argument("--w", type=int, default=390, help="tile width in px (default: 390)")
    ap.add_argument("--cols", type=int, default=4, help="columns in the sheet (default: 4)")
    ap.add_argument("-o", "--out", default=None, help="output image (default: beside video)")
    a = ap.parse_args(argv)
    try: out_p, sz = make_frames(a.video, a.times, a.out, a.w, a.cols)
    except (OSError, RuntimeError, ValueError) as e:
        print(f"frames: {e}", file=sys.stderr); return 2
    print("wrote", out_p, sz)
    return 0
