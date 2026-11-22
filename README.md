# film-kit

Make short, good-looking videos cheaply by mixing code motion, image models and (only where needed) video models.
Built from the 2026-11 Ghibli Claude film (cut 9); the film's art and story stay in its own repo.
Design and model routing: [docs/DESIGN.md](docs/DESIGN.md). Compositor API: [docs/CANVAS.md](docs/CANVAS.md).
New film in six steps: [QUICKSTART.md](QUICKSTART.md) (`python3 -m filmkit new NAME`). Full method: [recipes/cut9-method.md](recipes/cut9-method.md).

## Quickstart
Run from this repo's root, or from another dir with `export PYTHONPATH=<this repo>` (imports are `filmkit...`). Canvas needs Playwright:
find one with `find ~ -maxdepth 6 -type d -path '*node_modules/playwright'` and `export PW=<that dir>`; without it 4 tests skip.
```bash
pip install requests pillow                       # plus ffmpeg; canvas also needs node, playwright, chrome
python3 -m unittest discover tests && node --test              # offline; renders the 3 s canvas demo if playwright resolves
python3 -c "from filmkit.gen import route; print(route.pick('image')['model'], route.pick('video')['model'])"
python3 -c "from filmkit.gen import Gen; Gen(out='keys').image('a', 'hand-painted meadow, 16:9')"   # ~$0.01, key below
python3 examples/canvas_demo/make_assets.py      # procedural art + a small mp4 clip, into examples/canvas_demo/assets
python3 -m filmkit.timeline examples/canvas_demo/timeline.json            # validate: gaps, overlaps, files, cues
bash filmkit/canvas/render.sh examples/canvas_demo demo.mp4 3             # 3 parallel chunks, frame-count checked
node filmkit/canvas/render.js --project examples/canvas_demo --sheet sheet.jpg --from 0.2 --to 2.9 --n 6 --cols 3
python3 -m filmkit.review.strip reference.mp4 demo.mp4 compare.jpg        # then look at compare.jpg
bash filmkit/cut/finish.sh demo.mp4 track.wav final.mp4                   # film look + audio
```
Key for generation: `GEN_API_KEY`, else `~/secrets/apimart_api_key` (mode 600; never printed or logged).
Costs append to `cost.log`; an existing output is never regenerated. Set `PW` to a Playwright install and `CHROME`
to a browser binary if they are not found on their own.

## What to reuse for what
| need | use |
|---|---|
| pick the cheapest image/video model that passes our bench | `filmkit.gen.route.pick(kind, min_quality)`; data `filmkit/gen/models.json` |
| generate keyframes and video clips, cost-logged, idempotent | `filmkit.gen.Gen` (`image`, `video`) |
| one timeline for picture, sound and validation | `filmkit/timeline.py` (`validate`, `cue`) |
| stills with camera moves and clips, cut together by ffmpeg only | `filmkit.cut.render` (+ `cut/camera.py`) |
| code motion: parallax camera, plates, sprites, rigs, water, petals, splash, a clip as a layer | `filmkit/canvas` + `filmkit/rig` (`docs/CANVAS.md`; `examples/canvas_demo/shots/demo.js` uses all of it) |
| form shadow, haze, light shafts, dapple, rail trains, card-to-bird fold, face strokes, rack-focus plate blur | `filmkit/helpers/{look,rail,fold,face}.js` (opt-in: manifest `"helpers": [...]`), `FK.plate({blur})` (`examples/film_helpers/shots/helpers.js` uses each once) |
| render a canvas film in parallel chunks | `filmkit/canvas/render.sh DIR out.mp4 [jobs]` |
| cue-locked sound effects and sustained wind/river beds on a wav | `filmkit.cut.audio` |
| a walking character: one image prompt -> 8-frame cell sheet -> `filmkit.cut.cells` -> `FK.rig.walk` + `rig.strips` (feet synced to travel, bob, tail sway) | `recipes/walk-cycle.md` |
| alpha from an image model: sprite on flat magenta -> RGBA (`key.key`), plate top fade to open a farther layer (`key.fade_alpha`) | `filmkit.cut.key` |
| film look (bloom, grain, vignette, grade) and audio mux | `filmkit/cut/finish.sh` |
| compare a cut with a reference, contact strips, camera-move check | `filmkit.review.strip`, `review/strip.sh`, `review/camcheck.py` |
| independent review by three models | `review/review_tmpl.txt` + `review/reviewers.sh` (`filmkit/review/README.md`) |
| the order of work for a whole film | `recipes/cut9-method.md` |
| camera, cuts, focus, depth and colour rules | skill `cinematic-grammar` (agent-skills repo) |
| when to open which of the above | skill `code-animation` (`skills/code-animation`, linked by agent-skills `install.sh`) |
