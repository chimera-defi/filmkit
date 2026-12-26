# Review: 19bbb92cf6..HEAD (lane/rv-iris-audit-boxedge-1226-swarm)

Verdict: land. One pre-existing miss noted, not introduced here.

Range: one commit, 2975500042 "Canvas audit: flag glyphs touching the visible edge of an unclipped card".
Files: filmkit/canvas/render.js (glyph box in record(), face selection and edge check in cardFlush(), zero-size filter, output text), tests/layout_check.test.js (one new test).

Was the asked thing done? Yes for the alphabetic baseline. A text whose ink touches or crosses the inner face of its card is now reported as "touches or crosses its box edge", also inside a border (the face is the last fill large enough).

Findings
- No regression. Old-vs-new audit on the same grid (4 baselines x 3 aligns x rect/round/border x 9 gaps from -4 to 8, one project per baseline/align): 0 old findings lost, 0 new findings of any other kind. The 66 new findings are all "touches or crosses", at gaps -4, -1, 0 and 0.3 (0.3 prints as 0 because of Math.round). Gaps of 0.5 and up are not flagged.
- Miss (not a regression, same blind spot as the existing box checks): cards are matched only when the text anchor (ax, ay) lies inside the card (render.js cardFlush, `inb(t.ax, t.ay)`). For textBaseline 'top' the anchor is the em-box top and sits above the ink, so text touching or crossing the top edge of a card is never matched. Reproduced: textBaseline 'top', ink top at card top -4, anchor y=95.28 vs card top 100, face null, no finding. Left for a follow-up; a fix would match on the glyph box centre instead of the anchor.
- Minor: the detail prints Math.round(gap), so 0.3 shows as "0px clearance".
- Test coverage: the new test covers only the alphabetic baseline and a plain roundRect. Neither top-baseline nor curved-clip cases are tested.

Commands run
- node --test tests/layout_check.test.js (9/9 pass, PW from ~/.cache/filmkit/pw)
- Grid comparison (scripts in /tmp/grid, not committed): old render.js from `git archive 19bbb92cf6 filmkit` vs new, run with --audit --times 0.5.
- Instrumented copy of render.js in /tmp/grid/dbg (not committed) to confirm the top-baseline face=null cause.

Not run
- The full suite (`node --test tests/*.test.js` and the pytest command in AGENTS.md). No code was committed in this run, so the suite was not required; run before any landing of a fix.
