"""Character drift: does a generated clip keep the character on its sheet?
python3 -m filmkit.review.drift SHEET.png CLIP.mp4 OUT.jpg [--times 1,4,7]
Writes a 2x2 sheet (the character sheet, then the clip at each time) and prints the score card below.
Score each frame against the sheet (a person or a vision reviewer, not this script): each feature 2 = same,
1 = changed but still the same character, 0 = different or missing; out of frame scores 2 and is noted.
"Held" = 12 or more of 14 with no 0. Report per clip: lowest frame score and the feature that moved."""
import argparse, json, math, pathlib, subprocess, sys
from .. import env
from ..safeio import atomic_replace

FEATURES = ("hair: shape and colour", "face: jaw, nose, eye style", "glasses or other face feature",
            "top: garment, colour, collar", "bottom and shoes", "proportions: head to body, build",
            "line and fill: outline weight, flat fills or shading as on the sheet")

def held(scores):
    """scores: 7 ints 0-2 -> (total, held?)"""
    if len(scores) != len(FEATURES) or any(s not in (0, 1, 2) for s in scores): raise ValueError("7 scores of 0, 1 or 2")
    t = sum(scores); return t, t >= 12 and 0 not in scores

def sheet_cmd(sheet, clip, out, times=(1, 4, 7), w=640, h=360):
    if len(times) != 3: raise ValueError("three times make a 2x2 with the sheet")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", sheet]
    for t in times: cmd += ["-ss", str(t), "-i", clip]
    scale = "".join(f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2[v{i}];" for i in range(4))
    return cmd + ["-filter_complex", scale + "[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0", "-frames:v", "1", "-q:v", "3", out]

def _num(v):
    try: x = float(v)
    except (TypeError, ValueError): return None
    return x if math.isfinite(x) and x >= 0 else None

def _fail(msg):
    print(f"drift: {msg}", file=sys.stderr); sys.exit(2)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("sheet"); p.add_argument("clip"); p.add_argument("out"); p.add_argument("--times", default="1,4,7")
    a = p.parse_args(argv)
    try: times = [float(x) for x in a.times.split(",")]
    except ValueError: _fail("--times needs three numbers, e.g. 1,4,7")
    if len(times) != 3: _fail("--times needs three times, e.g. 1,4,7")
    if not all(math.isfinite(t) for t in times): _fail("--times needs three finite numbers, e.g. 1,4,7")
    for name, path in (("sheet", a.sheet), ("clip", a.clip)):
        if not pathlib.Path(path).is_file(): _fail(f"{name} is not a regular file: {path}")
    try:
        d = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration,avg_frame_rate:format=duration", "-of", "json", a.clip], capture_output=True, text=True, env=env.clean_env())
        try:
            info = json.loads(d.stdout)
            stream = (info.get("streams") or [{}])[0]
            durs = [x for x in (_num(stream.get("duration")), _num(info.get("format", {}).get("duration"))) if x is not None]
            if not durs: raise ValueError
            dur = min(durs)
            try:
                num, den = (stream.get("avg_frame_rate") or "0/1").split("/")
                fps = float(num) / float(den)
            except (ValueError, ZeroDivisionError): fps = 0.0
        except (ValueError, TypeError, AttributeError): _fail(f"cannot read the clip's length: {d.stderr.strip()[-200:]}")
        gap = 1 / fps if math.isfinite(fps) and fps > 0 else 0.1
        limit = max(0.0, dur - max(0.1, gap))
        times = [min(max(0.0, t), limit) for t in times]   # clamp to 0..last frame: 7 on a 6 s clip becomes 5.9, -1 becomes 0
        with atomic_replace(a.out) as tmp:
            r = subprocess.run(sheet_cmd(a.sheet, a.clip, str(tmp), times), capture_output=True, text=True, env=env.clean_env())
            if r.returncode: _fail(r.stderr.strip()[-300:])
            if not tmp.is_file() or tmp.stat().st_size == 0: _fail(f"ffmpeg wrote no {a.out}")
    except OSError as e: _fail(str(e))
    if not pathlib.Path(a.out).is_file(): _fail(f"ffmpeg wrote no {a.out}")
    print(f"{a.out}: sheet | {' | '.join(f'{t:g} s' for t in times)}")
    for i, f in enumerate(FEATURES, 1): print(f"{i}. {f}: _ _ _")
    print("held = 12+ of 14 per frame with no 0; also note extra fingers or limbs, on-screen text, speech")

if __name__ == "__main__": main()
