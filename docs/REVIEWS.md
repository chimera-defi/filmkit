# Reviews

Each milestone: a Haiku reviewer first, then an independent Opus reviewer on the frozen diff; both run the tests.
Fable reads once, at the end. A row is closed when a commit fixes it or the reason to keep it is written here.

## v0.3 M1: automated character motion (diff 9f8b7f3..1982c33, frozen in review)
Tests at review: Python 76 OK (1 skipped); node 20 (19 pass, 1 skipped). After fixes (c32df24): Python 80 OK (1 skipped); node 21 (20 pass, 1 skipped).

| # | from | severity | finding | resolution |
|---|---|---|---|---|
| 1 | Opus | should-fix | gait prompt asked for "same ground line"; `grid_ok` ran on the raw sheet, so that line touches the cell edge and both tries fail | prompt says "feet on one shared baseline, no ground line"; `grid_ok` erases ground-line rows first |
| 2 | Opus | should-fix | the sheet prompt began with the plan style ("... background art") | SPRITE's look phrase instead |
| 3 | Opus | should-fix | a failed gait sheet stopped the keys stage before any plate | the error is collected, the other jobs run |
| 4 | Opus | should-fix | wide gait walkers left the frame (run ~2600 px in 6 s) | pace capped so travel <= .45 W per shot |
| 5 | Opus | should-fix | tracked framing was not waist-up (head at .42 H) | TRACK medium (.95, 1.27), close (1.2, 1.5): thighs-up |
| 6 | Opus | should-fix | cycle ids walk/run clash with imported cycles | ids gait_walk / gait_run |
| 7 | Opus | nit | a shot that becomes act keeps its empty plate | cast keyframe has its own tag `<id>_cast` |
| 8 | Opus | nit | cast plate prompt used the action as the place | base setting when `where` is the action |
| 9 | Opus + Haiku | nit / risk | "steps" read as walking; "left" anywhere in the beat flipped the walker | `steps` dropped; left only right after the verb |
| 10 | Opus | nit | "the same a small girl" | leading article stripped |
| 11 | Opus + Haiku | nit | gait/cast without character, gait on a prop passed check_plan | check_plan errors |
| 12 | Opus | nit | grid_ok checked only left/right cell edges | top/bottom too |
| 13 | Haiku | bug | new `_ground` (any 35 % run) could erase a wide dark hem | line = run wider than 1.25x the figure's widest row above the band |
| 14 | Haiku | risk | `feet()` crashed when no pixel > 128 | falls back to the full width |
| 15 | Haiku | deviation | x .38 / wide drift differ from spec | kept on purpose: lead room ahead of the walker; a pan slides the ground under planted feet (smoke stills) |
| 16 | Haiku | nit | node test of the track camera holds by construction | kept; real-frame check: stills `smoke_walk3` (walker holds its place while the plate pans) |
| 17 | both | test gaps | retry/both-bad, ground-line sheet, cast refs and clip prompt, zero-call re-run, run gait, wide in-frame | tests added |

## v0.3 M2: run 3 friction, resume by task id, fg layers (diff 1822912..64cd90a)
Haiku review at 5896de6. Fixes in 907a816 (builder) and 64cd90a (run 4 friction). Tests after fixes: Python 86 OK (1 skipped); node 21 (20 pass, 1 skipped).

| # | from | severity | finding | resolution |
|---|---|---|---|---|
| 1 | Haiku | high | the marker was deleted on timeout or Ctrl-C while the provider task was live, so a re-run paid again | unlink only on download or terminal failure; `test_timeout_keeps_marker...` |
| 2 | Haiku | high | the cap check refused to resume an already-paid task | caps run only when there is no task id |
| 3 | Haiku | high | a crash between record and download logged the cost twice on resume | marker `<tid> recorded` before `_record`; resume skips it |
| 4 | Haiku | medium | a None task id was written; a non-atomic write; a failure after submit dropped the marker | id validated, tmp + `os.replace`, kept after submit |
| 5 | Haiku | medium | SIGKILL between the provider accepting and the marker write | documented in `_claim` (the window is the HTTP round trip) |
| 6 | Haiku | low | TOCTOU on marker reads | FileNotFoundError caught, claim retries |
| 7 | Haiku | medium | a character clause with no place word dropped all scenery | keeps the rest of the clause |
| 8 | Haiku | medium | "in the red coat" read as a place | `strip_dress` before the place search |
| 9 | Haiku | medium | a lone adverb became the pose | -ly adverbs dropped, "standing" if nothing is left |
| 10 | Haiku | high | the gait pops exemption covered the whole shot, cut-in included | exempt only after 0.25 s into a gait or clip shot |
| 11 | Haiku | medium | any palette jump passed on a planned light change | fails above 2x the limit or against the planned direction |
| 12 | Haiku | low | test gaps (timeout, resume past cap, plate edge cases) | tests added |
| 13 | Opus | high | any submit error freed the inflight key, including a ReadTimeout or Ctrl-C after the provider took the POST: pays twice | key freed only on a provable refusal (4xx, no task id, connect failure); otherwise the marker stays and the error says to check the provider |
| 14 | Opus | high | `s_clips` checked the video cap itself and blocked resuming a paid task | skipped when a marker holds a task id |
| 15 | Opus | medium | an expired task id polled pending forever | 404 or empty `data` counts as failed and clears the marker |
| 16 | Opus | medium | marker set "recorded" before the cost row: a kill lost the cost | cost row first, with the task id; resume skips a logged id |
| 17 | Opus | medium | two live runs polled one task; shared tmp name crashed | O_EXCL `.poll` lock with the owner's pid (dead owner taken over); `.tmp.<pid>` |
| 18 | Opus | medium | `strip_dress` took clothing words ending in -s as the verb | clothing nouns skipped |
| 19 | Opus | low | download saved a 403 page as the image | `raise_for_status`, `text/*` rejected, `.part` then rename |
| 20 | Opus | low | the -ly filter dropped lily, belly, family | exception list |
| 21 | Opus | low | 4 key threads could pass the cap together | Gen checks and reserves `est` under its lock |

