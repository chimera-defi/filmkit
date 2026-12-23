# Review: rv-iris-whale-gokay-1222 and rv-land-film-kit-12221648

Reviewer worktree `lane/rvb-film-kit-1-87727-swarm`, based on main `4e94e59`.
Read-only on the reviewed branches; one fix committed here for range 1.

## Range 1: rv-iris-whale-gokay-1222 (db160f5..79b7c0c)

One commit, "whale_cloud: a calf follows the mother through the breach":
`examples/whale_cloud/scene.js` poses a second, smaller whale .9 s behind,
`ride_check.js` regression hashes re-pinned, `proofs/ride_sheet.png` refreshed.

- Tests: `PW=<playwright> CHROME=/usr/bin/google-chrome node examples/whale_cloud/ride_check.js`
  passes at the reviewed commit (all functional, people, touch and regression
  checks; orbit/sun/fly/film hashes are exactly the committed BASELINE), and
  again after the fix below on top of current main, with the same hashes.
- The committed proofs are genuine: a fresh run reproduces `ride_sheet.png`,
  `ride_390.png` and `ride_1280.png` byte for byte.
- No test in `tests/` touches `whale_cloud/scene.js`; `ride_check.js` is its proof.
- Main does not have this change (no `calf` on main), and main has not touched
  `examples/whale_cloud` since the range base, so merging reverts nothing.
  `lane/iris-whale-gokay-1222-swarm` tip `4682d55` is the same diff rebased on
  current main; identical content apart from main's unrelated paint change.

Findings:
1. FIXED: `poseAt` deformed and re-normalled the whole calf every frame even
   when Ride hides it, roughly doubling the whale's per-frame CPU work during
   the ride for discarded output. Now guarded on `calf.root.visible`
   (commit `17da0f8`); pixels are unchanged.
2. Not fixed (cosmetic, out of scope): the calf's materials share the mother's
   `objScale` uniform while drawn at .42 scale, so its bump shading is ~2.4x
   strong; and its tail-wave phase uses the mother's clock, not `t-.9`.
3. No wrong logic, data loss or leak found; `ride.js` only samples the mother,
   and the hidden calf is skipped by the colour, depth and whale-distance passes.

VERDICT: land - the calf works in page and film, ride_check passes, and the only
real defect (wasted per-frame deformation while hidden) is fixed here.

## Range 2: rv-land-film-kit-12221648 (de8fc3e..b0d80ec)

One commit adding `LAND_REPORT.md` only; no code or tests touched.

- Verified the report's claims: each of the three named branch tips is an
  ancestor of main (`git rev-list --count origin/main..<branch>` = 0), the cited
  merge commits are on main (`c3b936c` PR #126, `fbe0367` PR #125, `de8fc3e`
  PR #128), and their merge times 14:10/14:16/14:25 -03:00 are the stated
  17:10-17:25Z. Nothing waits, nothing to merge.
- No defects; the file only adds a run report and removes nothing from main.

VERDICT: land - report-only commit whose claims check out against main.

## Commands

- `git log --oneline <range>` / `git show --stat <sha>` / `git diff <range>` for both ranges
- `git merge-base --is-ancestor <branch> main` and `git rev-list --count origin/main..<branch>`
  for the three landed branches; `git show -s --format=%cI` on `c3b936c fbe0367 de8fc3e`
- `PW=/tmp/opencode/npmtest/node_modules/playwright CHROME=/usr/bin/google-chrome node examples/whale_cloud/ride_check.js`
  at `79b7c0c` (temp worktree) and in this worktree after the fix
- `sha256sum` of regenerated proofs vs `git show 79b7c0c:...` committed proofs
- `node --test tests/*.test.js` is not needed: neither range touches code covered by it
