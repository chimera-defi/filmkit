# Neon vs Sonnet on three film-kit tasks

One run per task per lane (n=1). These are observations, not a ranking.

## Task 1: kit fix
- Neon, edit-only, about 30 min. 227 tests passed.
- A Fable review of the diff found 3 low defects.

## Task 2: director brief
- Neon wrote 75 lines; Sonnet wrote 93 lines.
- Unjudged. The test is the films each brief produces, not the text.

## Task 3: `filmkit loop`
| | Sonnet | Neon |
|---|---|---|
| attempts | 1 | 3 |
| size | 153 lines, 6 tests | 299 lines, 11 tests |
| time | about 5 min | longer (3 tries) |
| defects | the gate guessed the blind spec; no twin; the key-read step failed all subject shots | 2 of the 11 tests were test bugs; Opus review found 3 high defects |
| outcome | needed rework | fixed by a Sonnet builder, merged |

Why Neon needed 3 tries: headless `agy` denies shell commands and reads outside its working directory.

## What each lane looked good for
- Neon: a bounded edit with a test suite to check it (task 1), and a larger build when the review loop around it is in place. It
  needed a workable sandbox first, and its output needed review.
- Sonnet: fast first drafts of small modules (task 3 in 5 min). The draft guessed a spec it had not been given, so it needs a
  reviewer who knows the spec.
- Both lanes produced defects that an independent review caught. Neither output was merge-ready unreviewed.

## Limits
- One run per task: differences could be run-to-run noise.
- Task 2 has no verdict until films made from each brief are judged blind.
- Task 3 compares different numbers of attempts, and Neon's first two tries were blocked by the environment, not by the model.
