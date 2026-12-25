# abc series (paper and marker look)

Multi-part explainer on the claimed abc-conjecture proof. Source pages: vibemathlab.com, Dec 7-15, 2026.

- Part 0 (v2): the "why should I care" intro built on one repeated example, 3 + 125 = 128 (14 scenes, `scenes/w*.js`; the first version, `scenes/z*.js`, stays for history). Part 1: 40 s teaser (12 scenes, `scenes/t*.js`). Part 2: ELI5 explainer, 110 s (21 scenes, `scenes/e*.js`). Parts 3 to 7, one piece each, same size, style and audio so they join: 3 our own count (`triples.py`, `scenes/f*.js`), 4 what the Lean files say (`g*`), 5 what it would unlock (`h*`), 6 what could go wrong (`i*`), 7 what others say (`j*`).
- `python3 make.py --part 0|1|2|3|4|5|6|7` writes `pN/` (schedule, timeline, manifest; git-ignored).
- Draft (480p): `PART=1 RAW=out/raw1_draft.mp4 OUT=out/p1_draft_480.mp4 SCALE=0.4444 bash build.sh`; final: `PART=1 bash build.sh`.
- `lib/kit.js`: paper, grid, marker strokes that draw on, flat fills, heavy type. Sound is made in code (`audio/make.py`).
- Needs `PYTHONPATH=<repo root>` and `PW=$(python3 -m filmkit pw)`.
