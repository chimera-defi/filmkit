# HyperFrames next to FilmKit (optional lane)

[HyperFrames](https://github.com/heygen-com/hyperframes) renders HTML compositions to video (titles, captions, kinetic type, overlays). FilmKit already carries the agent skills `hyperframes`, `hyperframes-cli` and `hyperframes-registry` (in `~/.claude/skills`); the kit itself bundles nothing from it (see [PRIOR_ART](../docs/PRIOR_ART.md)).

Reach for it when a film needs a title card, caption track or kinetic-type overlay faster than `FK.*` text. Keep painted shots, parallax and the render pool in FilmKit.

1. Build the overlay as its own composition (`npx hyperframes init`, then `lint`, `check --json`, `snapshot`; follow the skill, which pins the CLI version).
2. Render it to an mp4 (or a transparent clip if the project supports it) in a scratch dir.
3. Lay it over the FilmKit cut with ffmpeg (`overlay`, then the usual sound mix) and run `python3 -m filmkit.check` on the result.

Needs Node 22+ and ffmpeg. Its CLI sends usage telemetry unless opted out; set the opt-out before unattended runs.
