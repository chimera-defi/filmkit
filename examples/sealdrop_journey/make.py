#!/usr/bin/env python3
# /// script
# dependencies = ["pillow", "pillow-heif", "numpy", "requests"]  # numpy, requests: the `filmkit image edit` subprocess runs in this env
# ///
"""make.py [--src IMG_DIR] [--land LAND.svgpath]: die-cut the painted objects into assets/o/, write schedule.json, data.js, timeline.json, manifest.json.
The source art is read-only and stays out of git (assets/ is ignored). Twelve stops, one hero + two small objects each, then a wall of all objects."""
import json, math, os, sys, random, glob, io, zipfile, hashlib, shutil, subprocess
from PIL import Image, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); ORIG = os.getcwd()
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
KIT_REPO = os.path.abspath(os.path.join(HERE, '../..'))
PHOTO_EXT = ('.jpg', '.jpeg', '.png', '.heic', '.webp')

def photo_mode(photos_arg, work_arg, style):
    if style not in ('anime', 'none'): raise SystemExit(f'make.py: unknown --style {style!r} (anime|none)')
    try:
        from pillow_heif import register_heif_opener
        register_heif_opener()
    except ImportError:
        raise SystemExit('make.py: pillow-heif is required for photo mode')
    src = photos_arg if os.path.isabs(photos_arg) else os.path.abspath(os.path.join(ORIG, photos_arg))
    if work_arg:
        work = work_arg if os.path.isabs(work_arg) else os.path.abspath(os.path.join(ORIG, work_arg))
    else:
        base = os.path.dirname(src) if os.path.isdir(src) else os.path.dirname(os.path.abspath(src))
        stem = os.path.basename(src) if os.path.isdir(src) else os.path.splitext(os.path.basename(src))[0]
        work = os.path.join(base, stem + '_work')
        if work == KIT_REPO or work.startswith(KIT_REPO + os.sep):
            work = os.path.join('/tmp', 'sealdrop_journey_' + stem + '_work')
    work = os.path.abspath(work)
    if work == KIT_REPO or work.startswith(KIT_REPO + os.sep):
        raise SystemExit(f'make.py: --work must not be inside the repo: {work}')
    for d in ('inputs', 'plate_cache', 'assets/p', 'shots', 'out'):
        os.makedirs(os.path.join(work, d), exist_ok=True)
    entries = []
    if os.path.isdir(src):
        for name in sorted(os.listdir(src)):
            f = os.path.join(src, name)
            if os.path.isfile(f) and name.lower().endswith(PHOTO_EXT) and not name.startswith('._'):
                entries.append((name, lambda f=f: open(f, 'rb').read()))
    elif os.path.isfile(src) and src.lower().endswith('.zip'):
        z = zipfile.ZipFile(src)
        for info in sorted(z.infolist(), key=lambda i: i.filename):
            base = os.path.basename(info.filename)
            if (not info.is_dir() and base.lower().endswith(PHOTO_EXT) and not base.startswith('._')
                    and '__MACOSX' not in info.filename.split('/')):
                entries.append((base, lambda n=info.filename, z=z: z.read(n)))
    else:
        raise SystemExit(f'make.py: --photos must be a folder or .zip: {src}')
    if not entries:
        raise SystemExit(f'make.py: no photos found in {src}')
    def capture(im):
        try:
            ex = im.getexif()
            for tag in (36867, 36868, 306):
                v = ex.get(tag)
                if not v:
                    try: v = ex.get_ifd(0x8769).get(tag)
                    except Exception: v = None
                if v: return str(v).strip()
        except Exception:
            pass
        return None
    photos = []; seen = set()
    for name, read in entries:
        data = read()
        sha = hashlib.sha256(data).hexdigest()
        if sha in seen: continue  # the same file under two names is one photo
        seen.add(sha)
        im = Image.open(io.BytesIO(data))
        ts = capture(im)
        im = ImageOps.exif_transpose(im).convert('RGB')
        inp = os.path.join(work, 'inputs', sha + '.png')
        if not os.path.exists(inp): im.save(inp)
        photos.append(dict(name=name, sha=sha, ts=ts, w=im.width, h=im.height, input=inp))
    photos.sort(key=lambda p: (0, p['ts'], p['name']) if p['ts'] else (1, p['name'], p['name']))
    env = dict(os.environ); env['PYTHONPATH'] = KIT_REPO + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    plates = []
    for k, p in enumerate(photos):
        if style == 'anime':
            cached = os.path.join(work, 'plate_cache', p['sha'] + '.png')
            if not os.path.exists(cached):
                prompt = (f'Paint this travel photo as an anime-style illustration. Keep the people and the composition '
                          f'as they are. Match the input aspect ratio ({p["w"]}x{p["h"]}).')
                sizes = ('9:16', '2:3', '3:4', '4:5', '1:1', '5:4', '4:3', '3:2', '16:9')
                size = min(sizes, key=lambda s: abs(math.log(p['w'] / p['h'] * int(s.split(':')[1]) / int(s.split(':')[0]))))
                r = subprocess.run(['python3', '-m', 'filmkit', 'image', 'edit', p['input'], prompt, cached, '--size', size], env=env)
                if r.returncode != 0 or not os.path.exists(cached):
                    print(f'photos {len(photos)}, plates {len(plates)}')
                    raise SystemExit(1)
            plate_src = cached
        else:
            plate_src = p['input']
        dst = os.path.join(work, 'assets', 'p', f'photo_{k:03d}.png')
        shutil.copyfile(plate_src, dst)
        plates.append(f'assets/p/photo_{k:03d}.png')
    print(f'photos {len(photos)}, plates {len(plates)}')
    if len(photos) != len(plates): raise SystemExit(1)
    W, H = 1080, 1350
    n = len(photos); per = round(max(1.2, min(3.2, 12.0 / n)), 2)
    t = 0.0; sched_photos = []
    for k in range(n):
        sched_photos.append(dict(art=f'photo_{k:03d}', t=round(t, 2), d=per)); t += per
    t_end = round(t, 2); dur = round(t + 3.5, 2)  # the end card takes the last 3.5 s, after the last photo
    sched = dict(mode='photo', W=W, H=H, photos=sched_photos, n=n, title=f'{n} PHOTOS', end=t_end, dur=dur, tWall=0, tLine=0)
    json.dump(sched, open(os.path.join(work, 'schedule.json'), 'w'))
    open(os.path.join(work, 'data.js'), 'w').write('window.SD = ' + json.dumps(sched) + ';\nwindow.LAND = "";\n')
    lines = ["Photos: the traveller's"]
    if style == 'anime': lines.append('Drawings: GPT Image 2')
    lines.append('Camera and sound: made in code')
    json.dump({"fps": 30, "w": W, "h": H, "duration": dur,
               "shots": [{"id": "main", "start": 0, "end": dur, "draw": "shots/main.js", "in": {"type": "cut"}}], "cues": {},
               "end_fade": {"start": round(dur - .4, 2), "dur": .4},
               "endcard": {"seconds": 3.5, "lines": lines}}, open(os.path.join(work, 'timeline.json'), 'w'))
    json.dump({"helpers": [], "images": {p['art']: {"file": f} for p, f in zip(sched_photos, plates)},
               "cycles": {}, "clips": {}, "libs": ["data.js"]}, open(os.path.join(work, 'manifest.json'), 'w'))
    shutil.copyfile(os.path.join(HERE, 'shots', 'photo.js'), os.path.join(work, 'shots', 'main.js'))

