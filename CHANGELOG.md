# Changelog

Newest first. One entry per landing on main; details in `git log --merges`.

## 2026-11-23
- Cut 11 round (a 13-shot film ported from its own engine and rebuilt on the kit): `recipes/port-old-film.md`;
  `filmkit.art` (import art, pixel anchors to fractions) and `filmkit.port` (rename table); manifest `"libs"`,
  `FK.afterShot`, `FK.shotNow`; `render.js --shot` and `--lock`; clip entries with `from`, `to`, `vf`; helpers `clipfx`
  (code-owned timing of a generated take), `splash`, `vehicle`, `birds`, `wind`; particles `dust`, `scraps`, `glints`.
- `filmkit.cut.tween`: in-betweens for a take that moves "on threes" (`--scan`, `--box`). `key --spill` (opt-in pink
  fringe removal; off by default because it thins purple paint), `cells --tol --spill`.
- Review: `same` (port parity), `pops` (preset for stepped takes, `--near` cue events), `cues`, `continuity`, `blind`
  (shuffled packs); lessons in `filmkit/review/README.md` (seam strips at 30 fps, a twin cut to measure the judges).
  `blind` cut pairs now show the last frame of the old shot and the first of the new one (they showed two frames of
  the new shot, so judges could not see the cuts).
- `examples/layers`: an 18 s film that is 100 % code (no image file) and switches on parallax, shading, particles,
  camera and grade in turn, with tests. Scaffold: `--size`, `--fps`; film scripts honour `$FILMKIT`; `new --help` no
  longer makes a directory called `--help`. `Gen(cap=...)` refuses a call that would pass the spend cap.
- Line budget now: core JS 585, helpers 774 (the port layer; `vehicle.js` 185 is the largest file).
- Audit for a next-time user: every README and QUICKSTART command run in a fresh clone and fixed where it drifted
  (README strip example needed a missing reference.mp4; QUICKSTART keyframe used a missing `char.png`; the film dir's
  `render.sh` and `review/strip.sh` resolved paths from the film dir, now from the caller; `filmkit.cut.audio` prints
  usage instead of a traceback; `render.js --lock` was documented but never existed). `INDEX.md` (problem -> tool) is
  now the one map; README links to it. Line budgets updated (core JS 445, helpers 282, Python 473).
- `FK.castShadow` (shadow from a sprite's own alpha) and `cells --align` (hind-paw alignment across sheets).
- `cells --scale` for sheets whose cell 0 is not a full pose; in-between recipe in `recipes/walk-cycle.md`.
- `python3 -m filmkit new NAME` scaffold (`filmkit/template/`) and `QUICKSTART.md` (six steps, technique and cost tables).
- Rigid-vehicle recipe (cut 10 train): code the rigid object in fitted perspective over an empty plate; three
  first+last-frame probes kept as evidence.
- `cells --ref` registration for pose and turn cells; key edge-band clamp; pose-cell recipe and skill notes.
- Core compositor trimmed to 432 lines; opt-in `filmkit/helpers/` (look, rail, fold, face, particles) via manifest
  `"helpers"`; 960x540 scale test; `Gen.video` verified live (veo3.1-fast, $0.14).

## 2026-11-22
- Film helpers ported from cut 9: form shade, haze, shafts, dapple, rail, fold, face, pre-blurred plates.
- Walk-cycle recipe: `filmkit.cut.cells`, `FK.rig.walk` and `FK.rig.strips`, key despill.
- `Gen.image` verified live (gpt-image-2, $0.0085); one provider adapter, since every model is served by ApiMart.
- Cold-start fixes: chroma key and alpha fade, wind and river beds, PW and PYTHONPATH hints.
- Review fixes: clip cache race, stale check, blink, sheet scale; built-in clip shots tested.
- First version (from `lib9`, renamed from ghibli-toolkit): routing, gen client, timeline, ffmpeg render, audio, JS
  canvas compositor, review tools, cut 9 recipe, `code-animation` skill.
