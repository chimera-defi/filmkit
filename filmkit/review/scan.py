"""`filmkit scan`: the temporal checks a single frame cannot show (flashes, a dead opening, still stretches). CPU only."""
import argparse, math, pathlib, subprocess, sys
import numpy as np
from .. import env

W, H, GY, GX = 96, 160, 5, 3   # grey copy and the block grid used for local flashes

def _fps(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                        "-of", "default=nw=1:nk=1", str(video)], capture_output=True, text=True, env=env.clean_env())
    if r.returncode != 0:
        raise RuntimeError(f"video not found or unreadable: {video}")
    try:
        a, b = r.stdout.strip().split("/"); fps = float(a) / float(b)
        if not math.isfinite(fps) or fps <= 0: raise ValueError
        return fps
    except (ValueError, ZeroDivisionError, OverflowError):
        raise RuntimeError(f"no video stream in {video}")

def frame_stats(video):
    """Stream the film once: per-step mean abs luma diff, and the block-mean luma grid per frame. Returns (diffs, blocks, fps)."""
    p = pathlib.Path(video)
    if p.exists() and not p.is_file():
        raise ValueError(f"video is not a regular file: {video}")
    fps = _fps(video)
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video), "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE, env=env.clean_env())
    n, prev, diffs, blocks = W * H, None, [], []
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        f = np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32)
        blocks.append(f.reshape(GY, H // GY, GX, W // GX).mean(axis=(1, 3)))
        if prev is not None:
            diffs.append(float(np.abs(f - prev).mean()))
        prev = f
    p.stdout.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed decoding {video}")
    if not blocks:
        raise RuntimeError("video has no frames")
    return np.array(diffs), np.array(blocks), fps

def scan(video, still_s=2.5):
    still_eps, tail_s, flash_lv = 0.05, 5, 40
    try: ok_still = isinstance(still_s, (int, float)) and not isinstance(still_s, bool) and math.isfinite(still_s) and still_s > 0
    except OverflowError: ok_still = False
    if not ok_still:
        raise ValueError("still seconds must be a positive finite number")
    d, blk, fps = frame_stats(video)
    try: still_frames = max(1, math.ceil(still_s * fps))
    except OverflowError: raise ValueError("still seconds must be a positive finite number")
    k = max(1, int(round(fps))); first = float(d[:k].mean()) if len(d) else 0.0
    rest = float(np.median(d[k:])) if len(d) > k else 0.0
    flashes = []   # a block (or the whole frame) jumps and is back within 6 frames (0.2 s); a hard cut does not come back
    for i in range(1, len(blk) - 1):
        jump = blk[i] - blk[i - 1]
        back = np.abs(blk[i + 1:i + 7] - blk[i - 1]).min(axis=0)
        if np.any((np.abs(jump) > flash_lv) & (back < np.abs(jump) * 0.25)):
            flashes.append(round(i / fps, 2))
    still, run, total = [], 0, len(blk) / fps
    for i, v in enumerate(d):
        run = run + 1 if v < still_eps else 0
        if run == still_frames:
            t0 = (i - run + 1) / fps
            if t0 < total - tail_s:   # the end card holds still by design
                still.append(round(t0, 2))
    return {"seconds": round(total, 2), "fps": round(fps, 2), "first_s_motion": round(first, 2), "median_motion": round(rest, 2),
            "first_vs_rest": round(first / rest, 1) if rest else None, "flash_candidates_s": flashes, "still_from_s": still}

def main_scan(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit scan", description="Temporal checks: first-second motion, flashes, still stretches.")
    ap.add_argument("video")
    ap.add_argument("--still", type=float, default=2.5, help="seconds without motion that count as a still stretch")
    a = ap.parse_args(argv)
    try:
        r = scan(a.video, a.still)
    except (RuntimeError, OSError, ValueError) as e:
        print(f"scan: {e}", file=sys.stderr); return 2
    for k, v in r.items():
        print(f"{k}: {v}")
    return 1 if r["still_from_s"] else 0   # flash candidates are listed, not failed: a hard cut can read as one; confirm on the frame
