"""Repair a seam inside a generated take: a pose that jumps in one frame (a head turn, an eye close), or a move held on threes.

python3 -m filmkit.cut.seam IN.mp4 OUT.mp4 --between A B [--between A B ...] [--hard x,y,w,h] [--feather 24]
  --between A B  replace frames A+1 .. B-1 with motion-compensated in-betweens from frame A to frame B (ffmpeg minterpolate),
                 so a one-frame swap plays as a short move. Frame count and indices are kept, so point tracks stay valid.
  --hard x,y,w,h  inside this box (take px) the in-betweens do not blend: the first half shows frame A, the second half frame B,
                 through a feathered mask. Use it on eyes: a flowed eye that opens or closes ghosts; a hard switch reads as a blink.
  --hold A --poly x,y;x,y;... [--track x,y,w,h] [--until B]
                 paste frame A's pixels inside the polygon (take px, 2 px feather) over frames A+1 .. B-1 (default:
                 to the end), shifted by the drift of the --track box (phase correlation against
                 frame A; pick a box of static set, not the moving character). For a costume detail the take dissolves (an earlier film:
                 a rolled sleeve that went see-through for 9 frames while the window post slid in front of it).
  --src S        take the held pixels from frame S instead of A (any frame, also a later clean one: an earlier film painted out a
                 smear the take left over the lake on frames 63-91 with frame 95, where the hand had left the shot).
  --keep-warm D  inside the polygon, keep the current frame where red exceeds blue by more than D (skin over a cool set),
                 with its outline (mask grown 9 px), so a hand passing through the held area stays.
Frames are read and written as PNG through ffmpeg; the output is x264 4:4:4 (a 4:2:0 re-encode darkens saturated art about
1.2/255 per pass), keeps the input fps and has no audio. Check the result with
`python3 -m filmkit.review.pops` and a 30 fps crop strip; flow in-betweens smear on large turns (keep B - A <= 6).
A take held on threes (a diff spike every third frame) plays smoothly as a chain: --between 57 60 --between 60 63 ...
Run a pair that needs --hard on its own pass, then the chain on its output (--hard applies to every pair of one run).
Holds are pasted after the in-betweens. A hold reads as a frozen patch if the body under it moves more than a few px: check a
crop strip of every 4th frame across the held range.
"""
import argparse, pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .. import env
from ..safeio import atomic_replace

ff = env.ff   # the one ffmpeg runner: filmkit/env.py

def fps_of(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                        "-of", "csv=p=0", p], capture_output=True, text=True, check=True, env=env.clean_env()).stdout.strip().rstrip(",")   # some ffprobe builds add ","
    n, d = r.split("/"); return float(n) / float(d)

def inbetween(fr, A, B, tmp):
    """B-A-1 motion-compensated frames between frames A and B of the list fr (paths); A-1 and B+1 give the motion
    estimator context (with only two frames minterpolate falls back to a duplicate)."""
    n, d = B - A - 1, pathlib.Path(tempfile.mkdtemp(dir=tmp))
    for k, i in enumerate([max(A - 1, 0), A, B, min(B + 1, len(fr) - 1)]): Image.open(fr[i]).save(d / f"a{k}.png")
    ff("-framerate", "1", "-i", str(d / "a%d.png"), "-vf",
       f"minterpolate=fps={n + 1}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", str(d / "o%03d.png"))
    outs = sorted(d.glob("o*.png"))   # outs[n + 1] is frame A, then the n in-betweens
    return [Image.open(p).convert("RGB") for p in outs[n + 2:2 * n + 2]]

