"""Cue alignment: audio onset (largest rise in log short-time energy, 10 ms hop) vs timeline cue time.
Usage: python3 -m filmkit.review.cues track.wav timeline.json [--only a,b,c] [--tol 0.1] [--win 0.4] [--out cues.json]
  [--stills film.mp4 dir]   (also writes <cue>.jpg, the frame at each cue time). Exit 1 when any |delta| > tol."""
import sys, json, wave, argparse, os
import numpy as np

HOP = 0.010

def read_wav(path):
    with wave.open(path) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(w.getnframes()), {1: np.uint8, 2: np.int16, 4: np.int32}[sw]).astype(np.float64)
    if sw == 1: x -= 128
    return x.reshape(-1, ch).mean(axis=1) / float(2 ** (8 * sw - 1)), sr

def onset(x, sr, cue, win):
    """Time of the hop with the largest rise in log energy inside [cue-win, cue+win]."""
    n = int(sr * HOP); a = max(0, int((cue - win) * sr) // n * n - n); b = min(len(x), int((cue + win) * sr) + n)
    seg = x[a:b]; m = len(seg) // n
    if m < 2: return None
    le = np.log(1e-9 + (seg[: m * n].reshape(m, n) ** 2).sum(axis=1))
    j = int(np.argmax(np.diff(le))) + 1
    return (a + j * n) / sr

def main(argv=None):
    p = argparse.ArgumentParser(prog="cues", description=__doc__.split("\n")[0])
    p.add_argument("wav"); p.add_argument("timeline"); p.add_argument("--only"); p.add_argument("--tol", type=float, default=0.1)
    p.add_argument("--win", type=float, default=0.4); p.add_argument("--out"); p.add_argument("--stills", nargs=2, metavar=("FILM", "DIR"))
    o = p.parse_args(argv)
    cues = json.load(open(o.timeline))["cues"]
    if o.only: cues = {k: cues[k] for k in o.only.split(",")}
    x, sr = read_wav(o.wav); rows = []
    for name, t in cues.items():
        on = onset(x, sr, t, o.win); dl = None if on is None else on - t
        rows.append({"cue": name, "time": t, "onset": on and round(on, 3), "delta": dl is not None and round(dl, 3) or dl,
                     "pass": dl is not None and abs(dl) <= o.tol})
        print(f"{name:16s} cue {t:7.2f}  onset {on if on is None else format(on, '7.2f')}  delta {dl if dl is None else format(dl, '+.3f')}  {'PASS' if rows[-1]['pass'] else 'FAIL'}")
    if o.stills:
        from filmkit.review.same import frame
        from PIL import Image
        os.makedirs(o.stills[1], exist_ok=True)
        for name, t in cues.items(): Image.fromarray(frame(o.stills[0], t, 640)).save(os.path.join(o.stills[1], f"{name}.jpg"), quality=88)
    ok = all(r["pass"] for r in rows); print("OK" if ok else "FAIL")
    if o.out: json.dump({"tol": o.tol, "cues": rows, "pass": ok}, open(o.out, "w"), indent=1)
    return 0 if ok else 1

if __name__ == "__main__": sys.exit(main())
