"""Shot A: Jupiter, Sun, silver coin, circle locked, black outside 1.08 x radius, push 1.00-1.06.
Run from the film folder: PYTHONPATH=<kit> python3 shots/A/build.py"""
import subprocess, sys, pathlib, shutil, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.environ['KIT'], 'skills/match-cut/scripts'))
import matchcut as mc
W, H, FPS = 1080, 1350, 24
HOLDS = [24, 22, 16]                    # 1.0 / 0.9 / 0.7 s at 24 fps (62 frames = 2.58 s; 2.6 s is not a whole frame count)
SRC = [('art/opening/03_jupiter.jpg', None, 1.08, 1.0), ('art/opening/02_sun.jpg', (522, 515, 400), 1.08, 1.9), ('art/opening/05_coin_silver.jpg', None, 1.0, 1.0)]  # file, circle, mask radius x r, gain (coin: 1.0 keeps its white field out)
TR = 0.34 * W
imgs = []
for f, circ, mr, gain in SRC:
    im = mc.load(pathlib.Path(f)); c = circ or mc.detect_circle(im)[:3]
    imgs.append((im, c, mr, gain)); print(f, c)
tmp = pathlib.Path('build/v4/A_tmp'); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
N = sum(HOLDS); yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - W / 2, yy - H / 2)
f = 0
for (im, c, mr, gain), n in zip(imgs, HOLDS):
    for i in range(n):
        z = 1 + 0.06 * f / (N - 1)
        fr = np.asarray(mc.align(im, c, (W, H), W / 2, H / 2, TR * z)).copy()
        k = np.clip((mr * TR * z - d) / 3 + .5, 0, 1)[..., None]      # 3 px soft edge, black outside
        Image.fromarray((np.clip(fr * gain, 0, 255) * k).astype(np.uint8)).save(tmp / f'f{f:04d}.png'); f += 1
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', str(tmp / 'f%04d.png'), '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p', '-crf', '12', '-preset', 'slow', 'build/v4/A.mp4'], check=True)
shutil.rmtree(tmp)
