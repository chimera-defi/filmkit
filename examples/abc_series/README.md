# abc series (paper and marker look)

Multi-part explainer on the claimed abc-conjecture proof. Source pages: vibemathlab.com, Dec 7-8, 2026.

- Part 0: 55 s "why should I care" intro for a stranger (10 scenes, `scenes/z*.js`, hand-coded, no Neon). Part 1: 40 s teaser (12 scenes, `scenes/t*.js`). Part 2: ELI5 explainer, 110 s (21 scenes, `scenes/e*.js`).
- `python3 make.py --part 0|1|2` writes `p0/`, `p1/` or `p2/` (schedule, timeline, manifest; git-ignored).
- Draft (480p): `PART=1 RAW=out/raw1_draft.mp4 OUT=out/p1_draft_480.mp4 SCALE=0.4444 bash build.sh`; final: `PART=1 bash build.sh`.
- `lib/kit.js`: paper, grid, marker strokes that draw on, flat fills, heavy type. Sound is made in code (`audio/make.py`).
- Needs `PYTHONPATH=<repo root>` and `PW=$(python3 -m filmkit pw)`.
