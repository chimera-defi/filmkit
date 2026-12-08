#!/usr/bin/env python3
"""make.py --part 1|2 [--dir D]: write p<N>/ (timeline.json, manifest.json, data.js, schedule.json, symlinks to shots/ lib/ scenes/) for one part of the abc series (4:5)."""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv; PART = int(A[A.index('--part') + 1]) if '--part' in A else 1
O, G, R, B, V, M = '#ff5a1f', '#2fb36d', '#ff6f61', '#1f43c9', '#6a3fd0', '#f2c230'
# (id, caption, tint); caption: 6 words or fewer, two lines ('|'), claims labelled "claimed" / "would"
P1 = dict(bpm=120, sec=3, tail=4, shots=[
 ('t01', 'Dec 7, 2026:|a big claim', O), ('t02', 'Claimed: abc proved,|with Claude', B), ('t03', 'Plus a long list|of famous problems', G),
 ('t04', '41 files state|the claims', V), ('t05', 'Each ends in sorry:|no proof shown', R), ('t06', 'Proofs "out soon,"|he says', O),
 ('t07', '"The single most|significant day"', B), ('t08', 'Claimed before.|Still open.', R), ('t09', 'If posted, Lean|checks each step', G),
 ('t10', 'Not "solved."|A master key?', M), ('t11', 'Next: abc,|drawn simply', V), ('t12', 'Proofs promised.|Nothing checked.', R)])
P2 = dict(bpm=96, sec=5, tail=5, shots=[   # 5 s scenes at 96 bpm = 8 beats each; one idea per scene
 ('e01', "A prime won't|split up evenly", O), ('e02', 'Primes: 2, 3, 5,|7, 11, 13 ...', B), ('e03', 'Every number is|a pile of primes', G), ('e04', '9 is just|3 times 3', V),
 ('e05', 'rad: list each|prime only once', O), ('e06', 'A sum to test:|2 + 9 = 11', B), ('e07', 'Find the primes|inside each number', G), ('e08', 'rad(2 · 9 · 11)|is 2 · 3 · 11 = 66', V),
 ('e09', 'Here c = 11.|rad is 66.', O), ('e10', 'Another sum:|1 + 8 = 9', B), ('e11', 'rad here:|just 2 and 3, so 6', G), ('e12', 'This time c = 9|beats rad = 6', R),
 ('e13', 'Repeated primes:|c outgrows rad', V), ('e14', 'The puzzle: how far|can c beat rad?', O), ('e15', 'Claimed: c stays|near rad, with slack', B), ('e16', 'The power can sit|as near 1 as you like', G),
 ('e17', 'K: a number too|big to ever use', V), ('e18', 'Many old theorems:|finite, no bound', R), ('e19', 'Claimed: a bound.|Search up to it.', G), ('e20', 'Would open|many doors at once', M), ('e21', 'Claimed, promised.|Not yet checked.', R)])
P0 = dict(bpm=96, sec=5, tail=5, shots=[   # Part 0: why should I care? 5 s scenes, one idea each, for a stranger with no maths
 ('z01', 'Math people|are buzzing', O), ('z02', 'Equation puzzles:|each its own lock', B), ('z03', 'Claimed: one key opens|many locks, not all', G), ('z04', 'Adding scrambles|the ingredients', V),
 ('z05', 'Claimed: “look only|up to here”', R), ('z06', 'Passwords? No link|found to code-breaking', O), ('z07', 'Some "if" guarantees|would become sure', B), ('z08', 'Would answer: does a|number pattern hit 0?', V),
 ('z09', 'A piece missing for|most of a century', G), ('z10', 'Claimed, promised.|Not yet checked.', R)])
P = {0: P0, 1: P1, 2: P2}[PART]
D = A[A.index('--dir') + 1] if '--dir' in A else f'p{PART}'
S = P['sec']; DUR = S * len(P['shots']) + P['tail']; END = DUR - P['tail']
shots = [dict(s=i * S, e=(i + 1) * S, id=i_, cap=c, tint=t) for i, (i_, c, t) in enumerate(P['shots'])]
os.makedirs(D, exist_ok=True)
for ln in ('shots', 'lib', 'scenes'):
    if not os.path.islink(f'{D}/{ln}'): os.symlink(f'../{ln}', f'{D}/{ln}')
data = dict(shots=shots, bpm=P['bpm'], dur=DUR, end=END, part=PART)
json.dump(data, open(f'{D}/schedule.json', 'w')); open(f'{D}/data.js', 'w').write('window.FILM = ' + json.dumps(data) + ';\n')
json.dump({"fps": 30, "w": 1080, "h": 1350, "duration": DUR, "shots": [{"id": "film", "start": 0, "end": DUR, "draw": "shots/film.js", "in": {"type": "cut"}}], "cues": {},
           "end_fade": {"start": DUR - 0.4, "dur": 0.4},
           "endcard": {"seconds": P['tail'], "lines": ["Directed by Iris: Claude Sonnet 5.5", ("Scenes and sound: Claude Sonnet 5.5, made in code" if PART == 0 else "Scenes: Neon (Gemini 4) and Claude Sonnet 5.5; sound made in code"), "Source: vibemathlab.com, December 7-8, 2026"]}}, open(f'{D}/timeline.json', 'w'))
scn = sorted(f[:-3] for f in os.listdir('scenes') if f.endswith('.js') and f[:-3] in {s[0] for s in P['shots']})
json.dump({"helpers": [], "images": {}, "cycles": {}, "clips": {}, "libs": ["data.js", "lib/kit.js"] + [f'scenes/{s}.js' for s in scn]}, open(f'{D}/manifest.json', 'w'))
print(D, 'ok', DUR, 's', len(shots), 'scenes; built:', scn)
