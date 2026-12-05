"""Iris clip-shot helpers: clips stay uint8 in memory; camera moves via PIL on uint8."""
import sys, pathlib, subprocess, math, functools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import *

@functools.lru_cache(maxsize=2)
def frames(path, w=W, h=H):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / path), "-vf",
                          f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

def view(u8, cx=0.5, cy=0.5, zoom=1.0, rot=0.0, dx=0.0, dy=0.0):
    """Camera on a uint8 frame: zoom >= 1 window centred at (cx, cy) plus pixel offset (dx, dy) for shake."""
    im = Image.fromarray(u8); iw, ih = im.size
    bw = min(iw, ih * W / H) / zoom; bh = bw * H / W
    x0 = min(max(cx * iw - bw / 2 + dx * bw / W, 0), iw - bw); y0 = min(max(cy * ih - bh / 2 + dy * bh / H, 0), ih - bh)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, center=(x0 + bw / 2, y0 + bh / 2))
    im = im.transform((W, H), Image.EXTENT, (x0, y0, x0 + bw, y0 + bh), resample=Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0

def shake(t, amp, freq=11.0, seed=0):
    """Smooth pseudo-random handheld offset in pixels."""
    a = math.sin(t * freq * 1.00 + seed) * 0.6 + math.sin(t * freq * 2.31 + seed * 3) * 0.3 + math.sin(t * freq * 4.7 + seed * 7) * 0.1
    b = math.sin(t * freq * 1.37 + seed + 2) * 0.6 + math.sin(t * freq * 2.03 + seed * 5) * 0.3 + math.sin(t * freq * 5.1 + seed) * 0.1
    return amp * a, amp * b

def grade(img, warm=0.0, lift=0.0, sat=1.0):
    if sat != 1.0:
        g = img.mean(axis=2, keepdims=True); img = g + (img - g) * sat
    if warm: img = img * np.array([1 + warm, 1, 1 - warm], np.float32)
    if lift: img = img + lift
    return img

def finish(img, n, vig=0.3):
    return grain(vignette(img, vig), n, 0.02)
