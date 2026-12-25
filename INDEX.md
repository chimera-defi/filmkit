# Index: problem to tool

**Find your problem, use the tool on its row.** New to the kit? Start with [QUICKSTART.md](QUICKSTART.md).
Paths are from the repo root. `FK.*` is the canvas compositor ([docs/CANVAS.md](docs/CANVAS.md)).

**Sections:** [Start and plan](#start-and-plan) · [Generate](#generate) · [Single images](#single-images) ·
[Motion](#motion) · [Render, sound, finish](#render-sound-finish) · [Review](#review)

## Start and plan

| problem | use |
|---|---|
| an agent that directs films with this kit (taste, operator rules, the work loop) | load [BOOT.md](BOOT.md) (Iris) first; full rules in [BOOT_DETAIL.md](BOOT_DETAIL.md), host overlay in [HOST.md](HOST.md) |
| a new film dir that renders at once | `python3 -m filmkit new NAME [--brief brief.md] [--seconds S] [--size 1920x1080] [--fps 30]` (template in `filmkit/template/`) |
| a whole film from a brief, with caps and a report | `python3 -m filmkit new NAME --brief brief.md`, then `python3 -m filmkit make FILM [--from S] [--until S] [--only S] [--ref ref.mp4] [--force-render] [--dry]` (`filmkit/make.py`; stages plan, keys, clips, sheet, render, audio, review, report; `examples/brief.md`) |
| a map-and-collage explainer timed to narration | `python3 -m filmkit new NAME --style vox-map --script script.txt`; edit `story.json`, then follow the film's `README.txt` ([notes](docs/styles/vox-map/NOTES.md), [story fields and zoom](docs/styles/vox-map/STORY.md)) |
| a cut-paper set in the rain, all code, $0 | copy `filmkit/styles/paper_theatre/paper.js` to the film's `lib/`, list it in `manifest.json` `"libs"` ([notes and what to push harder](docs/styles/paper-theatre/README.md)) |
| what this machine has (Python modules, node, ffmpeg, Playwright, Chrome, the Inter font, key present or missing); the Playwright path | `python3 -m filmkit doctor`, `python3 -m filmkit pw` (`filmkit/env.py`) |
| a plan shot drawn from art (camera by depth, subject, foreground, fx, grade; placeholders when art is missing) | helper `auto` (`FK.auto(spec)`, manifest `"helpers": ["particles", "look", "auto"]`) |
| a film dir made before v0.2 that bakes a kit path | edit the path in its scripts by hand; `repoint` is a no-op now (new film scripts find the kit at run time) |
| reuse art from another film | `python3 -m filmkit import SRC_MANIFEST FILM_DIR [ids ...] [--all] [--shots PATH] [--keep]` (engine `ax, ay` to `fx, fy`; `--shots` takes the ids the shot files name; `--keep` refuses to replace art that differs) |
| code shared by the shots of one film | manifest `"libs": ["lib/film.js"]` (film-local, loaded after helpers, before shots) |
| a real-time shader study (marbled paper, ice, fur, gears, ...) as a layer or shot | `python3 -m filmkit glsl fetch \| list \| add FILM STUDY`, helper `glsl` (`FK.glsl(url).draw(g, t, o)`); [docs/GLSL_STUDIES.md](docs/GLSL_STUDIES.md), `examples/glsl_study` |
| see every layer of a shot built from code alone | `examples/code_only` (18 s, no art: sky, hills, lake, meadow, train, bird, particles, light, grade) |
| the order of work for a whole film | [recipes/method.md](recipes/method.md); the agent skill `skills/code-animation` |
| camera, cuts, focus, depth and colour rules | [docs/CINEMATIC_GRAMMAR.md](docs/CINEMATIC_GRAMMAR.md); the agent skill `skills/cinematic-grammar` |
| an older film (own engine) moved onto the kit, proven unchanged | [recipes/port-old-film.md](recipes/port-old-film.md) (`filmkit.port`, `filmkit import --shots`, `review.same`); name map [docs/PORTING.md](docs/PORTING.md) |
| one timeline for picture, sound and validation | `filmkit/timeline.py` (`validate`, `cue`; `python3 -m filmkit.timeline T.json`) |

## Generate

| problem | use |
|---|---|
| the cheapest image or video model that passes our bench | `filmkit.gen.route.pick(kind, min_quality)`, `route.table(kind)`; data `filmkit/gen/models.json`; table in [docs/DESIGN.md](docs/DESIGN.md#model-routing) |
| keyframes and video clips, cost-logged, never paid twice | `filmkit.gen.Gen` (`image`, `video`) |
| a still or cut-out from ChatGPT Instant (free on a plan) in one cheap batch | [recipes/chatgpt-images.md](recipes/chatgpt-images.md) (`filmkit.gen.chatgpt`) |
| a still, a clip or a music track from code, delivered to a path with a log line (no browser) | [recipes/media-route.md](recipes/media-route.md) (`filmkit.gen.media` (`still`, `clip`, `music`, `collect`)) |
| video clips from Google Flow plan credits, or the same character across clips | [recipes/google-flow.md](recipes/google-flow.md) (`filmkit.gen.flow`, `[ingredients sheet.png]`) |
| realistic footage, or a recurring character, with video models | [recipes/video-model-film.md](recipes/video-model-film.md); drift check `python3 -m filmkit.review.drift` |
| your own image or video API, look, style pack or judge | [docs/EXTEND.md](docs/EXTEND.md) |
| a sprite on flat magenta to RGBA; a plate top fade to open a farther layer | `filmkit.cut.key` (`key`, `fade_alpha`; `--spill 40` for a pink fringe) |
| a pose sheet to cells cut at a common scale and foot line | `python3 -m filmkit.cut.cells` (`--ref`, `--scale`, `--align`, `--tol`, `--spill`) |

## Single images

Which route for which job, with cost and speed: [docs/IMAGE_TOOLS.md](docs/IMAGE_TOOLS.md).
Outside tools (3D, physics, shaders, audio) and when not to use them: [docs/TOOLS.md](docs/TOOLS.md).

| problem | use |
|---|---|
| one image, generated or edited | `python3 -m filmkit image gen PROMPT OUT [--route flare]`, `image edit IN PROMPT OUT` |
| the same film surface on every frame (halation, chroma, grain) | `image finish IN OUT [--seed N]` |
| a plate with exact perspective, as parallax layers | `image paint-scene NAME OUT [--layers DIR]` ([code painting](docs/IMAGE_TOOLS.md#code-painting)) |
| brush strokes that follow the forms | `image repaint IN OUT [--labels L.png] [--seed N]` |
| texture and edges at 1:1 before you accept a frame | `image crop-review IN OUT`; `make` writes `review/crops.jpg` |
| a product-reveal shot of a flat app or web UI screenshot, macro-lens look | outside tool dolly: `skills/dolly` ([notes](docs/TOOLS.md)) |
| a rigid 3D prop on a plate's perspective, or turning | `filmkit.model3d` over sand3d, optional ([traps](docs/IMAGE_TOOLS.md#3d-props)) |

## Motion

| problem | use |
|---|---|
| a wide that reads as a pan over one picture | 3+ camera layers by depth (1 : 2 : 4), camera travels: `FK.camera`; [docs/CINEMATIC_GRAMMAR.md](docs/CINEMATIC_GRAMMAR.md) |
| plates, sprites, tints, contact and cast shadows (`FK.castShadow`), a clip as a layer | `filmkit/canvas` ([docs/CANVAS.md](docs/CANVAS.md); `examples/canvas_demo` shows most of it: `python3 examples/canvas_demo/make_assets.py`, then `bash filmkit/canvas/render.sh examples/canvas_demo demo.mp4 3`, no model needed) |
| breathing, blinks, sway, limbs | `FK.rig.*` in `filmkit/rig/rig.js` (small angles) |
| a cutout puppet from one sprite (ears on a head on a body), nod, flick, crank | helper `puppet` (`FK.puppet.part`, `.nod`, `.flick`, `.crank`, `.life`, `.lid`) |
| an animal breathing or an ear flicking inside a video clip; a point tracked on a clip | helper `clipfx` (`FK.clipfx.*`) |
| a bird along a path, dust, thrown paper | helper `flight` (`FK.bird`, `FK.dust`, `FK.scraps`) |
| a character that walks with planted feet; sniffs, head turns | [recipes/walk-cycle.md](recipes/walk-cycle.md): one 8-pose sheet ($0.01), `cells`, then `FK.rig.walk(dist)` + `FK.rig.strips` |
| a train, car or boat that a video model morphs | [recipes/rigid-vehicle.md](recipes/rigid-vehicle.md) + helper `rigid` (`FK.rigid`: code in fitted perspective over an empty plate) |
| wheel spokes, a cycle driven by distance, wind on a plant | helper `wheel` (`FK.spokes`, `FK.cycle`, `FK.warp`) |
| a vehicle on a track, through a tunnel | helper `rail` (`FK.rail`: ride a rail by arc length, clip at the mouth) |
| card or paper becomes a bird | helper `fold` (`FK.fold`, `FK.bakeCycle`: fold plus a decal-baked cycle) |
| expression change on painted art | helper `face` (`FK.face.*`: strokes coloured from the art) |
| flat-lit sprites: form shadow, haze, light shafts, dapple | helper `look`; `FK.sprite(..., {form: FK.LIGHT.day})` shades any sprite, also inside `FK.bird` / `FK.cycle` |
| petals, motes (`{soft: true}`: glowing dots), splash | helper `particles` (pure in t); water shimmer `FK.water` (core) |
| water plane: rings, splash crown, wake, a floating bird, glints | helper `water` (`FK.surf.*`); techniques to borrow (buoyant camera, shared wave field, foam history): [docs/PRIOR_ART.md](docs/PRIOR_ART.md#water-studies-ideas-only-no-code-copied) |
| a folding Inception-style city sheet, hinges and glowing undersides | helper `inception` (`FK.inception.city`; fold algebra from Inception-City, MIT); `examples/inception_city` |
| rack focus | manifest `"blur"` (pre-blurred plate copies) + `FK.plate({blur})`, `FK.blurred` |
| faces, hands, fabric, animals where code reads fake | `Gen.video` clip played with `FK.clip`, code does the rest; [method](recipes/method.md) step 5 |
| a clip upscaled or sharpened at extraction; a bad stretch held or skipped | manifest clip `"vf"`; `FK.clip(..., {map})`, `P.n`, `FK.clipN` |
| a pose that jumps in one frame, or a take held on threes, inside a generated clip | `python3 -m filmkit.cut.seam IN OUT --between A B [--hard box]` (flow in-betweens; output 4:4:4); code picks the frame with `FK.clip(.., {rate: 0, map})`; a detail the take dissolves: `--hold A --poly ... --track box` |
| code owns the timing of a generated take (landing on a cue) | `FK.clip(g, id, t, {rate: 0, map: () => frame})` (core) |
| stills with camera moves and clips, cut by ffmpeg only (no canvas) | `filmkit.cut.render` + `filmkit/cut/camera.py` |
| motion on an interactive web page, not a film | `skills/code-animation/live-web-page.md` |

Helpers are opt-in, by name in the film's `manifest.json`: `"helpers": ["look", "rail", "fold", "face", "particles",
"flight", "clipfx", "water", "rigid", "wheel", "puppet", "glsl", "inception"]`. Film-only code goes in `"libs": ["lib/x.js"]`.
A small complete film that is 100 % code and switches its layers on one by one: `examples/code_only`.

## Render, sound, finish

| problem | use |
|---|---|
| render in parallel chunks; stills and contact sheets | `filmkit/canvas/render.sh DIR out.mp4 [jobs] [scale]` (worker pool); `bun filmkit/canvas/render.js --still/--sheet` |
| a still or sheet with the camera held still (breathing evidence); one shot alone | `render.js ... --lock`; `--shot ID` |
| cue-locked sound effects, wind and river beds | `python3 -m filmkit.cut.audio timeline.json events.json out.wav` |
| film look (bloom, grain, vignette, grade) and audio mux | `filmkit/cut/finish.sh in.mp4 track.wav out.mp4` (`""` for no track); before and after side by side: `python3 -m filmkit.review.strip demo.mp4 final.mp4 compare.jpg` |

## Review

| problem | use |
|---|---|
| compare with a reference; timestamped strips; did the camera move | `filmkit.review.strip`, `filmkit/review/strip.sh`, `filmkit/review/camcheck.py` |
| three independent reviewers and a stop rule | [filmkit/review/README.md](filmkit/review/README.md) (`review_tmpl.txt`, `reviewers.sh`) |
| one-frame pops (pose swaps) inside a shot; is every cut a cut | `python3 -m filmkit.review.pops VIDEO --timeline T [--box x,y,w,h --only ids]`; takes on threes: `--k 1.7 --floor 3 --near 0.2` |
| palette drift between shots; a character crop sheet | `python3 -m filmkit.review.continuity VIDEO --timeline T [--allow ids] [--crops c.json --sheet o.jpg] [--de 15]` |
| does each sound land on its cue | `python3 -m filmkit.review.cues EFFECTS.wav --timeline T [--swell ids] [--require-all]` |
| is this cut better than the last ones, judged blind | `python3 -m filmkit.review.blind SPEC --out DIR --reviewers a,b,c` (shuffled labels per judge, `KEY.json` kept apart); run the pop scan with an older cut as a control |
| did a port or a kit change move any pixel | `python3 -m filmkit.review.same A B --times 1,2 [--map new:old] [--tol 2]` |
| a reviewer leaves timestamped edit notes on the playing film | open `filmkit/review/notes.html` (or `?film=path.mp4`), pause, note, export JSON/text; [docs/EDIT_NOTES.md](docs/EDIT_NOTES.md) |

A look for any subject (palette, texture, light; code recipe or model clause): [docs/LOOKS.md](docs/LOOKS.md). What changed and when: [CHANGELOG.md](CHANGELOG.md). What each film taught the kit: [docs/LESSONS.md](docs/LESSONS.md).
