#!/usr/bin/env python3
"""make.py --part 0..6 [--dir D]: write p<N>/ (timeline.json, manifest.json, data.js, schedule.json, symlinks to shots/ lib/ scenes/) for one part of the abc series (4:5)."""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
A = sys.argv; PART = int(A[A.index('--part') + 1]) if '--part' in A else 1
O, G, R, B, V, M = '#ff5a1f', '#2fb36d', '#ff6f61', '#1f43c9', '#6a3fd0', '#f2c230'
# (id, caption, tint); caption: 6 words or fewer, two lines ('|'), claims labelled "claimed" / "would"
P1 = dict(bpm=120, sec=3, tail=4, shots=[
 ('t01', 'Dec 7, 2026:|a big claim', O), ('t02', 'Claimed: abc proof,|with Claude', B), ('t03', 'Plus a long list|of famous problems', G),
 ('t04', '41 files state|the claims', V), ('t05', 'Proofs posted 14 Dec,|computer-checked.', R), ('t06', 'Proofs posted 14 Dec.|No peer review found.', O),
 ('t07', '"The single most|significant day"', B), ('t08', 'Claimed before.|Still open.', R), ('t09', 'Proofs posted: Lean|checks each step', G),
 ('t10', 'Not "solved."|A master key?', M), ('t11', 'Next: abc,|drawn simply', V), ('t12', 'Proofs posted, checked.|Statement match open.', R)])
P2 = dict(bpm=96, sec=5, tail=5, shots=[   # 5 s scenes at 96 bpm = 8 beats each; one idea per scene
 ('e01', "A prime won't|split up evenly", O), ('e02', 'Primes: 2, 3, 5,|7, 11, 13 ...', B), ('e03', 'Every number is|a pile of primes', G), ('e04', '9 is just|3 times 3', V),
 ('e05', 'rad: list each|prime only once', O), ('e06', 'A sum to test:|2 + 9 = 11', B), ('e07', 'Find the primes|inside each number', G), ('e08', 'rad(2 · 9 · 11)|is 2 · 3 · 11 = 66', V),
 ('e09', 'Here c = 11.|rad is 66.', O), ('e10', 'Another sum:|1 + 8 = 9', B), ('e11', 'rad here:|just 2 and 3, so 6', G), ('e12', 'This time c = 9|beats rad = 6', R),
 ('e13', 'Repeated primes:|c outgrows rad', V), ('e14', 'The puzzle: how far|can c beat rad?', O), ('e15', 'Claimed: c stays|near rad, with slack', B), ('e16', 'The power can sit|as near 1 as you like', G),
 ('e17', 'K: a number too|big to ever use', V), ('e18', 'Many old theorems:|finite, no bound', R), ('e19', 'Claimed: a bound.|Search up to it.', G), ('e20', 'Would open|many doors at once', M), ('e21', 'Claimed and checked.|No peer review.', R)])
P0 = dict(bpm=120, sec=3, tail=4, shots=[   # Part 0 v2: why care? ONE example (3 + 125 = 128) drawn and repeated, 3 s scenes like the teaser
 ('w01', 'Take one sum:|3 + 125 = 128', O), ('w02', 'Every number is|built from primes', B), ('w03', 'Count the kinds|of blocks used', G), ('w04', 'Just three kinds:|2, 3 and 5', V),
 ('w05', 'Multiply them:|2 x 3 x 5 = 30', R), ('w06', '128 beats 30.|Call it a win', O), ('w07', 'Usually the other|way: 130 beats 13', B), ('w08', 'The abc claim:|big wins run out', G),
 ('w09', 'Sounds small.|Why care?', M), ('w10', 'Old puzzles ask:|how big can answers be?', V), ('r02', 'One limit would|reach four puzzles', R), ('w12', 'Fermat, big powers:|would be a second route', O),
 ('w13', 'Computer-checked.|No peer review found.', B), ('w14', 'Next: the claim,|in plain steps', G)])
P3 = dict(bpm=96, sec=5, tail=5, shots=[   # Part 3: sums that break the pattern (our own counts, labelled ours)
 ('r01', 'abc, in one line: c|can\'t go far past rad', M), ('f01', 'Pick a sum with no|shared factors', O), ('f02', 'Normally rad is|far bigger than c', B), ('f03', 'Rarely, c beats|rad', G), ('f04', 'How rare?|Very rare', V),
 ('f05', 'Ours: 234 beat rad,|of 137 million sums', R), ('f06', 'Biggest ratio we found:|1 + 4374 = 4375', O), ('f07', 'Claimed: past a point,|big wins stop', B), ('f08', 'Our best, up to 30,000:|c is rad to the 1.57', G),
 ('r02', 'Why care: it would|reach four puzzles', R), ('f09', 'Alpöge claims it.|Checked; no peer review.', R)])
P4 = dict(bpm=96, sec=5, tail=5, shots=[   # Part 4: number fields
 ('r01', 'abc, in one line: c|can\'t go far past rad', M), ('g01', 'So far:|whole numbers', O), ('g02', 'Add a new number:|i times i = -1', B), ('g03', 'Now 2 + 3i is|a number too', G), ('g04', 'Primes can split:|5 = (2+i)(2-i)', V),
 ('g05', '13 splits too.|3 and 7 do not', R), ('g06', 'Claimed: abc holds|here too', O), ('g07', 'Size is measured|by "height"', B), ('g08', 'Same story,|more numbers', G), ('r02', 'Why care: it would|reach four puzzles', R)])
