"""Strip check: contact sheets of reference vs cut, stacked, so a reviewer compares them at a glance.
Usage: python -m filmkit.review.strip ref.mp4 cut.mp4 out.jpg [--n 12] [--w 240]
Timestamped strips of one window: strip.sh; camera-move check: camcheck.py (see README.md)."""
import sys, subprocess, pathlib, tempfile
from .same import probe
from .. import env
from ..safeio import atomic_replace

def _frames(video, n, w, d):
    if type(n) is not int or type(w) is not int or n < 1 or w < 1 or n * w > 16384:
        raise ValueError("--n and --w must be positive integers with n*w <= 16384")
    p = pathlib.Path(video)
    if p.exists() and not p.is_file():
        raise ValueError(f"video is not a regular file: {video}")
    dur = probe(video)[2]
    with tempfile.NamedTemporaryFile(dir=d, suffix=".jpg", delete=False) as f:
        out = pathlib.Path(f.name)
    # n frames evenly spread over the whole video, tiled into one row
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf",
                    f"fps={n / dur:.6f},scale={w}:-2,tile={n}x1", "-frames:v", "1", out], check=True, env=env.clean_env())
    return out

def compare(ref, cut, out, n=12, w=240):
    with tempfile.TemporaryDirectory() as d:
        a, b = _frames(ref, n, w, d), _frames(cut, n, w, d)
        with atomic_replace(out) as tmp:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-i", b, "-filter_complex", "vstack", "-frames:v", "1", str(tmp)], check=True, env=env.clean_env())
    return out

def main(argv=None):
    a = sys.argv[1:] if argv is None else list(argv)
    if len(a) < 3 or a[0] in ("-h", "--help"): sys.exit(__doc__)
    try:
        n = int(a[a.index("--n") + 1]) if "--n" in a else 12; w = int(a[a.index("--w") + 1]) if "--w" in a else 240
        print(compare(a[0], a[1], a[2], n, w))
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError, ZeroDivisionError, subprocess.CalledProcessError) as e:
        print(f"strip: {e}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
