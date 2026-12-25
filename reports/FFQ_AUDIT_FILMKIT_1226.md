# Regression audit: 36 commits on main since 12-23 (2026-12-26)

Verdict: no stale-base revert or dropped behaviour found; 3 small regressions fixed.

- `1399ebe` test: `test_cli_error_lines` reused a fixed `/tmp/stub-bin-1225`, failing on rerun; now uses a temp dir.
- `d491708` test: restored `test_pick_key_stable_without_question_change`, dropped in t897 (`b10d4d1`); the other dropped test (`test_skills_paths`) is covered by `test_clean_install_copy`.
- `5175ba1` docs: `examples/shadows/published/README.md` listed three uncommitted files as "Two".
- Checked all 36 merges/commits with `git show`/diff; no merge dropped changes, no broken imports/links, no committed scratch dirs (only intentional reports/uv.lock).
- Note: `test_scaffold.py::test_scripts_find_the_kit_from_elsewhere` fails in this snapshot because uv exposes the worktree editable install; passes in CI per AGENTS.md.

Tests run: `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q tests/test_cli_error_lines.py tests/test_v09.py::Review::test_pick_key_stable_without_question_change tests/test_v09.py::Review::test_must_show_hard_only_first_two` (9 passed; test_cli_error_lines rerun 7 passed), `node --test tests/*.test.js` (119 passed, 1 skipped), full pytest (738 passed, 2 failed: fixed CLI test + environment-only scaffold test).
