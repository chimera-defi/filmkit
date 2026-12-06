#!/usr/bin/env python3
"""ratchet_sheet.py OLD.mp4 NEW.mp4 OUT.png [--old t,t,..] [--new t,t,..] [--w 320]
Same-frame check before a recut ships: one row per pair of times, the approved old cut on the left and the new cut on the right.
Default times are 0,0.5,...,3 s in both; pass --old/--new for the section changes (same count). Look at every row, then list what is worse."""
import subprocess, sys, io
from PIL import Image, ImageDraw
a = sys.argv[1:]; old_f, new_f, out = a[0], a[1], a[2]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
T = lambda s: [float(x) for x in s.split(',')]
default = '0,0.5,1,1.5,2,2.5,3'
to, tn, w = T(opt('--old', default)), T(opt('--new', default)), int(opt('--w', 320))
assert len(to) == len(tn), 'same number of old and new times'
def frame(f, t):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f, '-frames:v', '1', '-vf', f'scale={w}:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(r)).convert('RGB')
rows = [(frame(old_f, x), frame(new_f, y), x, y) for x, y in zip(to, tn)]
h = rows[0][0].height; sheet = Image.new('RGB', (2 * w + 6, len(rows) * (h + 4)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
for i, (o, n, x, y) in enumerate(rows):
    sheet.paste(o, (0, i * (h + 4))); sheet.paste(n, (w + 6, i * (h + 4))); d.text((4, i * (h + 4) + 3), f'OLD {x:g}s', fill=(255, 255, 0)); d.text((w + 10, i * (h + 4) + 3), f'NEW {y:g}s', fill=(0, 255, 255))
sheet.save(out); print('wrote', out, sheet.size)
