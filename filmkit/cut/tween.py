"""In-betweens for a generated take that moves "on threes" (a pose held 3 frames, then a jump: reads as a pose swap).
python3 -m filmkit.cut.tween take.mp4 out.mp4 --from 59 --to 77 [--step 3] [--box x0,y0,x1,y1 [--feather 40]] [--scan]
Frames FROM, FROM+step, ... TO (source frame numbers, 0-based) are kept as key poses; the frames between them are
replaced by motion-interpolated in-betweens (ffmpeg minterpolate). Length and timing of the take do not change.
--scan prints the frame-to-frame difference so the stepped stretch can be found (jumps at a fixed spacing).
Check the in-betweens by eye: an eye that closes between two keys becomes a 2-frame smear, which reads as a blink,
but a thin shape crossing a textured background (a hand over trees) smears badly. --box keeps the in-betweens inside
that box of the source frame (feathered edge) and the stepped source frames outside it (cut 11: head yes, hand no)."""
import argparse, pathlib, shutil, subprocess, sys, tempfile

def ff(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)

def scan(take):
    """Per-frame mean abs luma difference to the previous frame (frame 0 has none)."""
    import numpy as np
    w, h = 320, 180
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", take, "-vf", f"scale={w}:{h},format=gray",
                          "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    return [0.0] + [float(abs(f[i] - f[i - 1]).mean()) for i in range(1, len(f))]

def tween(take, out, a, b, step=3, box=None, feather=40):
    if (b - a) % step:
        sys.exit(f"--to minus --from must be a multiple of --step ({step})")
    fps = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=r_frame_rate", "-of", "csv=p=0", take], text=True).strip()
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / "k").mkdir(); (d / "t").mkdir()
        ff("-i", take, "-start_number", "0", str(d / "f%05d.png"))
        n = len(list(d.glob("f*.png")))
        if not 0 <= a < b < n: sys.exit(f"take has frames 0..{n - 1}")
        for i, k in enumerate([*range(a, b + 1, step), b]):   # last key twice: minterpolate drops the final interval
            shutil.copy(d / f"f{k:05d}.png", d / "k" / f"{i:03d}.png")
        ff("-framerate", "1", "-i", str(d / "k/%03d.png"), "-vf",
           f"minterpolate=fps={step}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:search_param=64",
           "-start_number", "0", str(d / "t/%05d.png"))
        for j in range(b - a):                      # tween frame j sits at source frame a + j; keys stay untouched
            if not j % step: continue
            src, tw = d / f"f{a + j:05d}.png", d / "t" / f"{j:05d}.png"
            if not box: shutil.copy(tw, src); continue
            from PIL import Image, ImageDraw, ImageFilter
            s, m = Image.open(src).convert("RGB"), Image.new("L", Image.open(src).size, 0)
            ImageDraw.Draw(m).rectangle(box, fill=255)
            Image.composite(Image.open(tw).convert("RGB"), s, m.filter(ImageFilter.GaussianBlur(feather / 2))).save(src)
        ff("-framerate", fps, "-start_number", "0", "-i", str(d / "f%05d.png"), "-c:v", "libx264", "-crf", "10",
           "-preset", "slow", "-pix_fmt", "yuv420p", out)
    return n

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("take"); p.add_argument("out", nargs="?")
    p.add_argument("--from", dest="a", type=int); p.add_argument("--to", dest="b", type=int)
    p.add_argument("--step", type=int, default=3); p.add_argument("--scan", action="store_true")
    p.add_argument("--box"); p.add_argument("--feather", type=float, default=40)
    o = p.parse_args()
    if o.scan:
        print(" ".join(f"{i}:{x:.1f}" for i, x in enumerate(scan(o.take))))
    else:
        if not o.out or o.a is None or o.b is None: sys.exit(__doc__)
        box = [int(v) for v in o.box.split(",")] if o.box else None
        print(f"{tween(o.take, o.out, o.a, o.b, o.step, box, o.feather)} frames, "
              f"in-betweens in {o.a}..{o.b} -> {o.out}")
