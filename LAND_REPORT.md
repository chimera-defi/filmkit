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
