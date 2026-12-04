# Lantern Thief v97: the FilmKit demo cut (68.5 s, 4:5, 13 MB)

One story (a fox takes a girl's lantern, and gives it back at a real lake) told in many styles. Every FilmKit tool has a
job in the story. `lantern_thief_v97.mp4` is the film; `code/assemble_v97.py` joins the shots, captions and sound;
`shots/` holds each shot's builder (text only, no media).

| Shot (film time) | Style | FilmKit piece |
|---|---|---|
| A-B 0-10 s, match cut | real photos, clay, rings | `skills/match-cut`, `filmkit.image` sculpt stills |
| C, D, E, F, G | psychedelic shader, painted and flat anime, action anime | `FK.glsl`, `filmkit.gen` (gpt-image-2, kling-v3), `FK.look` |
| MAP, fold (about 26 s) | engraved map, a gull flies out | `docs/styles/vox-map`, `FK.vox`, `FK.fold`, `FK.bird` |
| H, throw and stain | cel 3D lantern, reaction-diffusion stain | `filmkit.model3d` turntable, `filmkit/image/rd/` |
| I, J | dot lattice, real Deep Dream | `FK.ascii`, `filmkit/image/dream.py` |
| K | live-shader lake | `FK.glsl`, shader-skills (see `docs/SHADER_SKILLS.md`) |
| L | live action | `filmkit.gen` (Flow, kling-v3) |
| M | shadow play, puppet, credits | `FK.rig.walk`, `FK.puppet`, `FK.sprite`, `paper_theatre` |
| captions, music, mix, cue check | code | `filmkit.cut`, `python3 -m filmkit.review.cues` |

Added to the kit with this demo: `filmkit/image/dream.py` (GoogLeNet Deep Dream, needs torch and torchvision in a venv)
and `filmkit/image/rd/` (Gray-Scott bake in headless Chrome). Both came from this film's shots and are copied unchanged.
Rough: the reaction-diffusion and Deep Dream tools are tested only through this film.

Run the shots from `shots/<name>/` with `PYTHONPATH=<kit>`; generated media goes in the film folder and is not committed.
Earlier cuts of this film are in `examples/showcase/v*/`.
