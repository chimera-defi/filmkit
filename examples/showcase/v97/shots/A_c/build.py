"""Shot A_c: 13 round things on one locked circle, accelerating cuts, punch + flash. B_c = B unchanged.
Run from the film folder: KIT=<kit> python3 shots/A_c/build.py"""
import subprocess, sys, pathlib, shutil, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.environ['KIT'], 'skills/match-cut/scripts'))
import matchcut as mc
W, H = 1080, 1350
R = 'art/rounds/r_%s.png'
# name, file, circle (None = detect, 'bbox' = from bright-pixel bbox), mask x r, gain, frames
SRC = [('jupiter','art/opening/03_jupiter.jpg',None,1.08,1.0,7), ('moon',R%'moon','bbox',1.06,1.0,6), ('eye',R%'eye','bbox',1.04,1.0,6),
 ('citrus',R%'citrus','bbox',1.04,1.0,5), ('vinyl',R%'vinyl','bbox',1.04,1.0,5), ('sun','art/opening/02_sun.jpg',(522,515,400),1.08,1.9,5),
 ('clock',R%'clock','bbox',1.04,1.0,4), ('cat',R%'cat','bbox',1.04,1.0,4), ('lens',R%'lens','bbox',1.04,1.0,4),
 ('pizza',R%'pizza','bbox',1.04,1.0,4), ('mars',R%'planet','bbox',1.06,1.0,4), ('eclipse',R%'eclipse',None,1.5,1.0,3), ('coin','art/opening/05_coin_silver.jpg',None,1.0,1.0,5)]
assert sum(s[5] for s in SRC) == 62
def bbox_circle(im):
    g = np.asarray(im.convert('L'), float) > 45
    ys, xs = np.nonzero(g); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    return ((x0 + x1) / 2, (y0 + y1) / 2, ((x1 - x0) + (y1 - y0)) / 4)
TR = 0.34 * W; yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - W / 2, yy - H / 2)
tmp = pathlib.Path('build/v4/A_c_tmp'); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
f = 0
for name, fn, circ, mr, gain, n in SRC:
    im = mc.load(pathlib.Path(fn))
    c = bbox_circle(im) if circ == 'bbox' else (circ or mc.detect_circle(im)[:3])
    print(name, [round(float(v), 1) for v in c])
    for i in range(n):
        z = 1 + 0.06 * (1 - (1 - i / max(n - 1, 1)) ** 2)           # punch 1.00 -> 1.06 inside each hold (ease out)
        fr = np.asarray(mc.align(im, c, (W, H), W / 2, H / 2, TR * z), float).copy()
        k = np.clip((mr * TR * z - d) / 3 + .5, 0, 1)[..., None]
        out = np.clip(fr * gain, 0, 255) * k
        if i == 0 and f > 0: out = out + (255 - out) * 0.30 * k          # flash on the hard cut
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(tmp / f'f{f:04d}.png'); f += 1
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i',str(tmp/'f%04d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','12','-preset','slow','-an','build/v4/A_c.mp4'], check=True)
shutil.copy('build/v4/B.mp4', 'build/v4/B_c.mp4')
