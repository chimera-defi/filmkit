# Lantern track per take: hand-read hints every 15 source frames, refined to the bright-core centroid in a 90 px window.
# Run from the film folder: python3 shots/FG/track.py  -> shots/FG/art/<take>.track.json ([x, y, r] per source frame, source px 856x1072)
import json, subprocess, numpy as np
from pathlib import Path
w, h = 856, 1072
HINTS = {  # source frame: (x, y, r)
 'c2b': {0: (702, 525, 40), 15: (722, 535, 40), 30: (739, 568, 40), 45: (726, 585, 40), 60: (719, 585, 40), 75: (706, 592, 40), 90: (726, 585, 40), 105: (726, 592, 40), 120: (763, 619, 40)},
 'c3a': {0: (769, 452, 60), 15: (716, 452, 60), 30: (679, 602, 60), 45: (649, 562, 60), 60: (776, 635, 60), 75: (642, 719, 60), 90: (800, 570, 60), 105: (810, 570, 60), 120: (769, 452, 60)},
 'c3b': {0: (500, 665, 360), 15: (480, 635, 360), 30: (590, 615, 360), 45: (505, 615, 360), 60: (500, 665, 360), 75: (480, 660, 360), 90: (590, 650, 360), 120: (590, 650, 360)},
}
for take, hs in HINTS.items():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'shots/FG/art/{take}.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    ks = sorted(hs); out = []
    yy, xx = np.mgrid[0:h, 0:w]
    for n in range(len(fr)):
        hx, hy, hr = [float(np.interp(n, ks, [hs[k][i] for k in ks])) for i in range(3)]
        if take != 'c3b':
            f = fr[n].astype(np.int16); win = np.hypot(xx - hx, yy - hy) < 90
            m = win & (f[..., 0] > 235) & (f[..., 1] > 165) & (f[..., 2] < 140)
            if m.sum() > 40: hx, hy = float(xx[m].mean()), float(yy[m].mean())
        out.append([round(hx, 1), round(hy, 1), hr])
    a = np.array(out); k = np.ones(5) / 5
    for i in range(2): a[:, i] = np.convolve(np.pad(a[:, i], 2, mode='edge'), k, 'valid')
    Path(f'shots/FG/art/{take}.track.json').write_text(json.dumps(a.round(1).tolist()))
    print(take, len(a))
js = 'window.FK.TRACK = ' + json.dumps({t: json.loads(Path(f'shots/FG/art/{t}.track.json').read_text()) for t in HINTS}, separators=(',', ':')) + ';\n'
Path('shots/FG/lib/tracks.js').write_text(js)
