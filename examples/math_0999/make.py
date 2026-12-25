#!/usr/bin/env python3
"""make.py [--dir build]: write build/ (timeline.json, manifest.json, data.js, schedule.json, symlinks) for Why 0.999... = 1 (30 s, 4:5)."""
import json, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv
D = A[A.index('--dir') + 1] if '--dir' in A else 'build'

O, B, M, G, R = '#ff5a1f', '#1f43c9', '#f2c230', '#2fb36d', '#ff6f61'

# (id, duration_s, caption, tint)
SCENES = [
    ('s01', 4.5, 'Why 0.999\u2026 = 1|Three thirds tell it', O),
    ('s02', 4.5, 'One third is|0.333\u2026 forever', B),
    ('s03', 4.5, 'Add another third:|2/3 = 0.666\u2026', M),
    ('s04', 5.5, '3 \u00d7 0.333\u2026 = 0.999\u2026 = 1|They snap together', G),
    ('s05', 7.0, 'The gap keeps shrinking', R),
]
# Caption swapped when the points merge at t = 3.2 s in s05
CAP2 = {'s05': (3.2, 'Gap = 0, same point')}
TAIL = 4.0

t = 0.0
shots = []
for sid, dur, cap, tint in SCENES:
    sh = dict(s=round(t, 3), e=round(t + dur, 3), id=sid, cap=cap, tint=tint)
    if sid in CAP2:
        sh['cap2_at'], sh['cap2'] = CAP2[sid]
    shots.append(sh)
    t += dur
END = round(t, 3)
DUR = round(END + TAIL, 3)

os.makedirs(D, exist_ok=True)
for ln in ('shots', 'lib', 'scenes'):
    dst = os.path.join(D, ln)
    if not os.path.islink(dst):
        os.symlink(os.path.relpath(os.path.abspath(ln), os.path.abspath(D)), dst)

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
        'lines': ['Directed by Iris: Claude Opus 5.5', 'Scenes and sound: Gemini 4 Neon, made in code'],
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
