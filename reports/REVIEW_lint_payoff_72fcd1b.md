# Review: 5defa76f51..72fcd1b (branch lane/rv-supply-film-kit-filmkit-lint-py-20261229-swarm, HEAD 72fcd1bf308243aa86bd1941541af61b7eebf16d)

Was the asked thing done? Yes. Commit adds subject.prompt to the text payoff/permanence
search via `_drawn` (asserted subject prompt) and a regression test. Base fails the new test:
`test_lint_review_probes` -> `assert ['s1: plants "lantern"; ...'] == []`, so the false
"never paid off" warning on a shot whose cut-out prompt draws the lantern is real.
No report file was supplied/needed; no defects found (no code changes made).

Grid comparison of old vs new `payoff`/`permanence` over 3648 generated 2/3-shot plans (104 diffs):
- 75 payoff warning->none: later `subject.prompt` names the planted object (`a girl holding a lantern`), correctly not a dead plant.
- 4 payoff none->warning: 3-shot plan where shot 2 ends the lantern and shot 3's prompt draws it unchanged; now correctly warns "back unchanged".
- 5 payoff warning text changed plant-warning -> "back unchanged": shot 1 ends the lantern, shot 2 prompt draws it unchanged; more accurate.
- 20 permanence none->warning: only prompts like `a girl, no lantern`; `asserted()` now drops the negated mention, so the held object is correctly reported missing.
No case became a false negative.

Tests run (whole files, local):
- `uv run --no-project --with pytest --with numpy --with scipy --with pillow --with requests python -m pytest -q tests/test_lint.py tests/test_tier.py -p no:cacheprovider` -> 38 passed.
- same for `tests/test_review_defects.py` -> 5 passed.
- Not run: full suite (`boxrun ...` unreachable/not needed for no code change); no untested items.
No address, host, user or key file added by the diff.

VERDICT: land - real false-positive payoff fixed, grid shows only intended warning changes; tests test_lint.py, test_tier.py, test_review_defects.py pass.