if '--photos' in sys.argv:
    photo_mode(arg('--photos', None), arg('--work', None), arg('--style', 'anime'))
    sys.exit(0)
os.chdir(HERE)
# Set JOURNEY_KIT for build.sh when the demo art is outside the sibling checkout.
KIT = os.environ.get('JOURNEY_KIT') or os.path.abspath('../../../sealdrop-work/journey-kit')
SRC, LAND = arg('--src', KIT + '/rooms/img'), arg('--land', KIT + '/land.svgpath')
W, H = 1080, 1350

STOPS = [  # country, name, lon, lat (a city), hero, two small objects
 ('US', 'UNITED STATES', -122.4, 37.8, 'us-mug', 'us-key', 'us-mustard'),
 ('CA', 'CANADA', -79.4, 43.7, 'ca-tin', 'ca-mitten', 'ca-mug'),
 ('IS', 'ICELAND', -21.9, 64.1, 'is-sweater', 'is-pony', 'is-thermos'),
 ('NL', 'NETHERLANDS', 4.9, 52.4, 'nl-clogs', 'nl-tulip', 'nl-cargo'),
 ('DE', 'GERMANY', 13.4, 52.5, 'de-pretzel', 'de-beer', 'de-ticket'),
 ('FR', 'FRANCE', 2.35, 48.9, 'fr-espresso', 'fr-cheese', 'fr-pigeon'),
 ('JO', 'JORDAN', 35.9, 31.95, 'jo-tea', 'jo-keffiyeh', 'jo-camel-1'),
 ('AE', 'UNITED ARAB EMIRATES', 55.3, 25.2, 'ae-dallah', 'ae-dates', 'ae-glasses'),
 ('IN', 'INDIA', 77.2, 28.6, 'in-rickshaw', 'in-tiffin', 'in-lamp'),
 ('TH', 'THAILAND', 100.5, 13.75, 'th-tuktuk', 'th-rice', 'th-longtail'),
 ('CN', 'CHINA', 116.4, 39.9, 'cn-knot', 'cn-bottle', 'cn-cups'),
 ('AR', 'ARGENTINA', -58.4, -34.6, 'ar-mate', 'ar-wine', 'ar-pitcher'),
]
def diecut(src, dst, side, border):
    im = Image.open(src).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    s = side / max(im.size); im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    pad = border * 2; base = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); base.paste(im, (pad, pad), im)
    a = base.getchannel('A').point(lambda v: 255 if v > 8 else 0)
    cut = a.filter(ImageFilter.MaxFilter(2 * border + 1)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 128 else 0)
    out = Image.new('RGBA', base.size, (0, 0, 0, 0)); out.paste((248, 243, 230, 255), (0, 0), cut); out.alpha_composite(base); out.save(dst, optimize=True)

