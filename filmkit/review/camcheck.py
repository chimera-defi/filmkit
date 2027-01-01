"""Camera-move check: per shot, first frame | last frame with a grid.
A fixed background feature that sits on different grid cells means the camera moved.
Usage: python -m filmkit.review.camcheck in.mp4 timeline.json out.jpg
Needs ffmpeg and Pillow. Shots come from timeline["shots"] (id, start, end or dur)."""
import sys, json, subprocess, tempfile, os, math
from PIL import Image, ImageDraw
from .. import env
from ..safeio import atomic_replace

W, H, PAD = 640, 360, 10
EDGE = 0.06   # seconds in from each end, so a cut frame is not sampled

def _num(v):
    if not isinstance(v, (int, float)) or isinstance(v, bool): return False
    try: return math.isfinite(v)
    except OverflowError: return False

def _sample_times(tl, s):
    """First and last sample times, skipping incoming fades/dissolves and the film end_fade."""
    a = s["start"]; b = s.get("end", a + s.get("dur", 0))
    lo, hi = a + EDGE, b - EDGE
    tr = s.get("in")
    if isinstance(tr, dict) and tr.get("type") in ("fade", "dissolve") and _num(tr.get("dur")) and tr["dur"] > 0:
        lo = max(lo, a + tr["dur"] + EDGE)
    ef = tl.get("end_fade") if isinstance(tl, dict) else None
    if isinstance(ef, dict) and _num(ef.get("dur")) and ef["dur"] > 0:
        start = ef.get("start")
        if not _num(start):
            end = tl.get("duration")
            if not _num(end):
                ends = [x.get("end", x.get("start", 0) + x.get("dur", 0)) for x in tl.get("shots") or [] if isinstance(x, dict)]
                ends = [e for e in ends if _num(e)]
                end = max(ends) if ends else b
            start = end - ef["dur"]
        if start < b:
            hi = min(hi, start - EDGE)
    if lo > hi:
        mid = (a + b) / 2
        return mid, mid
    return lo, hi

def _frame(video, t, path):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,drawgrid=w=64:h=60:t=1:c=white@0.3"
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf", vf, path]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env.clean_env())
    if (r.returncode or not os.path.exists(path)) and t >= 0:  # past the last frame (low fps or rounded end): take the final frame
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-sseof", "-1", "-i", video,
                            "-update", "1", "-vf", vf, path], capture_output=True, text=True, env=env.clean_env())
    if r.returncode or not os.path.exists(path):
        raise subprocess.CalledProcessError(r.returncode, cmd, output=r.stdout, stderr=r.stderr)
    with Image.open(path) as im:
        return im.copy()

def camcheck(video, timeline, out):
    for name, path in (("video", video), ("timeline", timeline)):
        if not os.path.isfile(path):
            raise ValueError(f"{name} is not a regular file: {path}")
    with open(timeline) as f:
        tl = json.load(f)
        shots = tl["shots"]
    rows = []
    with tempfile.TemporaryDirectory() as d:
        for s in shots:
            a = s["start"]; b = s.get("end", a + s.get("dur", 0))
            pair = [_frame(video, t, os.path.join(d, f"{k}.jpg")) for k, t in enumerate(_sample_times(tl, s))]
            row = Image.new("RGB", (2 * W + PAD, H))
            row.paste(pair[0], (0, 0)); row.paste(pair[1], (W + PAD, 0))
            ImageDraw.Draw(row).text((6, 6), f"{s['id']} {a:.1f}-{b:.1f}s first | last", fill=(255, 255, 0))
            rows.append(row)
    half = (len(rows) + 1) // 2          # two columns of rows
    sheet = Image.new("RGB", (2 * (2 * W + PAD) + PAD, H * half))
    for i, r in enumerate(rows):
        sheet.paste(r, ((i // half) * (2 * W + 2 * PAD), (i % half) * H))
    with atomic_replace(out) as tmp: sheet.save(tmp, quality=86)

def main(argv=None):
    a = sys.argv[1:] if argv is None else list(argv)
    if len(a) != 3: sys.exit(__doc__)
    try: camcheck(*a); return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError, RecursionError, subprocess.CalledProcessError) as e:
        print(f"camcheck: {e}", file=sys.stderr); return 2

if __name__ == "__main__":
    sys.exit(main())