After fixes (34007bb): Python 95 OK (1 skipped); node 21 (20 pass, 1 skipped). Not done from row 15: a resume-count fallback;
a 404 or empty reply is enough on ApiMart.

## v0.4: vox-map style pack
Haiku review on bfe04c2 (Python 90 OK, 1 skipped; node 24, 23 pass, 1 skipped), fixed in 72b61c8. Opus review on the
frozen diff at 2d5b3c7 (Python 92 OK, 1 skipped; node 24, 23 pass, 1 skipped), fixed in 2cd88c7 (Python 98 OK, 1 skipped;
node 24, 23 pass, 1 skipped).

| # | from | severity | finding | resolution |
|---|---|---|---|---|
| 1 | Haiku | med | cue `"Seville#0"` silently resolved to the last occurrence | `#n` below 1 is an error |
| 2 | Haiku | med | Python hard-coded the sound tokens instead of reading `tokens.json` | build reads `tokens.json` |
| 3 | Haiku | med | `timeline.json` had no per-beat cues | `beat{k}` cues added |
| 4 | Haiku | med | `paper.py` imported scipy, which is not a dependency | numpy/PIL blur |
| 5 | Haiku | med | worktree differed from the frozen diff (Natural Earth `earth()` uncommitted) | committed and re-reviewed by Opus |
| 6 | Haiku | low | `"Seville#x"` gave "word not in script" | separate malformed-index error |
| 7 | Haiku | low | a highlight listed before its sheet never drew | sheet looked up by id |
| 8 | Haiku | low | no `filmkit/styles/__init__.py` | added |
| 9 | Haiku | low | `node --test tests/` fails on Node 24 (directory argument) | docs use `node --test tests/*.test.js` |
| 10 | Haiku | low | tick-per-letter vs 3-frame merge; X stroke length | kept: spec gaps, written in docs/styles/vox-map/NOTES.md |
| 11 | Opus | med | the scaffold failed to build one- and two-sentence scripts (beats clamped, fixed `end`) | elements on missing beats dropped; tests for 1 and 2 sentences |
| 12 | Opus | med | voice plus SFX clipped (peak 1.25) | `master()` scales the mix to `peak_db` |
| 13 | Opus | low-med | `poly()` pushed every off-map vertex out, bending Natural Earth coasts | only hand-drawn rings pushed (`ne: True` rings stay) |
| 14 | Opus | low-med | fake vertical coast at the ±180° cut | edges on ±180 marked `cut` and not stroked; a small V gap at the seam remains |
| 15 | Opus | low | first in-bounds copy named `Spain#-1.0`; unknown name raised a bare KeyError | plain name on the first in-bounds copy; ValueError with close matches |
| 16 | Opus | low | `package-data` missed the vox-map files | added |
| 17 | Opus | low | ink splash sat under a moving prop for 40 frames | no splash mid-flight; landing unchanged |
| 18 | Opus | low | slap sounds did not follow the JS letter timing | Python port of `FK.hash`, matches Node |
| 19 | Opus | low | cue `"Covid-19"` split as word plus offset | whole-string match first |
| 20 | Opus | low | template camera zooms 1.3/1.2 overshot the map | zooms .9 |

## v0.5: image tools, code painting, sand3d wrap
Round 1 (Haiku, then Opus; rows were merged into one fix list, so the source is not split) on the paint module and CLI (10f4b52, 52746a6), fixed in 8c04820 (Python 101 OK, 1 skipped;
node 24, 23 pass, 1 skipped).

