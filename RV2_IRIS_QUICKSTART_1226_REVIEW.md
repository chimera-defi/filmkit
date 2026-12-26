# Adversarial review: dab7379ced..HEAD (branch lane/rv2-iris-quickstart-1226-swarm)

Commits: 3d42626 (docs: fix quickstart uv setup and kit paths), 9be9946 (boot: uv.lock).
Diff surface: README.md, QUICKSTART.md, uv.lock only. No source, check, limit or validator changed.

Was the asked thing done? Yes. The docs now install deps with `uv sync --frozen --project film-kit`
into a project `.venv`, add it to PATH, and use `$KIT`-anchored script paths. Verified:
- `uv sync --frozen` against the committed pyproject.toml + uv.lock resolves and installs 9 pkgs
  (pillow/numpy/scipy/requests + filmkit). Lock is consistent, not stale.
- `filmkit/cut/finish.sh` and `filmkit/canvas/render.js` (the new `$KIT/...` targets) exist.
- `doctor` does report an `inter` check (filmkit/env.py:65), so the new Inter note is accurate.

"What input does the new check let through that the old stopped?" N/A: no check/limit/validator is in
the diff, so no case's answer changed. No generated grid run.

Tests touched: tests/test_docs_cmds.py (reads README), tests/test_generic.py, tests/test_package.py.
All pass. tests/test_scaffold.py::test_scripts_find_the_kit_from_elsewhere fails, but it is a
pre-existing environment artifact: filmkit is importable from the system `/usr/bin/python3` (editable
install pointing at this checkout), so the generated scripts' `python3 -c 'import filmkit'` fallback
succeeds. Unrelated to this docs-only diff.

VERDICT: land — docs/lock fix is correct and verified; no defect introduced.
Commands: `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q tests/test_docs_cmds.py tests/test_generic.py tests/test_package.py tests/test_scaffold.py`; `uv sync --frozen` (in a temp copy of pyproject.toml+uv.lock).
