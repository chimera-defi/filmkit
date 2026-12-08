#!/usr/bin/env python3
"""make.py: write v169/ (timeline.json, manifest.json, data.js, schedule.json, shots symlink) for the 54 s film."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
BPM, DUR = 120, 54.0   # 120 bpm so every beat change (5, 12, 19, 26, 33, 40, 50 s) lands on a bar-aligned beat
# start, end, name, caption lines [(t offset, text)], accent
BEATS = [(0, 5, 'instant', [(0, 'Say it.|Watch it appear.')], '#f2a33a'),
         (5, 12, 'research', [(0, 'It reads everything.')], '#c9573c'),
         (12, 19, 'atlas', [(0, 'Maps. Charts. Calm.')], '#3d6fa8'),
         (19, 26, 'crypto', [(0, 'One block at a time.')], '#7b5ea7'),
         (26, 33, 'miner', [(0, 'Machines hum.|A hash glows.')], '#3a8f6a'),
         (33, 40, 'meadow', [(0, 'Then it breathes.')], '#79b354'),
         (40, 50, 'chimera', [(0, 'All of it, together.'), (5.5, 'Pass the light on.')], '#b6453f'),
         (50, 54, 'credits', [], '#f2a33a')]
D = 'v169'; os.makedirs(D, exist_ok=True)
if not os.path.islink(f'{D}/shots'): os.symlink('../shots', f'{D}/shots')
data = dict(beats=[dict(s=b[0], e=b[1], id=b[2], caps=b[3], accent=b[4]) for b in BEATS], bpm=BPM, dur=DUR)
json.dump(data, open(f'{D}/schedule.json', 'w'))
open(f'{D}/data.js', 'w').write('window.FILM = ' + json.dumps(data) + ';\n')
json.dump({"fps": 30, "w": 1920, "h": 1080, "duration": DUR,
           "shots": [{"id": "film", "start": 0, "end": DUR, "draw": "shots/film.js", "in": {"type": "cut"}}], "cues": {},
           "end_fade": {"start": DUR - 0.4, "dur": 0.4},
           "endcard": {"seconds": 4, "lines": ["Directed by Iris: Claude Sonnet 5.5", "Story and storyboard: ChatGPT Instant", "Painted, animated and scored in code"]}},
          open(f'{D}/timeline.json', 'w'))
json.dump({"helpers": [], "images": {}, "cycles": {}, "clips": {}, "libs": ["data.js"]}, open(f'{D}/manifest.json', 'w'))
print(D, 'ok', DUR, 's')