P5 = dict(bpm=96, sec=5, tail=5, shots=[   # Part 5: what it would unlock
 ('r01', 'abc, in one line: c|can\'t go far past rad', M), ('h01', 'Would, if it holds:|a ripple effect', O), ('h02', 'Fermat, big powers:|would be a second route', B), ('h03', 'Curves with holes:|would give a size limit', G), ('h04', 'Close fractions:|would show how close', V),
 ('h05', 'His list adds: does a|pattern ever hit 0?', R), ('h06', 'Some "if" guarantees|would become sure', O), ('h07', 'Not covered:|Goldbach, twin primes', B), ('r02', 'Why care: it would|reach four puzzles', R), ('h08', 'Would. Claimed.|Checked; no peer review.', G)])
P6 = dict(bpm=96, sec=5, tail=5, shots=[   # Part 6: what could still go wrong
 ('r01', 'abc, in one line: c|can\'t go far past rad', M), ('i01', 'So what could|go wrong?', O), ('i02', 'Proofs posted 14 Dec.|Computer check passed.', B), ('i03', 'Lean, a proof checker,|must accept each step', G), ('i04', 'Statements must|match the famous ones', V),
 ('i05', 'Limit: towers of 2s,|Ackermann in some files', R), ('i06', 'An earlier abc proof|is not widely accepted', O), ('r02', 'If it holds, new|routes to four puzzles', R), ('i07', 'Still open: statement|match and peer review.', B)])
P7 = dict(bpm=96, sec=5, tail=5, shots=[   # Part 7: what others say
 ('j01', 'abc: c can\'t go far|past rad. Who agrees?', O), ('j02', 'Alpöge claims a proof.|Proofs posted 14 Dec.', B), ('j03', 'We found no paper|and no peer review.', G), ('j04', 'Naskręcki cheers.|A reaction, not a check', V),
 ('j05', 'Nov, a different result:|Riemann proof, certified', R), ('j06', 'Human Math association:|none can claim to grasp it', O), ('j07', 'Mochizuki claimed abc.|2018: critics see a gap', B), ('j08', 'Would reach old puzzles.|No peer review found.', G)])
P9 = dict(bpm=96, sec=5, tail=5, shots=[   # Part 0B: the public reaction (sourced: Vibe Math Lab, MLQ.ai, i10X, explainx, The Next Web)
 ('j01', 'abc: c can\'t go far|past rad. Who agrees?', O), ('j02', '41 Lean files:|proofs posted 14 Dec.', B), ('j03', 'We found no paper|and no peer review.', G), ('j04', 'Naskr\u0119cki cheers.|A reaction, not a check', V),
 ('j05', 'Nov, a different result:|Riemann proof, certified', R), ('b01', 'Nov proof: experts|split on the write-up', O), ('b02', 'A math group: put|understanding first', B), ('b03', 'On X: mostly "proofs|are blank"; few mock AI', V), ('j08', 'Would reach old puzzles.|No peer review found.', G)])
P8 = dict(bpm=96, sec=5, tail=5, shots=[   # Part 8 / film "The 1+4374=4375 triple": our own count, labelled ours; the claim labelled claimed
 ('k01', 'One sum in 136,785,886.|Can c beat rad?', O), ('k02', 'Almost always,|rad beats c', B), ('k03', 'Only 234 have|c bigger than rad', G), ('k04', 'The top five,|best first', V),
 ('k05', 'The winner:|1 + 4374 = 4375', O), ('k06', 'c is 20.8 times rad.|About rad^1.57', R), ('k07', 'Our count. Their claim:|computer-checked.', M)])
P = {8: P8, 0: P0, 1: P1, 2: P2, 3: P3, 4: P4, 5: P5, 6: P6, 7: P7, 9: P9}[PART]
D = A[A.index('--dir') + 1] if '--dir' in A else f'p{PART}'
S = P['sec']; DUR = S * len(P['shots']) + P['tail']; END = DUR - P['tail']
shots = [dict(s=i * S, e=(i + 1) * S, id=i_, cap=c, tint=t) for i, (i_, c, t) in enumerate(P['shots'])]
os.makedirs(D, exist_ok=True)
for ln in ('shots', 'lib', 'scenes'):
    if not os.path.islink(f'{D}/{ln}'): os.symlink(f'../{ln}', f'{D}/{ln}')
data = dict(shots=shots, bpm=P['bpm'], dur=DUR, end=END, part=PART)
json.dump(data, open(f'{D}/schedule.json', 'w')); open(f'{D}/data.js', 'w').write('window.FILM = ' + json.dumps(data) + ';\n')
json.dump({"fps": 30, "w": 1080, "h": 1350, "duration": DUR, "shots": [{"id": "film", "start": 0, "end": DUR, "draw": "shots/film.js", "in": {"type": "cut"}}], "cues": {},
           "end_fade": {"start": DUR - 0.15, "dur": 0.15},
           "endcard": {"seconds": P['tail'], "lines": ["Directed by Iris: Claude Sonnet 5.5", ("Scenes and sound: Claude Sonnet 5.5, made in code" if PART in (0, 3, 4, 5, 6, 7, 8, 9) else "Scenes: Neon (Gemini 4) and Claude Sonnet 5.5; sound made in code"), "Source: vibemathlab.com, December 7-15, 2026"]}}, open(f'{D}/timeline.json', 'w'))
scn = sorted(f[:-3] for f in os.listdir('scenes') if f.endswith('.js') and f[:-3] in {s[0] for s in P['shots']})
json.dump({"helpers": [], "images": {}, "cycles": {}, "clips": {}, "libs": ["data.js", "lib/kit.js"] + [f'scenes/{s}.js' for s in scn]}, open(f'{D}/manifest.json', 'w'))
print(D, 'ok', DUR, 's', len(shots), 'scenes; built:', scn)
