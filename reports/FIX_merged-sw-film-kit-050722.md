# Fix report: merged-sw-film-kit-050722 review findings

Branch: lane/fx-merged-sw-film-kit-050722-swarm
Merges done: lane/merged-sw-film-kit-050722-swarm (already contained), lane/rv-merged-sw-film-kit-050722-swarm (fast-forward-style merge, brought in 83a61660 sandbox result and reports/REVIEW_merged-sw-film-kit-050722.md), main (already up to date). No conflicts.

## Findings status

The review named three fixes. None needed new code in this worktree: each is already on the merged HEAD.

- loud: short non-silent clips treated as silent (a36a7705). Test: tests/test_loud.py::test_short_tone_is_normalised_not_treated_as_silent. Passes on merged HEAD. Not checked here: that it fails on the pre-fix base.
- camcheck: ffmpeg exit 0 with no output file (e484bece, plus the missing-file check in 83a61660). Test: tests/test_review_tools.py::test_camcheck_last_frame_sampling_handles_low_fps_end. Passes on merged HEAD. Not checked here: fail-on-base.
- clipfx: narrow boxes and bleed past x1 (a8b5ca12, plus the min-clamp in 83a61660). Test: tests/helpers_anim.test.js "clipfx breathe draws narrow boxes and never redraws past the box right edge". Passes on merged HEAD. Not checked here: fail-on-base.

## Discrepancy

The review text cites commit ed85962 as the fix commit. That sha does not exist in this repository. The equivalent change is in 83a61660 on lane/rv-merged-sw-film-kit-050722-swarm. The review also cites 41e5c51 (report commit); the report exists here as reports/REVIEW_merged-sw-film-kit-050722.md in the merged tree, under a different sha.

## Tests run

- `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest tests/test_loud.py tests/test_review_tools.py -q -p no:cacheprovider` -> 20 passed, 4 subtests passed.
- `node --test tests/helpers_anim.test.js` -> 10 pass, 0 fail.

## Not run

- Full suite (AGENTS.md says full suites go through boxrun; not run here).
- Fail-on-base check for the three new tests (the review says it was done on ee1f9be46e; I did not repeat it).
- Unmerged lane/edge-film-kit-train also changes filmkit/review/camcheck.py; not merged here and not reconciled with it.
