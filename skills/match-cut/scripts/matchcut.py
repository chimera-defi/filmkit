#!/usr/bin/env python3
"""Match-cut tool: find the dominant circle in each image, align them to one fixed circle, render hard cuts.

  matchcut.py detect IMG
  matchcut.py landing A.png B.png [--tol 0.04]
  matchcut.py render --manifest manifest.json --out out.mp4 [--seconds 5] [--size 1080x1350] [--dissolve 0.0]

Needs numpy, Pillow, scipy and ffmpeg. Images are opened with Pillow only.
"""
import argparse, json, math, pathlib, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage

FPS = 24
Image.MAX_IMAGE_PIXELS = 100_000_000


def load(path):
    im = ImageOps.exif_transpose(Image.open(path))
    im.load()
    return im.convert("RGB")


def detect_circle(im, work=320):
    """Return (cx, cy, r, confidence) in the pixels of `im`. Gradient-direction Hough vote, then a least-squares refit."""
    w0, h0 = im.size
    k = work / max(w0, h0)
    a = np.asarray(im.resize((max(8, round(w0 * k)), max(8, round(h0 * k))), Image.BILINEAR), float)
    a = ndimage.gaussian_filter(a, (1.2, 1.2, 0))
    gy, gx = ndimage.sobel(a, 0), ndimage.sobel(a, 1)  # per colour channel; keep the strongest channel at each pixel
    pick = np.argmax(np.hypot(gx, gy), axis=2)[..., None]
    gx, gy = np.take_along_axis(gx, pick, 2)[..., 0], np.take_along_axis(gy, pick, 2)[..., 0]
    mag = np.hypot(gx, gy)
    h, w = mag.shape
    ys, xs = np.nonzero(mag > max(np.percentile(mag, 92), 1e-6))
    ux, uy = gx[ys, xs] / mag[ys, xs], gy[ys, xs] / mag[ys, xs]
    radii = np.arange(max(6, int(0.06 * min(h, w))), int(0.55 * max(h, w)))
    acc = np.zeros((len(radii), h, w), np.float32)
    for i, r in enumerate(radii):
        for sgn in (1, -1):
            cx = np.rint(xs + sgn * r * ux).astype(int)
            cy = np.rint(ys + sgn * r * uy).astype(int)
            ok = (cx >= 0) & (cx < w) & (cy >= 0) & (cy < h)
            acc[i] += np.bincount(cy[ok] * w + cx[ok], minlength=h * w).reshape(h, w)
    acc = ndimage.gaussian_filter(acc, (1, 1.5, 1.5)) / (2 * np.pi * radii)[:, None, None]
    i, cy, cx = np.unravel_index(np.argmax(acc), acc.shape)
    cx, cy, r = float(cx), float(cy), float(radii[i])
    for _ in range(3):  # least-squares refit on edge pixels near the circle
        d = np.hypot(xs - cx, ys - cy)
        sel = np.abs(d - r) < max(2.5, 0.06 * r)
        if sel.sum() < 12:
            break
        x, y = xs[sel].astype(float), ys[sel].astype(float)
        sol = np.linalg.lstsq(np.c_[2 * x, 2 * y, np.ones_like(x)], x * x + y * y, rcond=None)[0]
        nr = math.sqrt(max(sol[2] + sol[0] ** 2 + sol[1] ** 2, 1e-6))
        if abs(nr - r) < 0.4 * r:
            cx, cy, r = sol[0], sol[1], nr
    d = np.hypot(xs - cx, ys - cy)
    near = np.abs(d - r) < max(2.5, 0.05 * r)
    # confidence: share of the circumference (36 sectors) that has an edge pixel on it
    ang = np.arctan2(ys[near] - cy, xs[near] - cx)
    conf = len(np.unique(((ang + np.pi) / (2 * np.pi) * 36).astype(int) % 36)) / 36
    return cx / k, cy / k, r / k, conf


def circle_for(entry, im):
    c = entry.get("circle")
    if isinstance(c, (list, tuple)):
        try:
            cx, cy, r = (float(v) for v in c[:3])
        except (TypeError, ValueError):
            pass
        else:
            if math.isfinite(cx) and math.isfinite(cy) and math.isfinite(r) and r > 0:
                return cx, cy, r, 1.0
    return detect_circle(im)


def normalized_circle(path):
    im = load(path)
    side = min(im.size)
    return tuple(value / side for value in detect_circle(im)[:3])


