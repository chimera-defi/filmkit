"""Render wrapper: timeline.json -> mp4 (stills get camera moves, clips are trimmed, audio muxed). Needs ffmpeg."""
import subprocess, sys, pathlib, tempfile
from .. import env, timeline
from ..safeio import atomic_replace
from . import camera

ff = env.ff   # the one ffmpeg runner: filmkit/env.py

def render(tl_path, out, workdir=None):
    tl_path = pathlib.Path(tl_path); base = tl_path.parent; t = timeline.load(tl_path)
    errs = timeline.validate(t, base)
    if errs: raise SystemExit("invalid timeline:\n" + "\n".join(errs))
    fps, W, H = t["fps"], t["w"], t["h"]
    wd = pathlib.Path(workdir or tempfile.mkdtemp(prefix="filmkit_")); wd.mkdir(parents=True, exist_ok=True)
    parts = []
    for i, s in enumerate(t["shots"]):
        n = round((s["end"] - s["start"]) * fps); part = wd / f"part_{i:06d}.mp4"
        enc = ["-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-frames:v", n]
        if s.get("draw"):
            raise SystemExit(f"shot {s['id']}: draw shots need the canvas renderer (filmkit/canvas/render.sh)")
        src = s.get("clip") or s["src"]
        if not (base / src).is_file():
            raise SystemExit(f"shot {s['id']}: input is not a regular file: {src}")
        with atomic_replace(part) as tmp:
            if s.get("clip"):
                ff("-i", base / s["clip"], "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps}", *enc, tmp)
            else:
                move = s.get("move")
                ff("-i", base / s["src"], "-vf", camera.zoompan((1, 1, .5, .5, .5, .5) if move is None else move, n, W, H, fps), *enc, tmp)
        parts.append(part)
    lst = wd / "list.txt"
    with atomic_replace(lst) as tmp:
        tmp.write_text("".join(f"file '{p.name}'\n" for p in parts))
    vf = []
    if t.get("end_fade"):
        ef = t["end_fade"]
        total = t.get("duration", t["shots"][-1]["end"] if t["shots"] else 0)
        st = ef.get("start") if ef.get("start") is not None else total - ef["dur"]
        vf = ["-vf", f"fade=t=out:st={st}:d={ef['dur']}"]
    aud = ["-i", base / t["audio"], "-c:a", "aac", "-b:a", "128k", "-shortest"] if t.get("audio") else []
    with atomic_replace(out) as tmp:
        ff("-f", "concat", "-safe", 0, "-i", lst, *aud, *vf, "-c:v", "libx264", "-crf", "20", "-movflags", "+faststart", tmp)
    return out

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit("usage: python -m filmkit.cut.render timeline.json out.mp4")
    try: print(render(sys.argv[1], sys.argv[2]))
    except SystemExit: raise
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, ZeroDivisionError, subprocess.CalledProcessError) as e: sys.exit(f"render: {e}")
