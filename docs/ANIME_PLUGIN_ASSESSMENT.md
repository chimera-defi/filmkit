# Assessment: makevoid/claude-make-an-anime

Read 2026-11-25. Ideas only; no code or text copied. Licence: MIT.

## What it is

A Ruby, fal.ai music-video pipeline for Claude Code. Plan-hash approval, per-job receipts, job waves and an MCP server.
A safety scan found no hooks and no install scripts. Hosts it calls: `queue.fal.run`, `rest.alpha.fal.ai`, `fal.ai` and the
CDN URLs those return. It loads the project's own Rakefile and config Ruby, so run it only on trusted projects.

## How it differs from film-kit

| | claude-make-an-anime | film-kit |
|---|---|---|
| core idea | video models make the shots | code paints and moves the shots; video is a minority lane |
| language | Ruby, rake | Python, stdlib plus Pillow |
| provider | fal.ai | APIMart (gpt-image keys, veo/kling clips) |
| safety model | plan-hash approval, receipts | pre-spend table, spend cap, cost.log, inflight markers |
| scale | job graph, waves, workers, MCP | one agent per cut, read with `crss peek` |
| size budget | large | a few hundred lines per tool |

## Ideas: adopted, adapted, skipped

| idea | verdict | why |
|---|---|---|
| Stale-art detection | adapted (B1) | Key hashed from prompt, so a changed prompt marks art stale instead of silently reusing it. |
| Rejected art archive | adapted (B1) | Old art moves to `rejected/`, not deleted. |
| Pre-spend cost table | adapted (B2) | Table plus refusal over cap; no approval file. |
| Pilot before fan-out | adapted (B2) | `--shot` runs one shot. |
| Loudness handling | adapted (B3) | Edge fades, peak scale, -16 LUFS, measured review row. |
| Plugin manifests, skill frontmatter, worked example | adapted (B4) | Lantern is the example. |
| Plan lint before paid calls | adapted (B5) | Scene rule for keyed prompts, camera-speed warning. |
| Camera brief, rules of thumb | adopted as prose | [PRIOR_ART.md](PRIOR_ART.md). |
| Review record and process lessons | adopted as prose | [PRIOR_ART.md](PRIOR_ART.md). |
| Resume receipt for paid jobs | skipped | Already done. The finding that a veo job submitted then killed has no saved request id is contradicted by `filmkit/gen/gen.py:74-89` and `:144`: `_claim` creates `<dest>.inflight` with O_EXCL, `_mark` writes the task id right after submit, so a killed run resumes by polling. A POST that may have been accepted is never retried (`never_sent`). |
| Duplicate shot id check | skipped | First line of `make.py` `check_plan` ("shot ids are not unique"); `timeline.validate` also rejects them. |
| Plan-hash approval gate, `approval.json` | skipped | The agent that writes the plan can write the approval file: ceremony, no security. Standing orders say decide, don't ask. B2's table and refusal is the useful part. |
| Per-class and per-shot retry budgets | skipped | B2's table shows one keyed retry per sprite as headroom. Revisit if cost.log shows retries blowing caps. |
| Voice lines, ducking, music field | deferred | `plan.sound` has no voice or music path and there is no TTS lane. Notes in PRIOR_ART.md. |
| Audio seam checks, episode assembly | skipped | One continuous `track.wav`, no scene joins. B3's 10 ms fades cover it. |
| Lip-sync correlation | skipped | Targets video-model drift; code shots take timing from cues. |
| Camera roll, pixel camera estimator, hidden-cut hunt | skipped | One `camMatrix` turns every layer, and the kit knows the directed move. The numeric part became B5's camera-speed warning. |
| Treadmill and runner speed lint | skipped | Distance-driven feet prevent in-place runs (`recipes/walk-cycle.md`). One-runner rule kept as prose. |
| Paper-cut split panels | skipped | No film needs them; about 45 lines when one does. |
| Declarative clip retime, `from_take` reuse | deferred | Clip layers only; video is a minority lane; nothing logged asks for it. |
| Job graph, waves, worker logs, assignment tables, per-scene config, MCP server | skipped | fal-scale multi-worker machinery; breaks the line budget. cost.log and inflight markers already give paid-call safety. |
| Provider OpenAPI schema fetch, Seedance draft/complete flow | skipped | fal-specific; ApiMart has neither. |
| Model capability check, `resolution` on `Gen.video` | skipped | ApiMart's resolution parameter and per-model durations are unverified; wiring would be guesswork. Provider lesson in docs only. |
| Upload cache by content hash | skipped | Saves bandwidth only; uploaded URLs may expire; video re-runs are rare. |
| Plugin `userConfig` for the key | skipped | Documented to reach MCP server env, not Bash, and we have no MCP server. Key stays `GEN_API_KEY` or `~/secrets/apimart_api_key`, mode 600. See open questions. |
| README, QUICKSTART, INDEX edits | handed off | The Wren rewrite owns those files; see recommendations below. |

## What we built from it (B1-B5)

| id | change |
|---|---|
| B1 | Stale-art key and `rejected/` archive, plus key redaction in generation errors |
| B2 | Pre-spend estimate table and `--shot` pilot |
| B3 | Loudness: edge fades, peak scale, -16 LUFS normalise and a measured review row |
| B4 | Plugin manifests, SKILL frontmatter and a worked Lantern example |
| B5 | Plan lint before paid calls: keyed-prompt scene rule and a camera-speed warning |

## Recommendations for the separate Wren README rewrite (not edits here)

1. Examples first: title, kind, seconds and generation cost for 2-3 films (Lantern Keeper, cut 9, the cold-start film).
2. A "How a shot is edited" table of fault, edit and cost. Code edits re-render free. A key re-buy costs one image call
   (`make --only keys --redo`, after B1). A clip costs one veo clip.
3. A tool-to-purpose prerequisites table with version floors; mark the `canvas_demo` path as needing no key.
4. A 10-line repository tree linking `INDEX.md`.
5. A small behind-the-scenes block (`keys.jpg`, `sheet.jpg`, `strip.jpg`, each under 200 KB).
6. A License line.

## Open

| question | note |
|---|---|
| Does plugin `userConfig` reach Bash, or only MCP server env? | Decides whether the key can move into plugin config. |
| Does `${CLAUDE_PLUGIN_ROOT}` expand inside skill text? | Decides how skills reference bundled scripts. |
| Post-publish install lines | `/plugin marketplace add chimera-defi/film-kit` and `/plugin install film-kit@film-kit`. Use only after the operator flips the repo public. |
