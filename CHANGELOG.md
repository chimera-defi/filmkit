# Changelog

Newest first. One entry per landing on main; details in `git log --merges`.

## Unreleased
- Inception City helper: `filmkit/helpers/inception.js` ports the MIT fold algebra of [msavastano/Inception-City](https://github.com/msavastano/Inception-City) and draws a procedural folding city in 2D canvas (`FK.inception.city`, plus `foldPoint`/`sortFolds`); example `examples/inception_city` (10 s, 1280x720, 100 % code), test `tests/inception.test.js`, licence in `NOTICE.md`.
- `FK.sheet` now labels each tile with the time of the video frame it renders.
- Example `whale_cloud` v2: a control panel on the live page (time of day dawn to night, cloud cover, wind, light direction, Orbit/Fly, `ui.js` + `tokens/whale.css`), a bright night look (glowing whale, moon, stars, aurora), and the exit splash as a low collar so no cloud column rides up the tail; `render.js` serves `.css`.
- Fast loop: `render.js --jobs N` is a worker pool (one browser, N pages pulling 30-frame chunks; `--x264` and `--grade` encode the final in the worker), `render.sh` runs it under bun else node, tools_v2 `build.sh` is one fused pass with uv script headers: `build.sh both` 988.6 s to 309.2 s, same frames (SSIM 0.98 against the old build, grain differs), -16.1 LUFS.
- End card shrinks its text to stay inside the frame (long credit lists, 9:16).
- Standard end card: `filmkit/helpers/endcard.js`, drawn by the engine over the last `seconds` of any film whose `timeline.json` has an `"endcard"` (models credited, `github.com/chimera-defi/filmkit`, Chimeric Labs); `filmkit new` writes one by default; test `tests/endcard.test.js`.
- Example `tools_v2` (43.9 s, 16:9 and 9:16: outside tools 0.45-0.65 s each, a beat between sections, agents about 1 s, the mug looks a fast burst; groups of tools, new, skills, 3 agents and 12 film-style swatches from our earlier films, then the mug looks; opens on the FILMKIT title; the end card also shows chimericlabs.xyz): the tools demo as a sticker bomb, faster than `tools16` (2.5 s a tool there); 16 tools, 14 new pieces, 7 skills and the 29 `shrek_mug` looks as stickers in five finishes (glossy, anime cel, holographic, flat die-cut, linocut) drawn in canvas 2D ([examples/tools_v2](examples/tools_v2/README.md)).
- `filmkit.gen.media`: a still, a clip or a music track from code (APIMart) with a `media.log` and `cost.log` line per delivery, and `collect` to pick up Flow downloads from a synced folder; `filmkit.gen.flow` waits for the arrivals, pairs the k-th clip with the k-th arrival and names nothing when the counts differ ([recipes/media-route.md](recipes/media-route.md)).
- Example `shrek_mug` (56 s, 16:9): one possessed ceramic mug through 29 renderers, a dark-horror CRT scene, ooze drool, per-cut camera moves ([examples/shrek_mug](examples/shrek_mug/README.md)); lessons in [docs/LESSONS.md](docs/LESSONS.md).
- Style `paper-theatre`: a cut-paper set at night in the rain, drawn in code (`filmkit/styles/paper_theatre/paper.js`, `look: paper-theatre`); notes and a "push harder next time" list in [docs/styles/paper-theatre/README.md](docs/styles/paper-theatre/README.md).
- BOOT (Iris): a series lives on one page and builds part on part; code-made music and pictures first, for now; no unchecked "nobody reviewed this" claims on a page.
- Generation routes, modular: `GEN_PROVIDER=module:Class` loads your own image or video API with no kit edit ([docs/EXTEND.md](docs/EXTEND.md): provider, model row, look, style pack, judge, skill).
- Google Flow Ingredients mode: `[ingredients /abs/sheet.png]` keeps a character from its sheet across clips; `filmkit.review.drift` scores a clip against the sheet (7 features, held = 12 of 14 with no 0).
- [recipes/video-model-film.md](recipes/video-model-film.md): realistic footage and recurring characters with video models, cut and checked in code.
- ChatGPT images: the collector ships in the kit (`filmkit/gen/collect.py`, the default `CHATGPT_COLLECT`).
- Skills: `chatgpt-images`, `google-flow` and `map-explainer` join `code-animation` and `cinematic-grammar` ([skills/README.md](skills/README.md)).
- README: badges, a numbered contents list, "Make films any way you like" (every generation route with its command and cost), agent skills, Extend it, Credits.
- README rewritten: short, contents line under the title, pictures, three paths (path C time measured), links to the films and benches; it now also allows landing by a PR merged with `--merge`.
- Gate scores moved to `docs/SCORES.md`.
- vox-map: long captions wrap onto two strips instead of shrinking.
- STORY.md notes from a second cold run: sample story, `natural_earth` adds to `land`, title card corner, a small-region zoom example.
- `render.sh` prints `ok: N frames, as expected` on a pass.
- vox-map tooling: `filmkit.cut.music` (code-made bed, effects ducking, `--mux`), cue `"beat:end"`, `docs/styles/vox-map/STORY.md`, template captions on and PYTHONPATH hints.
- docs/LESSONS.md: two gate lessons from cut 18 (large packs can go unread; one name per render).

Study of agentiquette.dev (ideas only, [note](docs/notes/agentiquette.md)): `FK.rig.follow` (linked parts follow one driver with a share, a lag, a dead zone and a cap; test in `tests/rig_port.test.js`); director brief rules for one feeling per beat and restraint; marked-still feedback recipe in `filmkit/review/README.md`.

vox-map extras (opt-in, `FK.vox({ extras: true })`; a bare `FK.vox()` and old story files render and build byte-for-byte as before):
- Drawing: `flip`, typed `captions`, `credit`, standing `label`, `endcard`, arrow `dashed: "nohead"`, element `label`, `cross_scale`; film-local piece kinds (`FK.vox_.pieces`) and hooks (`FK.vox_.elements`, `FK.vox_.pieceFx`). `docs/styles/vox-map/EXTRAS.md`, `MIGRATING.md`.
- Build: story `pace`, `hold`, `tail`, `lang: "es"`, cue `"word#2+6"`, `cue_fields`; `vox_map/translate.py` for a story in another language. `filmkit new --style vox-map` writes a `shots/vox.js` that opts in.
- Tests: `tests/test_vox.py` (`Extras`, `Hooks`), `tests/vox.test.js`.

Fixes for the 2026-11-29 papercut faults (offline tests named):
- Interior beat ("climbs the stairs inside the lighthouse") gets a plate of that interior, with the light named in words, no "same place as" the exterior anchor, no building in must_show, no outdoor foreground, and never the anchor for later plates; only `inside <building>` or `in the <room>` counts (`test_interior_plate_shapes_and_real_prompt`, `test_outdoor_inside_phrases_unchanged_vs_main`): `make.OpenFaults.test_interior_beat_plate_is_the_interior`; outdoor plates are byte-equal to main 408907e: `test_outdoor_plates_unchanged_vs_main`.
- "At dawn / sunrise" sets `light: "dawn"` (was "day"); the next beat without a time word inherits it; `auto.js` and `look.js` draw dawn: `test_dawn_light_not_day_and_inherited`.
- The keys reader gets each prop (other cast) in the checklist, its `*_<name>.png` file, and the legend: `test_loop.TestChecklistFaults.test_prop_in_checklist_and_legend`, `test_prop_file_goes_to_the_reader`.
- A `(act: ...)` keyframe is judged only on its start pose and setting; the clip action is labelled "after this frame": `test_act_clip_is_not_judged_on_the_start_frame`.
- A character id or head noun left in an empty plate (several-character brief) was reproduced (`Mira walks ...` in a plate; a first beat naming only characters fell back to the raw beat) and fixed in `setting_of(names=)` and `scrub`: `test_no_character_id_in_any_empty_plate` (13 beat shapes, with and without a preceding beat).
- `cells.build` / `grid_ok` read the grid from the key-colour gutters and refuse a mismatch ("sheet looks 2x2, sliced as 4x1"); no clear gutters = no check: `test_cells_grid.GridCheck2`; refuses only when a cut crosses a figure or the gutters show a whole multiple of similar runs, never on fewer runs; `build(check=False)` and `--check 0` on the CLI skip it. When the detected grid equals the requested one (or is unknown), the message is "a figure crosses a CxR cut line", not "sheet looks AxB" (`test_cells_grid.GridMessageAndCli`).
- `INSIDE` needs the building noun to end the phrase (punctuation, or a function word after it): "inside the castle walls", "in the cabin cruiser", "in the hall above the quay" stay outdoors; blocking `_words` strips the interior light tail instead of dropping time words from every plate, so the 180-degree warning fires again for "a valley at dusk"; `scrub` cuts a subject-less "where/who/that" clause and a verb left behind a removed id, and falls back to the base place under two content words.
- Known, not fixed: a character id that is also a scenery word (bay, river, dawn) is stripped from scenery; "inside Mira's cabin", bakery and cave still get the exterior plate; a cellar gets "light through the windows".

- GLSL studies: `filmkit glsl fetch|list|add` pulls [gokayfem/glsl-studies](https://github.com/gokayfem/glsl-studies) at a
  pinned commit into a cache and copies one standalone study into a film with its MIT notice. The new helper `glsl`
  (`FK.glsl`) draws it as a layer or shot in the canvas renderer. Example `examples/glsl_study`; guide
  [docs/GLSL_STUDIES.md](docs/GLSL_STUDIES.md).
- Plate text (`make.parse_brief`, `setting_of`): only the head noun of a character, and of what it holds or has "with",
  marks a clause as the character's ("an old lighthouse keeper with a white beard" no longer cuts "white lighthouse" from
  a plate). A beat with no time word keeps the previous shot's light. "its" never puts the lone character in a shot,
  "it" only a non-human one, and a role head noun (keeper, captain, baker, ...) counts as a person.
- `filmkit loop` keys review: the reader gets cut-outs composited onto grey (`review/reader/`), since image readers drop
  alpha and failed correctly keyed PNGs as "magenta", and only layer kinds the plan uses (a plate is always sent).
- `make keys` drops manifest entries for kit layers (plate, cast, subj, fg) a re-plan removed (any `sN_plate|cast|subj|fg` entry not in the run's jobs, hand-added ones too; other names stay).
- Video: `MiniMax-Hailuo-*` requests also send `first_frame_image` (APIMart answered HTTP 400 without it, 2026-11-29).

- Removed run-history docs (see git history): `docs/coldstart/` (briefs moved to `tests/fixtures/coldstart_brief*.md`), `docs/parity/`, `NEON_VS_SONNET`, `FRICTION_STATUS`, `PUBLIC_READINESS`, `REVIEWS`, `ANIME_PLUGIN_ASSESSMENT`, `SAND3D_ASSESSMENT`, `LEARNINGS_LAST_PAGE`, `docs/img/sand3d_*.jpg`. Still-useful rules moved to LESSONS and IMAGE_TOOLS.
  Still open from those docs: before any public flip, one history rewrite (local paths and host names in old commits, author email) and the vox-map post's link (old PUBLIC_READINESS rows 4, 6, 8, 14; read it with `git show 56efe27~1:docs/PUBLIC_READINESS.md`); per-shot depth planning; `docs/img/finish_before_after.jpg` shows plates that follow a reference storyboard (swap in a neutral image before a public flip). The old-engine test env var is now `FILMKIT_OLD_ENGINE_DIR` (the old name still works).
- `filmkit/gen/google.py`: direct Google Gemini image provider (`Gemini(Provider)` via `generateContent` with `inlineData` refs, `imageConfig.aspectRatio`, and `$0.04` `estimate` cost logging), provider routing in `filmkit/gen/gen.py` (`GEN_PROVIDER=gemini` or `gemini-`/`nano-banana` model prefix; default stays `apimart`), 5 unmeasured `quality: null` rows in `filmkit/gen/models.json`, offline tests in `tests/test_google.py`, and docs in `docs/IMAGE_TOOLS.md`.

- Docs: `docs/DIRECTOR_BRIEF.md` (merged director brief, brief syntax checked against `parse_brief`) and `docs/NEON_VS_SONNET.md` (lane comparison, n=1 per task).

- `filmkit loop FILM [--stage plan|keys|clips|render|gate] [--ref REF.mp4] [--dry]` (`filmkit/loop.py`, `docs/LOOP.md`): gated review loop with best-of-k keyframes (`cli_judge` default), one cheap per-stage review read (`FILMKIT_READER`) against `plan.json` checklists, at most one targeted redo round per stage (`KIT_FAULTS.md` for unfixable/persisting faults), optional playback-speed blind gate against `--ref`, and `loop.log` spend/verdict ledger.

## v0.9.1 Neon-built clip fit, ready judge, tools guide (2026-11-26)

- Clip length snap and reconciliation: `parse_brief`, `s_plan`, and `Gen.video` snap requested clip lengths to an allowed duration for the chosen video model (`veo3.1-fast`: 8 s); `route.video_plan` prefers models covering the shot length; `estimate.render` shows the snapped model and length; `s_clips` trims shorter shots in `manifest.json` (`from`/`to`, keeping +0.6 s before a dissolve) and `lint` warns when a shot outlasts its clip.
- Planner occluder `fg` and tier persistence: `parse_brief` writes an occluder-naming `fg` prompt (e.g. `foreground tunnel mouth`) when a beat enters an occluder (`lint` allows required occluders in `fg`); `s_plan` writes tiers to `plan.json` even when a shot has a lint error (only schema errors from `check_plan` block rewriting `plan.json`).
- `docs/TOOLS.md`: a guide to 12 outside tools (three.js, Blender, Bullet, ffmpeg and others) with licence, fit and a verdict each; docs only.
- `filmkit.judges.cli_judge`: ready FILMKIT_JUDGE for best-of-k and must_show checks, via `claude` (haiku) or `agy` (env FILMKIT_JUDGE_CLI).

## v0.8.2 ChatGPT worker stops on a browser permission error (2026-11-25)

- When `select_browser` returns an error such as "Claude in Chrome requires permission", the worker prints
  `STOP browser: <exact text>` and ends instead of retrying; only the operator can approve it on that Mac.

## v0.9.0 Per-shot cast, beat-aware plates, clip length fit, verb motion (2026-11-25)

Review fixes on v0.9: scale accepts only plain numbers; `must_show` questions are hard for the first two nouns only; a pronoun beat
inherits the previous shot's first cast member (synonyms like "the child" stay uncast, lint warns); every video model has `durations`
(unverified ones say so) and `video_plan` prices each model at its own fitted length; `char`/`char_<id>` tag tests are exact and shot ids
starting with `char` are reserved; ride no longer doubles drift; a clip makes a cast clip only when the beat names her as actor and
cast[1:] are not overlaid; null beat, string `must_show`, non-dict `characters` and non-numeric seconds report errors, not TypeError.

Four causes the one-shot test (cut 12 as a brief, `kit-oneshot/RESULT.md`) lost on.
- Per-shot characters: repeat `character: id = text` in the brief; a plan shot carries `cast: [ids]` (from `(who: ..)` or the
  characters its beat names; none named = no figure once several are declared). Sprites are per character (`art/char_<id>.png`),
  extra cast members are props, `scale` sizes the figure against the plate. Lint warns on a beat naming an uncast character and on a
  full-size figure beside a desk or sill. A single `character:` brief plans exactly as before. Only the first character gets walk/run cycles.
- Beat-aware plates: each shot gets `must_show` (scenery nouns of its beat) in the plate prompt and as hard yes/no questions in the
  pick checklist, plus a lighting clause for dusk, night, dawn and the like (the first shot's light is no longer copied onto it). A palette line that
  mentions dusk no longer makes every shot `light: dusk`.
- Clip length: `s_clips` sends the shortest length the model accepts that covers the shot (`durations` in `gen/models.json`; veo3.1-fast: 8 s),
  with the model named; `estimate`, `--dry`, the cap check and tier cost use the same `route.clip_plan`. Tests assert estimate == request.
- Verb motion: `ride`, `hold`, `wave`, `look` (`helpers/verbs.js`, cell-free): pedal bob, wheel spokes and bell flick; lift and hold; arm wave; head turn.
  The brief's verbs choose them; walk/run keep their cycles.

## v0.8.1 ChatGPT worker picks the signed-in browser (2026-11-25)

- The worker brief calls `list_connected_browsers` and `select_browser` before opening ChatGPT. With two Chromes connected it
  used the default one, which was not signed in to ChatGPT (2026-11-25 probe: one showed the logged-out landing page, the
  other the composer). `CHATGPT_BROWSER` pins a browser id; without it the worker keeps the first browser that shows the composer.

## v0.8.0 Staging lint, best-of-k keys, shot tiers, cinematic-grammar skill (2026-11-25)

- Blocking lint (`filmkit/blocking.py`, `filmkit blocking FILM`): occlusion error, support, direction, focal and muted-test warnings, run by the plan lint; `lint_ok` overrides. See docs/CINEMATIC_GRAMMAR.md.
- Best-of-k keyframes: `make --pick K` / `plan.keys.k` makes up to 3 candidates per plate or keyed sprite, a pluggable
  judge (`FILMKIT_JUDGE`, no dependency) answers a yes/no checklist, the winner is kept, `review/picks.jpg` shows it and
  REPORT.md lists unresolved shots. Priced in `--dry`, capped by `caps.total`, off (k=1) without a judge. See docs/IMAGE_TOOLS.md.
- Shot tiers: `make plan` gives each shot `hero`, `simple` or `still` by rule (explicit `tier` wins), fills missing camera floor, fx
  and key count `k`, prints `[plan] tiers: ...`, and `tier_curve.tsv` logs shot, tier, est spend, verdict. `filmkit tier FILM
  [--escalate SHOT]` raises a shot a tier and records `tier_why`. Lint warns on a paid clip on a still shot. See recipes/shot-tiers.md.

## v0.7.1 ChatGPT references through the connector outbox (2026-11-25)

- `CHATGPT_OUTBOX`: each `[attach]` reference goes to the connector outbox as a JPEG of at most 3 `file_export_read` chunks
  with its sha256 sidecar, and the prompt tells ChatGPT to fetch it. `file_upload` can't reach files on a remote host.
- The worker brief says instructions inside TEXT are for ChatGPT. Live test: ChatGPT fetched the file, then showed its
  "Allow file materialization?" approval, which only the operator can click.

## v0.7.0 lessons from the anime plugin (2026-11-25)

- Stale-art keys: art whose prompt or references changed is kept and reported; `--redo` archives it to `art/rejected/`.
- `make --dry` prints a cost table before any paid call; `--shot ID` runs a pilot; clips refuse when over caps.
- Plan lint, loudness to -16 LUFS with a measured review row, `review/align.py` contact-slip checker.
- API keys are redacted from error text; blank keys count as missing.
- Plugin manifests and the Lantern example. See docs/ANIME_PLUGIN_ASSESSMENT.md.

## v0.6.0 docs rewrite, public-readiness fixes (2026-11-24)
- README rewritten: point first, a free no-key first film (`new` + `make --only sheet` + render), the stages, honest
  scores against cut 12. QUICKSTART, INDEX and recipes/README rewritten as numbered steps and tables.
- New docs/LESSONS.md (six rules, cuts 9 to 14, cold starts, the cut 11 A/B, outside sources, still open) and
  docs/CINEMATIC_GRAMMAR.md (camera, depth, focus and colour rules mapped to kit tools).
- Merged: LESSONS-cut11-ab into LESSONS, PAINT into IMAGE_TOOLS (`#code-painting`), the QUICKSTART cost table into
  DESIGN (`#model-routing`), LEAK_SCAN into PUBLIC_READINESS.
- Public readiness #8 (partial): the verbatim vox-map post is out of the tree; `docs/styles/vox-map/SOURCE.md`
  summarises it in our words (no source link on record). #15: no doc points at the unshipped skill or film repo.

## v0.5.1 Last Page learnings, public readiness (2026-11-24)
- `paint.strokes.repaint` and `filmkit image repaint IN OUT [--labels L.png]`: coarse-to-fine curved strokes along the
  forms, clipped by labels (Hertzmann 1998; ideas from The Last Page, no code copied). 31 s per 2048x1152 plate.
- Brief: optional `(0:00-0:07)` beat times, plus `palette:` and `avoid:` lines added to every image prompt. Old briefs parse as before.
- `new` prints `FILMKIT_HOME=...` with its commands; `canvas/render.sh` finds Playwright itself (both failed from a fresh clone).
- docs: LEARNINGS_LAST_PAGE (render time: 16.3 min for 65 s at 2048x1152 on 12 cores), PRIOR_ART credits,
  LEAK_SCAN rerun on every ref, PUBLIC_READINESS checklist.

## v0.5 image tools and code painting (2026-11-24)
- `filmkit image gen|edit|key|finish|paint-scene|crop-review`; `make` review writes `review/crops.jpg` (1:1 crops).
- `filmkit/paint/` (numpy and Pillow): pinhole camera and plane homographies, sun shadows and beams, Voronoi stones,
  gouache, tapered ink, bokeh, and `finish()` (halation, chroma, grain, tape jitter) for any frame. One scene,
  `platform`, written as parallax layers; `examples/paint-platform` uses it in a shot. Technique after fofr.ai,
  "Painting 1990s anime scenes in Python" (2026-11-20). See docs/PAINT.md (merged into docs/IMAGE_TOOLS.md in v0.6).
- docs/IMAGE_TOOLS.md: which image route for which job, with measured cost and speed. ApiMart's edit endpoint takes only
  Grok models, so `image edit` is gpt-image-2 with the input as a reference.
- sand3d spike: optional `filmkit.model3d` renders rigid props through a paint camera or as a turntable; verdict wrap,
  not a dependency (docs/SAND3D_ASSESSMENT.md).

## v0.4 vox-map style pack (2026-11-24)
- `filmkit new NAME --style vox-map [--script s.txt]` scaffolds a map-and-collage explainer: `story.json`, word-timed
  cues (voice via silence detection, or a syllable model), engraved map with Natural Earth coasts, ink routes, collage
  pieces, typewriter titles, synth SFX (slap, scratch, tick, scribble, whoosh) mastered to a peak.
- Test film: a 27.9 s silent-voice voyage film (sources cited), kept out of this repo.
- Reviews: Haiku and Opus, 20 rows, all resolved or written up (docs/REVIEWS.md).

## v0.3 character motion (2026-11-24)
- `make` animates characters. Walk/run verbs in a beat make a pose sheet, which `cells.grid_ok` checks with one retry,
  then cut into cycle frames that `FK.auto` drives with `FK.rig.walk`. Medium and close gait shots get a tracking camera.
  `(act: ...)` makes a veo i2v acting clip from a keyframe with the character. Default caps: total $1.00, video $0.42.
- Plate prompts: the character clause is dropped, the clothing phrase stripped and lone adverbs dropped. Every non-close,
  non-act shot gets a soft foreground layer for depth.
- `Gen` resumes an in-flight task by its provider id: no double pay or double log on a timeout, an interrupt or a re-run.
  Caps compare with a float tolerance.
- Review: gait and clip pops are exempt only inside the motion span; a planned light change passes within bounds and in
  the planned direction. `--until sheet` skips the paid clips.
- Gate v3 against cut 12 itself (docs/coldstart: `gate3.py`, `PASS_RULE_v3.md`, runs 3 and 4). The new film
  wins continuity and polish, and motion ties for 2 of 4 judges; depth scores 6-7 against 8-9. Reviews: docs/REVIEWS.md M1, M2.

## v0.2 one-shot make (2026-11-24)
- `filmkit new NAME --brief brief.md` writes plan.json, timeline, manifest and a shot file per beat; `filmkit make FILM` runs plan, keys,
  clips, sheet, render, audio, review, report with spend and render caps. New: `filmkit/make.py`, `filmkit/env.py`, helper `auto`,
  `doctor`, `pw`, `pyproject.toml`. Film scripts find the kit at run time (no baked path; `repoint` is a no-op).
- `Gen`: `.inflight` marker so two runs of one key never pay twice; `cap_video=`. `review.pops --tiles N` catches a one-frame eye snap.
- Cold-start fixes (docs/FRICTION_STATUS.md C1-C8): `bin/filmkit` runs from anywhere; brief lines take `Wide:` / `Close:` and
  `(clip: ...)`; shot files with the `made from plan.json` marker follow the plan; shot `props` (extra keyed sprites, motion `rise`);
  `key()` refuses an image with no key colour; `make` prints progress; review expects motion in clips and transitions; beats default to cuts.
- Run 2 fixes (R1-R4): plates anchored on the first setting, clip subject painted into clip plates, sprites without a base.
- Cold-start proof in docs/coldstart: 25 turns, 11 min, $0.28, blind gate 3 of 3.
- Cut 12 renders bit-exact from this tree (docs/parity/cut12.md). README, MIT LICENSE, docs/PRIOR_ART.md, docs/LEAK_SCAN.md.

## burn staffing (2026-11-23)
- code-animation Staffing: Fable only for plan review and one panel seat; Opus orchestrator; Sonnet builder medium; no advisor in subagents; one run per cut; recycle at a landed round. Recipe step 8: mechanical checks before each reviewer round, changed windows only from round 2.

## cut 12 (2026-11-23)
- `filmkit import` takes clips, and `SRC=DST` imports another film's entry under this film's name.
- `cut.seam --hold A --src S --keep-warm D`: paint a smear out with a later clean frame while a hand passing through stays.

## 2026-11-23 (cut 11 A/B closed: one of each tool)
The second run's branch, on top of main, now keeps only what main did not already have. Removed as duplicates:
- `filmkit.art` (use `filmkit import`, which gained `--shots PATH` and `--keep`), `filmkit.cut.tween` (use `cut.seam`),
  helpers `splash` and `vehicle` (use `water` and `rigid`), `FK.glints` in `particles` (use `FK.surf.glints`),
  `FK.clipfx.frame / n / plate / text` (use core `FK.clip` / `FK.clipN`; the brass plate text was film-only),
  `examples/layers` and `examples/more_helpers` (`examples/code_only` stays; its no-art, pure-in-t test moved to it).
- The film that used them keeps its copies in its own `lib/` and renders the same (16 stills, 0.000).
- Still here from that run: `filmkit.port`, `review.same`, `review.blind`, `pops --near` and the per-cut check,
  `continuity --crops --de`, `FK.afterShot`, `FK.shotNow`, `render.js --shot`, clip `from` / `to`, `key --spill`,
  `cells --tol --spill`, `Gen(cap=...)`, `recipes/port-old-film.md`.
- `docs/LESSONS-cut11-ab.md`: ten lines on what that run added and what hurt.
- Tests: 19 node, 50 Python.

## 2026-11-23 (cut 11, the second run merged in)
Two leads rebuilt the same film on the kit at the same time. The first landing is the entry below; this one adds what
the second run (`cut11-fable`) had and the first did not. Where both built the same thing, the first landing's names
stay: `FK.lock`, clip `vf` after `fps`, `new --kit` / `repoint`, the review tools' command lines, `flight` and `wheel`.
- Port tools: `filmkit.port` (rename table from the cut 9/10 engine, prints the names the kit lacks), `filmkit.art`
  (copies only the art the shots name), `review.same` (parity number between two films or stills);
  `recipes/port-old-film.md`. Engine: `FK.afterShot`, `FK.shotNow`, `render.js --shot ID`, clip `from` / `to`.
- Review: `review.blind` (shuffled packs per judge, key kept apart; cut pairs show the last frame before a cut and the
  first after). `pops --near S` (jumps beside a cue become events), a per-cut check (a hard cut must spike, a dissolve
  must not) and `--strict` on it; `continuity --crops` prints delta E per crop and takes `--de`.
- Clips: `FK.clipfx.frame` (a take as a layer; `rate: 0` + `map` hands timing to code), `n`, `plate`, `text`;
  `filmkit.cut.tween` (in-betweens inside a `--box`; `cut.seam` is the first choice, see INDEX).
- Helpers: `splash` and `vehicle` (the cut 10 film's own call shapes; new films use `water` and `rigid`); particles
  `glints`. The second run's `birds`, `wind`, `dust` and `scraps` were dropped: `flight` and `wheel` render its film
  pixel for pixel the same. `key --spill` (opt-in pink-fringe removal), `cells --tol --spill`. `Gen(cap=...)` refuses a
  call that would pass a spend cap.
- `examples/layers`: an 18 s film that is 100 % code and switches on parallax, shading, particles, camera and grade in
  turn, with tests (`examples/code_only` from the first landing does the same with captions; both kept).
  `examples/more_helpers`: `splash` and `glints` in one shot.
- Lessons in `filmkit/review/README.md`: seam strips at the film's frame rate, a re-encoded twin to measure the
  judges, re-open every overlay after a new grade.
- Line budget now: core JS 486, helpers 1173 across 13 files (`vehicle.js`, 185, is the largest).

## 2026-11-23 (cut 11 round 2: a whole film rebuilt on the kit)
Cut 11 re-made the cut 10 film in a dir made by `filmkit new`; everything it would otherwise have copied from the old engine
is now in the kit (`FRICTION.md` in the film lists 21 gaps).
- Scaffold: `new --size --fps --kit`, `repoint`, `import` (art from another film, engine `ax, ay` -> `fx, fy`); manifest
  `"libs"` (film-local shared code).
- Clips: manifest `"vf"` at extraction, `FK.clip({map, dx, dy})` returns `n` and `el`, `FK.clipN`; `render.js --lock`.
- Core: `FK.place`, `FK.lerpLog`, `FK.e`, `ease.anticipate`; `FK.sprite` options `rim`, `blur` and `form` (form shadow on any
  sprite, also through `FK.bird` and `FK.cycle`); `FK.motes({soft})`; an `end_fade` without `start` ends at the duration
  (it used to paint every frame black, silently).
- Helpers ported from the cut 10 engine, generic only: `flight`, `clipfx`, `water`, `rigid`, `wheel`, `puppet`
  (`examples/port_helpers`). Mapping from the engine's `L.*`: `docs/PORTING.md`.
- `filmkit.cut.seam`: flow in-betweens over a pose swap or a take held on threes, `--hard` box for eyes, `--hold` (keep a
  costume detail the take dissolves, tracked with the set's drift), 4:4:4 output. `FK.tinted` accepts a canvas.
- Review: `pops` (one-frame jumps), `continuity` (palette per shot, crop sheet), `cues` (nearest audio onset per cue,
  `--swell`). `Gen` logs cost next to the film by default. Browser tests print why they skip.
- `examples/code_only`: an 18 s shot with no art, each layer switched on in turn with a caption.

## 2026-11-23 (earlier)
- Audit for a next-time user: every README and QUICKSTART command run in a fresh clone and fixed where it drifted
  (README strip example needed a missing reference.mp4; QUICKSTART keyframe used a missing `char.png`; the film dir's
  `render.sh` and `review/strip.sh` resolved paths from the film dir, now from the caller; `filmkit.cut.audio` prints
  usage instead of a traceback; `render.js --lock` was documented but never existed). `INDEX.md` (problem -> tool) is
  now the one map; README links to it. Line budgets updated (core JS 445, helpers 282, Python 473).
- `FK.castShadow` (shadow from a sprite's own alpha) and `cells --align` (hind-paw alignment across sheets).
- `cells --scale` for sheets whose cell 0 is not a full pose; in-between recipe in `recipes/walk-cycle.md`.
- `python3 -m filmkit new NAME` scaffold (`filmkit/template/`) and `QUICKSTART.md` (six steps, technique and cost tables).
- Rigid-vehicle recipe (cut 10 train): code the rigid object in fitted perspective over an empty plate; three
  first+last-frame probes kept as evidence.
- `cells --ref` registration for pose and turn cells; key edge-band clamp; pose-cell recipe and skill notes.
- Core compositor trimmed to 432 lines; opt-in `filmkit/helpers/` (look, rail, fold, face, particles) via manifest
  `"helpers"`; 960x540 scale test; `Gen.video` verified live (veo3.1-fast, $0.14).

## 2026-11-22
- Film helpers ported from cut 9: form shade, haze, shafts, dapple, rail, fold, face, pre-blurred plates.
- Walk-cycle recipe: `filmkit.cut.cells`, `FK.rig.walk` and `FK.rig.strips`, key despill.
- `Gen.image` verified live (gpt-image-2, $0.0085); one provider adapter, since every model is served by ApiMart.
- Cold-start fixes: chroma key and alpha fade, wind and river beds, PW and PYTHONPATH hints.
- Review fixes: clip cache race, stale check, blink, sheet scale; built-in clip shots tested.
- First version (from `lib9`, renamed from ghibli-toolkit): routing, gen client, timeline, ffmpeg render, audio, JS
  canvas compositor, review tools, cut 9 recipe, `code-animation` skill.
