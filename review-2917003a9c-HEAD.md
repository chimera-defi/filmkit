# Independent review: 2917003a9c..HEAD

Branch `lane/rv-merged-sw-film-kit-80844b-swarm`, HEAD `2a6823a` (boot = adds uv.lock).
Asked thing: three hardening fixes on top of the merge. All three are present, correct, and tested.

VERDICT: land

Findings:
- `filmkit/gen/google.py:75,77,81,83` — redact-then-truncate. Real fix: the key sat at offset 490 and
  `text[:500]` cut it to 10 chars, so `_red` could not match and the prefix leaked. Now `_red(full)[:N]`.
  No new leak (empty-key path unchanged). Test `test_error_bodies_redact_the_key_before_truncating` covers
  the straddle case at 500/300/120 limits.
- `filmkit/review/cues.py:30-35` — cue-time validator. Grid old-vs-new (my own harness, onsets stubbed):
  changed cases are bool(accept->reject), nan/inf/ninf/str/hugeint/non-dict(raw
  ValueError/OverflowError/TypeError/AttributeError -> clean ValueError), and np.float32/np.int64
  (accept->reject). Only the numpy case is a behavior tightening; no in-repo caller passes numpy cue
  times (only JSON dicts / literal dicts at tests/test_review_tools.py:208), and the pre-existing param
  loop already rejects np.float32/np.int64 for window/fps/tol/floor. Legit floats unaffected. Not a regression.
- `filmkit/model3d.py:42` — `os.chmod(stage, _dest_mode(dst))` before replace. Matches `safeio.atomic_replace`
  semantics; new sprite gets `0666 & ~umask`, existing file keeps its mode, symlink dest replaced not followed.
  No data loss; staging still cleaned on failure.
- `uv.lock` added in `2a6823a` as required.

Tests run:
- `pytest -q tests/test_google.py tests/test_model3d.py tests/test_review_surfaces_and_cues.py` -> 25 passed, 7 subtests.
- Full `pytest -q -n auto --dist=loadscope tests/` -> 1 failed (test_scaffold), 783 passed.
  The failure is environmental, not from this diff: the worktree carries an untracked `.venv` with an
  editable filmkit that uv puts on sys.path, so scripts launched from `/` find the kit. Removing `.venv`
  and rerunning `tests/test_scaffold.py` -> 8 passed. Diff touches none of the scaffold/scripts.
