#!/usr/bin/env python3
"""frames.py: cut the 12 film-style swatches (assets/styles/*.jpg, 660x495) from frames of our own films. $0, deterministic.
Needs ffmpeg, and PW for the dot-lattice still (rendered from examples/showcase/endmark). Sources: see SRC below."""
import os, subprocess, sys, tempfile
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); os.chdir(HERE)
EX = lambda p: os.path.join(ROOT, 'examples', p)
LT = EX('showcase/lantern_thief_4x5.mp4')
# name: (source file, time in s or None for an image, crop box x0,y0,x1,y1 in source pixels, 4:3)
SRC = {
 'ghibli':    (EX('astra62/the-spirit-train-720p.mp4'), 6,   (320, 120, 960, 600)),
 'flat':      (LT, 12,   (0, 330, 1080, 1140)),
 'painted':   (LT, 22,   (0, 250, 1080, 1060)),
 'action':    (LT, 30,   (0, 50, 1080, 860)),
 'shader':    (LT, 40,   (0, 350, 1080, 1160)),
 'photoreal': (LT, 45,   (0, 280, 1080, 1090)),
 'scifi':     (EX('clean_sweep/clean-sweep-720p.mp4'), 12, (160, 0, 1120, 720)),
 'matchcut':  ('MONTAGE', None, None),  # Jupiter, Sun, a coin and the clay lantern, one circle
 'clay':      (LT, 2.4,  (0, 60, 1080, 870)),
 'dots':      ('DOTS', None, (330, 0, 810, 360)),
 'vox':       (os.path.join(ROOT, 'docs/img/vox_cold.jpg'), None, (560, 60, 1240, 570)),
 'paper':     (os.path.join(ROOT, 'docs/img/paper_theatre.jpg'), None, (300, 40, 600, 265)),
}
os.makedirs('assets/styles', exist_ok=True)
tmp = tempfile.mkdtemp(prefix='styles_')
for name, (src, t, box) in SRC.items():
    if src == 'MONTAGE':
        im = Image.new('RGB', (660, 495))
        for k, tt in enumerate((0.2, 0.8, 1.4, 2.4)):
            png = os.path.join(tmp, f'm{k}.png'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(tt), '-i', LT, '-frames:v', '1', png], check=True)
            im.paste(Image.open(png).convert('RGB').crop((0, 130, 1080, 940)).resize((330, 248), Image.LANCZOS), ((k % 2) * 330, (k // 2) * 247))
        im.save(f'assets/styles/{name}.jpg', quality=88, optimize=True); print(name, im.size); continue
    if src == 'DOTS':
        png = os.path.join(tmp, 'dots.png'); subprocess.run(['node', os.path.join(ROOT, 'filmkit/canvas/render.js'), '--project', EX('showcase/endmark'), '--still', png, '--t', '3'], check=True, capture_output=True); src = png
    elif t is not None:
        png = os.path.join(tmp, name + '.png'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', png], check=True); src = png
    im = Image.open(src).convert('RGB').crop(box).resize((660, 495), Image.LANCZOS)
    im.save(f'assets/styles/{name}.jpg', quality=88, optimize=True); print(name, im.size)
for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
os.rmdir(tmp)
