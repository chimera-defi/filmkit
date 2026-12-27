# Review of commits ed557e50d5..HEAD (branch lane/rv-merged-sw-film-kit-533624-swarm)

Asked thing done? Yes: the three fixes plus boot lockfile are present; one follow-up defect was fixed here.

- f52e3ef cells: symlinked outdir ancestor check + empty contacts guard. New test fails on base: base only checks the leaf, so `link/sub` gets created outside before key.py raises "refusing a symlinked output dir" (wrong message and side effect); empty contacts previously raised IndexError.
- bffac98 image_cli: detail score no longer NaN/warns on single-pixel axes. New test fails on base (4 RuntimeWarnings on 600x1 crop).
- cc3f5d4 continuity: short-shot fade margins. New test fails on base (s1 sampled inside fade: luma .55 vs .81, flags on s2). Fixed here: the new `elif` also fired when lo/hi margin were 0 (or below the 0.25 default), so any shot under 0.5 s without a fade was sampled from a to b instead of inset. Base vs fixed grid: only short shots whose explicit margin exceeds 0.25 and fits now change (e.g. 0.8 s shot with 0.65 fade: 0.2..0.6 -> 0.65..0.8); 0.2 s and 0.4 s no-fade shots stay inset (0.05..0.15 / 0.1..0.3).
- 8bb684e boot: uv.lock only.

No address, host, user or key file added to code.

Not run: full test_scaffold environment failure is pre-existing (checkout .venv has editable filmkit and raw python3 on PATH imports it from `/`); Node suite has 4 Playwright skips and a stray playwright require probe error, 160 pass.

VERDICT: land, after fixing the too-broad continuity fallback; pytest touched files pass and full suite only hits the pre-existing scaffold env failure.
