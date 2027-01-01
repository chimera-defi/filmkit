"""Shot-to-shot continuity: luma, saturation, Lab a*/b*, black/white points per shot; flags jumps between shots.
Usage: python -m filmkit.review.continuity VIDEO --timeline T.json [--allow id1,id2]
       [--crops crops.json --sheet out.jpg]
       python -m filmkit.review.continuity VIDEO --every SEC     (no timeline: stats per SEC-second slice, no flags)
crops.json = {"boy": [[t, x, y, w, h], ...]} in 1080p px; --sheet writes one row per name for cross-shot
comparison and prints, per name, the colour distance (delta E, CIE76, of the crop means) of each crop from the first:
FLAG over --de (default 15). Keep a box inside one flat colour (a cap, a scarf); a box that takes in skin or
background measures those."""
import sys, json, argparse, subprocess, math
import numpy as np
from .pops import probe
from . import same
from .. import env
from ..safeio import atomic_replace

# Abs shot-to-shot deltas; calibrated on a shipped 44 s hand-built film (0/11 same-lighting cuts flagged; a planned day->dusk
# change flags until --allow), a one-shot film (real color/black/luma jumps still caught; a borderline black -0.104 cleared),
# and one reference film.
LIM = dict(luma=0.14, sat=0.20, a=10.0, b=24.0, black=0.15, white=0.15)
LIGHT_ORDER = {"day": 3, "dawn": 2, "dusk": 2, "night": 1}

def planned_light(stats, i, a, b, lim=LIM):
    """True when a planned light change explains the jump between shots i-1 and i: luma must not move
    against the plan (darker for dusk/night, brighter for dawn/day) and no channel may jump 2x."""
    if a == b: return False
    d = {k: stats[i][k] - stats[i - 1][k] for k in lim}
    if a in LIGHT_ORDER and b in LIGHT_ORDER and LIGHT_ORDER[a] != LIGHT_ORDER[b]:
        return not (abs(d["luma"]) > lim["luma"] and (d["luma"] < 0) != (LIGHT_ORDER[b] < LIGHT_ORDER[a]))
    return not any(abs(d[k]) > 2 * lim[k] for k in lim)

def lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = (c @ m.T) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return 116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])

def stats(fr):  # fr: (n,h,w,3) uint8
    x = fr.reshape(-1, 3).astype(np.float32)
    mx, mn = x.max(1), x.min(1)
    y = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32)) / 255
    _, a, b = lab(x[::7])
    return dict(luma=float(y.mean()), sat=float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0).mean()),
                a=float(np.median(a)), b=float(np.median(b)), black=float(np.percentile(y,
                    5)), white=float(np.percentile(y, 95)))

def sample(video, t, w=320):
    W, H, _ = probe(video); h = int(round(w * H / W / 2)) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf",
        f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True, env=env.clean_env()).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3) if raw else None

