"""Pop finder: per-frame diffs; flags a frame whose diff towers over the median of its +-20 neighbours
in the same shot (pose swap, one-frame jump).
Usage: python -m filmkit.review.pops VIDEO --timeline T.json [--box x,y,w,h] [--k 3] [--floor F]
       [--only a,b] [--near S] [--tiles N] [--json out.json]
box is in 1080p px (scaled to the video). Exit 0 always; --strict exits 1 when anything is flagged or a cut fails.
--near S: a flag within S seconds of a timeline cue (a stamp hit, a landing: meant to jump) is listed as an event, not
a flag. Read the event list; a real pop can sit on a cue. Cuts: every hard cut must itself tower over its neighbours and
a dissolve or fade must not ("cuts" in the result). Takes that move on threes under a moving camera only double the
difference: scan them with --k 1.7 --floor 3 and run an older cut as a control (docs: filmkit/review/README.md)."""
import sys, json, subprocess, argparse, math
from bisect import bisect_left, bisect_right
import numpy as np
from .. import env
from ..safeio import atomic_replace

def probe(video):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=width,height,r_frame_rate", "-of", "csv=p=0", video],
                                env=env.clean_env()).decode(errors="replace").strip().rstrip(",")
    parts = [x.strip() for x in o.split(",")]
    try:
        if len(parts) != 3: raise ValueError
        w, h = int(parts[0]), int(parts[1])
        n, d = parts[2].split("/", 1)
        fps = float(n) / float(d)
        if w <= 0 or h <= 0 or not math.isfinite(fps) or fps <= 0: raise ValueError
        return w, h, fps
    except (ValueError, ZeroDivisionError, OverflowError):
        raise ValueError(f"no readable video frame info for {video}: {o[:120]!r}") from None

def read_gray(video, width=480, rgb=False):
    """All frames as uint8 (N,h,w) gray or (N,h,w,3) rgb at reduced width."""
    W, H, _ = probe(video)
    w, h = width, int(round(width * H / W / 2)) * 2
    fmt, c = ("rgb24", 3) if rgb else ("gray", 1)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={w}:{h}", "-f", "rawvideo",
        "-pix_fmt", fmt, "-"],
                         capture_output=True, check=True, env=env.clean_env()).stdout
    a = np.frombuffer(raw, np.uint8)
    return a.reshape(-1, h, w, 3) if rgb else a.reshape(-1, h, w)

def _box(box, W=1920, H=1080):
    if (not isinstance(box, (list, tuple)) or len(box) != 4
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in box)):
        raise ValueError(f"--box needs four finite numbers: x,y,w,h, got {box!r}")
    x, y, w, h = box
    if w <= 0 or h <= 0:
        raise ValueError(f"--box {list(box)} needs positive width and height")
    if x < 0 or y < 0 or x + w > W or y + h > H:
        raise ValueError(f"--box {list(box)} is outside the {W}x{H} frame")
    return x, y, w, h

def _crop(g, box):
    sx, sy = g.shape[2] / 1920, g.shape[1] / 1080
    x, y, w, h = _box(box)
    return g[:, int(y * sy):int((y + h) * sy), int(x * sx):int((x + w) * sx)]

def diffs(g, box=None, tiles=0, chunk=64):
    """d[i] = mean abs diff between frame i and i+1. Worked in chunks of frames: a whole film as float32 is
    several GB of temporaries, and each frame's value does not depend on the chunk."""
    if box:
        g = _crop(g, box)
    out = [np.zeros(0, np.float32)]
    for i in range(0, len(g) - 1, chunk):
        d = np.abs(np.diff(g[i:i + chunk + 1].astype(np.float32), axis=0))
        if tiles > 1:  # max over a tiles x tiles grid: one small tile changing for one frame is not averaged away
            _, h, w = d.shape
            if tiles > min(h, w): raise ValueError(f"tiles {tiles} is too large for a {w}x{h} frame")
            # Split the full frame into near-equal tiles, including partial edge rows and columns.
            y = np.arange(tiles + 1) * h // tiles
            x = np.arange(tiles + 1) * w // tiles
            sums = np.add.reduceat(d, y[:-1], axis=1)
            sums = np.add.reduceat(sums, x[:-1], axis=2)
            areas = np.outer(np.diff(y), np.diff(x)).astype(np.float32)
            d = (sums / areas).max(axis=(1, 2))
        else:
            d = d.mean(axis=(1, 2))
        out.append(d)
    return np.concatenate(out)

