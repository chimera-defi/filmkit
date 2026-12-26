# Canvas text audit false positives fixed (2026-12-26)

`filmkit/canvas/render.js --audit` now tracks `clip()` (with `save()`/`restore()`): text clipped out of view is ignored, clipped fills are not treated as cards, and an equal-area offset drop-shadow rect no longer replaces the card behind it.
Flags before -> after (`node filmkit/canvas/render.js --project DIR --audit`):
- `examples/val-eth-explainer` build: 109 -> 98 findings; overlaps 2 -> 0, taller-than-box 7 -> 0, under-9px 100 -> 98 (2 clipped-out texts now ignored).
- `examples/instant_showcase` v169: 39 -> 31 findings; wider/taller 2 -> 0, under-9px 37 -> 31 (6 clipped-out hash labels now ignored).
Tests: `PW=/jobs/job1/home/.npm/_npx/e41f203b7505f1fb/node_modules/playwright CHROME=/usr/bin/google-chrome node --test tests/layout_check.test.js tests/overlap_gate.test.js` -> 7 passed, 0 failed.
Not run: full pytest suite, other example films.
