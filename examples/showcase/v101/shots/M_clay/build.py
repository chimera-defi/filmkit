"""Credits clay lantern: one full turntable turn in 4.5 s (108 frames, loops), same grade as shot B. Run from the film folder: python3 shots/M_clay/build.py"""
import subprocess, os, shutil, pathlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
W, H = 1080, 1350
BG = np.array([17, 17, 20], float)
turn = [f'art/sculpt/turntable/{i:04d}.png' for i in range(36)]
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
N = 108
tmp = pathlib.Path('build/v4/Mc_tmp'); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
for i in range(N):
    v = 36 * i / N; a, b = int(v) % 36, (int(v) + 1) % 36; f = v - int(v)
    fr = grade(load(turn[a]) * (1 - f) + load(turn[b]) * f, v)
    Image.fromarray(fr).save(tmp / f'r{i:03d}.png')
    subprocess.run(['python3', '-m', 'filmkit', 'image', 'finish', str(tmp / f'r{i:03d}.png'), str(tmp / f'f{i:03d}.png'), '--seed', str(i)], check=True, capture_output=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', str(tmp / 'f%03d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                '-crf', '12', '-preset', 'slow', 'build/v4/M_clay.mp4'], check=True)
os.makedirs('build/v4/M_stills', exist_ok=True)
for t, i in (('0.0', 0), ('1.5', 36), ('3.0', 72)): shutil.copy(tmp / f'f{i:03d}.png', f'build/v4/M_stills/clay_{t}.png')
shutil.rmtree(tmp)
