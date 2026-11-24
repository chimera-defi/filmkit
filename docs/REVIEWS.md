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
