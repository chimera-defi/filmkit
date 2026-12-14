#!/usr/bin/env python3
"""make.py [--dir D] [--no-endcard]: val-eth-explainer, 89s, 12 shots, 854x480 16:9 480p"""
import json, os, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv
D = A[A.index('--dir') + 1] if '--dir' in A else 'build'
NO_ENDCARD = '--no-endcard' in A
NO_CAPTION = '--no-caption' in A

O, B, G, M, V, C = '#ff5a1f', '#1f43c9', '#2fb36d', '#f2c230', '#6a3fd0', '#ff6f61'

SHOTS = [
    ('s01', 7,  "Your Validator Keys|0x00 · 0x01 · 0x02", O),
    ('s02', 7,  "An elliptic curve: easy forward,|hard to reverse", B),
    ('s03', 7,  "Three curves. Three jobs.|BN254 ≠ BLS12-381 ≠ secp256k1", G),
    ('s04', 7,  "0x00 / 0x01 / 0x02 are|WITHDRAWAL PREFIXES — not keys, not curves", M),
    ('s05', 7,  "0x00 → 0x01: one message,|no exit required", B),
    ('s06', 7,  "0x01 → 0x02: compounding rewards|AND prerequisite for PQ keys (EIP-8483)", G),
    ('s07', 7,  "Drake Dec 3: AI-found classical attack.|BN254 worst. BLS12-381 exposed. No CRQC yet.", V),
    ('s08', 7,  "With PQ: ~700k validators × 3 KB =|impossible blocks. Fewer validators = network health.", C),
    ('s09', 7,  "ETH PQ plan: leanXMSS + EIP-8530.|PQ-Orbit: 6,144 finality validators (draft).", O),
    ('s10', 7,  "Not 0x00 is the firm PQ rule.|0x01 or 0x02 → register PQ key (EIP-8483 / #5975).", M),
    ('s11', 7,  "No emergency. No fork date.|Check, migrate, done.", G),
    ('s12', 7,  "Primary sources.|Drake · Preston · chaskin · donnoh · Guillemet", C),
]

TAIL = 0 if NO_ENDCARD else 5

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

data = dict(shots=shots, bpm=120, dur=DUR, end=END)
with open(os.path.join(D, 'schedule.json'), 'w') as f:
    json.dump(data, f, indent=2)
with open(os.path.join(D, 'data.js'), 'w') as f:
    f.write('window.FILM = ' + json.dumps(data) + ';\n')
    if NO_CAPTION:
        f.write('window.FK_NO_CAPTION = true;\n')

timeline = {
    "fps": 30,
    "w": 854,
    "h": 480,
    "duration": DUR,
    "shots": [{"id": "film", "start": 0, "end": DUR, "draw": "shots/film.js", "in": {"type": "cut"}}],
    "cues": {},
    "end_fade": {"start": DUR - 0.4, "dur": 0.4},
}
if TAIL > 0:
    timeline["endcard"] = {
        "seconds": TAIL,
        "lines": [
            "Ethereum Validator Keys — Iris/FilmKit",
            "Facts: ethereum.org, EIP-7251, pq.ethereum.org",
        ],
    }

with open(os.path.join(D, 'timeline.json'), 'w') as f:
    json.dump(timeline, f, indent=2)

scn = sorted(f[:-3] for f in os.listdir('scenes') if f.endswith('.js') and f[:-3] in {s[0] for s in SHOTS})
manifest = {
    "helpers": ["endcard"] if TAIL > 0 else [],
    "libs": ["data.js", "lib/kit.js"] + [f"scenes/{s}.js" for s in scn],
    "images": {},
    "cycles": {},
    "clips": {},
}
with open(os.path.join(D, 'manifest.json'), 'w') as f:
    json.dump(manifest, f, indent=2)

# Write a scene loader that injects all scene scripts
scene_loads = '\n'.join(f"  await load(document.createElement('script'), '/scenes/{s}.js');" for s in scn)
print(f"Built {D}/: {len(shots)} shots × 7s = {END}s content + {TAIL}s endcard = {DUR}s total")
print(f"Scenes: {', '.join(scn)}")
