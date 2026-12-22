# Independent review: c700253066..HEAD

VERDICT: land — the frozen diff fixes the guided-leap landing ring hanging in place while the whale climbs, and introduces no logic or data regression.

## Findings

No blocking defects found.

- `examples/whale_cloud/ride.js:43-60` — `nearestBack` now delegates to `backSpot`; the selected `(u, phi)` matches the previous search, `point/front/normal` come from the same `surfaceFrame`, and `distance` is recomputed to the same surface point (no silent deletion or threshold change).
- `examples/whale_cloud/ride.js:155-166` — `stepLeap` refreshes `lastNear` from `backSpot` each airborne step, so the guided-leap target and cue ring follow the climbing whale. Independent Node harness against real three.js: base c700253066 kept the same target on 67/67 air frames; patched tree moved it on 67/67 air frames and still landed at frame 434.
- `examples/whale_cloud/ride_check.js:195-196,227` — `ringFrozen` check runs only while airborne after a prior frame exists; `target` is guaranteed non-null in `air` (set by `stepAir`/`stepLeap` before `state()`), so no crash or false positive path found.
- `uv.lock:1` (added by boot commit 7bbe431) — matches `pyproject.toml`; `uv lock --check` and `uv sync --frozen --dry-run` pass.

## Commands run

- `node --check examples/whale_cloud/ride.js`
- `node --check examples/whale_cloud/ride_check.js`
- `node --experimental-default-type=module /tmp/opencode/harness.mjs` (patched `ride.js` + `hoverboard.js` + repo three.js)
- `node --experimental-default-type=module /tmp/opencode/harness_base.mjs` (base c700253066 comparison)
- `uv lock --check`
- `uv sync --frozen --dry-run`
