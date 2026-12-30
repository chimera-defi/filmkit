# Fix first: supply-film-kit-filmkit-lint-py-20261229-swarm

Merged lane/supply-film-kit-filmkit-lint-py-20261229-swarm (72fcd1b) and
lane/rv-supply-film-kit-filmkit-lint-py-20261229-swarm (3244fea) by fast-forward;
main was already contained. No merge conflicts.

The review found no remaining defects ("no defects found (no code changes made)"),
so no further code change was made. The fix is 72fcd1bf308243aa86bd1941541af61b7eebf16d:
lint: count subject prompt when checking payoff (adds `_drawn` over subject.prompt to
`payoff`/`permanence` plus regression test in tests/test_tier.py).

Tests run locally (touched files):
`uv run --no-project --with pytest --with numpy --with scipy --with pillow --with requests python -m pytest -q tests/test_lint.py tests/test_tier.py -p no:cacheprovider`
-> 38 passed. These cover the lint/tier rules only; they do not run the full suite.
Not run: boxrun full suite.
