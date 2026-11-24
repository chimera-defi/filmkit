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

## v0.3: against cut 12 itself (2026-11-25)

The bar went up: the new film has to beat **cut 12**, the 44 s hand-built film, in a blind gate. The rule
(`PASS_RULE_v3.md`) was fixed before any v0.3 judging:
- The control is a disguised cut 12 twin: re-encoded, 2.5 % crop, a small saturation and warmth shift, and frames 0.25 s later.
- Judges see only A, B and C, with no reference image.
- A judge passes when the new film scores strictly above both cut 12 and the twin on 3 or more of the 4 criteria, and
  that judge's own scores for cut 12 and the twin differ by at most 1.
- The panel (Opus, Sonnet, Haiku) passes on 2 of 3, and Fable judges once at the end.
- The script is `gate3.py`, the brief `brief3.md` (7 beats, with walking, running, `(act: ...)` and `(clip: ...)`), and the prompt `PROMPT3.txt`.

Calibration: the v0.2 run 2 film through the same gate failed the panel. It lost on motion (4 vs 6-7) and on depth (7 vs 8).

| | run 3 (kit 1822912: v0.3 M1, walk/run cycles + acting clips) | run 4 (kit 5896de6: + M2 fixes, a foreground layer on every non-close shot) |
|---|---|---|
| agent turns | 27 | 25 |
| wall time | 17.5 min | 19.7 min |
| agent (Claude) cost | $0.36 | $0.30 |
| generation spend | $0.40 logged (+ up to $0.14 for one orphaned clip, row 1 of `run3_FRICTION.md`) | $0.59 ($0.42 video) |
| friction rows | 3 | 4 |
| Opus: new vs cut 12 (depth motion continuity polish) | 7 5 8 7 vs 8 5 5 5 (above on 2) | 7 5 7 7 vs 8 4 5 5 (above on 2) |
| Sonnet | 7 6 8 8 vs 8 6 6 6 (2) | 7 5 9 7 vs 8 6 6 6 (2) |
| Haiku | 6 6 7 6 vs 8 7 5 6 (1) | 6 6 8 7 vs 9 5 5 5 (3, pass) |
| Fable (final judge, run once) | not run | 6 5 8 7 vs 8 7 6 6 (2), verdict cut 12 |
| twin spotted | Haiku, Sonnet | Sonnet, Fable |
| result | **panel FAIL** | **panel FAIL, final FAIL** |

**The gap:**
- The cold-start film now beats cut 12 on **continuity and polish** with every judge.
- Its **motion** improved from 3-5 (v0.2) to 5-6, which ties cut 12 for Opus and Sonnet.
- It still loses on **depth** (6-7 vs 8-9).
- Cut 12's depth comes from hand-placed multi-plane layers with real overlap: foreground leaves crossing a character,
  hands and props in front of faces, and clips with parallax baked in. The kit's plates are single paintings with one
  keyed subject and one soft foreground strip.
- Motion still loses for Fable and Haiku in run 4. Walk cycles read as motion, but held close-ups between clips do not.
- Closing the gap needs per-shot depth planning: a mid-ground layer, overlap between the subject and the foreground,
  and a camera move that shows the parallax. More cycles alone won't do it.

Run 3's friction rows were fixed for run 4:
- orphaned clip task id;
- orphaned verbs in plate prompts;
- review false alarms on gait pops and planned light changes.

Run 4's rows were fixed after it:
- the cap's float compare;
- `--until sheet` now skips the paid clips stage;
- `new` prints the `bin/filmkit` path.

Status of every row is in `../FRICTION_STATUS.md`.
