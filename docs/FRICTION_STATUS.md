# Friction status: every earlier cold-start and cut 11/12 row

Sources: the friction log of an earlier cold-start film (a fox on a misty bridge; 30 rows in five rounds) and the cut 11 log.
The cut 12 log is byte-identical to the cut 11 one, so its 24 rows are listed once. Those logs stay with their films. "Proof" names the test or check that holds the fix.
Rows that were process, not kit, say so. Status as of v0.2.0.

## Earlier cold start (fox on a misty bridge)
| # | friction | status | proof |
|---|---|---|---|
| 1 | brief said `lib9`; the kit is its own repo | closed (process) | the kit is `film-kit`; nothing says lib9 |
| 2, 12 | Playwright tests skipped silently without `PW`; no way to find Playwright | closed in code | `filmkit/env.py` finds it ($PW, cache, node, npm root, bounded search); `tests/pwskip.py` uses it; `test_playwright_found_without_pw`; 0 browser skips with `PW` unset |
| 3 | `from filmkit` needed an undocumented PYTHONPATH | closed in code | `python3 -m filmkit make` sets PYTHONPATH and FILMKIT_HOME for every step; `pyproject.toml` for `pip install -e .`; `test_scripts_find_the_kit_from_elsewhere` |
| 4 | `timeline.load` left the file open | closed | `with open` in `timeline.py` |
| 5 | no alpha from image models | closed in code | `filmkit.cut.key`; `make` keys every sprite; `test_key_and_fade` |
| 6 | no sustained ambience | closed in code | `audio` kinds wind and river; `make` adds the plan's bed; `test_bed` |
| 7, 11 | several shots in one file, no shared code | closed | manifest `"libs"`; `FK.auto` shot files from the plan; `test_libs_order_and_escape` |
| 8, 11 | camera past the plate edge showed a hard edge | closed in code | `FK.auto` computes `cover >= 1 + 2 d maxPan / W` (+0.04); CANVAS.md gotcha for hand shots |
| 9, 11 | `review.strip` with no args gave a traceback | closed | usage text; `test_cells_and_strip_usage` |
| 10, 12 | walk was a 2-frame slide | closed (recipe) | `recipes/walk-cycle.md`, `FK.rig.walk`; `make` does not auto-walk (subjects breathe, bob or drift) |
| 13 | ground-line remover cut through the body | closed | `cells.py` bottom 6 % only |
| 14 | key-colour fringe | closed | unmix despill; `test_spill` |
| 15, 16, 26 | shared checkout switched by two sessions; worktree name clash; swallowed `git worktree add` output | open (process) | not kit code. The rule: one worktree per session under your own name, check `git worktree list` |
| 17, 23, 30 | pose cells of another sheet scaled or registered wrong | closed | `cells --ref`, `--scale`; `test_ref_registration_and_key_edge` |
| 18 | key.py divide by zero at the tolerance edge | closed | clamp; `test_ref_registration_and_key_edge` |
| 19, 24 | dissolve between pose cells showed two heads | closed (recipe) | hard swaps, `recipes/walk-cycle.md` |
| 20 | a gen job started twice paid twice | closed in code | output cache plus `.inflight` marker in `Gen`; `test_inflight_marker` |
| 21 | previous cell drawn under the new one left a ghost | closed (recipe) | walk-cycle recipe |
| 22 | helpers moved; manifest needed `"helpers"` | closed in code | `new --brief` writes the helper list |
| 25, 27 | `ctx.filter` blur on a small shape drew nothing | closed | `FK.castShadow`, `FK.blurred`; `test_cast_shadow_follows_alpha_silhouette` |
| 28 | hind paw at a different x per cell | closed | `cells --align`; `test_align_feet_on_hind_paw` |
| 29 | 2x2 sheet sliced as 4x1 | open (judgement) | the recipe says to view the cells; no automatic check of the grid |

## cut 11 / cut 12 (porting the hand-built film to the kit)
| # | friction | status | proof |
|---|---|---|---|
| 1 | `new` had no size or fps flag | closed | `new --size --fps`; brief keys `size`, `fps`; `test_scaffold_size_and_fps` |
| 2 | `new` baked the kit path into the film's scripts | closed in code | scripts resolve the kit at run time (`FILMKIT_HOME` or `import filmkit`); `test_no_kit_path_anywhere`; `repoint` is a no-op |
| 3 | no art import from another film | closed | `filmkit import`; `test_convert_group_and_idempotent` |
| 4 | no film-local shared code | closed | manifest `"libs"`; `test_libs_order_and_escape` |
| 5, 6 | clip filter, frame map, breathe/track/flick | closed | clip `vf`, `FK.clip({map})`, helper `clipfx`; `test_clip_map_n_and_lock`, `test_vf_in_stamp` |
| 7, 8, 9 | flight, splash, rigid vehicle were film code | closed | helpers `flight`, `water`, `rigid`; `test_every_helper_draws` |
| 10 | `render.js --lock` was documented, not built | closed | `test_clip_map_n_and_lock` |
| 11 | no continuity, pop or cue check | closed in code | `review/{continuity,pops,cues}.py`; `make review` runs pops and continuity on every film |
| 13 | `Gen` cost.log was cwd-relative | closed | log next to the film; `test_gen_log_default` |
| 14, 18, 22 | no repair for a take on threes or a dissolving detail; 4:2:0 darkening | closed | `cut.seam`; `test_threes_to_ones`, `test_hold_follows_drift`, `test_hard_box_keeps_keys` |
| 15, 16 | engine conveniences and auto form shade missing | closed | core and `FK.sprite` options, helper `puppet`; node tests |
| 17 | one missing shot file stops every still | wontfix (by design) | `new --brief` writes every shot file, so a fresh film never hits it |
| 19 | cut 10 soundfont lived in another repo | closed (film side) | film's `audio/make_audio.py` path list |
| 20 | `cues` picked the loudest onset | closed | nearest onset; `test_cues_offsets` |
| 21 | `end_fade` without `start` gave black frames | closed | default start; `make review` also checks for black frames outside the planned fades |
| 23 | `FK.tinted` failed on a canvas | closed | width/height fallback; node tests |
| 24 | pops missed a one-frame eye snap in a face box | closed in code | `pops --tiles N`; `test_small_tile_one_frame` |

