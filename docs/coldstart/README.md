# Cold-start proof (2026-11-24)

One fresh Claude agent (Sonnet, medium effort, `claude -p`, no skills, no prior context) got a fresh clone of the kit, the
9-line `brief.md` and `PROMPT.txt`: make a 20-30 s film, spend at most $1 (video at most $0.40), one full render, do not
edit the kit, log every problem in FRICTION.md. The pass rule (`PASS_RULE.md`) was fixed before run 1.

| | run 1 (kit 076d626) | run 2 (kit 6b6e4f4, after fixing run 1's rows) |
|---|---|---|
| agent turns | 33 | 25 |
| wall time | 9.9 min | 10.7 min |
| generation spend | $0.284 (video $0.140) | $0.276 (video $0.140) |
| agent (Claude) cost | $0.55 | $0.34 |
| full renders | 1 | 1 |
| friction rows | 7 (`run1_FRICTION.md`) | 4 (`run2_FRICTION.md`) |
| blind gate vs the earlier hand-assembled fox film | PASS, 2 of 3 judges (Haiku gave no scores) | PASS, 3 of 3 judges |
| criteria above the fox film (opus / sonnet / haiku) | 4 / 4 / - | 4 / 4 / 3 |
| new film vs cut 12, out of 10 (depth, motion, continuity, polish) | opus 6 4 5 4, sonnet 6 5 6 5 | opus 7 3 6 6, sonnet 6 5 6 5, haiku 5 4 5 5 |

The blind gate (`gate.py`): the new film, the fox film and a re-encoded twin of the fox film as a control, shuffled to
letters; each judge reads 2 fps and 12 fps contact sheets plus cut 12 at 1 fps as the reference. Control gap 0 in both runs.

Reading: the kit takes a fresh agent from brief to a finished, reviewed film in about 25 turns and 11 minutes for under
$0.30 of generation, and the result beats our earlier cold-start film on every judge. It does not yet match cut 12
(the 44 s hand-built film): judges rate it 5-7 on depth and polish but 3-5 on motion, because subjects mostly hold a pose
while the camera moves. Character animation (walk cycles, acting) is still hand work through `recipes/walk-cycle.md`.

Run 2's rows 1, 2 and 4 were fixed after the run (plates anchored on the first setting without the character, a clip
shot's plate paints the clip subject, sprites ask for no base); row 3 (long stages) is covered by progress lines and the
background hint. Status of every row: `../FRICTION_STATUS.md`.

## Caveats
- The operator's bar was "a better film than cut 12 in fewer turns". Turns: yes (25 against many sessions). Film: no;
  judges put it at 3-7 of 10 against cut 12.
- The control (a re-encode of the fox film) was spotted as a duplicate by every judge, so "control gap 0" says little
  about judge noise.
- `gate.py` was written for this proof, on the pattern of `filmkit.review.blind` (shuffled letters, a hidden twin);
  after run 1 it was changed only so that a judge who returns no score sheet counts as a fail.
- Run 2 used kit 6b6e4f4. The fixes made after it (R1, R2, R4, K1) were checked by a keys-only live run on
  `examples/brief.md` (10 of 10 keys clean, $0.204), not by another full cold start; all three render jobs were used.
