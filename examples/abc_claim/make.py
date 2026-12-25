#!/usr/bin/env python3
"""make.py [--w 1080]: write v45/ (timeline.json, manifest.json, data.js, schedule.json, symlinks to shots/ lib/ scenes/) for the 75 s abc film (4:5)."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
BPM, DUR, END = 120, 75.0, 71.0   # 3 s = 6 beats; every cut lands on a beat
# (start, end, id, caption, tint): caption is 6 words or fewer, two lines at most ('|' breaks the line)
SHOTS = [
 (0, 3, 's01', 'A master key|for number theory?', '#f2a33a'),
 (3, 6, 's02', 'Dec 7: a claim,|made with Claude', '#3d6fa8'),
 (6, 9, 's03', '41 files state|what is claimed', '#1f9d9a'),
 (9, 12, 's04', 'Proofs posted;|computer check passed.', '#c9573c'),
 (12, 15, 's05', 'Start with|the simplest sum', '#f2a33a'),
 (15, 18, 's06', 'Multiply each prime|once: 66', '#7b5ea7'),
 (18, 21, 's07', 'Claim: c stays|near its primes', '#3a8f6a'),
 (21, 24, 's08', 'One huge|constant, K', '#c9573c'),
 (24, 27, 's09', 'Claimed before.|Still called open.', '#3d6fa8'),
 (27, 30, 's10', 'Goldfeld: the top|unsolved problem', '#f2a33a'),
 (30, 33, 's11', 'Old: finitely many.|No bound.', '#7b5ea7'),
 (33, 36, 's12', 'Claim: here|is a bound', '#3a8f6a'),
 (36, 39, 's13', 'It would find|every point', '#1f9d9a'),
 (39, 42, 's14', 'Would give Fermat|a second proof', '#c9573c'),
 (42, 45, 's15', "Roth's exceptions|would be findable", '#3d6fa8'),
 (45, 48, 's16', "Vojta's is|stronger than abc", '#f2a33a'),
 (48, 51, 's17', 'Will a sequence|ever hit zero?', '#7b5ea7'),
 (51, 54, 's18', 'Claimed: decidable|for any order', '#3a8f6a'),
 (54, 57, 's19', 'Riemann hypothesis|claimed, every field', '#1f9d9a'),
 (57, 60, 's20', 'Encryption?|No link found.', '#c9573c'),
 (60, 63, 's21', 'Some proofs would|lose a condition', '#3d6fa8'),
 (63, 66, 's22', 'Numbers too big|to ever run', '#f2a33a'),
 (66, 71, 's24', 'Proofs posted;|match still open.', '#c9573c'),
]
import sys
A = sys.argv; D = A[A.index('--dir') + 1] if '--dir' in A else 'v45'; ONLY = A[A.index('--only') + 1].split(',') if '--only' in A else None
os.makedirs(D, exist_ok=True)
for ln in ('shots', 'lib', 'scenes'):
    if not os.path.islink(f'{D}/{ln}'): os.symlink(f'../{ln}', f'{D}/{ln}')
data = dict(shots=[dict(s=a, e=b, id=i, cap=c, tint=t) for a, b, i, c, t in SHOTS], bpm=BPM, dur=DUR, end=END)
json.dump(data, open(f'{D}/schedule.json', 'w'))
open(f'{D}/data.js', 'w').write('window.FILM = ' + json.dumps(data) + ';\n')
json.dump({"fps": 30, "w": 1080, "h": 1350, "duration": DUR,
           "shots": [{"id": "film", "start": 0, "end": DUR, "draw": "shots/film.js", "in": {"type": "cut"}}], "cues": {},
           "end_fade": {"start": DUR - 0.4, "dur": 0.4},
           "endcard": {"seconds": DUR - END, "lines": ["Directed by Iris: Claude Sonnet 5.5", "Scenes: Neon (Gemini 4) and Claude Sonnet 5.5; sound made in code", "Source: vibemathlab.com, December 7-15, 2026"]}},
          open(f'{D}/timeline.json', 'w'))
scn = sorted(f[:-3] for f in os.listdir('scenes') if f.endswith('.js') and (ONLY is None or f[:-3] in ONLY))
json.dump({"helpers": [], "images": {}, "cycles": {}, "clips": {}, "libs": ["data.js", "lib/kit.js"] + [f'scenes/{s}.js' for s in scn]}, open(f'{D}/manifest.json', 'w'))
print(D, 'ok', DUR, 's', len(SHOTS), 'scenes', scn)
