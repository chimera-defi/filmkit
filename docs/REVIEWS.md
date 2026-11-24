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
