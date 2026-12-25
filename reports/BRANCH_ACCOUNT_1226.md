# Branch account (2026-12-26)

Read-only audit of the lane/* branches named in the brief. No branch was modified,
cherry-picked or deleted; nothing was pushed or deployed.

## What this checkout actually contains

The worktree (`lane/merged-sw-film-kit-d4d50b-swarm`) is a snapshot, not the live
film-kit clone:

- `git remote -v` -> empty. There is **no `origin`**, so `git cherry origin/main BRANCH`
  cannot be run here.
- `git show-ref` -> only `refs/heads/main`, `refs/heads/lane/merged-sw-film-kit-d4d50b-swarm`
  and `refs/swarm/head`. **None of the named lane/* branches exist as refs.**
- `git fsck` lists one dangling commit only (the local stash). So there are no unmerged
  lane commits hiding in the object store either.

Conclusion: the branches named in the brief are already resolved on `main` in this
snapshot (their commits are reachable from `main`), or the branch never reached this
snapshot. No branch can be compared with `git cherry` here. The decisions below come
from `git log --all` / `git merge-base --is-ancestor SHA main` on the 1347-commit `main`.

## Decisions (per named branch)

| branch (brief) | state here | decision | main commit(s) |
|---|---|---|---|
| audit-film-kit-r2* | merged | already in main another way | 41ab209 (PR #53), 65e09c7 (r2), a6c3f69 (r3) |
| fk-paper-theatre-1222* | merged | already in main another way | e43a672 (retry), dc96702 (PR #118), 8c26493 (PR #133) |
| iris-fk-leftovers-1223 | merged | already in main another way (LAND_REPORT.md:50) | a8e7ba8, caa1214, 4961da0 |
| iris-whale-ride-779-1222 | merged | already in main another way | 37ea4b9 (PR #120), ca9d87f (PR #121) |
| iris-531-leftovers-audit-1222 | name absent; theme landed | already in main another way | 8fc4896 (PR #102), 673c462 (PR #100), 406eeb5 |
| iris-715-watchbox-1222 | name absent, no "watchbox"/"715" in history | cannot assess here | — |
| iris-ffmpeg-probe-1221 | name absent; ffprobe theme landed | already in main another way | d2f5028, acc8201, 2f55bee, 7071b94 |
| fk-render-sandbox-1222 | merged | already in main another way | 9cf0ef6 (PR #73), 039614c, 0d03949 |

No branch shows unique, untested work in this snapshot, so there was nothing worth
cherry-picking onto this lane; no source commit was moved and no ref was deleted.

## Commands run

```
git remote -v ; git show-ref ; git fsck --no-progress
git log --all --oneline --grep=<branch theme> -i
git merge-base --is-ancestor <sha> main   # for each landing commit above
```
