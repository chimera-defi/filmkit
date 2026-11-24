# Leak scan before any public release

Prepared for the maintainer's decision; the repo stays private. Scope: every ref in the repository (41 refs, 126 commits,
94 of them non-merge), re-run 2026-11-24 with gitleaks 8.21.2 on branch `last-page`. The full pass/fail list, including
licences, media and fresh-clone checks, is [PUBLIC_READINESS.md](PUBLIC_READINESS.md). Re-run these on the release tag.

| check | command | result |
|---|---|---|
| secrets in history | `gitleaks git --log-opts=--all .` | no leaks |
| secrets in the tree | `gitleaks dir .` | no leaks |
| key or env files ever committed | file names matching `.env`, `.pem`, `.key`, `secret`, `token`, `credential` in any commit | none (`filmkit/styles/vox_map/tokens.json` is design tokens) |
| host paths added in history | `git log --all -p`, added lines matching `/home/<user>`, `/Users/`, `~/workspace`, `/tmp/claude-`, a host config dir | 7 lines in `tests/test_import.py`, `filmkit/gen/chatgpt.py`, `README.md`, `skills/code-animation/SKILL.md` (commits b6ac78b, 9c404ae, 2d56b16, e81ae55), all gone from the tree |
| host and account names added in history | same, matching the maintainer's handle, host software and private repo names | `filmkit/gen/chatgpt.py`, `recipes/chatgpt-images.md` (9c404ae, 273bd85, 5e70355, 102bef7, 076d626) and `skills/code-animation/SKILL.md` (e81ae55); all gone from the tree |
| host mentions in the tree | `git grep -E "/home/[a-z]\|/Users/\|~/workspace\|/tmp/claude-"` | none outside the scan docs. `~/secrets/<provider>_api_key` is a documented default key location (`GEN_API_KEY` overrides it) |
| author identity | `git log --all --format=%ae` | all 126 commits carry the maintainer's personal email address. Hiding it needs a history rewrite and a force-push: the maintainer's call, not done |
| session links in commit messages | `git log --all --format=%B`, `claude-session` or `claude.ai/code` | none |

API keys are read at run time from `GEN_API_KEY` or `~/secrets/<provider>_api_key` and are never written to logs or files
(`filmkit/gen/gen.py`). Generated films write `cost.log` (model, cost, prompt), not keys.
