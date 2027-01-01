"""Contact alignment: how far a prop slips on the surface it rests on, frame by frame, at sub-pixel precision.
Usage: python -m filmkit.review.align SRC contacts.json [--fps 30] [--t0 0] [--tol 1.5] [--json out.json]
       [--strips DIR] [--strict]
SRC is an mp4 or a directory of PNG frames (sorted *.png, full resolution). contacts.json is a list of
{"name", "t0", "t1", "prop": [x,y,w,h], "surface": [x,y,w,h], "normal": deg (optional), "follow": bool (default true)}
in pixels of the video; t in seconds (frame dir: index = round((t - --t0) * fps), --t0 is the time of the first frame).
Each box is tracked by phase correlation (Hann window, parabolic peak) against its own patch at the contact's t0, the
box re-centred each frame on the last estimate (follow; the surface always follows, so camera moves cancel).
slip = prop shift - surface shift. With "normal" (deg, image coords: 90 = down) only the component along it is
reported, so rolling along a rail is allowed and leaving it is not; else the 2D magnitude. Prints max, frame, mean and
frames over --tol; --strips writes DIR/<name>.jpg (union crop of both boxes, every frame, 1:1, time labels).
Exit 0 always; --strict exits 1 when any contact exceeds --tol."""
import sys, json, glob, subprocess, argparse, os
import numpy as np
from filmkit.review import pops
from .. import env
from ..safeio import atomic_replace

def gray(f):
    return f.astype(np.float32) @ np.array([.299, .587, .114], np.float32)

def _finite(v, what):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v):
        raise ValueError(f"{what} must be a finite number, got {v!r}")
    return float(v)

def _box(box, H, W):
    if (not isinstance(box, (list, tuple)) or len(box) != 4
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v) for v in box)):
        raise ValueError(f"box needs four finite numbers x,y,w,h, got {box!r}")
    x, y, w, h = [int(v) for v in box]
    if w <= 0 or h <= 0:
        raise ValueError(f"box {list(box)} needs positive width and height")
    if x < 0 or y < 0 or x + w > W or y + h > H:
        raise ValueError(f"box {list(box)} is outside the {W}x{H} frame")
    return x, y, w, h

def load(src, c, fps, off):
    """RGB frames (n,h,w,3) and times for one contact."""
    if not isinstance(c, dict):
        raise ValueError(f"contact must be an object, got {c!r}")
    name = c.get("name")
    t0, t1 = _finite(c.get("t0"), f"contact {name!r} t0"), _finite(c.get("t1"), f"contact {name!r} t1")
    if os.path.isdir(src):
        fl = sorted(glob.glob(os.path.join(glob.escape(str(src)), "*.png")))
        a, b = int(round((t0 - off) * fps)), int(round((t1 - off) * fps))
        if not fl or a < 0 or b < a or a >= len(fl):
            raise ValueError(f"contact {name!r}: no frames in {src} for t0={t0}..t1={t1}")
        from PIL import Image
        fr = []
        for p in fl[a:min(b + 1, len(fl))]:
            with Image.open(p) as im:
                fr.append(np.asarray(im.convert("RGB")))
        if len({f.shape for f in fr}) != 1:
            raise ValueError(f"contact {name!r}: frames in {src} have unequal sizes")
        return np.stack(fr), [off + (a + i) / fps for i in range(len(fr))]
    W, H, vf = pops.probe(src)
    if not (np.isfinite(vf) and vf > 0):
        raise ValueError(f"no readable frame rate for {src}")
    n = int(round((t1 - t0) * vf)) + 1
    if n < 1:
        raise ValueError(f"contact {name!r}: t1 must not be before t0")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", src, "-frames:v", str(n), "-f",
        "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True, env=env.clean_env()).stdout
    if not raw:
        raise ValueError(f"contact {name!r}: no frames in {src} at t0={t0}")
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return fr, [t0 + i / vf for i in range(len(fr))]

