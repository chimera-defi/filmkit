# Shadows: source of the published film

This is the composition behind the published `shadows-{720,1080}` video files (81 s, 4:5, 30 fps),
including the 2026-12-25 label fixes. `examples/shadows/scenes` is an older, different version.

`assets/ant.png` is the film's ant mascot, AI-generated for this project. `schedule.json` holds the shot times the score reads.

It renders with HyperFrames (`rebuild.sh OUTDIR`), not with `filmkit`. Three files are not committed:
- `assets/gsap.min.js`: GSAP, from the npm package `gsap`.
- the HyperFrames CLI that `rebuild.sh` calls from `$HOME/.agents/skills/hyperframes`.
- `assets/InterDisplay-Black.otf`: Inter (OFL), from https://github.com/rsms/inter/releases

A clean-clone build has not been run from this directory.
