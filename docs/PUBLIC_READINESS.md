# Public readiness checklist

The repo is private. These checks were run on 2026-11-24, on branch `last-page` (main plus the Last Page work), across
every ref in the repository: 41 refs, 126 commits (94 of them non-merge) when last scanned. Re-run them on the release tag before the
maintainer changes visibility. Nothing here rewrites history.

| # | check | result | evidence / what to do |
|---|---|---|---|
| 1 | secrets in history | PASS | `gitleaks git --log-opts=--all .` (8.21.2): no leaks |
| 2 | secrets in the tree | PASS | `gitleaks dir .`: no leaks. No `.env`, `.pem`, `.key` or credential file was ever committed (`filmkit/styles/vox_map/tokens.json` holds design tokens). |
| 3 | absolute local paths, tree | PASS | `git grep -E "/home/[a-z]\|/Users/\|~/workspace\|/tmp/claude-"`: only this checklist and LEAK_SCAN quote the pattern. `~/secrets/<provider>_api_key` remains as a documented default key location (`GEN_API_KEY` overrides it). |
| 4 | absolute local paths, history | FAIL (history only) | Added lines in older commits: `tests/test_import.py` (b6ac78b, a cut 10 work path); `filmkit/gen/chatgpt.py` (9c404ae, the default inbox path); `README.md` and `skills/code-animation/SKILL.md` (2d56b16, e81ae55, local checkout paths). All are gone from the tree. Removing them needs a history rewrite: the maintainer's call. |
| 5 | maintainer-specific names, tree | PASS with one fix | No host, persona or account names in code or docs. `LICENSE` names the copyright holder (`chimera-defi`), as intended. `CHATGPT_INBOX` and `CHATGPT_COLLECT` have no defaults, and the tool exits with a message if they are unset. Fixed on this branch: README named a private skills repo. |
| 6 | maintainer-specific names, history | FAIL (history only) | Older commits of `filmkit/gen/chatgpt.py` and `recipes/chatgpt-images.md` (9c404ae, 273bd85, 5e70355, 102bef7, 076d626) name the maintainer's host software and inbox. `skills/code-animation/SKILL.md` (e81ae55) names the maintainer's private film repos and their site. Same remedy as #4. |
| 7 | reference-film frames or untrusted media, all history | PASS with a note | 19 media files ever committed, 1.5 MB in total: five OFL/Apache fonts, nine tiny sprites made by us (`examples/port_helpers/assets`), `docs/lantern.jpg` (our cold-start film), two sand3d proofs (ours), and `docs/img/finish_before_after.jpg`. Note: the last one shows three plates **we generated** from our own prompts (`p1_plate_bridge_lake`, `p3_plate_cliff_coast`, `p5_plate_window_day`), whose compositions follow the reference film's storyboard. No frame of the reference film is in any commit. Swap in a neutral image if that matters. |
| 8 | third-party text in the repo | **FAIL** | `docs/styles/vox-map/PROMPT.md` is a verbatim copy (1,381 words) of a public post by an unnamed author, with no licence. Replace it with a short summary in our words and a link to the source, and point `vox.js`, `tokens.json` and `vox_map/__init__.py` at the summary. It stays in history unless rewritten. |
| 9 | every third-party idea credited | PASS | [PRIOR_ART.md](PRIOR_ART.md) credits fofr.ai, The Last Page (marked no licence, ideas only), Hertzmann 1998, sand3d (Apache-2.0) and the vox-map post. The vox-map pack credits Natural Earth (public domain). |
| 10 | licences compatible with MIT | PASS | Required deps: Pillow (MIT-CMU), numpy (BSD-3), requests (Apache-2.0). Bundled fonts: Anton, Libre Caslon (OFL-1.1), Permanent Marker, Special Elite (Apache-2.0), each with its licence file. Optional at run time only, never bundled: sand3d (Apache-2.0) over bpy (GPL), Playwright (Apache-2.0). No code from The Last Page (unlicensed) or the fofr.ai article. |
| 11 | tests green from a fresh clone, documented deps only | PASS | `git clone` of this branch into an empty folder, then a new venv with only Pillow 13.0, numpy 2.5 and requests, plus system ffmpeg, node 24, Chrome and Playwright. `python3 -m unittest discover -s tests`: `Ran 132 tests`, `OK (skipped=1)`. `node --test tests/*.test.js`: 24 tests, 23 pass, 0 fail, 1 skipped. `filmkit doctor`: all ok. |
| 12 | example film renders from a fresh clone | PASS after two fixes | From the same clone with no API key: `bin/filmkit new demo` then the printed render command gave 90 of 90 frames, 1280x720. `filmkit/canvas/render.sh examples/code_only` gave 540 of 540 frames, 1920x1080, in 15 s. Fixed on this branch: `new` now prints `FILMKIT_HOME=...` with its render and review commands (they failed without a pip install), and `canvas/render.sh` finds Playwright itself (it failed unless `PW` was set). On a machine without Playwright, the user installs it (`npm i playwright`); `doctor` reports it missing. |
| 13 | repo size | PASS | Packed clone of every branch: 2.0 MB. Working tree: 3.1 MB. Media ever committed: 1.5 MB (see #7). Films and generated art live outside this repo. |
| 14 | git author email | FLAG (maintainer's decision) | All 126 commits are authored by the maintainer's personal handle and email address. Hiding it needs a history rewrite (for example to a GitHub noreply address) and a force-push. Not done. Commit trailers name only models (Opus, Sonnet, Fable); there are no session links. |
| 15 | docs point only at things in the repo | FAIL | 7 files point at the `cinematic-grammar` skill or "the film repo's" `CINEMATIC_GRAMMAR.md` and plans, none of which ship here (`INDEX.md`, `QUICKSTART.md`, `recipes/README.md`, `recipes/cut9-method.md`, `skills/code-animation/SKILL.md` and others; `git grep -E "the film repo\|cinematic-grammar"`). Ship the skill under `skills/`, or drop or summarise the pointers in the docs rework. |

## Before flipping to public

1. Fix #8: replace `PROMPT.md` with a summary and a link.
2. Decide #4, #6 and #14 together. One history rewrite (path and identifier scrub plus author email) clears all three.
   Without a rewrite they stay readable in old commits.
3. Fix #15 in the docs rework.
4. Optionally replace `docs/img/finish_before_after.jpg` (#7).
5. Re-run #1 to #3 on the release tag.