def _grab_frames(video, times, w, h, fps=None):
    """RGB frames at `times`, matching `-ss` first-frame-at-or-after selection, in one ffmpeg decode pass."""
    if fps is None: _, _, fps = probe(video)
    req = [float(f"{t:.3f}") for t in times]
    idx = [max(0, math.ceil(t * fps - 1e-9)) for t in req]
    want, size = sorted(set(i for i in idx if i is not None)), w * h * 3
    if not want: return [None] * len(idx)
    sel = "+".join(f"eq(n\\,{i})" for i in want)
    cmd = ["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"select='{sel}',scale={w}:{h}",
           "-vsync", "0", "-frames:v", str(len(want)), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True, env=env.clean_env()).stdout
    got = {i: np.frombuffer(raw[k * size:k * size + size], np.uint8).reshape(h, w, 3)
           for k, i in enumerate(want[:len(raw) // size])}
    return [got.get(i) if i is not None else None for i in idx]

def frames_at(video, times, w=320):
    """Frames at all `times`, matching `sample(video, t, w)` exactly, in one ffmpeg decode pass instead of two
    ffmpeg/ffprobe subprocesses per time (`-ss` picks the first frame with pts >= the requested time)."""
    W, H, fps = probe(video); h = int(round(w * H / W / 2)) * 2
    return _grab_frames(video, times, w, h, fps)

def _seg_times(a, b, n=6, margin=0.25, lo_margin=None, hi_margin=None):
    le, he = lo_margin or 0.0, hi_margin or 0.0
    ml, mh = max(margin, le), max(margin, he)
    if a + ml < b - mh - 1e-6:
        lo, hi = a + ml, b - mh
    elif (le > margin or he > margin) and a + le < b - he - 1e-6:
        lo, hi = a + le, b - he
        if hi >= b: hi = b - min(0.05, (b - lo) / 2)
    else:
        lo, hi = a + min(margin, (b - a) / 4), b - min(margin, (b - a) / 4)
    return list(np.linspace(lo, hi, n))

def seg_stats_many(video, specs, w=320):
    """`seg_stats` for several shots sharing one ffmpeg decode pass. Each spec is the positional args after `video`."""
    if seg_stats is not _seg_stats_orig: return [seg_stats(video, *sp) for sp in specs]   # a test or caller replaced seg_stats
    times = [_seg_times(*sp) for sp in specs]
    frames = frames_at(video, [t for ts in times for t in ts], w) if times else []
    out, k = [], 0
    for ts in times:
        fr = [f for f in frames[k:k + len(ts)] if f is not None]; k += len(ts)
        out.append(stats(np.stack(fr)))
    return out

def seg_stats(video, a, b, n=6, margin=0.25, lo_margin=None, hi_margin=None):
    return seg_stats_many(video, [(a, b, n, margin, lo_margin, hi_margin)])[0]
_seg_stats_orig = seg_stats

def shot_margins(tl, shot):
    """Extra (lo_margin, hi_margin) to skip incoming fade/dissolve and outgoing end_fade (+0.05 s seek pad)."""
    tr = shot.get("in") or {}
    dur = tr.get("dur", 0.0) if tr.get("type") in ("fade", "dissolve") else 0.0
    lo = dur + 0.05 if isinstance(dur, (int, float)) and dur > 0 else 0.0
    hi = 0.0
    ef = (tl or {}).get("end_fade") or {}
    if ef and isinstance(ef.get("dur"), (int, float)) and ef["dur"] > 0:
        ef_start = ef.get("start")
        if ef_start is None:
            end = tl.get("duration") if isinstance(tl, dict) else None
            if not isinstance(end, (int, float)) or isinstance(end, bool):
                shots = (tl or {}).get("shots") if isinstance(tl, dict) else None
                ends = [s.get("end") for s in shots if isinstance(s, dict)] if isinstance(shots, list) else []
                ends = [e for e in ends if isinstance(e, (int, float)) and not isinstance(e, bool)]
                end = max(ends) if ends else shot["end"]
            ef_start = end - ef["dur"]
        if ef_start < shot["end"]:
            hi = max(0.0, shot["end"] - ef_start) + 0.05
    return lo, hi

def _crops(crops, W=1920, H=1080):
    if not isinstance(crops, dict):
        raise ValueError(f"crops must be an object of name -> [[t,x,y,w,h], ...], got {crops!r}")
    out = []
    for name, lst in crops.items():
        if not isinstance(name, str) or not name:
            raise ValueError(f"bad crop name {name!r}")
        if not isinstance(lst, list) or not lst:
            raise ValueError(f"crops for {name!r} must be a non-empty list")
        rows = []
        for c in lst:
            if (not isinstance(c, (list, tuple)) or len(c) != 5
                    or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in c)):
                raise ValueError(f"crop for {name!r} needs five finite numbers t,x,y,w,h, got {c!r}")
            t, x, y, w, h = c
            x, y, w, h = int(x), int(y), int(w), int(h)
            if w <= 0 or h <= 0:
                raise ValueError(f"crop for {name!r} needs positive width and height, got {list(c)}")
            if x < 0 or y < 0 or x + w > W or y + h > H:
                raise ValueError(f"crop for {name!r} is outside the {W}x{H} frame: {list(c)}")
            rows.append((float(t), x, y, w, h))
        out.append((name, rows))
    if not out:
        raise ValueError("crops must not be empty")
    return out

def sheet(video, crops, out, hgt=240, de=15.0):
    from PIL import Image, ImageDraw
    if isinstance(de, bool) or not isinstance(de, (int, float)) or not math.isfinite(de):
        raise ValueError(f"de must be a finite number, got {de!r}")
    crops = _crops(crops)
    reqs = [(name, t, x, y, w, h) for name, lst in crops for t, x, y, w, h in lst]
    frames = iter(_grab_frames(str(video), [r[1] for r in reqs], 1920, 1080))
    rows, res = [], {}
    for name, lst in crops:
        tiles, labs = [], []
        for t, x, y, w, h in lst:
            fr = next(frames)
            if fr is None: raise OSError(f"ffmpeg gave no frame at {t:.3f}s of {video}")
            im = Image.fromarray(fr, "RGB").crop((x, y, x + w, y + h))
            labs.append([float(v.mean()) for v in lab(np.asarray(im, np.float32).reshape(-1, 3))])
            im = im.resize((max(int(w * hgt / h), 1), hgt)); ImageDraw.Draw(im).text((4, 4), f"{name} {t:.1f}s",
                fill=(255, 255, 0))
            tiles.append(im)
        row = Image.new("RGB", (sum(i.width for i in tiles), hgt)); x0 = 0
        for i in tiles: row.paste(i, (x0, 0)); x0 += i.width
        rows.append(row)
        d = [round(float(np.linalg.norm(np.subtract(v, labs[0]))), 1) for v in labs]
        res[name] = dict(dE=d, flag=max(d) > de)
        print(f"{name:14s} dE from the first crop: " + " ".join(f"{v:.1f}" for v in d)
              + ("  FLAG" if max(d) > de else ""))
    img = Image.new("RGB", (max(r.width for r in rows), hgt * len(rows)))
    for j, r in enumerate(rows): img.paste(r, (0, j * hgt))
    with atomic_replace(out) as tmp: img.save(tmp, quality=90)
    return res

def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("video"); p.add_argument("--timeline"); p.add_argument("--every",
        type=float)
    p.add_argument("--allow",
        default=""); p.add_argument("--crops"); p.add_argument("--sheet"); p.add_argument("--json")
    p.add_argument("--de", type=float, default=15.0)
    a = p.parse_args(argv); allow = set(a.allow.split(","))
    try:
        tl = None
        if a.timeline:
            with open(a.timeline, encoding="utf-8") as fh: tl = json.load(fh)
            if not isinstance(tl, dict) or not isinstance(tl.get("shots"), list): raise ValueError("timeline needs a shots list")
            segs = [(s, s["id"], s["start"], s["end"]) for s in tl["shots"]]
        elif a.every is not None:
            if not (math.isfinite(a.every) and a.every > 0): raise ValueError("--every must be a positive finite number")
            dur = same.probe(a.video)[2]
            segs = [(None, f"{t:.0f}s", t, min(t + a.every, dur)) for t in np.arange(0, dur - 0.5, a.every)]
        else: p.error("need --timeline or --every")
        if tl is None:
            st = [(i, seg_stats(a.video, s, e)) for _, i, s, e in segs]
        else:
            specs = [(s, e, *((6, 0.25, *shot_margins(tl, sh)) if sh is not None else ())) for sh, i, s, e in segs]
            st = [(i, v) for (_, i, _, _), v in zip(segs, seg_stats_many(a.video, specs))]
        print(f"{'shot':10s} luma   sat   a*    b*   black white  | delta vs previous")
        res = []
        for j, (i, s) in enumerate(st):
            line, fl = "", []
            if j:
                d = {k: s[k] - st[j - 1][1][k] for k in s}
                fl = [k for k in LIM if abs(d[k]) > LIM[k]] if a.timeline and i not in allow else []
                line = " ".join(f"{k}{d[k]:+.2f}" for k in LIM) + ("  FLAG " + ",".join(fl) if fl else "")
            res.append(dict(shot=i, **s, flags=fl))
            print(f"{i:10s} {s['luma']:.2f} {s['sat']:.2f} {s['a']:5.1f} {s['b']:5.1f} "
                  f"{s['black']:.2f} {s['white']:.2f}  | {line}")
        if a.json:
            with atomic_replace(a.json) as tmp: tmp.write_text(json.dumps(res, indent=1))
        if a.crops and a.sheet:
            with open(a.crops, encoding="utf-8") as fh: crops = json.load(fh)
            sheet(a.video, crops, a.sheet, de=a.de); print("sheet", a.sheet)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, subprocess.CalledProcessError) as e:
        print(f"continuity: {e}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__": sys.exit(main())