def _num(v):
    if not isinstance(v, (int, float)) or isinstance(v, bool): return False
    try: return math.isfinite(v)
    except OverflowError: return False

def _timeline(tl):
    if not isinstance(tl, dict) or not isinstance(tl.get("shots"), list):
        raise ValueError("timeline must be a JSON object with a shots list")
    for i, s in enumerate(tl["shots"]):
        if not isinstance(s, dict):
            raise ValueError(f"shots[{i}] must be an object")
        for k in ("start", "end"):
            if not _num(s.get(k)) or s[k] < 0:
                raise ValueError(f"shots[{i}].{k} must be a non-negative finite number")
        tr = s.get("in")
        if tr is not None and not isinstance(tr, dict):
            raise ValueError(f"shots[{i}].in must be an object or null")
    cues = tl.get("cues")
    if cues is not None:
        if not isinstance(cues, dict):
            raise ValueError("cues must be an object")
        for n, c in cues.items():
            if not _num(c):
                raise ValueError(f"cue {n!r} time must be a finite number")
    return tl["shots"], cues or {}

def analyse(video, timeline, box=None, k=3.0, floor=1.0, width=480, only=None, near=0.0, tiles=0):
    for name, val in (("k", k), ("floor", floor), ("near", near)):
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            raise ValueError(f"--{name} must be a finite number, got {val!r}")
    if k <= 0: raise ValueError(f"--k must be positive, got {k!r}")
    if floor < 0: raise ValueError(f"--floor must not be negative, got {floor!r}")
    if near < 0: raise ValueError(f"--near must not be negative, got {near!r}")
    if isinstance(tiles, bool) or not isinstance(tiles, int) or tiles < 0:
        raise ValueError(f"--tiles must be zero or positive, got {tiles!r}")
    _, _, fps = probe(video)
    g = read_gray(video, width)
    if box:
        g = _crop(g, box)
    d = diffs(g, None, tiles)
    with open(timeline) as _f: tl = json.load(_f)
    shots, cues = _timeline(tl)
    cuts = [int(round(s["start"] * fps)) for s in shots[1:]]  # d[c-1] is the step into frame c
    cutset = {c - 1 for c in cuts}
    flags, med = [], {}
    for s in shots:
        if only and s["id"] not in only: continue
        a, b = int(round(s["start"] * fps)), int(round(s["end"] * fps))
        idx = [i for i in range(a, min(b, len(d) + 1) - 1) if i not in cutset and i >= a]
        if not idx: continue
        med[s["id"]] = float(np.median(d[idx]))
        for i in idx:  # local baseline: +-20 frames, same shot (idx is sorted: slice the window, not the whole shot)
            nb = [j for j in idx[bisect_left(idx, i - 20):bisect_right(idx, i + 20)] if abs(j - i) > 1]
            m = float(np.median(d[nb])) if nb else med[s["id"]]
            if d[i] > max(k * m, floor):
                flags.append(dict(t=round((i + 1) / fps, 3), frame=i + 1, value=round(float(d[i]), 2), shot=s["id"],
                                  ratio=round(float(d[i]) / max(m, 1e-6), 1)))
    ev = lambda f: min(((abs(f["t"] - c), n) for n, c in cues.items()), default=(9e9, None))
    events = [dict(f, cue=ev(f)[1]) for f in flags if near and ev(f)[0] <= near]
    flags = [f for f in flags if not (near and ev(f)[0] <= near)]
    cutres = []
    for s, c in zip(shots[1:], cuts):  # a hard cut must spike over its own neighbourhood; a dissolve or fade must not
        nb = [j for j in range(max(c - 21, 0), min(c + 20, len(d))) if j not in cutset]
        m = float(np.median(d[nb])) if nb else 0.0
        hard = (s.get("in") or {}).get("type", "cut") == "cut"
        v = float(d[c - 1])
        cutres.append(dict(shot=s["id"], t=s["start"], value=round(v, 2), type="cut" if hard else s["in"]["type"],
                           ratio=round(v / max(m, 1e-6), 1), ok=bool(v > max(k * m, floor)) == hard))
    around = {shots[j + 1]["id"]: [round(float(x), 2) for x in d[max(c - 4, 0):c + 3]] for j, c in enumerate(cuts)}
    step = max(int(round(fps * 0.2)), 1)
    slow = np.abs(g[step::step].astype(np.float32) - g[:-step:step]).mean(axis=(1, 2))  # frame i vs i+step, every step-th i
    return dict(fps=fps, flags=flags, events=events, cuts=cutres, median=med, around_cuts=around,
                slow5fps=[round(float(x), 2) for x in slow])

