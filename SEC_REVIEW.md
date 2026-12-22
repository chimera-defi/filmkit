# Independent review c700253066..HEAD (sec-film-kit-t122215)

Fixed real defects found in the range; style and extra tests skipped.

- ffmpeg temp files lost the output extension (`${OUT}.tmp.XXXXXX`), so ffmpeg could not pick a muxer and finish.sh / strip.sh / bin/hf_overlay.sh failed (exit 234, no out/final.mp4, no review/strip.jpg). Temp names now keep the destination suffix.
- make.py s_render: the new skip condition made a symlinked out/film.mp4 re-render instead of skip, and render.sh realpath -m follows the link, clobbering a file outside the film dir; out/film.mp4 and out/renders.log symlinks are now refused (renders.log symlink also zeroed the render cap count).
- filmkit/loop.py _stage_gate: reviewer dir names from gate/KEY.json were unvalidated (../ escape listed and handed outside files to the judge) and symlinked review files inside a reviewer dir leaked paths; unsafe names and symlinked review files are refused.
- filmkit/gen/gen.py open_download: the DNS check was TOCTOU (rebinding DNS could answer public at check time, private at connect); connections are pinned to the checked public addresses.

VERDICT: land - the hardening is sound once the broken temp naming and the symlink-following render path are fixed; full suite green after the fixes.
Commands run (uv per AGENTS.md, --no-project as CI; .venv set aside so the scripts cannot find the installed kit, as CI does):
uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q -n auto --dist=loadscope tests/
node --test tests/*.test.js
uv run ... python -m pytest -q tests/test_scaffold.py   (8 passed after fix; test_render_sound_strip was the red reproducer)
uv lock --check
