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
