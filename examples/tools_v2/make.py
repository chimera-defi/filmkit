#!/usr/bin/env python3
# /// script
# dependencies = ["pillow"]
# ///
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

# times: outside tools and section changes breathe; inside a section the gaps taper (the film speeds up); the mug looks are a burst.
GAP = {'tools': (.65, .45), 'new': (.5, .32), 'skills': (.5, .32), 'personas': (1.1, .9), 'styles': (.3, .2)}   # gap after the first and the last sticker of a section
BEAT = {'tools': .8, 'new': .7, 'skills': .8, 'personas': .8, 'styles': .7}   # an extra beat between one section and the next
def times():
    ts = {'hook': [-1.0, 0.3, 0.6, 0.9, 1.2]}   # FILMKIT is already down at frame 0
    nxt = 1.8
    for st in ('tools', 'new', 'skills', 'personas', 'styles'):
        n = sum(1 for i in IT if i['stage'] == st); g0, g1 = GAP[st]; ts[st] = []; x = nxt
        for k in range(n):
            ts[st].append(round(x, 2)); x += g0 + (g1 - g0) * k / max(1, n - 1)
        nxt = ts[st][-1] + g1 + BEAT[st]
    x = nxt; l = []
    for k in range(29):
        l.append(round(x, 2)); x += 0.18 if k < 9 else 0.12 if k < 19 else 0.09
    ts['looks'] = l; ts['finish'] = [round(l[-1] + 0.2 + 0.3 * k, 2) for k in range(5)]
    cnt = {}
    for it in IT:
        k = cnt.get(it['stage'], 0); cnt[it['stage']] = k + 1; it['t'] = round(ts[it['stage']][k], 2); it['idx'] = k
    for it in IT: it['n'] = cnt[it['stage']]
    pull = round(ts['finish'][-1] + 0.8, 2); return pull, round(pull + 4.6, 2), round(pull + 9.1, 2)
PULL, END, DUR = times()

def nominal(it):
    if it.get('art'):
        w, h = Image.open(it['art']).size; return w, h
    if it['id'] == 'filmkit': return 760, 460
    if it['stage'] == 'hook': return 400, 400
    if it['stage'] == 'styles': return 500, 400
    if it['stage'] == 'personas': return 420, 420
    return (520, 360) if it['stage'] == 'tools' else (560, 390)

# one block per group (tools stack together, skills together, ...), a small gap between groups, space order = time order
GROUP_COLS = {'hook': 5, 'tools': 7, 'new': 7, 'skills': 7, 'personas': 3, 'styles': 7, 'looks': 7, 'finish': 5}
COLUMNS = {'landscape': [['hook', 'tools', 'new', 'skills'], ['personas', 'styles', 'looks', 'finish']],
           'portrait': [['hook', 'tools', 'new', 'skills', 'personas', 'styles', 'looks', 'finish']]}
OFFSET = {'styles': (.34, .12)}   # styles are just another group, nudged off the grid

def layout(W, H, kind, sc):
    rnd = random.Random(7); px, py = 0.60, 0.64; cols = GROUP_COLS
    ws = [nominal(i) for i in IT]; mw = sum(w for w, h in ws) / len(ws) * sc; mh = sum(h for w, h in ws) / len(ws) * sc
    gap = mh * 0.32; P = [None] * len(IT)
    colw = max(cols[g] for g in cols) * mw * px; x_off = 0
    for col in COLUMNS[kind]:
        y = 0; cx = x_off + colw / 2
        for g in col:
            idx = [i for i, it in enumerate(IT) if it['stage'] == g]; nc = cols[g]; rows = math.ceil(len(idx) / nc)
            ox, oy = OFFSET.get(g, (0, 0)); gx = cx + ox * mw; gy = y + (rows - 1) / 2 * mh * py + oy * mh
            for k, i in enumerate(idx):
                r, c = divmod(k, nc); c = c if r % 2 == 0 else nc - 1 - c
                pg = .85 if g in ('hook', 'finish') else px   # wider spacing: the first stickers and the finish names stay whole
                x = gx + (c - (nc - 1) / 2) * mw * pg + (r % 2) * mw * 0.18; yy = y + r * mh * py
                x += rnd.uniform(-.14, .14) * mw * px; yy += rnd.uniform(-.2, .2) * mh * py + oy * mh
                if k and k % 5 == 0: prev = P[idx[k - 1]]; x, yy = prev['x'] * .55 + x * .45, prev['y'] * .55 + yy * .45   # a lap-over inside the group
                w, h = ws[i]; b = IT[i].get('big', 1)
                P[i] = dict(IT[i], x=round(x), y=round(yy), w=round(w * sc * b), h=round(h * sc * b), rot=round(rnd.uniform(-8, 8), 1))
            if g == 'hook':
                for _ in range(3): rnd.random()   # the hook lost one sticker (3 draws): the rest of the wall keeps its seeded layout
            y += rows * mh * py + gap
        x_off += colw + mw * px * .9
    next(p for p in P if p['id'] == 'filmkit')['rot'] = -3
    x0 = min(p['x'] - p['w'] / 2 for p in P); x1 = max(p['x'] + p['w'] / 2 for p in P)
    y0 = min(p['y'] - p['h'] / 2 for p in P); y1 = max(p['y'] + p['h'] / 2 for p in P)
    fit = min(W / (x1 - x0), H / (y1 - y0)) * (0.93 if kind == 'portrait' else 0.9)   # portrait fills the frame height: no empty band
    return dict(items=P, bbox=[x0, y0, x1, y1], fit=round(fit, 3), cx=round((x0 + x1) / 2), cy=round((y0 + y1) / 2))

for name, W, H, kind, sc in [('v169', 1920, 1080, 'landscape', 1.0), ('v916', 1080, 1920, 'portrait', 0.9)]:
    L = layout(W, H, kind, sc); D = name
    os.makedirs(D, exist_ok=True)
    for ln in ('lib', 'shots', 'assets'):
        p = f'{D}/{ln}'
        if not os.path.islink(p): os.symlink(f'../{ln}', p)
    json.dump(dict(L, W=W, H=H, dur=DUR, pull=PULL, end=END), open(f'{D}/schedule.json', 'w'), indent=0)
    open(f'{D}/data.js', 'w').write('window.WALL = ' + open(f'{D}/schedule.json').read() + ';\n')
    json.dump({"fps": 30, "w": W, "h": H, "duration": DUR, "shots": [{"id": "wall", "start": 0, "end": DUR, "draw": "shots/wall.js", "in": {"type": "cut"}}],
               "cues": {}, "end_fade": {"start": round(DUR - 0.4, 2), "dur": 0.4},
               "endcard": {"seconds": 4.5, "lines": ["Directed by Iris: Claude Sonnet 5.5", "Mug art: GPT Image 2", "Stickers, camera and sound: made in code",
                                       "Style frames from our earlier films: GPT-6.2 Astra, Kling, Seedance, MiniMax Hailuo",
                                       "Shaders and lantern: gokayfem; dot lattice: 0xSero (MIT)"]}}, open(f'{D}/timeline.json', 'w'))
    arts = sorted({i.get('art') or i['swatch'] for i in IT if i.get('art') or i.get('swatch')})
    json.dump({"helpers": [], "images": {a: {"file": a} for a in arts}, "cycles": {}, "clips": {}, "libs": ["data.js", "lib/glyphs.js", "lib/stickers.js"]}, open(f'{D}/manifest.json', 'w'))
    print(D, len(L['items']), 'bbox', L['bbox'], 'fit', L['fit'])
