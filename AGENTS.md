# film-kit
This toolkit makes short films with agents and cuts, mixes, and checks them in code.
Run `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q -n auto --dist=loadscope tests/` and `node --test tests/*.test.js` to match CI (`--no-project` keeps the filmkit package out of the test env, as in CI; without it `test_scaffold` fails because the scripts find the installed kit, and without pip/setuptools the wheel test in `test_package` fails).
Review every keyframe before generating video clips.
Draw rigid scenery and props in code and reserve video models for motion that deforms.
Review timestamped contact sheets against the reference at every cut.
