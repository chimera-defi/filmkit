"""Cue sync: finds the audio onset nearest each timeline cue and reports the offset in frames (PASS if |off| <= 3).
Usage: python -m filmkit.review.cues MEDIA --timeline T.json [--window .3] [--fps 30] [--tol 3] [--json out.json]"""
import sys, json, argparse, subprocess
import numpy as np

def onsets(media, hop=0.01, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", media, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); n = int(sr * hop); m = len(x) // n
    e = np.log10((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-10)
    return np.maximum(np.diff(e, prepend=e[0]), 0), hop  # positive log-energy difference per hop

def check(media, cues, window=0.3, fps=30.0, tol=3, floor=0.5):
    o, hop = onsets(media); out = []
    for name, t in sorted(cues.items(), key=lambda kv: kv[1]):
        a, b = max(int((t - window) / hop), 0), min(int((t + window) / hop) + 1, len(o))
        seg = o[a:b]
        if len(seg) == 0 or seg.max() < floor: out.append(dict(cue=name, t=t, status="no onset",
            strength=float(seg.max() if len(seg) else 0))); continue
        k = a + int(seg.argmax()); off = (k * hop - t) * fps
        out.append(dict(cue=name, t=t, onset=round(k * hop, 3), frames=round(off, 1),
            strength=round(float(seg.max()), 2),
                        status="PASS" if abs(off) <= tol else "FAIL"))
    return out

def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("media"); p.add_argument("--timeline", required=True)
    p.add_argument("--window", type=float, default=0.3); p.add_argument("--fps", type=float, default=30.0)
    p.add_argument("--tol", type=float, default=3); p.add_argument("--floor", type=float,
        default=0.5); p.add_argument("--json")
    a = p.parse_args(argv)
    r = check(a.media, json.load(open(a.timeline))["cues"], a.window, a.fps, a.tol, a.floor)
    for c in r:
        res = (f"onset {c['onset']:6.2f}s  off {c['frames']:+5.1f}f  str {c['strength']:.2f}  {c['status']}"
               if "onset" in c else f"{c['status']} (max {c['strength']:.2f})")
        print(f"{c['cue']:18s} {c['t']:6.2f}s  {res}")
    if a.json: json.dump(r, open(a.json, "w"), indent=1)
    return 0

if __name__ == "__main__": sys.exit(main())
