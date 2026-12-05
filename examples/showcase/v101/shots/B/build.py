"""Shot B: clay lantern, 8 build steps (2-3 frames each) then half a turn (views 0..18 of 36), warm rim, floor shadow, bloom/grain via `filmkit image finish`.
Run from the film folder: KIT=<kit> python3 shots/B/build.py"""
import subprocess, os, shutil, pathlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
W, H = 1080, 1350
BG = np.array([17, 17, 20], float)
steps = [f'shots/B/steps/step_{i:04d}.png' for i in range(0, 15, 2)]
turn = [f'art/sculpt/turntable/{i:04d}.png' for i in range(36)]
HOLD = [3, 2, 3, 2, 2, 3, 2, 2]                    # 19 frames = 0.79 s (about 0.1 s a step)
NT = 34 - sum(HOLD)                                 # 15 frames for the half turn
def load(p, scale=1.0):
    im = Image.open(p).convert('RGB')
    if scale != 1.0:   # step stills use the front camera; the turntable orbit uses 0.8x focal length about (540, 675)
        im = im.resize((int(W * scale), int(H * scale)), Image.LANCZOS); c = Image.new('RGB', (W, H), (17, 17, 20))
        c.paste(im, (int(540 - 540 * scale), int(675 - 675 * scale))); im = c
    return np.asarray(im, float)
def mask_of(a): return (np.abs(a - BG).sum(-1) > 14).astype(float)
fm = mask_of(load(turn[0])); ys = np.nonzero(fm.max(1))[0]; FLOOR_Y = int(ys.max()) + 14
yy, xx = np.mgrid[0:H, 0:W]
# background: a warm pool of light on a dark floor, darker at the corners
d = np.hypot((xx - W / 2) / 700, (yy - 1000) / 520)
bg = np.stack([34 * np.exp(-d**2 * 1.6) + 9, 22 * np.exp(-d**2 * 1.6) + 7, 20 * np.exp(-d**2 * 1.6) + 9], -1)
# floor shadow: soft ellipse under the lantern
sh = np.exp(-(((xx - W / 2) / 250) ** 2 + ((yy - FLOOR_Y) / 38) ** 2) ** 1.0) 
sh = ndimage.gaussian_filter(sh, 14)
bg = bg * (1 - 0.85 * sh[..., None])
def grade(a, ang):
    m = mask_of(a); mb = ndimage.gaussian_filter(m, 1.2)
    lum = a.mean(-1, keepdims=True) / 255
    tint = np.array([1.12, 0.98, 0.84])
    clay = (a * 0.98) * tint
    # rim: band just inside the silhouette, stronger on the side facing the light (right, turning with the lantern)
    er = ndimage.binary_erosion(m > .5, iterations=9)
    band = ndimage.gaussian_filter(((m > .5) & ~er).astype(float), 3)
    side = np.clip((xx - W / 2) / 330, -1, 1) * 0.5 + 0.5
    rim = band * (0.25 + 0.95 * side ** 1.6)
    clay = clay + rim[..., None] * np.array([255, 150, 55]) * 0.9
    out = bg * (1 - mb[..., None]) + clay * mb[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)
frames = []
for p, n in zip(steps, HOLD): frames += [grade(load(p, 0.8), 0)] * n
e = lambda t: t * t * (3 - 2 * t) * .35 + t * .65         # gentle ease, mostly constant speed
for i in range(NT):
    v = 18 * e(i / (NT - 1)); a, b = int(v), min(35, int(v) + 1); f = v - a
    frames.append(grade(load(turn[a]) * (1 - f) + load(turn[b]) * f, v))
tmp = pathlib.Path('build/v4/B_tmp'); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
for i, fr in enumerate(frames):
    Image.fromarray(fr).save(tmp / f'r{i:03d}.png')
    subprocess.run(['python3', '-m', 'filmkit', 'image', 'finish', str(tmp / f'r{i:03d}.png'), str(tmp / f'f{i:03d}.png'), '--seed', str(i)], check=True, capture_output=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', str(tmp / 'f%03d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                '-crf', '12', '-preset', 'slow', 'build/v4/B.mp4'], check=True)
os.makedirs('build/v4/B_stills', exist_ok=True)
for t, i in (('0.1', 2), ('0.5', 12), ('0.9', 21), ('1.3', 31)): shutil.copy(tmp / f'f{i:03d}.png', f'build/v4/B_stills/t{t}.png')
shutil.rmtree(tmp)