def shift(ref, cur, win):
    """Sub-pixel (dx, dy) of cur relative to ref: phase correlation, parabolic peak."""
    a, b = (ref - ref.mean()) * win, (cur - cur.mean()) * win
    R = np.fft.fft2(b) * np.conj(np.fft.fft2(a))
    r = np.fft.ifft2(R / (np.abs(R) + 1e-9)).real
    iy, ix = np.unravel_index(np.argmax(r), r.shape)
    out = []
    for ax, i in ((1, ix), (0, iy)):
        n = r.shape[ax]
        line = r[iy] if ax == 1 else r[:, ix]
        l, m, p = line[(i - 1) % n], line[i], line[(i + 1) % n]
        d = l - 2 * m + p
        out.append((i if i <= n // 2 else i - n) + (0.5 * (l - p) / d if d else 0.0))
    return np.array(out)

def track(g, box, follow):
    """Shift (n,2) of the box content vs frame 0, in pixels (x, y)."""
    if not len(g):
        raise ValueError("no frames to track")
    H, W = g[0].shape
    x, y, w, h = _box(box, H, W)
    win = np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)
    ref = g[0][y:y + h, x:x + w]
    s, out = np.zeros(2), [np.zeros(2)]
    for f in g[1:]:
        o = np.round(s) if follow else np.zeros(2)
        cx, cy = int(np.clip(x + o[0], 0, W - w)), int(np.clip(y + o[1], 0, H - h))
        s = np.array([cx - x, cy - y]) + shift(ref, f[cy:cy + h, cx:cx + w], win)
        out.append(s)
    return np.array(out)

def strip(fr, times, c, path):
    from PIL import Image, ImageDraw
    bs = [[int(v) for v in c["prop"]], [int(v) for v in c["surface"]]]
    x0, y0 = max(0, min(b[0] for b in bs) - 12), max(0, min(b[1] for b in bs) - 12)
    x1, y1 = max(b[0] + b[2] for b in bs) + 12, max(b[1] + b[3] for b in bs) + 12
    tw, th = min(x1, fr.shape[2]) - x0, min(y1, fr.shape[1]) - y0
    cols = max(1, 1600 // tw)
    img = Image.new("RGB", (cols * tw, -(-len(fr) // cols) * th), (0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, f in enumerate(fr):
        px, py = (i % cols) * tw, (i // cols) * th
        img.paste(Image.fromarray(f[y0:y0 + th, x0:x0 + tw]), (px, py))
        d.text((px + 3, py + 2), f"{times[i]:.3f}s", fill=(255, 255, 0))
    with atomic_replace(path) as tmp: img.save(tmp, quality=92)

def _safe_dir(path):
    p = os.path.normpath(path)
    if os.path.isabs(p):
        cur, parts = os.sep, [x for x in p.split(os.sep) if x]
    else:
        cur, parts = os.curdir, [x for x in p.split(os.sep) if x]
    for part in parts:
        cur = os.path.join(cur, part)
        if os.path.islink(cur):
            raise ValueError(f"refusing a symlinked strips dir: {path}")
    return p

def _safe_name(name):
    if (not isinstance(name, str) or not name or name in (".", "..") or name.startswith(".")
            or any(ch in name for ch in "/\\\0") or any(ord(ch) < 32 or ord(ch) == 127 for ch in name)):
        raise ValueError(f"bad contact name {name!r}: use a plain name, not a path")
    return name

def analyse(src, contacts, fps=30.0, off=0.0, tol=1.5, strips=None):
    if not isinstance(contacts, list) or not contacts:
        raise ValueError("contacts must be a non-empty list of objects")
    fps, off, tol = _finite(fps, "fps"), _finite(off, "t0"), _finite(tol, "tol")
    if fps <= 0:
        raise ValueError(f"fps must be positive, got {fps}")
    res = []
    for c in contacts:
        if not isinstance(c, dict):
            raise ValueError(f"contact must be an object, got {c!r}")
        name = _safe_name(c.get("name"))
        if c.get("normal") is not None:
            _finite(c["normal"], f"contact {name!r} normal")
        if "prop" not in c or "surface" not in c:
            raise ValueError(f"contact {name!r} needs prop and surface boxes")
        fr, times = load(src, c, fps, off)
        if len(fr) < 2:
            raise ValueError(f"contact {name!r}: need at least two frames")
        g = [gray(f) for f in fr]
        sp = track(g, c["prop"], c.get("follow", True))
        ss = track(g, c["surface"], True)
        slip = sp - ss
        if c.get("normal") is not None:
            a = np.radians(c["normal"]); slip = slip @ np.array([np.cos(a), np.sin(a)])
        else:
            slip = np.hypot(slip[:, 0], slip[:, 1])
        m = np.abs(slip); k = int(np.argmax(m))
        res.append(dict(name=name, max=round(float(m[k]), 3), frame=k, t=round(times[k], 3),
                        mean=round(float(m.mean()), 3), over=[i for i in range(len(m)) if m[i] > tol],
                        slip=[round(float(v), 3) for v in slip]))
        if strips:
            sd = _safe_dir(strips)
            os.makedirs(sd, exist_ok=True)
            strip(fr, times, c, os.path.join(sd, name + ".jpg"))
    return res

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src"); ap.add_argument("contacts")
    ap.add_argument("--fps", type=float, default=30.0); ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--tol", type=float, default=1.5); ap.add_argument("--json"); ap.add_argument("--strips")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args(argv)
    try:
        with open(a.contacts, encoding="utf-8") as fh:
            contacts = json.load(fh)
        res = analyse(a.src, contacts, a.fps, a.t0, a.tol, a.strips)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, ZeroDivisionError,
            subprocess.CalledProcessError) as e:
        print(f"align: {e}", file=sys.stderr); return 2
    print(f"{'contact':<16}{'max px':>8}{'frame':>7}{'t':>8}{'mean':>8}  over {a.tol}")
    for r in res:
        print(f"{r['name']:<16}{r['max']:>8.2f}{r['frame']:>7}{r['t']:>8.3f}{r['mean']:>8.2f}  {r['over'] or '-'}")
    if a.json:
        try:
            with atomic_replace(a.json) as tmp: tmp.write_text(json.dumps(res, indent=1))
        except OSError as e: print(f"align: {e}", file=sys.stderr); return 2
    return 1 if a.strict and any(r["over"] for r in res) else 0

if __name__ == "__main__":
    sys.exit(main())
