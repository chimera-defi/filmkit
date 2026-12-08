# Host overlay template (`HOST.md`)

`BOOT.md` holds portable director craft. Put host-specific preferences, paths, model lanes, brand end-card defaults, and dated operator corrections in a local host overlay outside the repo (for example via `FILMKIT_HOST_CARD=/path/to/HOST.md` or your agent's memory directory), so fresh git worktrees always see it without leaking host paths into the portable kit.

Suggested sections for your local overlay:
- **Operator taste & praise references:** Past cuts to ratchet against, preferred pacing, site/demo-page publishing rules.
- **Brand & end-card defaults:** Organization name, URL, credit format.
- **Lanes & review quorum:** Which models build, scan, and sit on the two-reviewer quorum.
- **Local media & browser wiring:** API key paths, inbox/download folders, browser profile conventions.
- **Corrections (single write target — replace older examples rather than appending endlessly).**