def hard(frames, ims, A, B, box, feather):
    """in-betweens ims (for frames A+1..B-1) take box from frame A (first half) or B (second half), feathered."""
    x, y, w, h = box; f = max(0, min(feather, w // 4, h // 4))
    m = Image.new("L", (w, h), 0); m.paste(255, (f, f, w - f, h - f))
    if f > 1: m = m.filter(ImageFilter.GaussianBlur(f / 2))
    for k, im in enumerate(ims):
        src = Image.open(frames[A if k < len(ims) / 2 else B]).convert("RGB").crop((x, y, x + w, y + h)); im.paste(src, (x, y), m)
    return ims

def drift(a, b):
    """(dx, dy) integer shift that moves gray array b onto a (phase correlation)."""
    R = np.fft.fft2(a - a.mean()) * np.conj(np.fft.fft2(b - b.mean())); r = np.fft.ifft2(R / (abs(R) + 1e-9)).real
    y, x = np.unravel_index(r.argmax(), r.shape); h, w = r.shape
    return int(x if x < w / 2 else x - w), int(y if y < h / 2 else y - h)

def hold(frames, A, B, poly, track, S=None, warm=None):
    """frames A+1..B-1 get frame S's (default A) pixels inside poly, moved by the drift of the track box; with warm,
    pixels of the current frame where R - B > warm (and 9 px around them) are left alone."""
    src = Image.open(frames[A if S is None else S]).convert("RGB"); W, H = src.size
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255); m = m.filter(ImageFilter.GaussianBlur(2))
    gray = lambda im: np.asarray(im.convert("L"), dtype=float)
    x, y, w, h = track or (0, 0, W, H)
    ref = gray(Image.open(frames[A]).convert("RGB"))[y:y + h, x:x + w]
    ox, oy = drift(gray(src)[y:y + h, x:x + w], ref); out = []
    for i in range(A + 1, B):
        im = Image.open(frames[i]).convert("RGB"); dx, dy = drift(gray(im)[y:y + h, x:x + w], ref)
        mv = (1, 0, -dx, 0, 1, -dy); mi = m.transform((W, H), Image.AFFINE, mv)
        if warm is not None:
            a = np.asarray(im, dtype=int); k = Image.fromarray(((a[..., 0] - a[..., 2]) > warm).astype(np.uint8) * 255)
            k = k.filter(ImageFilter.MaxFilter(19)).filter(ImageFilter.GaussianBlur(2))
            mi = Image.fromarray((np.asarray(mi, dtype=float) * (1 - np.asarray(k, dtype=float) / 255)).astype(np.uint8))
        sm = (1, 0, -(dx - ox), 0, 1, -(dy - oy))
        im.paste(src.transform((W, H), Image.AFFINE, sm), (0, 0), mi); im.save(frames[i])
        out.append((dx, dy))
    return out

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--between", nargs=2, type=int, action="append", default=[], metavar=("A", "B"))
    ap.add_argument("--feather", type=int, default=24)
    ap.add_argument("--hard", help="x,y,w,h: no blend in this box (eyes): A for the first half, then B")
    ap.add_argument("--hold", type=int, help="frame A whose pixels inside --poly are kept on the frames after it")
    ap.add_argument("--poly", help="x,y;x,y;... polygon in take px (with --hold)")
    ap.add_argument("--track", help="x,y,w,h box of static set used to follow the take's drift (with --hold)")
    ap.add_argument("--until", type=int, help="first frame NOT held (default: end of take)")
    ap.add_argument("--src", type=int, help="frame whose pixels are held (default: --hold A); may be later than A")
    ap.add_argument("--keep-warm", type=int, help="leave current-frame pixels with R - B above this (skin) un-held")
    a = ap.parse_args(argv)
    try:
        fps = fps_of(a.inp)
        with tempfile.TemporaryDirectory() as tmp:
            fr = pathlib.Path(tmp) / "f"; fr.mkdir()
            ff("-i", a.inp, "-vsync", "0", "-start_number", "0", str(fr / "%05d.png"))
            frames = sorted(fr.glob("*.png"))
            for A, B in a.between:
                if not 0 <= A < B - 1 < len(frames) - 1: sys.exit(f"--between {A} {B}: need 0 <= A < B-1, B < {len(frames)}")
                ims = inbetween(frames, A, B, tmp)
                if a.hard: ims = hard(frames, ims, A, B, [int(v) for v in a.hard.split(",")], a.feather)
                for k, im in enumerate(ims): im.save(frames[A + 1 + k])
            if a.hold is not None:
                if not a.poly: sys.exit("--hold needs --poly")
                end = len(frames) if a.until is None else a.until
                if not 0 <= a.hold < end <= len(frames):
                    sys.exit(f"--hold {a.hold} --until {end}: need 0 <= A < until <= {len(frames)}")
                if a.src is not None and not 0 <= a.src < len(frames):
                    sys.exit(f"--src {a.src}: need 0 <= src < {len(frames)}")
                poly = [tuple(float(v) for v in q.split(",")) for q in a.poly.split(";")]
                d = hold(frames, a.hold, end, poly, [int(v) for v in a.track.split(",")] if a.track else None,
                         a.src, a.keep_warm)
                print(f"hold {a.hold}: drift (dx, dy) from {d[0] if d else None} to {d[-1] if d else None}")
            with atomic_replace(a.out) as tmp:
                ff("-framerate", f"{fps}", "-i", str(fr / "%05d.png"), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv444p", str(tmp))  # 4:4:4: 4:2:0 darkens
    except (OSError, ValueError, TypeError, KeyError, IndexError, ZeroDivisionError, OverflowError, subprocess.CalledProcessError) as e:
        sys.exit(f"seam: {e}")
    print(f"{a.out}: {len(frames)} frames at {fps:g} fps; in-betweens {a.between}")

if __name__ == "__main__":
    main()
