# ASKS 531 closure: render evidence

Branch: `lane/backlog-531-closure-1220-swarm`, cut from the job's main worktree
(`15029b6`, `lane/backlog-531-1220-swarm`). No push.

## Carried from `lane/rv-render-equiv-astra62-1220-swarm`: nothing (source absent)

The source branch and its commits `e30b142` / `e2bbd25` are not in this clone:

```
$ git cat-file -t e30b142
fatal: Not a valid object name e30b142
$ git cat-file -t e2bbd25
fatal: Not a valid object name e2bbd25
$ git remote -v
(no output; .git/FETCH_HEAD points at file:///home/agents/.sessions/... which does not exist here)
```

The pack holds 393 commits, none of them the branch tip or its ancestors past the
shallow boundary. I did not invent the rv `render.py`/`timeline.py` fixes or the
branch's `equiv/REPORT.md`, logs, checks and hashes. The evidence below was
regenerated in this worktree instead.

## Host render: 1 s code-only film

Film: `/tmp/one_second` (640x360 timeline, one canvas shot, 30 frames), draft
960x540, jobs 2, 2 CPUs. Two independent runs were byte-identical:

| run | wall | load before | sha256 of draft.mp4 |
|---|---|---|---|
| 1 | 1.857 s | 1.49 | `2d2330b778c32f2ed941d3ca81c60a7edc017c64c7764b0313c4fdd20994b884` |
| 2 | 1.937 s | 1.49 | `2d2330b778c32f2ed941d3ca81c60a7edc017c64c7764b0313c4fdd20994b884` |
| evidence run | 1.377 s | 0.68 | `2d2330b778c32f2ed941d3ca81c60a7edc017c64c7764b0313c4fdd20994b884` |

The 30 per-frame md5s are in `host-frame-md5.txt`; run 1 and run 2 compared equal
(`diff` clean), so the host path is frame-deterministic. Full output:
`host-render.log`, hash: `host-sha256.txt`.

## Sandbox render: not runnable here

`filmkit render --where sandbox` only writes a queue brief and polls
`~/.filmkit/swarm/STATUS.tsv`; the sandbox runner is a separate lane that is not
installed in this worktree. The attempt wrote
`render-one_second-20261220-052213.md` and timed out after 8 s
(`FILMKIT_SWARM_TIMEOUT=8`), rc 1. No `STATUS.tsv`, no sandbox output, therefore
no sandbox hash and no host-vs-sandbox frame diff. See `sandbox-attempt.log` and
`sandbox-queue.md`.

## astra62: render through timeline + data

Removed `examples/astra62/render.sh` and `examples/astra62/render.py`; updated
`README.md` and `env.sh`. The film now renders with:

```
bash examples/astra62/audio/make.sh   # score/effects -> out/track.wav (12 s)
filmkit render examples/astra62      # --preset draft --jobs 2 in this run
```

Draft result: 960x540, 30 fps, 1350 frames, 45.000 s, wall 47.56 s on 2 CPUs
(prep 0.1 s, render 42.5 s, audio 2.0 s, finish 0.8 s, checks 2.1 s). All three
render checks PASS (duration, video, frames); see `astra62-draft-checks.json`
and `astra62-draft-REPORT.md`. Draft sha256:
`aa67a3b0f0fdae69ad8381d93ab8ad43179e021457439b40ed36cbdfbd4b18ab`. A 1080p
final render was not run (time on 2 CPUs).

## Tests

`uv run --with pytest python -m pytest -q tests/test_render.py`
-> `13 passed, 2 skipped, 6 subtests passed`.

## Open

- The rv render.py/timeline.py fixes and the branch's equivalence report remain
  uncarried: the source commits are unavailable in this clone.
- The sandbox half of the hash/frame-diff comparison needs a sandbox runner.
- astra62 was verified at draft resolution only.
