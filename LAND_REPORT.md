# Landing report — film-kit (worktree land-film-kit-12231132)

Run: 2026-12-23. Repo: /home/agents/workspace/film-kit (origin github.com/chimera-defi/filmkit).
Base when the run started: main = 10f6c06.

## Merged branch and sha (per line)

- lane/sweepland-film-kit-1223-swarm (efc4afc) -> 6920c18 (PR #138, merged with `gh pr merge --merge`)
  - report-only commit: reports/LANDING_LEDGER_1223.tsv (header + comments, no rows)
  - review rv-sweepland-film-kit-1223: land
  - Tested: node --test tests/*.test.js pass (109 pass, 1 skip, 0 fail)
  - no PR checks are configured on the repo, so none were pending; merged after `gh pr checks --watch` reported none
  - live check: reports/LANDING_LEDGER_1223.tsv present on origin/main, also visible from the film-kit-live checkout's origin
  - worktree: none exists for this job (nothing to remove)
  - archived: git cherry main lane/sweepland-film-kit-1223-swarm printed no line; refs/archive/lane/sweepland-film-kit-1223-swarm = efc4afc; refs/heads/lane/sweepland-film-kit-1223-swarm deleted
  - local checkout /home/agents/workspace/film-kit pulled to 6920c18

## Dropped with reason

- residue-film-kit-2-1223: operator: superseded on main by 44f34d0 (same cost-0 and key-before-marker change;
  3 of its 5 commits are already patch-equal on main, the other 2 are reworked there) and the rest of the branch
  would revert newer main work (marker kept on resume, newer tests/docs). Branch lane/residue-film-kit-2-1223-swarm
  left in place (5 commits ahead; never merged).

## Left with what it waits for

- pass-deslop-film-kit-live-1217-again (759ed01, removes the dead `_inbox_name_ok` helper from filmkit/gen/media.py):
  waits for its review. rv-pass-deslop-film-kit-live-1217-again is held after a killed sandbox attempt
  (`offload failed, needs host`); its brief is still queued. No review verdict yet, so nothing merged.

# Landing report — film-kit (worktree land-film-kit-12231503)

Run: 2026-12-23. Repo: /home/agents/workspace/film-kit (origin github.com/chimera-defi/filmkit).
Base when the run started: main = 6920c18.

## Merged branch and sha (per line)

- lane/pass-deslop-film-kit-live-1217-again-swarm (e25540d) -> 4bccbde (PR #139, merged with `gh pr merge --merge`)
  - removes the unused `_inbox_name_ok` helper from filmkit/gen/media.py (grep finds no callers)
  - review rv-pass-deslop-film-kit-live-1217-again: land
  - Tested: uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q tests/test_media.py pass (32 passed)
  - CI: the `tests` check passed in 7m20s before the merge
  - live check: film-kit-live worktree updated to 4bccbde; `import filmkit.gen.media` loads from it and `_inbox_name_ok` is absent
  - worktree: none exists for this job (nothing to remove)
  - archived: `git cherry main lane/pass-deslop-film-kit-live-1217-again-swarm` printed no line; refs/archive/lane/pass-deslop-film-kit-live-1217-again-swarm = e25540d; refs/heads/lane/pass-deslop-film-kit-live-1217-again-swarm deleted
  - local checkout /home/agents/workspace/film-kit pulled 6920c18..4bccbde

## Dropped with reason

- iris-fk-leftovers-1223: operator: all four commits are already on main via review-fixed landings
  a8e7ba8 (rig cut + FK.blurred), caa1214 (safeio locks), 4961da0 (sandbox render guard); each is
  code-identical or corrected on main and the tests were landed with them. `landed:<sha>` was refused by
  `swarm drop` because the review-corrected main patches are not patch-equal to the branch commits.
  Branch lane/iris-fk-leftovers-1223-swarm left in place (4 commits ahead per `git cherry`; never merged).

## Left with what it waits for

- sweeph-film-kit-1223 (90a49fd): waits for its review. No review existed (`swarm status rv-sweeph-film-kit-1223`
  had no row), so rv-sweeph-film-kit-1223 was queued with `swarm add` (brief /tmp/opencode/rv-sweeph-film-kit-1223.md,
  repo /home/agents/workspace/film-kit, commit 90a49fd). It is a landing-ledger branch that merges four lane
  branches and is based on an old main; the rv must decide whether anything is still wanted and whether merging
  would revert newer main work. Branch left in place; nothing merged.
