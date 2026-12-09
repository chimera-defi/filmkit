#!/usr/bin/env python3
"""make.py [--dir D] [--no-endcard]: build timeline.json, manifest.json, data.js, schedule.json for Chapter B (Roth/Subspace/Skolem, 55s, 4:5)."""
import json, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv
D = A[A.index('--dir') + 1] if '--dir' in A else 'build'
NO_ENDCARD = '--no-endcard' in A

O, G, R, B, V, M = '#ff5a1f', '#2fb36d', '#ff6f61', '#1f43c9', '#6a3fd0', '#f2c230'

SHOTS = [
    ('r01', 'How close can a fraction|get to √2?', O),
    ('r02', 'Infinitely many fractions|beat 1/q²', B),
    ('r03', 'Nudge exponent to 2+ε:|the crowd suddenly stops', G),
    ('r04', 'Roth proved "finitely many"|— never where they stop', M),
    ('r05', 'Effective Roth claims|an explicit stop sign', O),
    ('r06', 'Ridout: fix the primes|and the wall drops to 1+ε', V),
    ('r07', 'Lift to many dimensions:|the Subspace Theorem', B),
    ('r08', "Skolem's Problem:|will a recurrence hit zero?", M),
    ('r09', 'Effective Subspace gives N₀:|check up to N₀ and stop', G),
    ('r10', 'Posted in Lean:|claimed, proofs still sorry', R),
]

SEC = 5.0
TAIL = 0.0 if NO_ENDCARD else 5.0
END = SEC * len(SHOTS)          # 50.0 s body
DUR = END + TAIL                # 55.0 s default, 50.0 s with --no-endcard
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
data = dict(shots=shots, bpm=BPM, dur=DUR, end=END, no_endcard=NO_ENDCARD)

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
}
if not NO_ENDCARD:
    timeline["end_fade"] = {"start": DUR - 0.4, "dur": 0.4}
    timeline["endcard"] = {
        "seconds": TAIL,
        "lines": [
            "Effective Roth, Ridout & Subspace → Skolem",
            "Scenes and sound: Gemini 4 Neon, made in code",
        ],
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

print(f"{D} ok: {DUR}s (endcard={not NO_ENDCARD}), {len(shots)} scenes ({scn})")