def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("video"); p.add_argument("--timeline", required=True)
    p.add_argument("--box"); p.add_argument("--k", type=float, default=3.0); p.add_argument("--floor", type=float,
        default=1.0)
    p.add_argument("--only"); p.add_argument("--json"); p.add_argument("--strict", action="store_true")
    p.add_argument("--near", type=float, default=0.0); p.add_argument("--tiles", type=int, default=0)
    a = p.parse_args(argv)
    try:
        box = [float(v) for v in a.box.split(",")] if a.box else None
        if box is not None and (len(box) != 4 or not all(np.isfinite(box))):
            raise ValueError("--box needs four finite numbers: x,y,w,h")
        if a.tiles < 0: raise ValueError("--tiles must be zero or positive")
        r = analyse(a.video, a.timeline, box, a.k, a.floor, only=a.only.split(",") if a.only else None,
                    near=a.near, tiles=a.tiles)
        print(f"fps {r['fps']:.2f}  flags {len(r['flags'])}  (k={a.k}, floor={a.floor}, box={box})")
        print("   t(s)  frame  value  ratio  shot")
        for f in r["flags"]: print(f"{f['t']:7.2f} {f['frame']:6d} {f['value']:6.2f} {f['ratio']:6.1f}  {f['shot']}")
        if r["events"]:
            print("events (near a cue, not counted): " + " ".join(f"{f['t']:.2f}:{f['cue']}" for f in r["events"]))
        bad = [c for c in r["cuts"] if not c["ok"]]
        print(f"cuts: {len(r['cuts']) - len(bad)} of {len(r['cuts'])} as planned"
              + "".join(f"\n  FAIL {c['shot']} {c['t']:.2f}s {c['type']} {c['value']} x{c['ratio']}" for c in bad))
        print("diffs around cuts (3 before .. 3 after):")
        for s, v in r["around_cuts"].items():
            print(f"  {s:10s}", v)
        sl = r["slow5fps"]
        if sl:
            print(f"5 fps pass: max {max(sl):.1f} at t={sl.index(max(sl)) * 0.2:.1f}s, median {float(np.median(sl)):.1f}")
        else:
            print("5 fps pass: too short for a 0.2 s sample")
        if a.json:
            with atomic_replace(a.json) as tmp: tmp.write_text(json.dumps(r, indent=1))
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, subprocess.CalledProcessError) as e:
        print(f"pops: {e}", file=sys.stderr); return 2
    return 1 if a.strict and (r["flags"] or bad) else 0

if __name__ == "__main__": sys.exit(main())
