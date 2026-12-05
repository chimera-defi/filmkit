# Lantern Thief v101: the FilmKit demo cut (57.7 s, 4:5, 12.7 MB)

One story (a fox takes a girl's lantern, and gives it back at a real lake) told in many styles, in under a minute. It replaces
v97 and v98: it is v97's picture with the lantern-on-water take from v98, the long holds and the chase sped up about 1.3x, a
fixed caption ("Dry lantern. Soaked fox."), and a short three-card end credit: Claude Sonnet 5.5 (story, code), Kling v3, gpt-image-2, Flow Music, Iris (director),
FilmKit and a link to chimericlabs.xyz/research/filmkit. `lantern_thief_v101.mp4` is the film;
`code/assemble_v101.py` joins the shots, captions and sound; `shots/` holds each shot's builder (text only, no media).

| Shot (film time) | Style | FilmKit piece |
|---|---|---|
| A-B 0-3.7 s, match cut | real photos, clay, rings | `skills/match-cut`, `filmkit.image` sculpt stills |
| C-G 3.7-27 s | psychedelic shader, flat and painted anime, action anime | `FK.glsl`, `filmkit.gen` (gpt-image-2, kling-v3), `FK.look` |
| MAP 19.2-21.8 s | engraved map of the route | `docs/styles/vox-map`, `FK.vox` |
| H 27.2-28.5 s | 3D lantern thrown, wet stain | `filmkit.model3d` turntable, `filmkit/image/rd/` (reaction-diffusion) |
| I-J 28.5-33.2 s | dot lattice, real Deep Dream | `FK.ascii`, `filmkit/image/dream.py` |
| K 33.2-36.7 s | live-shader lake | `FK.glsl`, shader-skills (`docs/SHADER_SKILLS.md`) |
| L 36.7-49.6 s | live action | `filmkit.gen` (kling-v3, gpt-image-2) |
| M 49.6-57.6 s | shadow play, puppet, three credit cards | `FK.rig.walk`, `FK.puppet`, `FK.sprite`, `paper_theatre` |
| captions, music, mix, cue check | code; score from Flow Music | `filmkit.cut`, `python3 -m filmkit.review.cues` |

The score is cut to the shot lengths, never stretched: the quiet bar sits under H-J and the swell lands on K's flare.
`code/assemble_v101.py` reads the v4 body render, `lantern_thief_v97.mp4` and `art/w1v.mp4` (made by `shots/W/gen_W.py`), which
are not committed; the film file here is the result. Run shots from `shots/<name>/` with `PYTHONPATH=<kit>`.
Rough: only the film's cue check (`python3 -m filmkit.review.cues`) was run on the final audio, not a listening test by a second person.
Earlier cuts are in `examples/showcase/v*/`.
