# `filmkit loop`: Gated Review Loop

`filmkit loop FILM [--stage plan|keys|clips|render|gate] [--ref REF.mp4] [--dry]`

Runs the build-and-review pipeline with automatic quality checks, at most one targeted redo round per stage, and a per-stage ledger.

## Stages

1. **`plan`**: runs `make.s_plan` (tier assignment, schema checks, staging lint, timeline/manifest/shot generation) and prints the dry-run cost estimate against `caps`. `tier.assign` only persists `k: 2` on `hero` shots (leaving `still`/`simple` shots unset so `keys.k` / `loop`'s default `k = 2` takes effect). Stops on any error or over-cap estimate.
2. **`keys`**: enables best-of-k keyframe selection by default (`k = 2` is set in memory when the plan has no `keys.k`, never written to `plan.json`; sets `FILMKIT_JUDGE` to `python3 -m filmkit.judges.cli_judge` if unset), runs `make.s_keys`, then runs one reader check over the full-resolution per-shot art. The reader checklist explicitly distinguishes `*_plate.png` (empty BG), `*_cast.png` (opaque full-scene clip start keyframe WITH character, never a transparent cutout), and `*_subj.png` / `*_fg.png` (keyed cut-outs, shown to the reader composited onto grey in `review/reader/`, because image readers drop alpha; only the layers the plan uses are shown). A redo remakes only the layers the reader faulted (an issue names its file, e.g. `s2_subj`; an unnamed one goes to the plate or cast), once. Each finding joins that layer's `avoid` (a `Do not:` line in its prompt; notes ending `(pass)` are dropped). A faulted plate or cast moves to the next image model (`keys.models[tag]`); keyed cut-outs keep their model, since another may not key on magenta. The redo model can cost several times more.
3. **`clips`**: skipped if no shot has `clip`; otherwise runs `make.s_clips`, builds `review/clips.jpg`, and runs one reader check + at most one targeted clip redo.
4. **`render`**: runs `sheet`, `render`, `audio`, `review`, `report`, then runs one reader check over `review/strip.jpg`, `review/sheet.jpg`, `review/crops.jpg` plus mechanical `review/checks.json`. Any failing finding goes straight to `KIT_FAULTS.md` and the loop stops; keys are not re-bought at this stage.
5. **`gate`**: when `--ref REF.mp4` is given (skipped in full-loop runs without `--ref`; required for `--stage gate`), builds a blind pack via `filmkit.review.blind` comparing the candidate cut, `--ref`, and a disguised re-encoded twin of `--ref`. All three get the same beats (the candidate's `timeline.json` shot times), cut pairs and a 1 s `m_mid` motion window (30 fps image tiles; twin offset +0.25 s), so the README gives nothing away. Judges read images only. Writes `review/gate/rule.txt` before judging, runs one round across the multi-judge `FILMKIT_GATE_REVIEWERS` panel (plan -> build -> test/render -> review/refactor -> multi-judge blind verify), and records `review/gate/result.json`.

**Gate rule.** Criteria (1-10): continuity, motion, fidelity, polish. A judge passes when the candidate is strictly above both ref and twin on at least 3 of 4. The panel passes only if every judge passes; an abstaining judge fails. Noise (sum of |ref - twin| over the criteria above 4) is reported per judge, not gating.

## Stop Rules & `KIT_FAULTS.md`

- At most **one** redo round per stage; never loops repeatedly.
- Never hand-patches `shots/*.js` or `plan.json` to mask failures.
- Any failure in a stage, including an exception, is logged as `fail: <type>: <msg>` and stops the loop.
- Faults marked `fixable: false`, render findings, or still failing after one redo round are appended to `FILM/KIT_FAULTS.md`, and the loop stops.

## Environment Variables

- `FILMKIT_JUDGE`: best-of-k vision judge (defaults to `python3 -m filmkit.judges.cli_judge` during `loop` when unset; supports `FILMKIT_JUDGE_CLI=claude|agy`).
- `FILMKIT_READER`: per-stage review reader command (default: `claude -p --model haiku --allowed-tools=Read`). Supports `claude`, custom stdin readers, and `agy` Gemini / Claude 5.5 models (e.g. `agy --model gemini-4-argon-medium`, `agy --model gemini-4-neon-medium --effort medium`, `agy --model claude-sonnet-5-5`); for `agy`, `loop` automatically passes `-p <prompt>` and `--add-dir` for the reviewed image directories. Returns JSON `{"findings": {"<shot_id>": {"pass": bool, "issues": [...], "fixable": bool}}}`.
- `FILMKIT_GATE_REVIEWERS`: comma-separated reviewer specs for the blind gate (default: `opus,sonnet,haiku`). Supports Claude CLI (`opus`, `sonnet`, `haiku`, `claude:<model>`), `agy` Gemini (`gemini-4-neon-medium`, `gemini-4-argon-medium`, `gemini-pro-orchestrator-neon`, `agy:gemini-4-hydrogen-medium@medium`), and `agy` Claude 5.5 (`agy:claude-opus-5-5-medium`, `agy:claude-sonnet-5-5`), including mixed multi-judge panels (e.g. `agy:gemini-4-neon-medium,agy:claude-opus-5-5-medium,agy:claude-sonnet-5-5`).
- `FILMKIT_GATE_CLI`: optional default CLI (`claude` or `agy`, default `claude`) for bare non-`gemini-*` names in `FILMKIT_GATE_REVIEWERS`.

## Ledger (`FILM/loop.log`)

Each stage appends one tab-separated line:

```text
stage	spend	passes	verdict
```

- `spend`: USD delta logged to `cost.log` during that stage.
- `passes`: `0` (skipped), `1` (initial pass only), or `2` (initial + 1 redo round).
- `verdict`: `pass`, `skip`, `fail: ...`, or gate panel summary.
