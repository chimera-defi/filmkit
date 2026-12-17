# film-kit
This toolkit makes short films with agents and cuts, mixes, and checks them in code.
Run `uv run --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist python -m pytest -q -n auto --dist=loadscope tests/` and `node --test tests/*.test.js` to match CI.
Review every keyframe before generating video clips.
Draw rigid scenery and props in code and reserve video models for motion that deforms.
Review timestamped contact sheets against the reference at every cut.
