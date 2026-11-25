# Shot tiers: spend by rule, not by hand

`make --only plan` (and `filmkit new --brief`) runs `tier.assign` and prints `[plan] tiers: 3 hero, 2 simple, 2 still, est $X`.

| tier | picked when | fills (only if missing) |
|---|---|---|
| hero | shot has `clip`; or its beat has an act/entrance/transformation cue and it is the first or last shot | `k` 2, camera floor 0.03/s when it has no `amount`, clip allowed |
| simple | a subject moving across the frame (walk, run) or a prop with motion | `k` 1, camera floor 0.02/s when it has no `amount` |
| still | none of the above | push camera (amount sized to the floor 0.04/s when you give none), fx `['motes']`, `k` 1, no clip (lint warns) |

- An explicit `tier`, `camera` (including its `amount`) or `fx` (even `[]`) is never overwritten; the floor only sizes a missing camera or a missing `amount`. A shot's `k` sets its best-of-k candidates (`--pick` overrides). Delete `tier` to re-derive it.
- Review failed on s3? `filmkit tier FILM --escalate s3` raises it still -> simple -> hero and writes `tier_why`; re-run keys.
- `filmkit tier FILM` lists tiers and estimated spend and writes nothing (`--escalate` writes); `make --only plan` writes tiers only when the plan passes its checks; `tier_curve.tsv` (shot, tier, est spend, verdict) gains rows each run.
- The floor replaces ad-hoc static-still warnings. The blocking-lint dead-shot rule still reports; the tier fixes it.
