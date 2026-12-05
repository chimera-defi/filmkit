"""Shared helpers for CLEAN SWEEP shot scripts (frozen API: builders use these, never change their signatures).

A shot script is tools/shots/<id>.py with `def frame(t, n) -> np.ndarray (1080, 1920, 3) uint8` where t is seconds
from the shot start and n the frame index; `python3 tools/shots/<id>.py` calls `render(id, frame)` and writes
out/seg/<id>.mp4 (exact frame count from timeline.json). `--still T` writes review/<id>_T.jpg instead.
Run from examples/clean_sweep.
"""
import json, subprocess, sys, pathlib, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 24
ROOT = pathlib.Path(__file__).resolve().parent.parent
TL = json.loads((ROOT / "timeline.json").read_text())
FONT_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_SEMI = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_MONO_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def shot(sid): return next(s for s in TL["shots"] if s["id"] == sid)

@functools.lru_cache(maxsize=64)
def font(path, size): return ImageFont.truetype(path, size)

@functools.lru_cache(maxsize=32)
def load(path, w=None, h=None):
    """RGB or RGBA image from art/ as a float32 array 0..1, optionally resized (cover-fit is the caller's job)."""
    im = Image.open(ROOT / path)
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    if w and h: im = im.resize((w, h), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x

def cam(img, cx, cy, zoom, rot=0.0, out=(W, H)):
    """Crop a camera window from img (H x W x C float 0..1): centre (cx, cy) as fractions of the image, zoom 1 = the
    largest 16:9 window that fits; rot in degrees. Returns out-sized float array. Pure function of its args."""
    ih, iw = img.shape[:2]
    ar = out[0] / out[1]
    bw = min(iw, ih * ar) / zoom; bh = bw / ar
    x0 = cx * iw - bw / 2; y0 = cy * ih - bh / 2
    x0 = min(max(x0, 0), iw - bw); y0 = min(max(y0, 0), ih - bh)
    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if rot:
        pil = pil.rotate(rot, resample=Image.BICUBIC, center=(x0 + bw / 2, y0 + bh / 2))
    pil = pil.transform(out, Image.EXTENT, (x0, y0, x0 + bw, y0 + bh), resample=Image.BICUBIC)
    return np.asarray(pil).astype(np.float32) / 255.0

def over(base, top, x=0, y=0, alpha=1.0):
    """Alpha-composite RGBA float `top` onto RGB float `base` at integer (x, y), in place-safe (returns new)."""
    out = base.copy(); th, tw = top.shape[:2]; bh, bw = base.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + tw, bw), min(y + th, bh)
    if x1 <= x0 or y1 <= y0: return out
    t = top[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (t[..., 3:4] if t.shape[2] == 4 else np.ones_like(t[..., :1])) * alpha
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + t[..., :3] * a
    return out

def text_layer(lines, size, fontpath=FONT_BOLD, fill=(255, 255, 255), spacing=1.15, align="center", tracking=0):
    """RGBA float array holding the text lines, tight-ish box. Use over() to place it."""
    f = font(fontpath, size)
    widths = [f.getlength(l) + tracking * max(len(l) - 1, 0) for l in lines]
    w = int(max(widths) + size); h = int(size * spacing * len(lines) + size * 0.6)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (w - widths[i]) / 2 if align == "center" else size / 2
        y = size * 0.3 + i * size * spacing
        if tracking:
            for ch in l: d.text((x, y), ch, font=f, fill=fill + (255,)); x += f.getlength(ch) + tracking
        else: d.text((x, y), l, font=f, fill=fill + (255,))
    return np.asarray(im).astype(np.float32) / 255.0

def caption(base, line, t, t0=0.0, t1=99.0, size=96, y=None):
    """Trailer card text: whole line, white with a soft dark shadow, centred, fades 0.15 s in and out. Font >= 5 % width."""
    a = ease((t - t0) / 0.15) * ease((t1 - t) / 0.15)
    if a <= 0: return base
    tl = text_layer([line], size, tracking=4)
    sh = np.asarray(Image.fromarray((tl * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
    sh[..., :3] = 0; sh[..., 3] *= 0.85
    th, tw = tl.shape[:2]; x = (W - tw) // 2; yy = (H - th) // 2 if y is None else y
    return over(over(base, sh, x, yy, a), tl, x, yy, a)

def grain(img, n, amt=0.035):
    rng = np.random.default_rng(1000 + n)
    g = rng.normal(0, amt, (H // 2, W // 2, 1)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    return img + g

def vignette(img, k=0.35):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2
    return img * (1 - k * r[..., None])

def clip_frames(path, w=W, h=H):
    """All frames of a video clip as a list of float arrays (cover-fit to w x h). Cached on disk is the caller's job."""
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(ROOT / path)], capture_output=True, text=True, check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / path), "-vf",
                          f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return [f.astype(np.float32) / 255.0 for f in a]

def to_u8(img): return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)

def render(sid, frame):
    s = shot(sid); n_frames = s["frames"]
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1]); n = int(round(t * FPS))
        (ROOT / "review").mkdir(exist_ok=True)
        Image.fromarray(to_u8(frame(t, n))).save(ROOT / "review" / f"{sid}_{t:.2f}.jpg", quality=90); return
    out = ROOT / s["seg"]; out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                           "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for n in range(n_frames):
        ff.stdin.write(to_u8(frame(n / FPS, n)).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    got = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                          "stream=nb_read_frames", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip()
    assert int(got) == n_frames, (sid, got, n_frames)
    print(sid, "ok", n_frames, "frames ->", out)
