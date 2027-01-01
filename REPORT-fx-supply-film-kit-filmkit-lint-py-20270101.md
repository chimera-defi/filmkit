# Fix report: fx-supply-film-kit-filmkit-lint-py-20270101

Merged `lane/supply-film-kit-filmkit-lint-py-20270101-swarm`, `lane/rv-supply-film-kit-filmkit-lint-py-20270101-swarm`, and `main` (no conflicts). The two lanes carried the same direct-negation fix (`90e35dd` / `d20a4fd`) and the review report (`f298863`).

## Finding fixed
`filmkit/blocking.py`: `asserted()` reused `NEG = ... \b(?:no|without|not)\b[^,.]*`, stripping the rest of the clause after a negation and losing true cast/person warnings in cases like "no hat and the fox runs", "the girl is not afraid and the fox runs", "she has no idea the fox waits there", and "the girl did not see the fox". `NEG` now removes only the negation and the single noun (plus optional determiner) it directly governs. `filmkit/lint.py` and `tests/test_lint.py` from the lanes implement the direct-negation cast/person behavior; the test now covers the four over-suppression beats (expecting the fox warning) and uses "no child" so the person-warning assertion is not vacuous.

## Tests run
- `uv run --no-project --with pytest python -m pytest tests/test_lint.py tests/test_blocking.py -q -p no:cacheprovider` -> 36 passed.
- Not run: full suite via `boxrun` (not installed on this host); `tests/test_make.py` (known pre-existing unrelated failure noted in review).
