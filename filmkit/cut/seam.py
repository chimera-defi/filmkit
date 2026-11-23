"""Repair a seam inside a generated take: a pose that jumps in one frame (a head turn, an eye close), or a move held on threes.

python3 -m filmkit.cut.seam IN.mp4 OUT.mp4 --between A B [--between A B ...] [--hard x,y,w,h] [--feather 24]
  --between A B  replace frames A+1 .. B-1 with motion-compensated in-betweens from frame A to frame B (ffmpeg minterpolate),
                 so a one-frame swap plays as a short move. Frame count and indices are kept, so point tracks stay valid.
  --hard x,y,w,h  inside this box (take px) the in-betweens do not blend: the first half shows frame A, the second half frame B,
                 through a feathered mask. Use it on eyes: a flowed eye that opens or closes ghosts; a hard switch reads as a blink.
Frames are read and written as PNG through ffmpeg; the output is x264 4:4:4 (a 4:2:0 re-encode darkens saturated art about
1.2/255 per pass), keeps the input fps and has no audio. Check the result with
`python3 -m filmkit.review.pops` and a 30 fps crop strip; flow in-betweens smear on large turns (keep B - A <= 6).
A take held on threes (a diff spike every third frame) plays smoothly as a chain: --between 57 60 --between 60 63 ...
Run a pair that needs --hard on its own pass, then the chain on its output (--hard applies to every pair of one run).
Tried and dropped (cut 11): pasting a costume detail from an earlier frame with a tracked mask; it went see-through when the take reframed.
"""
import argparse, pathlib, subprocess, sys, tempfile
from PIL import Image, ImageFilter

def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)

def fps_of(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                        "-of", "csv=p=0", p], capture_output=True, text=True, check=True).stdout.strip()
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
    x, y, w, h = box; f = max(2, min(feather, w // 4, h // 4))
    m = Image.new("L", (w, h), 0); m.paste(255, (f, f, w - f, h - f)); m = m.filter(ImageFilter.GaussianBlur(f / 2))
    for k, im in enumerate(ims):
        src = Image.open(frames[A if k < len(ims) / 2 else B]).convert("RGB").crop((x, y, x + w, y + h)); im.paste(src, (x, y), m)
    return ims

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--between", nargs=2, type=int, action="append", default=[], metavar=("A", "B"))
    ap.add_argument("--feather", type=int, default=24)
    ap.add_argument("--hard", help="x,y,w,h: no blend in this box (eyes): A for the first half, then B")
    a = ap.parse_args(argv)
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
        ff("-framerate", f"{fps}", "-i", str(fr / "%05d.png"), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv444p", a.out)  # 4:4:4: a 4:2:0 round trip darkens saturated art by ~1.2/255 per pass
    print(f"{a.out}: {len(frames)} frames at {fps:g} fps; in-betweens {a.between}")

if __name__ == "__main__":
    main()
