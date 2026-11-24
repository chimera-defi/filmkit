# Gate v3 pass rule: does a cold-start film beat cut 12? (fixed 2026-11-24, before any v3 judging)
Pack (gate3.py build, seeded shuffle): new film, cut 12 (out_cut12.mp4), and a disguised cut 12 twin (control):
re-encoded, 2.5 % crop per side scaled back, +5 % saturation and a slight warm shift, frames sampled 0.25 s later.
Per film: whole film at 2 fps, 2 s from the middle at 12 fps. No reference image; judges see only A, B, C.
Judges: Opus, Sonnet, Haiku (claude -p, Read only); Fable once, as final judge, on the same pack.
Per judge: PASS when the new film scores strictly above BOTH cut 12 and its twin on >= 3 of 4 criteria
(depth, motion, continuity, polish) AND the judge's control gap |cut12 - twin| <= 1 on every criterion.
An abstaining judge (no score sheet) fails.
Panel PASS: >= 2 of 3 of Opus, Sonnet, Haiku. FINAL PASS: panel PASS and Fable PASS.
Reported, not gated: whether a judge's reasons call two entries the same film (twin_spotted), each judge's VERDICT.
Calibration (before the v3 cold start): the v0.2 run 2 film through the same gate, to show where the bar sits.