## Found in the v0.2 smoke run (before the cold start)
| # | friction | status | proof |
|---|---|---|---|
| S1 | plate prompt carried the beat's character, so the model painted the fox into the background | closed in code | default plate prompt asks for the empty setting |
| S2 | sprite came back as a painted scene in a magenta vignette; the key left a blob | closed in code | `cut.key.on_key` scores the key fraction; one automatic retry, then a clear error; `test_scene_in_vignette_scores_low` |

## Found in the v0.2 cold start (The Lantern Keeper, run 1: 33 turns, 9.9 min)
| # | friction | status | proof |
|---|---|---|---|
| C1 | `python3 -m filmkit` failed outside the kit without PYTHONPATH | closed in code | `bin/filmkit` shim sets PYTHONPATH and FILMKIT_HOME; QUICKSTART uses it |
| C2 | `new --brief` pasted "Wide:" and "(clip: ...)" into plate and subject prompts | closed in code | framing prefix sets the view and subject size, `(clip: ...)` becomes the shot's clip; `test_brief_to_plan` |
| C3 | plan.json edits never reached the shot files | closed in code | files carrying the `made from plan.json` marker follow the plan; deleting the line keeps hand edits; `test_plan_stage_and_no_overwrite` |
| C4 | no second sprite per shot (the lantern) | closed in code | shot `props` (keyed by `make keys`, drawn by `FK.auto`, motion `rise`); `test_sheet_from_placeholders_and_art` |
| C5 | `key()` turned an image with no magenta into an opaque PNG without a word | closed in code | root cause: with the keyed `char.png` as a reference the model answers with a transparent background, read as black; `cut.key.flat` paints alpha onto the key colour first; `key(require=.02)` raises on a truly keyless image; `test_transparent_background_counts_as_key`, `test_key_refuses_an_image_without_the_key_colour` |
| C6 | `make` ran minutes with little output | closed in code | a line per finished image, a background hint at start, QUICKSTART says so |
| C7 | pops and continuity FAILed on the veo clip and planned dissolves | closed in code | flags inside clip shots and transitions are reported as expected; palette jumps fail only on hard cuts |
| C8 | judges saw double exposures at the dissolves (not a child row; from the blind gate) | closed in code | beats default to hard cuts after the opening fade |

## Found in the v0.2 cold start, run 2 (25 turns, 10.7 min)
| # | friction | status | proof |
|---|---|---|---|
| R1 | plate prompts still carried the character's actions | closed in code | `setting_of`: the first beat's setting anchors every plate, character clauses dropped; `test_brief_to_plan` |
| R2 | a clip is made from an empty plate, so the heron had nothing to animate | closed in code | a `(clip: ...)` shot's plate asks for the clip subject in place; `test_brief_to_plan` |
| R3 | `make` stages run past a 2-minute tool timeout | closed (docs + output) | per-image progress lines, a background hint at start, QUICKSTART says to background it |
| R4 | a keyed sprite came back standing on a little platform | closed in code | `SPRITE` asks for no base or platform; `test_brief_to_plan` |
| K1 | (keys-only live check on `examples/brief.md` after run 2) subject prompts carried the place, and alpha answers scored 0 on the key check | closed in code | subject prompt is the action only (`pose_of`); `flat` above; the check's 10 keys all clean, $0.204 |
| M | subjects mostly hold a pose; judges rate motion 3-5 of 10 vs cut 12 | closed in code (v0.3) | walk/run verbs make gait cycles from a pose sheet, `(act: ...)` makes a veo acting clip; motion 5-6 in the v0.3 gate (ties cut 12 for Opus and Sonnet) |

## Found in the v0.3 cold starts (runs 3 and 4, brief3.md)
| # | row | status | fix |
|---|---|---|---|
| V1 | a 115 s tool timeout killed `make` mid-clip; the `.inflight` marker held no task id, so the clip was orphaned (maybe billed, never logged) | closed in code | the marker holds the provider task id; a re-run resumes polling it, skips the caps (already paid) and never logs twice; timeout keeps the marker |
| V2 | plate prompts read "the runs up the meadow path", poses "alone" | closed in code | character clause dropped from plates, clothing phrase stripped, lone adverbs dropped; `test_plate_pose_edges` |
| V3 | review FAILed the planned sunset grade change and the in-place walk cycle | closed in code | continuity passes a planned light change within bounds and in the planned direction; pops are exempt only inside the gait span after the cut-in |
| V4 | `new` printed `python3 -m filmkit make`, which fails without an install | closed in code | prints the kit's `bin/filmkit` path |
| V5 | 3 x 0.14 = 0.42000000000000004 > cap 0.42 refused a third clip | closed in code | caps compare with a 1e-9 tolerance; `test_cap_float_sum_not_refused` |
| V6 | `make --until sheet` ran the paid clips stage first | closed in code | `--until sheet` skips clips (clip shots show their plate) |
| V7 | `new` writes caps.renders 2; the task wanted 1 | kept | 2 is the default for a draft plus a final; the plan says so and is editable |
| open | depth: 6-7 vs cut 12's 8-9 in the v0.3 gate | open | needs per-shot depth planning (mid layer, overlap, parallax move); see `coldstart/README.md` |
