# Assemble J: chained endless zoom over dream stills + centred dot-ring lantern. usage: assemble.py DREAMDIR OUTFRAMES
import sys, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
D, OUT = sys.argv[1], sys.argv[2]; N, FR = 5, 96; W, Hh = 1080, 1350
st = [Image.open(f'{D}/dream_{k}.png').convert('RGB').resize((W, Hh), Image.LANCZOS) for k in range(N)]
def zoom(im, s):
    w, h = W / s, Hh / s; return im.resize((W, Hh), Image.BICUBIC, box=((W - w) / 2, (Hh - h) / 2, (W + w) / 2, (Hh + h) / 2))
ring = Image.new('RGB', (W, Hh)); d = ImageDraw.Draw(ring); cx, cy = 540, 675
for r, n in ((330, 120), (300, 108), (270, 96)):
    for i in range(n):
        a = 2 * math.pi * i / n; x, y = cx + r * math.cos(a), cy + r * math.sin(a); rr = 7 if r == 330 else 5
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 190, 90))
glow = Image.new('L', (W, Hh)); gd = ImageDraw.Draw(glow); gd.ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=255)
glow = glow.filter(ImageFilter.GaussianBlur(70)); ringg = np.asarray(ring.filter(ImageFilter.GaussianBlur(5)), float)
disc = Image.new('L', (W, Hh)); ImageDraw.Draw(disc).ellipse((cx - 345, cy - 345, cx + 345, cy + 345), fill=255); disc = np.asarray(disc.filter(ImageFilter.GaussianBlur(30)), float)[..., None] / 255
ringa = np.asarray(ring, float); glowa = np.asarray(glow, float)[..., None] / 255
for f in range(FR):
    u = f / FR * N; k = min(int(u), N - 1); p = u - k          # p: 0..1 inside still k; scale 2^p
    a = zoom(st[k], 2 ** p); a = np.asarray(a, float)
    if p > 0.6 and k < N - 1:                                     # dissolve into the next picture (its own zoom restarts at 1x)
        b = np.asarray(zoom(st[k + 1], 2 ** (p - 0.6)), float); t = (p - 0.6) / 0.4; t = t * t * (3 - 2 * t); a = a * (1 - t) + b * t
    a = a * (1 - 0.6 * disc)  # dark seat behind the ring so the lantern reads
    a = a * 0.85 + glowa * np.array([90, 50, 15]) * 0.8                # warm lantern glow at centre
    a = np.maximum(a, ringg * 0.8); a = np.maximum(a * (1 - (ringa.max(-1, keepdims=True) > 0)), ringa) if False else np.maximum(a, ringa)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{OUT}/f{f:03d}.png')
