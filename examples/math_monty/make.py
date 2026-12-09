#!/usr/bin/env python3
"""make.py [--dir build]: write build/ (timeline.json, manifest.json, data.js, schedule.json, symlinks) for Monty Hall (30 s, 4:5)."""
import json, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv
D = A[A.index('--dir') + 1] if '--dir' in A else 'build'

O, B, M, G, R = '#ff5a1f', '#1f43c9', '#f2c230', '#2fb36d', '#ff6f61'

# (id, duration_s, caption, tint)
SCENES = [
    ('s01', 4.5, 'You pick Door 1|1/3 here, 2/3 in the other two', O),
    ('s02', 6.0, 'Host opens a goat door|All 2/3 collapses onto Door 2', G),
    ('s03', 6.0, 'Host opens 98 goat doors|99% vs 1% — obviously switch!', M),
    ('s04', 4.0, 'You only lose by switching|if you picked the car first', B),
    ('s05', 4.5, 'Switching doubles your odds|Every single time', G),
]
TAIL = 5.0

t = 0.0
shots = []
for sid, dur, cap, tint in SCENES:
    shots.append(dict(s=round(t, 3), e=round(t + dur, 3), id=sid, cap=cap, tint=tint))
    t += dur
END = round(t, 3)
DUR = round(END + TAIL, 3)

os.makedirs(D, exist_ok=True)
abs_d = os.path.abspath(D)
for ln in ('shots', 'lib', 'scenes'):
    dst = os.path.join(D, ln)
    if os.path.islink(dst):
        os.unlink(dst)
    os.symlink(os.path.relpath(os.path.abspath(ln), abs_d), dst)

data = dict(shots=shots, bpm=120, dur=DUR, end=END)
json.dump(data, open(f'{D}/schedule.json', 'w'), indent=2)
open(f'{D}/data.js', 'w').write('window.FILM = ' + json.dumps(data) + ';\n')

timeline = {
    'fps': 30,
    'w': 1080,
    'h': 1350,
    'duration': DUR,
    'shots': [{'id': 'film', 'start': 0, 'end': DUR, 'draw': 'shots/film.js', 'in': {'type': 'cut'}}],
    'cues': {},
    'end_fade': {'start': round(DUR - 0.4, 3), 'dur': 0.4},
    'endcard': {
        'seconds': TAIL,
        'lines': ['Scenes and sound: Gemini 4 Neon, made in code'],
    },
}
json.dump(timeline, open(f'{D}/timeline.json', 'w'), indent=2)

scn = [sid for sid, _, _, _ in SCENES]
manifest = {
    'helpers': [],
    'images': {},
    'cycles': {},
    'clips': {},
    'libs': ['data.js', 'lib/kit.js'] + [f'scenes/{s}.js' for s in scn],
}
json.dump(manifest, open(f'{D}/manifest.json', 'w'), indent=2)
print(D, 'ok', DUR, 's', len(shots), 'scenes:', scn)
