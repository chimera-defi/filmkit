# Review 9a354aae3f..d20a4fd (lane/rv-supply-film-kit-filmkit-lint-py-20270101-swarm)

Asked thing done? Partly. d20a4fd replaces raw `s.get("beat")` with `blocking.asserted(beat)` in the cast-missing and person warnings (filmkit/lint.py:39-46), so "no fox, the girl waves" no longer warns that fox is uncast. Its new test fails on base 9a354aae3f with the exact old warning, so the bug is real and fixed for that case. No author report file found (note only).

Defect left: `asserted` uses `NEG = \b(?:no|without|not)\b[^,.]*` (filmkit/blocking.py:7), which strips to the end of the comma/period clause, not just the negated noun. Reusing it here newly suppresses true cast warnings whenever "no/not/without" appears earlier in a comma-free compound clause: "no hat and the fox runs", "the girl is not afraid and the fox runs", "she has no idea the fox waits there", "the girl did not see the fox" all lost the "names fox" warning. Fix: strip only the negation directly governing the name (e.g. `\b(?:no|without|not)\s+(?:(?:a|an|the|any)\s+)?<name>\b`) rather than whole clauses.

Test note: in test_negated_character_is_not_missing the "no girl, just the wind" assertion is vacuous because girl is a declared character, so the person-warning regex already suppressed it on base.

Old/new grid (13 beats x cast ["girl"]/[]): only the intended negated cases plus the four over-suppression cases above changed.

Tests run (local, targeted):
- `uv run --no-project --with pytest python -m pytest tests/test_lint.py -q -p no:cacheprovider` -> 24 passed.
- `... tests/test_blocking.py ...` -> 12 passed.
- `... tests/test_make.py ...` -> 1 failed (test_sheet_from_placeholders_and_art), same failure on base; unrelated.
- New test on base worktree 9a354aae3f -> failed at cast-is assertion, old warning reproduced.
Not run: full suite via boxrun (boxrun is not installed on this host).
No address/host/user/key names added.