| # | from | severity | finding | resolution |
|---|---|---|---|---|
| 1 | Haiku/Opus | high | crop-review crashed (StopIteration) below about 1800x900 | half-overlapping grid, fewer crops on small frames; tests at 1280x720 and 160x90 |
| 2 | Haiku/Opus | med | `finish` crashed on L, P, LA, I;16 | processed as RGB(A), mode restored |
| 3 | Haiku/Opus | med | tanh shoulder ignored `strength` | blended by strength; .02 stays within 3 levels |
| 4 | Haiku/Opus | low | `--n` and `--size` not validated | validated, exit 2 |
| 5 | Haiku/Opus | low | raw tracebacks on a missing file or unknown scene | one-line error, exit 2 |
| 6 | Haiku/Opus | low | CLI `finish` dropped alpha | kept, tested |
| 7 | Haiku/Opus | low | make's crop hook ignored ffmpeg's return code; bare except | stale frame deleted, rc checked, error in checks.json |
| 8 | Haiku/Opus | low | gen/edit wrote PNG bytes under a .jpg name | converted by extension |
| 9 | Haiku/Opus | low | scene panels not scaled with output size (256x144: 5.8 s, 684 MB) | scaled; 0.42 s, 96 MB |
| 10 | Haiku/Opus | low | wall light bars used a fixed tan(11°) | from the sun vector |
| 11 | Haiku/Opus | low | dead code, unused imports, rails not clipped and tapered, scene.py over 120 lines | removed; rails via `clip_seg` and tapered ink; helpers to `paint/comp.py` (scene 114 lines) |
| 12 | Haiku/Opus | low | `image gen --route chatgpt` only printed a message | wraps `filmkit.gen.chatgpt` |

Round 2 on the fix diff 52746a6..8c04820 (Haiku: not ready; Opus: approve after one fix; Opus ran Python 101 OK,
node 24, 23 pass, 1 skipped), fixed in b3f7e88 (Python 127 OK, 1 skipped, after merging v0.4; node 24, 23 pass, 1 skipped).

| # | from | severity | finding | resolution |
|---|---|---|---|---|
| 13 | Haiku | med | the "dead" canopy line still applied a warm tint; removing it changed the scene | tint restored; colour-ratio test |
| 14 | Opus | med | `gen x.jpg` left x.png and a rerun with a new prompt returned the cached old image; `edit a.png .. a.jpg` never edited | generate in a temp dir, save to OUT; same-stem edit refused |
| 15 | Haiku | med | P-mode `finish` lost its palette colours | quantized back to the original palette; P with transparency returns RGBA |
| 16 | Opus | low | tracebacks for a non-image input, unknown extension, missing output dir | one-line errors, exit 2; parent dir created |
| 17 | Opus | low | `La` crashed, HxWx1 arrays crashed, `I` range assumed | converted, squeezed, 16-bit assumption documented |
| 18 | both | low | a skipped crop-review showed PASS | shown as INFO; test with ffmpeg rc=1 |
| 19 | Opus | low | `q` reused for the canopy array | renamed |
| 20 | both | low | ref paths with spaces broke the ChatGPT request | rejected with a clear error |
| 21 | Haiku | low | `__main__` guard above the Model3D tests | moved to the end |
| 22 | Haiku | low | unguarded `clip_seg` None; turntable on an empty build | rail skipped; RuntimeError with a message |
| 23 | Opus | info | model3d never runs in CI (no bpy) | kept: the spike ran it (docs/SAND3D_ASSESSMENT.md); the no-bpy error is tested |

## Final read (Fable, once, before v0.5.0)
| # | severity | finding | resolution |
|---|---|---|---|
| 1 | high | round 2 moved paid `image gen/edit` into a temp dir, so `cost.log` and the in-flight marker were deleted with it (unlogged spend, no resume) | cache, marker and `cost.log` persist beside OUT, keyed by the request; live check: one $0.0085 call logged once with its task id, no marker left, rerun 0 s and not charged |
| 2 | med | IMAGE_TOOLS gave flare the bench price ($0.0265) | logged price: $0.09-0.11, median $0.101 over 28 calls; caps were safe (image estimate is $0.10) |
| 3 | med | v0.3's submit/poll/download changes had only run against fakes | the same live call above went through them |
| 4 | low | OSS scans skipped JSON and some host strings | rescanned with JSON, `~/workspace`, `~/.claude`, bench paths; wording made generic |
| 5 | low | possible stray card in the vox film at 24 s | checked at full size: the ransom-note "eighteen" building letter by letter, as designed |
| 6 | low | SAND3D_ASSESSMENT date and line count | fixed |

## v0.5.1 Last Page learnings and public readiness (independent Opus read of the frozen diff 2f26bdb..b6f91b2)

| # | sev | finding | resolution |
|---|---|---|---|
| 1 | med | a time range inside `(clip: ...)` was taken as the beat's time, and the clip was lost | ranges are matched only outside the clip; test |
| 2 | med | a clock range in prose (`1:30 - 2:45`) was read as the beat's time | only `(0:00-0:07)` anywhere, or a bare range opening the beat; test |
| 3 | low | the rounding remainder could land on a timed last beat | the remainder goes on an untimed beat; test |
| 4 | low | a beat holding only a time range became an empty beat | rejected with a message; test |
| 5 | low | `repaint` raises on a 1-pixel-high image (`np.gradient`) | kept as is: plates are never that thin |
| 6 | low | commit counts in LEAK_SCAN and PUBLIC_READINESS were stale | re-counted; re-count again on the release tag |

The reviewer found nothing in `canvas/render.sh` (`set -e` safe; an empty `PW` falls back to node's resolve), the
`repaint` CLI, the doc claims or leaks.
