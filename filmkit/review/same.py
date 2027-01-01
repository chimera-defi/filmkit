"""Port parity: mean abs RGB diff of A and B frames at given times (stills allowed, then time is ignored).
Usage: python3 -m filmkit.review.same A.mp4 B.mp4 --times 1.0,2.5
[--map "20.4:20.0,30:29.6"] [--tol 2.0] [--w 640] [--out j.json]
Exit 1 when any diff > tol. Also holds probe() and frame(), reused by the other review tools."""
import sys, io, json, argparse, subprocess, math, warnings
import numpy as np
from PIL import Image
from .. import env
from ..safeio import atomic_replace

STILL = (".png", ".jpg", ".jpeg", ".bmp", ".webp")

def probe(video):
    """(width, height, duration seconds) of a video; prefers the video stream duration, falling back to the container."""
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=width,height,duration:format=duration", "-of", "json", video],
                                env=env.clean_env())
    j = json.loads(o)
    if not isinstance(j, dict): raise ValueError(f"invalid ffprobe JSON for {video}")
    streams = j.get("streams") or []
    if not isinstance(streams, list) or not streams or not isinstance(streams[0], dict):
        raise ValueError(f"no video stream in {video}")
    s = streams[0]
    fmt = j.get("format")
    fmt = fmt if isinstance(fmt, dict) else {}
    def _val(v, cast):
        try: return cast(str(v).strip().rstrip(","))
        except (TypeError, ValueError): return cast(0)
    def _dur(v):
        d = _val(v, float)
        return d if math.isfinite(d) and d > 0 else 0.0
    dur = _dur(s.get("duration")) or _dur(fmt.get("duration"))
    if not dur: raise ValueError(f"no readable duration for {video}")
    w, h = _val(s.get("width"), int), _val(s.get("height"), int)
    if w <= 0 or h <= 0: raise ValueError(f"no readable size for {video}")
    return w, h, dur

def _grab(video, t):
    return subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.4f}", "-i", video,
                                    "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], env=env.clean_env())

def _last_seek(video):
    """Seek time of the last frame of the video stream, ignoring audio that runs past the picture."""
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "packet=pts_time", "-of", "csv=p=0", video], env=env.clean_env())
    pts = []
    for tok in raw.decode(errors="replace").replace(",", " ").split():
        try: pts.append(float(tok))
        except ValueError: pass
    pts = [v for v in pts if math.isfinite(v)]
    if pts: return max(0.0, max(pts))
    dur = probe(video)[2]
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=avg_frame_rate", "-of", "csv=p=0", video], env=env.clean_env())
    try:
        n, d = raw.decode(errors="replace").strip().rstrip(",").split("/")
        fps = float(n) / float(d)
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    return max(0.0, dur - (1.5 / fps if math.isfinite(fps) and fps > 0 else 1.0))

def frame(video, t=0.0, w=None, crop=None):
    """RGB uint8 array of the frame at t (an image file is loaded as is), scaled to width w, cropped (x,y,w,h) first."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            if video.lower().endswith(STILL):
                with Image.open(video) as raw: im = raw.convert("RGB")
            else:
                png = _grab(video, t)
                if not png and t >= 0: png = _grab(video, _last_seek(video))
                with Image.open(io.BytesIO(png)) as raw: im = raw.convert("RGB")
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as e:
        raise ValueError(f"image too large: {e}") from e
    if crop: x, y, cw, ch = crop; im = im.crop((x, y, x + cw, y + ch))
    if w: im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)
    return np.asarray(im)

def compare(a, b, pairs, w=640, tol=2.0):
    rows = []
    for ta, tb in pairs:
        fa, fb = frame(a, ta, w), frame(b, tb, w)
        if fa.shape != fb.shape: fb = np.asarray(Image.fromarray(fb).resize((fa.shape[1], fa.shape[0])))
        d = float(np.abs(fa.astype(int) - fb.astype(int)).mean())
        rows.append({"tA": ta, "tB": tb, "diff": round(d, 3), "pass": d <= tol})
    return rows

def main(argv=None):
    p = argparse.ArgumentParser(prog="same", description=__doc__.split("\n")[0])
    p.add_argument("a"); p.add_argument("b"); p.add_argument("--times", default="")
    p.add_argument("--map", default=""); p.add_argument("--tol", type=float, default=2.0)
    p.add_argument("--w", type=int, default=640); p.add_argument("--out")
    o = p.parse_args(argv)
    try:
        pairs = [tuple(map(float, s.split(":"))) for s in o.map.split(",") if s]
        if any(len(x) != 2 for x in pairs): raise ValueError("--map needs comma-separated tA:tB pairs")
        pairs += [(float(t), float(t)) for t in o.times.split(",") if t]
        if o.w < 1: raise ValueError("--w must be positive")
        if not math.isfinite(o.tol): raise ValueError("--tol must be finite")
        if not all(math.isfinite(t) for p in pairs for t in p): raise ValueError("times must be finite")
    except ValueError as e:
        print(f"same: {e}", file=sys.stderr); return 2
    if not pairs: p.error("give --times or --map")
    try: rows = compare(o.a, o.b, pairs, o.w, o.tol)
    except (OSError, subprocess.CalledProcessError, ValueError) as e:
        print(f"same: {e}", file=sys.stderr); return 2
    for r in rows: print(f"tA {r['tA']:7.2f}  tB {r['tB']:7.2f}  diff {r['diff']:7.3f}  "
                                   f"{'PASS' if r['pass'] else 'FAIL'}")
    ok = all(r["pass"] for r in rows); print("OK" if ok else "FAIL", f"(tol {o.tol})")
    if o.out:
        try:
            with atomic_replace(o.out) as tmp: tmp.write_text(json.dumps({"tol": o.tol, "rows": rows, "pass": ok}, indent=1))
        except OSError as e: print(f"same: {e}", file=sys.stderr); return 2
    return 0 if ok else 1

if __name__ == "__main__": sys.exit(main())
