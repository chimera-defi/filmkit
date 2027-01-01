"""Cue sync: finds the audio onset nearest each timeline cue and reports the offset in frames (PASS if |off| <= 3).
Usage: python -m filmkit.review.cues MEDIA --timeline T.json [--window .3] [--fps 30] [--tol 3] [--swell a,b] [--require-all] [--json out.json]
The onset is the local peak of rising energy (>= floor) NEAREST the cue, not the strongest one in the window: cues 0.25 s apart
(a thud on each step) would otherwise steal each other's onset. Run it on the effects stem when the film has one (music masks hits).
--swell names cues whose sound fades in on purpose (no attack): they report "swell" and are not scored.
Fix: a rising slope cut off at the window edge is no longer counted as an onset.
--require-all scores every cue, including swells, and exits 1 if any onset is missing or out of tolerance."""
import sys, json, argparse, pathlib, subprocess
import math
import numpy as np
from .. import env
from ..safeio import atomic_replace

def onsets(media, hop=0.01, sr=16000):
    if not pathlib.Path(media).is_file():
        raise ValueError(f"media is not a regular file: {media}")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", media, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True, env=env.clean_env()).stdout
    x = np.frombuffer(raw, np.float32); n = int(sr * hop); m = len(x) // n
    if not m:
        return np.empty(0), hop
    e = np.log10((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-10)
    return np.maximum(np.diff(e, prepend=e[0]), 0), hop  # positive log-energy difference per hop

def check(media, cues, window=0.3, fps=30.0, tol=3, floor=0.5, swell=(), require_all=False):
    for name, value in (("window", window), ("fps", fps), ("tol", tol), ("floor", floor)):
        try: ok = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
        except OverflowError: ok = False
        if not ok: raise ValueError(f"{name} must be a finite number")
        if name == "fps" and value <= 0: raise ValueError("fps must be > 0")
        if name in ("window", "tol") and value < 0: raise ValueError(f"{name} must be >= 0")
    if not isinstance(cues, dict):
        raise ValueError("cues must be an object")
    for name, t in cues.items():
        try: ok = isinstance(t, (int, float)) and not isinstance(t, bool) and math.isfinite(t)
        except OverflowError: ok = False
        if not ok: raise ValueError(f"cue {name!r} time must be a finite number")
    o, hop = onsets(media)
    if require_all:
        window = max(window, tol / fps)
    # Detect peaks before windowing so a cropped rising slope cannot count as an attack.
    peaks = np.flatnonzero((o > 0) & (o >= floor) & (o >= np.r_[o[:1], o[:-1]]) & (o >= np.r_[o[1:], o[-1:]]))
    n = len(o)
    def idx_a(x):
        if not math.isfinite(x): return n if x > 0 else 0
        if x <= 0: return 0
        return n if x >= n else math.ceil(x - 1e-9)
    def idx_b(x):
        if not math.isfinite(x): return n if x > 0 else 0
        if x <= -1: return 0
        return n if x >= n else max(0, math.floor(x + 1e-9) + 1)
    out = []
    for name, t in sorted(cues.items(), key=lambda kv: kv[1]):
        if name in swell and not require_all:
            out.append(dict(cue=name, t=t, status="swell", strength=0.0))
            continue
        a = idx_a((t - window) / hop)
        b = idx_b((t + window) / hop)
        candidates = peaks[peaks.searchsorted(a):peaks.searchsorted(b)]
        if not len(candidates):
            out.append(dict(cue=name, t=t, status="no onset", strength=float(o[a:b].max(initial=0))))
            continue
        k = min(candidates, key=lambda i: abs(i * hop - t))
        off = (k * hop - t) * fps
        out.append(dict(cue=name, t=t, onset=round(k * hop, 3), frames=round(off, 1),
            strength=round(float(o[k]), 2),
            status="PASS" if abs(off) <= tol + 1e-9 else "FAIL"))
    return out

def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("media"); p.add_argument("--timeline", required=True)
    p.add_argument("--window", type=float, default=0.3); p.add_argument("--fps", type=float, default=30.0)
    p.add_argument("--tol", type=float, default=3); p.add_argument("--floor", type=float,
        default=0.5); p.add_argument("--json"); p.add_argument("--swell", default="")
    p.add_argument("--require-all", action="store_true", help="score every cue and exit 1 on any miss")
    a = p.parse_args(argv)
    try:
        with open(a.timeline, encoding="utf-8") as stream:
            timeline = json.load(stream)
        if not isinstance(timeline, dict) or not isinstance(timeline.get("cues"), dict):
            raise ValueError("timeline must be a JSON object with a cues object")
        r = check(a.media, timeline["cues"], a.window, a.fps, a.tol, a.floor,
                  tuple(x for x in a.swell.split(",") if x), a.require_all)
        for c in r:
            res = (f"onset {c['onset']:6.2f}s  off {c['frames']:+5.1f}f  str {c['strength']:.2f}  {c['status']}"
                   if "onset" in c else f"{c['status']} (max {c['strength']:.2f})")
            print(f"{c['cue']:18s} {c['t']:6.2f}s  {res}")
        if a.json:
            with atomic_replace(a.json) as tmp: tmp.write_text(json.dumps(r, indent=1))
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, subprocess.CalledProcessError) as e:
        print(f"cues: {e}", file=sys.stderr); return 2
    return int(a.require_all and any(c["status"] != "PASS" for c in r))

if __name__ == "__main__": sys.exit(main())