def align(im, circ, size, tcx, tcy, tr):
    """Scale and translate `im` so circle `circ` lands on (tcx, tcy) with radius tr; beyond the picture, the border's median colour."""
    W, H = size
    cx, cy, r = circ[:3]
    s = tr / r
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx, sy = (xx - tcx) / s + cx, (yy - tcy) / s + cy  # inverse map: output pixel -> source pixel
    a = np.asarray(im, np.float32)
    out = np.stack([ndimage.map_coordinates(a[..., c], [sy, sx], order=1, mode="nearest") for c in range(3)], -1)
    ring = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    outside = (sx < 0) | (sx > a.shape[1] - 1) | (sy < 0) | (sy > a.shape[0] - 1)
    out[outside] = np.median(ring, axis=0)  # beyond the picture: its median border colour
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def mask_outside(im, size, tcx, tcy, tr, k, colour=(0, 0, 0), feather=0.02):
    """Paint everything beyond k x the circle radius with `colour` (feathered): hides a photo's text strip or a white field."""
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx - tcx, yy - tcy) / tr
    a = np.clip((d - k) / max(feather, 1e-4), 0, 1)[..., None]  # 0 inside, 1 beyond
    out = np.asarray(im, np.float32) * (1 - a) + np.array(colour, np.float32) * a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def parse_size(s):
    w, h = s.lower().split("x")
    return int(w), int(h)


def write_credits(items, path):
    lines = ["# Credits", ""]
    for n, it in enumerate(items, 1):
        lines.append(f"{n}. {it.get('title', it['file'])} - {it.get('creator', 'unknown')} - {it.get('licence', '?')} - {it['source_url']}")
    pathlib.Path(path).write_text("\n".join(lines) + "\n")


def render(manifest, out, seconds=5.0, size=(1080, 1350), dissolve=0.0, mask=0.0):
    mp = pathlib.Path(manifest)
    items = json.loads(mp.read_text())
    if isinstance(items, dict):
        items = items["images"]
    W, H = size
    tcx, tcy, tr = W / 2, H / 2, 0.34 * W
    frames = []
    for it in items:
        im = load(mp.parent / it["file"])
        circ = circle_for(it, im)
        print(f"{it['file']}: cx={circ[0]:.1f} cy={circ[1]:.1f} r={circ[2]:.1f} conf={circ[3]:.2f}", file=sys.stderr)
        al = align(im, circ, size, tcx, tcy, tr)
        k = float(it.get("mask", mask))  # per-image override; 0 = off
        if k > 0:
            al = mask_outside(al, size, tcx, tcy, tr, k, tuple(it.get("mask_colour", (0, 0, 0))))
        frames.append(np.asarray(al, np.float32))
    total = round(seconds * FPS)
    n = len(frames)
    nd = round(dissolve * FPS)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="matchcut_"))
    try:
        w = [max(float(it.get("hold", 1)), 0.01) for it in items]  # relative hold lengths, e.g. 1.0, 0.9, 0.7 for a quickening rhythm
        starts = [round(total * sum(w[:i]) / sum(w)) for i in range(n)] + [total]
        for f in range(total):
            k = max(i for i in range(n) if starts[i] <= f)
            frame = frames[k]
            start_next = starts[k + 1]  # first frame index of image k+1
            if nd and k + 1 < n and f >= start_next - nd:
                a = (f - (start_next - nd)) / nd
                frame = frame * (1 - a) + frames[k + 1] * a
            Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).save(tmp / f"f{f:05d}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "f%05d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-preset", "slow", "-movflags", "+faststart", str(out)], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    write_credits(items, pathlib.Path(out).with_name("credits.md"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("detect"); d.add_argument("image")
    l = sub.add_parser("landing")
    l.add_argument("first")
    l.add_argument("second")
    l.add_argument("--tol", type=float, default=0.04, help="maximum offset or radius difference as a fraction of the shorter side")
    r = sub.add_parser("render")
    r.add_argument("--manifest", required=True); r.add_argument("--out", required=True)
    r.add_argument("--seconds", type=float, default=5.0); r.add_argument("--size", default="1080x1350")
    r.add_argument("--dissolve", type=float, default=0.0)
    r.add_argument("--mask", type=float, default=0.0, help="paint beyond this multiple of the circle radius black (0 = off)")
    a = ap.parse_args(argv)
    if a.cmd == "detect":
        cx, cy, rad, conf = detect_circle(load(a.image))
        print(f"cx={cx:.1f} cy={cy:.1f} r={rad:.1f} confidence={conf:.2f}")
    elif a.cmd == "landing":
        ax, ay, ar = normalized_circle(a.first)
        bx, by, br = normalized_circle(a.second)
        offset = math.hypot(bx - ax, by - ay)
        flagged = offset > a.tol or abs(br - ar) > a.tol
        print(f"{'FLAG' if flagged else 'OK'} offset={offset:.4f} radius_ratio={br / ar:.4f}")
        return int(flagged)
    else:
        render(a.manifest, a.out, a.seconds, parse_size(a.size), a.dissolve, a.mask)


if __name__ == "__main__":
    sys.exit(main())
