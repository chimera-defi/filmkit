# Host overlay (`HOST.md`)

`BOOT.md` holds portable director craft. Host-specific preferences, paths, model lanes, brand end-card defaults and dated operator corrections live outside the repo in `~/.claude/CLAUDE.md`, `operator.md` and `local.md` (for example via `FILMKIT_HOST_CARD=/path/to/HOST.md` or your agent's memory directory), so fresh git worktrees always see them without leaking host paths into the portable kit. Corrections have a single write target: replace older examples rather than appending endlessly.
