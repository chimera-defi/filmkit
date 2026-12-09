#!/usr/bin/env python3
"""make.py [--dir D] [--no-endcard]: build timeline.json, manifest.json, data.js, schedule.json in D (default build/) for Chapter C (Vojta & Bombieri-Lang, 59s / 55s, 4:5)."""
import json, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv
D = A[A.index('--dir') + 1] if '--dir' in A else 'build'
NO_ENDCARD = '--no-endcard' in A

O, G, R, B, V, M = '#ff5a1f', '#2fb36d', '#ff6f61', '#1f43c9', '#6a3fd0', '#f2c230'

SHOTS = [
    ('v01', 5, "Above abc sits|Vojta's Conjecture", V),
    ('v02', 5, 'Bottom layer: abc|controls 1D sums', O),
    ('v03', 5, 'Curves with 2+ holes:|finitely many points', B),
    ('v04', 5, 'Old proof: finite.|New claim: a bound.', M),
    ('v05', 5, 'Bombieri-Lang lifts|it to surfaces', G),
    ('v06', 5, 'One height inequality|implies them all', V),
    ('v07', 5, 'abc ⊂ Faltings ⊂|Bombieri-Lang ⊂ Vojta', O),
    ('v08', 5, '12 of the 41 Lean|files live here', B),
    ('v09', 5, 'Shafarevich & Lang-|Silverman follow too', G),
    ('v10', 5, 'Effective — with|Ackermann-size bounds', R),
    ('v11', 5, 'A potential master key|— proofs still sorry', M),
]

TAIL = 0 if NO_ENDCARD else 4
BPM = 120

shots = []
t = 0
for sid, dur, cap, tint in SHOTS:
    shots.append(dict(s=t, e=t + dur, id=sid, cap=cap, tint=tint))
    t += dur

END = t
DUR = END + TAIL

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

data = dict(shots=shots, bpm=BPM, dur=DUR, end=END)
with open(os.path.join(D, 'schedule.json'), 'w') as f:
    json.dump(data, f, indent=2)
with open(os.path.join(D, 'data.js'), 'w') as f:
    f.write('window.FILM = ' + json.dumps(data) + ';\n')

timeline = {
    "fps": 30,
    "w": 1080,
    "h": 1350,
    "duration": DUR,
    "shots": [{"id": "film", "start": 0, "end": DUR, "draw": "shots/film.js", "in": {"type": "cut"}}],
    "cues": {},
    "end_fade": {"start": DUR - 0.35, "dur": 0.35},
}
if TAIL > 0:
    timeline["endcard"] = {
        "seconds": TAIL,
        "lines": [
            "Vojta & Bombieri-Lang: The Master Key Above abc",
            "Scenes and sound: Gemini 4 Neon, made in code",
        ],
    }

with open(os.path.join(D, 'timeline.json'), 'w') as f:
    json.dump(timeline, f, indent=2)

scn = sorted(f[:-3] for f in os.listdir('scenes') if f.endswith('.js') and f[:-3] in {s[0] for s in SHOTS})
manifest = {
    "helpers": [],
    "images": {},
    "cycles": {},
    "clips": {},
    "libs": ["data.js", "lib/kit.js"] + [f"scenes/{s}.js" for s in scn],
}
with open(os.path.join(D, 'manifest.json'), 'w') as f:
    json.dump(manifest, f, indent=2)

print(f"{D} ok: {DUR}s (endcard={TAIL}s), {len(shots)} scenes ({scn})")
