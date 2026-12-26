# Canvas text audit on examples (2026-12-26)

Command: `PW=<playwright> node filmkit/canvas/render.js --project <dir> --audit` (node, Chrome).
Built make.py films in `/tmp/audit-proj` copies with `uv run --no-project --with pillow --with numpy python make.py`; no film changed.
No existing fix found in `git log --all` or `lane/*`.

## Direct example projects (exit code / flags)
- `examples/astra62` — exit 1: 2 under-9px in shot `ticket` @7.40s: `"LAKE RAILWAY"` 3.4px, `"07   •   238"` 3.0px (9px/8px on ticket prop, 1920x1080). Real under-9px prop microtext; no false positives.
- `examples/code_only` — exit 0, clean.
- `examples/firefly` — exit 0, clean.
- `examples/glsl_study` — exit 0, clean.
- `examples/inception_city` — exit 0, clean.
- `examples/port_helpers` — exit 0, clean.
- `examples/shader_world` — exit 0, clean.
- `examples/showcase/seg4` — exit 0, clean.
- `examples/showcase/endmark` — exit 0, clean.
- `examples/canvas_demo` — skipped: `assets/` missing (gitignored).
- `examples/film_helpers` — skipped: `assets/` missing (gitignored).
- `examples/paint-platform` — skipped: `assets/far.png` missing.
- `examples/clean_sweep` — skipped: asset for clip `s:s01` missing (manifest/asset 404).

## Built make.py projects (exit code / flags)
- `examples/instant_showcase` (`v169`) — exit 1: 39 findings. 37 under-9px: 30 scrolling hash strings @30.37s, 5 byte labels @43.87s, 2 byte labels @50.63s (20px on 1920x1080 => 4.1–4.5px on 390). True small-text measurements but decorative hex/byte micro-labels, not reading copy. 2 wider/taller `"Then it breathes."` @37.13s: false positive (clipped shadow `fillRect` matched as a card; clip paths untracked).
- `examples/tools_v2` (`v169`, `v916`) — both exit 0, clean.
- `examples/shadows` (`p1`) — exit 0, clean.
- `examples/math_0999` (`build`) — exit 0, clean.
- `examples/math_primes` (`build`) — exit 0, clean.
- `examples/abc_claim` (`v45`) — exit 0, clean.
- `examples/abc_series` (`p1` only) — exit 0, clean; other parts not built/audited.
- `examples/math_monty` (`build`) — exit 1: 25 under-9px day numbers in shot s03 @13.57s, 24px on 1080x1350 => 8.7px on 390. Marginal true positive (0.3px under threshold; illustrative calendar labels).
- `examples/val-eth-explainer` (`build`) — exit 1: 109 findings. 100 under-9px reading copy (11–20px on 854x480 => 4.1–8.8px on 390): real reading faults. 2 overlaps @16.70s (`"Three curves. Same hard problem..."` and `"Source: EF Dec 6..."` over the film caption): false positives, s03 subtitles are clipped out by the scene fit clip and clips are untracked. 7 taller-than-box @83.43s credits names: false positives, audit matched the offset drop-shadow card (+7,+9) behind each row instead of the row card.

## Not audited
- `examples/sealdrop_journey`: external `sealdrop-work/journey-kit` art absent.
- `examples/match_cut`: no `timeline.json`; `examples/whale_cloud`, `clay_dax`, `tools16`, `hyperframes_demo`, `baku_city`, `lantern`, `mcp_inbox`, `shrek_mug`: no filmkit canvas `timeline.json` project.

## Tests
No code changed; no test suite run (report only). Audit commands above were the verification.
