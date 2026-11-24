# Leak scan before any public release

Prepared for the maintainer's decision; the repo stays private. Scope: every ref in the repository (all branches and tags),
2026-11-24, gitleaks 8.21.2. Re-run the same commands on the final tag before flipping visibility.

| check | command | result |
|---|---|---|
| secrets in history | `gitleaks git --log-opts=--all .` | no leaks in 48 non-merge commits (73 commits in all, before the v0.2.0 merge) |
| secrets in the tree | `gitleaks dir .` | no leaks |
| key or env files ever committed | file names matching `.env`, `.pem`, `.key`, `secret`, `token` in any commit | none |
| host paths added in history | `git log --all -p`, added lines with `<host-path>` | 2 lines: an old cut 10 work path in `tests/test_import.py` and an Agent Host inbox path in `filmkit/gen/chatgpt.py`; both replaced by env vars (`CUT10_WORK`, `CHATGPT_INBOX`) in v0.2 |
| host mentions in the tree | `git grep -E "/home/\|~/workspace"` | `skills/code-animation/SKILL.md` named the maintainer's local checkouts (`~/workspace/film-kit-live`, a local film checkout). It was the maintainer's installed skill (made generic in v0.3); drop or generalise those lines for a public copy |
| author identity | `git log --all --format=%ae` | every commit carries the maintainer's personal email address. Hiding it needs a history rewrite and a force-push: the maintainer's call, not done |

API keys are read at run time from `GEN_API_KEY` or `~/secrets/apimart_api_key` and are never written to logs or files
(`filmkit/gen/gen.py`). Generated films write `cost.log` (model, cost, prompt), not keys.

## Before going public
1. Decide on the author email (rewrite history with a noreply address, or accept it).
2. Generalise the host lines in `skills/code-animation/SKILL.md`.
3. Re-run the three gitleaks and grep commands above on the tag; all must stay clean.
