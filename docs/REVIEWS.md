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
