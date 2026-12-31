# Review: 71cb2dad4e..HEAD (branch lane/rv-supply-film-kit-filmkit-image-dream-py-20261230-swarm)

Asked thing: yes for paint/scene; dream commit claimed to validate source before creating output but checked source only after check_out(), which mkdirs the output dir.

Diff: 2e14915 (paint/scene non-string name -> KeyError) and 3c9e39c (dream stills/source validation).
- scene check grid old/new: unhashable []/{}/set() changed TypeError -> KeyError; None,1,"nope",b"x",(1,) stayed KeyError. No accepted input changed. Harmless.
- dream defect (fixed here in 31530cd): missing source still created OUTDIR. Broken-case command before fix: `uv run --no-project --with pillow --with numpy python -c "...dream.main([missing, out])..."` -> "out exists: True". After fix: "out exists: False". Test now also asserts dir 'a' absent.
- dream new tests on base: on base the missing-source and stills cases either created output/loaded model or accepted invalid values; test's mock setup fails them on base (no bug-drop issue).

Tests run (whole files, passed 52 passed, 2 skipped, 61 subtests passed):
`uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q tests/test_image_layers.py tests/test_paint.py -p no:cacheprovider`
Also ran old/new scene validator grid and dream broken-case command above.
Not run: full suite (per host rule; no code beyond targeted fix pending boxrun). No network host/user/key added.

Commit: 31530cd
VERDICT: land — defect fixed in 31530cd; targeted tests pass.
