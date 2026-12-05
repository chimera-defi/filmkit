#!/usr/bin/env python3
"""make.py [--src DIR_WITH_KEYED_MUGS]: die-cut the 29 mug PNGs, then write v169/ and v916/ (timeline.json, manifest.json,
data.js, symlinks to lib/ shots/ assets/) from items.json. Layout is a seeded snake over a grid so each sticker laps its neighbours."""
import json, math, os, random, sys
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
SRC = sys.argv[sys.argv.index('--src') + 1] if '--src' in sys.argv else None
IT = json.load(open('items.json'))['items']

def diecut(src, dst, side=440, border=15):
    im = Image.open(src).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    s = side / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    pad = border * 2; base = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); base.paste(im, (pad, pad), im)
    a = base.getchannel('A').point(lambda v: 255 if v > 8 else 0)
    cut = a.filter(ImageFilter.MaxFilter(2 * border + 1)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 128 else 0)
    out = Image.new('RGBA', base.size, (0, 0, 0, 0)); out.paste((244, 241, 232, 255), (0, 0), cut); out.alpha_composite(base)
    out.save(dst, optimize=True)

os.makedirs('assets/mugs', exist_ok=True)
if SRC:
    seen = set()
    for it in IT:
        a = it.get('art')
        if a and a not in seen:
            seen.add(a); diecut(os.path.join(SRC, os.path.basename(a)), a)

# times (multiples of 0.2 s, 150 bpm)
def times():
    ts = {'hook': [-0.3, 0.4, 0.8, 1.2, 1.6]}
    ts['tools'] = [2.0 + 0.6 * k for k in range(16)]
    ts['new'] = [11.6 + 0.8 * k for k in range(14)]
    ts['skills'] = [22.8 + 0.6 * k for k in range(7)]
    x = 27.0; l = []
    for k in range(29):
        l.append(round(x, 2)); x += 0.6 if k < 9 else 0.4 if k < 19 else 0.2
    ts['looks'] = l; ts['finish'] = [round(l[-1] + 0.2 + 0.8 * k, 2) for k in range(5)]
    cnt = {}
    for it in IT:
        k = cnt.get(it['stage'], 0); cnt[it['stage']] = k + 1; it['t'] = round(ts[it['stage']][k], 2); it['idx'] = k
    for it in IT: it['n'] = cnt[it['stage']]
    pull = round(ts['finish'][-1] + 0.8, 2); return pull, round(pull + 5.8, 2), round(pull + 10.8, 2)
PULL, END, DUR = times()

def nominal(it):
    if it.get('art'):
        w, h = Image.open(it['art']).size; return w, h
    if it['id'] == 'filmkit': return 760, 460
    if it['stage'] == 'hook': return 400, 400
    return (520, 360) if it['stage'] == 'tools' else (560, 390)

def layout(W, H, cols, sc):
    rnd = random.Random(7); px, py = 0.60, 0.64
    ws = [nominal(i) for i in IT]; mw = sum(w for w, h in ws) / len(ws) * sc; mh = sum(h for w, h in ws) / len(ws) * sc
    rows = math.ceil(len(IT) / cols); P = []
    for i, it in enumerate(IT):
        r, c = divmod(i, cols); c = c if r % 2 == 0 else cols - 1 - c
        x = (c - (cols - 1) / 2) * mw * px + (r % 2) * mw * 0.18; y = (r - (rows - 1) / 2) * mh * py
        x += rnd.uniform(-.14, .14) * mw * px; y += rnd.uniform(-.2, .2) * mh * py
        if i and i % 5 == 0: x, y = P[-1]['x'] * .55 + x * .45, P[-1]['y'] * .55 + y * .45   # a lap-over: lands half on its neighbour
        w, h = ws[i]; b = it.get('big', 1)
        P.append(dict(it, x=round(x), y=round(y), w=round(w * sc * b), h=round(h * sc * b), rot=round(rnd.uniform(-8, 8), 1)))
    P[0]['rot'] = -3
    x0 = min(p['x'] - p['w'] / 2 for p in P); x1 = max(p['x'] + p['w'] / 2 for p in P)
    y0 = min(p['y'] - p['h'] / 2 for p in P); y1 = max(p['y'] + p['h'] / 2 for p in P)
    fit = min(W / (x1 - x0), H / (y1 - y0)) * 0.9
    return dict(items=P, bbox=[x0, y0, x1, y1], fit=round(fit, 3), cx=round((x0 + x1) / 2), cy=round((y0 + y1) / 2))

for name, W, H, cols, sc in [('v169', 1920, 1080, 10, 1.0), ('v916', 1080, 1920, 5, 0.9)]:
    L = layout(W, H, cols, sc); D = name
    os.makedirs(D, exist_ok=True)
    for ln in ('lib', 'shots', 'assets'):
        p = f'{D}/{ln}'
        if not os.path.islink(p): os.symlink(f'../{ln}', p)
    json.dump(dict(L, W=W, H=H, dur=DUR, pull=PULL, end=END), open(f'{D}/schedule.json', 'w'), indent=0)
    open(f'{D}/data.js', 'w').write('window.WALL = ' + open(f'{D}/schedule.json').read() + ';\n')
    json.dump({"fps": 30, "w": W, "h": H, "duration": DUR, "shots": [{"id": "wall", "start": 0, "end": DUR, "draw": "shots/wall.js", "in": {"type": "cut"}}],
               "cues": {}, "end_fade": {"start": round(DUR - 0.4, 2), "dur": 0.4},
               "endcard": {"seconds": 5, "lines": ["Film, code and direction: Claude Sonnet 5.5", "Mug art: GPT Image 2", "Stickers, camera and sound: drawn and synthesised in code"]}}, open(f'{D}/timeline.json', 'w'))
    arts = sorted({i['art'] for i in IT if i.get('art')})
    json.dump({"helpers": [], "images": {a: {"file": a} for a in arts}, "cycles": {}, "clips": {}, "libs": ["data.js", "lib/glyphs.js", "lib/stickers.js"]}, open(f'{D}/manifest.json', 'w'))
    print(D, len(L['items']), 'bbox', L['bbox'], 'fit', L['fit'])
