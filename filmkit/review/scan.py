"""`filmkit scan`: the temporal checks a single frame cannot show (flashes, a dead opening, still stretches). CPU only."""
import argparse, subprocess, sys
import numpy as np

W, H = 96, 160

def frame_diffs(video, fps=30):
    """Mean absolute luma step between neighbouring frames (0-255 scale), plus mean luma, on a small grey copy."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={W}:{H},format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {r.stderr.decode(errors='replace').strip()}")
    f = np.frombuffer(r.stdout, np.uint8)
    f = f[: len(f) // (W * H) * W * H].reshape(-1, H, W).astype(np.float32)
    if len(f) < 3:
        raise RuntimeError("video has fewer than 3 frames")
    return np.abs(np.diff(f, axis=0)).mean(axis=(1, 2)), f.mean(axis=(1, 2))

def scan(video, fps=30, still_s=2.5, still_eps=0.15, tail_s=5):
    d, lum = frame_diffs(video, fps)
    first = float(d[:fps].mean()); rest = float(np.median(d[fps:])) if len(d) > fps else 0.0
    # flash: luma jumps and comes back within 3 frames (hard cuts do not come back)
    flashes = []
    for i in range(1, len(lum) - 3):
        up = lum[i] - lum[i - 1]
        if abs(up) > 6 and min(abs(lum[i + k] - lum[i - 1]) for k in (1, 2, 3)) < abs(up) * 0.25:
            flashes.append(round(i / fps, 2))
    still, run = [], 0
    for i, v in enumerate(d):
        run = run + 1 if v < still_eps else 0
        if run == int(still_s * fps):
            t0 = (i - run + 1) / fps
            if t0 < len(lum) / fps - tail_s:   # the end card holds still by design
                still.append(round(t0, 2))
    return {"seconds": round(len(lum) / fps, 2), "first_s_motion": round(first, 2), "median_motion": round(rest, 2),
            "first_vs_rest": round(first / rest, 1) if rest else None, "flash_at_s": flashes, "still_from_s": still}

def main_scan(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit scan", description="Temporal checks: first-second motion, flashes, still stretches.")
    ap.add_argument("video"); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--still", type=float, default=2.5, help="seconds without motion that count as a still stretch")
    a = ap.parse_args(argv)
    r = scan(a.video, a.fps, a.still)
    for k, v in r.items():
        print(f"{k}: {v}")
    return 1 if r["flash_at_s"] or r["still_from_s"] else 0
