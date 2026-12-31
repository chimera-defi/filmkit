# Review ee1f9be46e..HEAD (lane/rv-merged-sw-film-kit-050722-swarm)

Asked thing done: yes, all three fixes target real bugs shown on base ee1f9be46e.
- a36a770 loud: short non-silent clips were treated as silent because normalise used measure() (None below gate). Now checks peak == -inf. New test fails on base (normalise returns None, file untouched).
- e484bec camcheck: last-frame fallback only triggered on nonzero ffmpeg exit, but `ffmpeg -ss 0.940` past EOF exits 0 and writes no file, so the new test still failed with FileNotFoundError. Fixed in ed85962 by also falling back/raising when the output file is absent. New test failed on base (CalledProcessError).
- a8b5ca1 clipfx: narrow boxes drew CW+0.6 past x1. Fixed in ed85962 to also clamp the 0.6 seam bleed to remaining box width when the last column is <0.6 px. New test fails on base (narrow box drew nothing).
Tests run (whole files):
- `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest tests/test_loud.py tests/test_review_tools.py -q -p no:cacheprovider` -> 20 passed, 4 subtests.
- `node --test tests/helpers_anim.test.js` -> 10 pass.
- New tests on base worktree ee1f9be46e -> all 3 fail as above.
Not run: full suite via boxrun (`boxrun` not installed on this host).
Diff adds no addresses, hosts, users, or key files.
Branch: lane/rv-merged-sw-film-kit-050722-swarm. Head fix commit: ed85962.