os.makedirs('assets/o', exist_ok=True)
ids = sorted(os.path.basename(f)[:-5] for f in glob.glob(SRC + '/*.webp'))
for i in ids:
    if not os.path.exists(f'assets/o/{i}.png'): diecut(f'{SRC}/{i}.webp', f'assets/o/{i}.png', 430, 14)
size = {i: Image.open(f'assets/o/{i}.png').size for i in ids}

# time: each stop gets a camera move (ends at its t), then hero, then the two small ones; stops shorten as the film speeds up
D = [round(4.4 - 2.3 * (k / 11) ** .8, 2) for k in range(12)]
t = 0.0; stops = []
def px(lon, lat): return [(lon + 180) * 10, (84 - lat) * 10]
for k, (cc, nm, lon, lat, hero, a, b) in enumerate(STOPS):
    x, y = px(lon, lat); d = D[k]; f = d / 4.4
    objs = [dict(art=hero, t=round(t + .05, 2) if k else -1.0, dx=0, dy=-250, w=440, rot=-3 + 6 * (k % 2)),
            dict(art=a, t=round(t + .05 + (.25 if k == 0 else max(.4, d * .14)), 2), dx=-290, dy=290, w=300, rot=-8 + (k % 3) * 2),
            dict(art=b, t=round(t + .05 + (.5 if k == 0 else max(.75, d * .27)), 2), dx=290, dy=310, w=300, rot=7 - (k % 3) * 2)]
    stops.append(dict(cc=cc, name=nm, x=x, y=y, t=round(t, 2), d=d, objs=objs)); t += d
T_WALL = round(t + .3, 2)
used = [o['art'] for s in stops for o in s['objs']]
order = used + [i for i in ids if i not in used]
rnd = random.Random(11); wall = []; tt = T_WALL + .02
cols, rows = 7, 10
cell = 1.0
for n, art in enumerate(order[:cols * rows]):
    r, c = divmod(n, cols); c = c if r % 2 == 0 else cols - 1 - c
    w0, h0 = size[art]; sc = min(168 / max(w0, h0), 1.0) * (1.0 if max(w0, h0) > 200 else 1)
    wall.append(dict(art=art, t=round(tt, 2), x=round(W * (c + .5) / cols + rnd.uniform(-14, 14) + (r % 2) * 10 - 5), y=round(H * (.075 + .665 * r / (rows - 1)) + rnd.uniform(-10, 10)),
                     w=round(w0 * sc * (1 + rnd.uniform(-.05, .12))), rot=round(rnd.uniform(-9, 9), 1)))
    tt += .06 if n < 14 else .045 if n < 40 else .03
ts = [w['t'] for w in wall]; byd = sorted(range(len(wall)), key=lambda i: math.hypot(wall[i]['x'] - W / 2, wall[i]['y'] - H * .38) + rnd.uniform(-60, 60))
for rank, i in enumerate(byd): wall[i]['t'] = ts[rank]   # the wall bursts outward from the middle
wall.sort(key=lambda w: w['t'])
T_LINE = round(tt + .5, 2); T_END = round(T_LINE + 2.8, 2); DUR = round(T_END + 3.5, 2)
sched = dict(W=W, H=H, stops=stops, wall=wall, tWall=T_WALL, tLine=T_LINE, end=T_END, dur=DUR)
json.dump(sched, open('schedule.json', 'w'))
land = ' '.join(open(LAND).read().split())
open('data.js', 'w').write('window.SD = ' + json.dumps(sched) + ';\nwindow.LAND = ' + json.dumps(land) + ';\n')
json.dump({"fps": 30, "w": W, "h": H, "duration": DUR, "shots": [{"id": "main", "start": 0, "end": DUR, "draw": "shots/main.js", "in": {"type": "cut"}}], "cues": {},
           "end_fade": {"start": round(DUR - .4, 2), "dur": .4},
           "endcard": {"seconds": 3.5, "lines": ["Directed by Iris: Claude Sonnet 5.5", "Painted objects: GPT Image 2", "Map, camera and sound: made in code"]}}, open('timeline.json', 'w'))
arts = sorted(set(used) | {w['art'] for w in wall})
json.dump({"helpers": [], "images": {a: {"file": f'assets/o/{a}.png'} for a in arts}, "cycles": {}, "clips": {}, "libs": ["data.js"]}, open('manifest.json', 'w'))
print('stops', len(stops), 'wall', len(wall), 'dur', DUR, 'tWall', T_WALL)
