# Review: merged-sw-film-kit-daeebe (ed557e50d5..6fea3c92e8ef)

Branch: lane/rv-merged-sw-film-kit-daeebe-swarm @ 6fea3c92e8ef (reviewed ed557e50d5..HEAD)
Verdict: **land** — all three claimed bugs are real, fixed correctly, and covered by new tests that fail on the base and pass at HEAD. No correctness, data-loss, or regression defects found.

## Findings

- `filmkit/helpers/puppet.js:120` — lid fill height now ends at `h - ry`, equal to the lash-line `yl = -ry*0.1 + h - ry*0.9`; old fill ran `0.1*ry` past the lash. Base test fails (new test uses `ry: 50`; old code bottom=5 vs lash=0), HEAD passes. Not a defect that the fixture's `ry` changed.
- `filmkit/review/align.py:103` — `strip()` coerces prop/surface box values with `int(v)`, matching `_box()` truncation in `track()`; fixes `TypeError: 'float' object cannot be interpreted as an integer` when writing strips for float boxes. Base fails, HEAD passes.
- `filmkit/rig/rig.js:43-44` — `strips()` now honours manifest `ax`/`ay` (and falls back to `im.width`/`im.height` for canvas frames) exactly like `FK.sprite`/`rig.cut`; base places anchor at `fx/fy` fractions and fails the new test (expects x=140,y=30; base gives x=100,y=-30), HEAD passes. No caller/API regression: missing `a.m` behavior unchanged from base.
- `uv.lock` (commit 6fea3c9 "boot") — lockfile only; consistent with pyproject (`uv lock --check` passes). Adds only public PyPI/`files.pythonhosted.org` URLs, no addresses, hosts, users, or key files in code. No stale-base damage, no silent deletions.

## Commands run

- `node --test tests/rig_port.test.js tests/helpers_characters.test.js` (HEAD: 25 pass, 0 fail)
- `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q tests/test_align.py` (HEAD: 14 passed, 27 subtests)
- Same test files against base ed557e50d5 in a temporary worktree: rig_port 1 fail (strips), helpers_characters 1 fail (lid), test_align 1 fail (`test_float_boxes_still_write_strips` TypeError).
- `uv lock --check` (consistent)
- Not run: full test suite (no code commits made; read-only review).
