# Replay candidates from film-kit git history

Each block was proven by exporting the parent commit with `git archive`, overlaying only the fix's test file, running the one test file (FAIL), then running the same test file on the fix tree (PASS). No source or test files were changed.

## 2a77eaa

- Fix: `2a77eaa5cef758a3bc21c60da9e8a19da9752ed1`
- Parent: `6f823c4bbfb9a77dba5fb905c7a3fce2f4cd9e40`
- Test file: `tests/edit_notes.test.js`
- Test command: `nice -n 19 node --test tests/edit_notes.test.js`
- Failing test: `edit notes page: phone-sized static UI, pure export formatting`
- Source changed: `filmkit/review/notes.html:50-51` (2+/1-)
- Symptom: Formatting a note time just below a minute boundary prints a seconds value of 60 instead of carrying into the next minute (for example 59.97 displays as `0:60.0`).

## ca55463

- Fix: `ca55463acc1c3423567ddddfc790b06447d5cd37`
- Parent: `2db61a7335ecf4f63f71b1003528498bb7ad9dcd`
- Test file: `tests/film_links.test.js`
- Test command: `nice -n 19 node --test tests/film_links.test.js`
- Failing test: `linked film folder is allowed`
- Source changed: `filmkit/canvas/render.js:38-53,105-125` (15+/5-); also example timeline text/layout files
- Symptom: A canvas project whose build folder links back to folders inside its own film is rejected at prep time as an asset path escape, so linked example films fail to render.

## d275926

- Fix: `d27592639140b6beb6ec84494733e49a2f9f932d`
- Parent: `90b1cfcec3de72049df0b90e2b8ac8f276b8d366`
- Test file: `tests/paper_theatre.test.js`
- Test command: `nice -n 19 node --test tests/paper_theatre.test.js`
- Failing test: `an empty jittered sheet starts a path before it fills or clips`
- Source changed: `filmkit/styles/paper_theatre/paper.js:149-156` (1+/1-)
- Symptom: Drawing a jittered sheet whose points collapse to nothing fills or clips the previous canvas path because no new path was started first.

## 2080cf7

- Fix: `2080cf7e64506574360b0df0c5dc97dc797a8691`
- Parent: `9559beb8abee57d3bdc5b191327aa505400b9f89`
- Test file: `tests/paper_theatre.test.js`
- Test command: `nice -n 19 node --test tests/paper_theatre.test.js`
- Failing tests: `degenerate inputs stay finite and balanced (no NaN reaching the canvas)`, `mixHex reads 3, 6 and 8 digit hex and falls back to black`, `a sheet with no outline paints nothing, so it cannot refill the previous path`
- Source changed: `filmkit/styles/paper_theatre/paper.js` (47+/34-, multiple helper regions at lines 9, 111-173, 390-1351)
- Symptom: Paper-theatre helpers crash or send NaN/negative radii to the canvas when given null options, short arrays, negative sizes, or malformed hex colours; an outline-less sheet can repaint the previous path.

## 428c734

- Fix: `428c734b88e003b7b97e717cb115a8073ff99295`
- Parent: `921c04d49f2d55b0466fc6d92b6fed15d9bd7124`
- Test file: `tests/test_media.py`
- Test command: `nice -n 19 uv run --offline --no-project --with pillow --with numpy --with scipy --with requests --with pytest python -m pytest -q tests/test_media.py`
- Failing test: `MediaTests::test_resume_clears_its_own_marker_so_a_later_call_is_not_wedged`
- Source changed: `filmkit/gen/media.py:10,254-263` (7+/3-)
- Symptom: A media task that resumes and settles leaves its `.inflight` marker behind, so a later submission for the same output name is treated as blocked.

## 688c36f

- Fix: `688c36f892e76f01294a311cbfb469843f25067e`
- Parent: `ac034509fb683cd777eb3a499f1aec096e92e57f`
- Test file: `tests/test_media.py`
- Test command: `nice -n 19 uv run --offline --no-project --with pillow --with numpy --with scipy --with requests --with pytest python -m pytest -q tests/test_media.py`
- Failing test: `MediaTests::test_resume_keeps_a_marker_that_guards_another_submit`
- Source changed: `filmkit/gen/media.py:254-263` (2+/4-)
- Symptom: Resuming one media task deletes another submission's `.inflight` marker, allowing a different submit to bypass the guard for the same output name.

## a583d0c

- Fix: `a583d0c932acbdff946bf63ca83ea4cfe3d90f3d`
- Parent: `44f34d0cff3cc08e711422987915486f47d2c2ef`
- Test file: `tests/test_edge_entry.py`
- Test command: `nice -n 19 uv run --offline --no-project --with pillow --with numpy --with scipy --with requests --with pytest python -m pytest -q tests/test_edge_entry.py`
- Failing test: `StandaloneCliErrorEdges::test_audio_corrupt_wav_event_reports_clean_error` (mid-sample wav subtest)
- Source changed: `filmkit/cut/audio.py:87-90` (1+/1-)
- Symptom: Running the audio cutter on a wav event whose data is cut mid-sample prints a Python traceback instead of a single `audio:` error line.

## caa1214

- Fix: `caa1214caaf23edebdc6e5118177f75d91092393`
- Parent: `9559beb8abee57d3bdc5b191327aa505400b9f89`
- Test file: `tests/test_safeio.py`
- Test command: `nice -n 19 uv run --offline --no-project --with pillow --with numpy --with scipy --with requests --with pytest python -m pytest -q tests/test_safeio.py`
- Failing tests: `LockHardening::test_append_refuses_world_writable_lock_dir`, `LockHardening::test_append_refuses_symlinked_lock_dir`, `LockHardening::test_append_refuses_symlinked_lock_file`, `LockHardening::test_render_lock_refuses_symlinked_lock_file`, `LockHardening::test_render_lock_tightens_group_and_other_bits`
- Source changed: `filmkit/safeio.py:1-15,52-70,73-100,117-120` (27+/7-)
- Symptom: Lock files and lock directories in the system temp directory are opened without rejecting symlinks or loose permissions, and a render lock file left group/world accessible is not tightened.

## Commits tried

10 candidate commits replayed, 8 proven. Two failed the replay check because their new test file already passed on the parent tree: `5be00c4` (the added neighbour-link assertion also passes at its parent `ca55463`, so the test does not distinguish the fix) and `90b1cfc` (its corrupt-wav test passed at parent `688c36f` because the test's working-directory path made it hit a clean missing-file error instead of exercising the corrupt file; that gap was only closed by `a583d0c`). Other inspected commits were skipped as test-only/doc/example changes, one-line changes, already covered by the excluded range `de8fc3e4..5fcae4e0`, or already used by the hard set (`fk-clean-lock`).
