# Survey: film-kit architecture (lp-14-1220)

**Verdict:** coherent, well-layered pipeline; no blocker seen. One real risk: a routed clip can be shorter than its shot and only `lint` warns, so an unattended run can freeze the shot's tail.

## Architecture (250 words)

film-kit is a Python + Node film pipeline driven by briefs. Per README, `filmkit new` turns a brief into `plan.json`; `filmkit make` runs eight idempotent stages — plan, keys, clips, sheet, render, audio, review, report — each skipping work whose output exists. In `filmkit/make.py:16` the stage list is fixed; stage functions parse brief beats into shots with small regex rules (framing, clip, who, scale), assign tiers, lint/block, and write `shots/*.js`, `timeline.json` and `manifest.json`. Generated media is confined to `filmkit/gen`. `filmkit/gen/route.py` is a pure router over `models.json`: it picks the cheapest image/video model passing a quality floor and returns a priced `(model, seconds, usd)` tuple that dry-run estimates and live generation share, avoiding estimate/live drift. `gen/gen.py` wraps providers under spend caps. File safety is centralised in `filmkit/safeio.py`: `atomic_replace` writes a random temp file beside the destination then `os.replace`s it, and `append_text` uses the same path for append-only logs, resisting symlink/hardlink tricks. Free code routes (canvas `FK.*`, vox-map, paint, shaders) sit beside paid API routes behind one `Provider` seam, so one film can mix code shots and generated clips. Spend is bounded by `caps` in `plan.json`, rows in `cost.log`, and stale-art keys. Tests run under pytest and Node's test runner.

## Findings

- Stage ordering and idempotence: `filmkit/make.py:16`, `filmkit/make.py:800`.
- Shared route pricing: `filmkit/gen/route.py:59`, used by `filmkit/make.py:809` and `filmkit/estimate.py:165`.
- Atomic writes: `filmkit/safeio.py:5`, `filmkit/safeio.py:26`.

## Concrete risk

`video_plan` falls back to the longest available clip when no model covers the requested length, returning `secs < want` (`filmkit/gen/route.py:70-73`). Nothing blocks this: `lint` only warns that the last seconds will hold (`filmkit/lint.py:50-52`), and the canvas clamps clip frames (`filmkit/canvas/engine.js:113`). An unattended `make` can therefore ship a frozen final frame on a long shot. Mitigation: fail or require an explicit acknowledgement when `fit_seconds(m, want) < want`.
