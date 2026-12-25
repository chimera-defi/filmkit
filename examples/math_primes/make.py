#!/usr/bin/env python3
"""make.py [--dir D]: build timeline.json, manifest.json, data.js, schedule.json in D (default build/) for Math Short B (35s, 4:5)."""
import json, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv
D = A[A.index('--dir') + 1] if '--dir' in A else 'build'
O, G, R, B, V, M = '#ff5a1f', '#2fb36d', '#ff6f61', '#1f43c9', '#6a3fd0', '#f2c230'

SHOTS = [
    ('p01', 'Every whole number|above 1 is made|of primes', O),
    ('p02', 'One unique recipe|for every number', B),
    ('p03', 'Drop the repeats:|that\'s rad(n)', G),
    ('p04', 'Repeats shrink rad.|No repeats? No shrink.', M),
    ('p05', 'Usually rad is huge.|Rarely, it collapses.', V),
    ('p06', '21× smaller than 4375.|That\'s the abc puzzle.', R),
]

SEC = 5
TAIL = 5
DUR = SEC * len(SHOTS) + TAIL   # 35 s
END = DUR - TAIL                # 30 s
BPM = 96

os.makedirs(D, exist_ok=True)
for ln in ('shots', 'lib', 'scenes'):
    p = os.path.join(D, ln)
    target = os.path.relpath(os.path.abspath(ln), os.path.abspath(D))
    if os.path.islink(p):
        if os.readlink(p) != target:
            os.unlink(p)
            os.symlink(target, p)
    elif not os.path.exists(p):
        os.symlink(target, p)

shots = [dict(s=i * SEC, e=(i + 1) * SEC, id=sid, cap=cap, tint=tint)
         for i, (sid, cap, tint) in enumerate(SHOTS)]
data = dict(shots=shots, bpm=BPM, dur=DUR, end=END)

with open(f'{D}/schedule.json', 'w') as f:
    json.dump(data, f, indent=2)
with open(f'{D}/data.js', 'w') as f:
    f.write('window.FILM = ' + json.dumps(data) + ';\n')

timeline = {
    "fps": 30,
    "w": 1080,
    "h": 1350,
    "duration": DUR,
    "shots": [{"id": "film", "start": 0, "end": DUR, "draw": "shots/film.js", "in": {"type": "cut"}}],
    "cues": {},
    "end_fade": {"start": DUR - 0.4, "dur": 0.4},
    "endcard": {
        "seconds": TAIL,
        "lines": [
            "Directed by Iris: Claude Opus 5.5",
            "Every whole number above 1 is made of primes",
            "Scenes and sound: Gemini 4 Neon, made in code",
        ],
    },
}
with open(f'{D}/timeline.json', 'w') as f:
    json.dump(timeline, f, indent=2)

scn = sorted(f[:-3] for f in os.listdir('scenes') if f.endswith('.js') and f[:-3] in {s[0] for s in SHOTS})
manifest = {
    "helpers": [],
    "images": {},
    "cycles": {},
    "clips": {},
    "libs": ["data.js", "lib/kit.js"] + [f"scenes/{s}.js" for s in scn],
}
with open(f'{D}/manifest.json', 'w') as f:
    json.dump(manifest, f, indent=2)

print(f"{D} ok: {DUR}s, {len(shots)} scenes ({scn})")
