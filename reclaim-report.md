# Reclaim audit: 8 unlanded lane branches

Checked each branch against its own merge-base with main (never main's tip as base), hunk by hunk, against main tip d029163.

| branch | verdict | proof |
|---|---|---|
| lane/audit-film-kit-r2-cont-cont-swarm | SUPERSEDED | every temp-file/symlink hunk (mkstemp+os.replace in cut/render, stale, gen/*, make, pick, chatgpt, flow, importart) is re-done centrally by filmkit/safeio.py atomic_replace/append_text with O_NOFOLLOW (safeio.py:61,88,120); tag escaping = out_name filmkit/gen/collect.py:12; broken-inbox symlinks = collect.inbox_files islink skip; serialized budget = filmkit/gen/media.py:27 _dir_lock docstring matches commit 25441f8 verbatim; stale rejected.log = append_text O_NOFOLLOW |
| lane/gaps-film-kit-r2-cont-cont-swarm | SUPERSEDED | validate-before-scaffold = filmkit/__main__.py:60-67; clip_plan try/except = filmkit/lint.py:50; min_motion/clip model pins = filmkit/make.py:468-503; caps.total reporting = filmkit/estimate.py:195-208; paid-submit marker kept = filmkit/gen/gen.py:444; egg-info untracked in main; est guard = filmkit/gen/gen.py:210; remaining diff is pre-refactor old code (loud.py without env.clean_env, timeline.py without allow_missing_audio) main already replaced |
| lane/hunt-film-kit-r2-cont-cont-swarm | LANDED | raw= spec fix is on main at tests/test_security_files.py:775 (raw=film/"out/raw.mp4"); render.write_queue dirs use spec.raw.parent filmkit/render.py:250; `pytest tests/test_security_files.py -k symlink` 36 passed |
| lane/land-ready-film-kit-1223-train | LANDED | branch tree is byte-identical to its merge-base 64ed31d (ancestor of main; `git diff 64ed31d branch` empty), LAND_REPORT.md identical to main's |
| lane/pass-review-film-kit-live-duet | LANDED | end_fade-without-start infer = filmkit/canvas/core.js:86 start = ef.start ?? D - ef.dur with D = timelineDuration(core.js:71); main already carries the same test tests/canvas_core.test.js:70; `node --test tests/canvas_core.test.js` fail 0 |
| lane/rb-film-kit-edge-film-kit-r3-cont-swarm | STALE | single sandbox-result commit b1c34cf predates main's hardening: branch lacks _tile_cfg validation main has in review/blind.py, lacks label/cue guards main has in styles/vox_map/build.py; most files identical to main, the rest are older versions of already-landed stricter code |
| lane/rb-filmkit51-1222-swarm | LANDED | est=0 / est= empty refusal already in filmkit/gen/gen.py:210 (v<=0) and :206 ("est=" in line unreadable); main test already covers est= f.png at tests/test_media.py:463; `pytest tests/test_media.py -k MediaPendingEstimateEdges` 2 passed |
| lane/rbb-film-kit-2-32502-swarm | LANDED | validate_plan refactor/clip_fields = filmkit/make.py:437-503; check_plan KeyError/AttributeError = make.py:613; brief wording "plan size" make.py:296; raw= spec tests/test_security_files.py:775; parse_log strptime guard filmkit/gen/flow.py:115; only leftover is 858-line uv.lock churn, stale |

Counts: landed 5, superseded 2, stale 1, keep 0, conflict 0. Nothing to port; no branch needed a fresh branch off main.

Tests run (targeted, narrowest per touch): `python3 -m pytest -q tests/test_media.py -k MediaPendingEstimateEdges` -> 2 passed; `python3 -m pytest -q tests/test_security_files.py -k symlink` -> 36 passed, 4 subtests passed; `node --test tests/canvas_core.test.js` -> fail 0. Not run: full pytest/node suites, ffmpeg-dependent render tests, anything outside this checkout.
