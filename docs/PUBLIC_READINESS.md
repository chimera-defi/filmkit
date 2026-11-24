# Public readiness checklist

**Not public yet: four items need the maintainer (#4, #6, #14 need a history rewrite; #8 is partial).** The repo is
private. Checks re-run 2026-11-24 on branch `docs-rewrite` (v0.6.0) across every ref: 44 refs, 128 commits before the
v0.6.0 commits; rows 1-3, 8, 12 and 15 were re-run then, and the rest stand as of v0.5.1. Re-run them on the release tag before the maintainer changes visibility. Nothing here rewrites history.

| # | check | result | evidence / what to do |
|---|---|---|---|
| 1 | secrets in history | PASS | `gitleaks git --log-opts=--all .` (8.21.2): no leaks |
| 2 | secrets in the tree | PASS | `gitleaks dir .`: no leaks. No `.env`, `.pem`, `.key` or credential file was ever committed (`filmkit/styles/vox_map/tokens.json` holds design tokens). |
| 3 | absolute local paths, tree | PASS | `git grep -E "/home/[a-z]\|/Users/\|~/workspace\|/tmp/claude-"`: only this checklist and one historical review row quote the pattern. `~/secrets/<provider>_api_key` remains as a documented default key location (`GEN_API_KEY` overrides it). |
| 4 | absolute local paths, history | FAIL (history only) | Added lines in older commits: `tests/test_import.py` (b6ac78b, a cut 10 work path); `filmkit/gen/chatgpt.py` (9c404ae, the default inbox path); `README.md` and `skills/code-animation/SKILL.md` (2d56b16, e81ae55, local checkout paths). All are gone from the tree. Removing them needs a history rewrite: the maintainer's call. |
| 5 | maintainer-specific names, tree | PASS with one fix | No host, persona or account names in code or docs. `LICENSE` names the copyright holder (`chimera-defi`), as intended. `CHATGPT_INBOX` and `CHATGPT_COLLECT` have no defaults, and the tool exits with a message if they are unset. Fixed in v0.5.1: README named a private skills repo. |
| 6 | maintainer-specific names, history | FAIL (history only) | Older commits of `filmkit/gen/chatgpt.py` and `recipes/chatgpt-images.md` (9c404ae, 273bd85, 5e70355, 102bef7, 076d626) name the maintainer's host software and inbox. `skills/code-animation/SKILL.md` (e81ae55) names the maintainer's private film repos and their site. Same remedy as #4. |
| 7 | reference-film frames or untrusted media, all history | PASS with a note | 19 media files ever committed, 1.5 MB in total: five OFL/Apache fonts, nine tiny sprites made by us (`examples/port_helpers/assets`), `docs/lantern.jpg` (our cold-start film), two sand3d proofs (ours), and `docs/img/finish_before_after.jpg`. Note: the last one shows three plates **we generated** from our own prompts (`p1_plate_bridge_lake`, `p3_plate_cliff_coast`, `p5_plate_window_day`), whose compositions follow the reference film's storyboard. No frame of the reference film is in any commit. Swap in a neutral image if that matters. |
| 8 | third-party text in the repo | **PARTIAL** | v0.6.0 removed `docs/styles/vox-map/PROMPT.md` (a verbatim copy, 1,381 words, of a public post by an unnamed author, no licence) and replaced it with [styles/vox-map/SOURCE.md](styles/vox-map/SOURCE.md), a summary in our words; `vox.js`, `tokens.json` and `vox_map/__init__.py` point at it. Still open: the post's link was never recorded (not in history or on a web search), so there is no link yet; the verbatim text stays in history unless rewritten. |
| 9 | every third-party idea credited | PASS | [PRIOR_ART.md](PRIOR_ART.md) credits fofr.ai, The Last Page (marked no licence, ideas only), Hertzmann 1998, sand3d (Apache-2.0) and the vox-map post. The vox-map pack credits Natural Earth (public domain). |
| 10 | licences compatible with MIT | PASS | Required deps: Pillow (MIT-CMU), numpy (BSD-3), requests (Apache-2.0). Bundled fonts: Anton, Libre Caslon (OFL-1.1), Permanent Marker, Special Elite (Apache-2.0), each with its licence file. Optional at run time only, never bundled: sand3d (Apache-2.0) over bpy (GPL), Playwright (Apache-2.0). No code from The Last Page (unlicensed) or the fofr.ai article. |
| 11 | tests green from a fresh clone, documented deps only | PASS | `git clone` of this branch into an empty folder, then a new venv with only Pillow 13.0, numpy 2.5 and requests, plus system ffmpeg, node 24, Chrome and Playwright. `python3 -m unittest discover -s tests`: `Ran 132 tests`, `OK (skipped=1)`. `node --test tests/*.test.js`: 24 tests, 23 pass, 0 fail, 1 skipped. `filmkit doctor`: all ok. |
| 12 | example film renders from a fresh clone | PASS after two fixes | From the same clone with no API key: `bin/filmkit new demo` then the printed render command gave 60 of 60 frames (the 2 s default), 1280x720; on v0.6.0 a fresh clone followed README path A to 660 of 660 frames for the example brief. `filmkit/canvas/render.sh examples/code_only` gave 540 of 540 frames, 1920x1080, in 15 s. Fixed in v0.5.1: `new` now prints `FILMKIT_HOME=...` with its render and review commands (they failed without a pip install), and `canvas/render.sh` finds Playwright itself (it failed unless `PW` was set). On a machine without Playwright, the user installs it (`npm i playwright`); `doctor` reports it missing. |
| 13 | repo size | PASS | Packed clone of every branch: 2.0 MB. Working tree: 3.1 MB. Media ever committed: 1.5 MB (see #7). Films and generated art live outside this repo. |
| 14 | git author email | FLAG (maintainer's decision) | Every commit (128 before v0.6.0) is authored by the maintainer's personal handle and email address. Hiding it needs a history rewrite (for example to a GitHub noreply address) and a force-push. Not done. Commit trailers name only models (Opus, Sonnet, Fable); there are no session links. |
| 15 | docs point only at things in the repo | PASS | v0.6.0 ships [CINEMATIC_GRAMMAR.md](CINEMATIC_GRAMMAR.md) and points every former skill or film-repo pointer at it, or marks the film's own notes as not in this repo. `git grep -E "the film repo\|cinematic-grammar"` finds only this row. |

## Before flipping to public

1. #8: add the vox-map post's link to `SOURCE.md` if it turns up; the summary is already in our words.
2. Decide #4, #6 and #14 together. One history rewrite (path and identifier scrub plus author email) clears all three.
   Without a rewrite they stay readable in old commits.
3. Optionally replace `docs/img/finish_before_after.jpg` (#7).
4. Re-run #1 to #3 on the release tag.

## How the scans were run

| check | command | result |
|---|---|---|
| secrets in history | `gitleaks git --log-opts=--all .` (8.21.2) | no leaks |
| secrets in the tree | `gitleaks dir .` | no leaks |
| key or env files ever committed | file names matching `.env`, `.pem`, `.key`, `secret`, `token`, `credential` in any commit | none (`filmkit/styles/vox_map/tokens.json` is design tokens) |
| host paths added in history | `git log --all -p`, added lines matching `/home/<user>`, `/Users/`, `~/workspace`, `/tmp/claude-`, a host config dir | 7 lines in `tests/test_import.py`, `filmkit/gen/chatgpt.py`, `README.md`, `skills/code-animation/SKILL.md` (commits b6ac78b, 9c404ae, 2d56b16, e81ae55), all gone from the tree |
| host and account names added in history | same, matching the maintainer's handle, host software and private repo names | `filmkit/gen/chatgpt.py`, `recipes/chatgpt-images.md` (9c404ae, 273bd85, 5e70355, 102bef7, 076d626) and `skills/code-animation/SKILL.md` (e81ae55); all gone from the tree |
| author identity | `git log --all --format=%ae` | every commit carries the maintainer's personal email address (#14) |
| session links in commit messages | `git log --all --format=%B`, `claude-session` or `claude.ai/code` | none |

API keys are read at run time from `GEN_API_KEY` or `~/secrets/<provider>_api_key` and are never written to logs or files
(`filmkit/gen/gen.py`). Generated films write `cost.log` (model, cost, prompt), not keys. (This section was
`docs/LEAK_SCAN.md` until v0.6.0.)
