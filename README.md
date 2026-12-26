# film-kit

[![tests](https://github.com/chimera-defi/filmkit/actions/workflows/tests.yml/badge.svg)](https://github.com/chimera-defi/filmkit/actions/workflows/tests.yml) [![licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE) [![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](#pick-a-path) [![Node 18+](https://img.shields.io/badge/node-18%2B-green.svg)](#pick-a-path) [![generation from $0](https://img.shields.io/badge/generation-from%20%240-brightgreen.svg)](#make-films-any-way-you-like)

**Contents**
1. [Films and pages made with it](#films-and-pages-made-with-it)
2. [Pick a path](#pick-a-path)
3. [Make films any way you like](#make-films-any-way-you-like): code, shaders, image models, video models, ChatGPT, Google Flow, realistic footage
4. [Map explainers](#map-explainers-vox-map)
5. [How it works](#how-it-works)
6. [What else is in the box](#what-else-is-in-the-box)
7. [Agent skills](#agent-skills)
8. [Extend it](#extend-it)
9. [Docs map](#docs-map)
10. [Credits](#credits)
11. [Working on the kit](#working-on-the-kit)

**Make short films with an agent: a hand-painted story film from a ten-line brief, a map-and-collage explainer from a
script, or realistic footage from video models, all cut, mixed and checked in code.**

- Image models paint the keyframes. Code moves the camera and the characters.
- A video model is used only where a shot needs real motion.
- The kit renders, adds sound and checks the result.
- One agent, a few turns, under a dollar of generation. Map films cost $0.
- Every route is a plug-in: code, shaders, image and video APIs, ChatGPT and Google Flow in your browser.

```bash
git clone https://github.com/chimera-defi/filmkit.git film-kit
uv sync --frozen --project film-kit  # installs Pillow, numpy, scipy, requests into film-kit/.venv
export PATH="$PWD/film-kit/.venv/bin:$PATH"  # python3 finds the kit's dependencies
film-kit/bin/filmkit doctor      # says what is missing; never prints a key
```

`doctor` exits with status 1 if any check reports `MISS`. A missing API key
alone is fine for the free story film. If `inter` is missing, install it
(`sudo apt install fonts-inter` on Debian/Ubuntu); films that ask for Inter fail loudly at render without it. If Playwright is missing, install it
(`bun add playwright`, or `npm install playwright` with Node) and point `PW`
at its installed package directory (`node_modules/playwright`) before rendering.

![The Lantern Keeper: a 24 s film made from a 9-line brief by a fresh agent with this kit, $0.28 in generation](docs/lantern.jpg)

*The Lantern Keeper*: 24 s, from a 9-line brief, by a fresh agent that had only this repo. 25 turns, 11 minutes,
$0.28 of image and video generation, one render.

[![The Lantern Thief v101: a 57.7 s story told in a dozen kinds of picture, from a circle-locked match cut to a live-action lake](docs/lantern_thief_v101_poster.jpg)](examples/showcase/v101/lantern_thief_v101.mp4)

*The Lantern Thief* ([watch the 57.7 s film](examples/showcase/v101/lantern_thief_v101.mp4), 4:5): one story, told in a dozen kinds of
picture. It opens on a match cut that keeps one circle locked while the object changes, then runs through shader, anime, 3D,
[dot-lattice](docs/IMAGE.md), real Deep Dream ([frames to judge](examples/showcase/v98/deepdream_frames.jpg)) and live-action
takes to a calm lake, and ends on a shadow-play credit wall. It uses [shader-skills](docs/SHADER_SKILLS.md), the
[vox-style map](docs/styles/vox-map/EXTRAS.md) and the [match-cut skill](skills/match-cut/SKILL.md). How it was made:
[examples/showcase/v101](examples/showcase/v101/README.md); earlier cuts in [v98](examples/showcase/v98/README.md) and
[v97](examples/showcase/v97/README.md). Questions or fixes for the demo go to the repo owner,
[chimera-defi](https://github.com/chimera-defi/filmkit/issues).

More: [*Shrek Mug, Shrek Mug, Shrek Mug*](examples/shrek_mug/README.md), one possessed mug through 29 renderers (56 s, 16:9; [watch](examples/shrek_mug/shrek_mug_v5.mp4)).

![A map explainer made by a fresh agent from the repo alone: two island kingdoms, a trade route, captions, code-made music, $0](docs/img/vox_cold.jpg)

*A map explainer*: 15 s, made by a fresh agent from the repo alone, with no paid calls.

**Agents:** load [`BOOT.md`](BOOT.md) (Iris, the kit's director persona) before making a film.

## Films and pages made with it

| page | what it is |
|---|---|
| [Ghibli Claude](https://chimericlabs.xyz/research/ghibli-claude/) | a Ghibli-style short film rebuilt in code, with a giant white wolf, and how it was built |
| [Claude v Neon](https://chimericlabs.xyz/research/claude-v-neon-film/) | a three-part map explainer film, all on one page, in English and Spanish |
| [Image model bench](https://chimericlabs.xyz/research/image-model-bench/) | 25 image models on one gateway, 17 scored on faces, plates and cut-out props: which ones the kit uses |
| [Video model bench](https://chimericlabs.xyz/research/video-model-bench/) | 15 image-to-video models, and where code motion is enough |

## Pick a path

You need:
- Python 3.10+ with Pillow, numpy, scipy and requests
- ffmpeg and ffprobe
- Node 18+ with Playwright, and Chrome or Chromium

No editable install is needed once the Python deps are present: `bin/filmkit` runs from any folder (the bare `filmkit` command below needs the editable install above, or use `$FK`). After the clone, set `FK=$PWD/film-kit/bin/filmkit`.
For module commands below, also set `KIT=$PWD/film-kit` and `export PYTHONPATH="$KIT${PYTHONPATH:+:$PYTHONPATH}"` before changing folders.

| path | cost | time | you get |
|---|---|---|---|
| **A. Free story film** (no key) | $0 | a few minutes | a 22 s film from the example brief, drawn with placeholder art |
| **B. Real story film** | about $0.20 for the example brief | 10-20 min | the same brief with painted keyframes, sound and a review |
| **C. Map explainer** | $0 | under a minute to run for a 14 s film; a fresh agent's first film took 10 min | a map-and-collage film from a script, with captions and music ([below](#map-explainers-vox-map)) |

**A. Free story film, no key** (run from the folder you cloned into)
1. `$FK new fox --brief film-kit/examples/brief.md`
2. `$FK make fox --only sheet`, then open `fox/review/sheet.jpg` (a contact sheet of every shot).
3. `FILMKIT_HOME=$PWD/film-kit bash fox/render.sh` renders 660 frames. The film is `fox/out/film.mp4`.

With your own brief, this free route draws placeholder plates only, not the story's characters or action.
For a free story film, write `shots/*.js` with the canvas compositor: see [examples/code_only](examples/code_only) and [docs/CANVAS.md](docs/CANVAS.md). A worked free story film: [examples/firefly](examples/firefly).
After rendering, run `$FK make fox --only audio`, then `--only review` and `--only report` (each with `$FK make fox`).

**B. Real story film:** set an APIMart key in `GEN_API_KEY` (or save it in `~/secrets/apimart_api_key`, mode 600),
then follow [QUICKSTART.md](QUICKSTART.md). Two commands do it all (`$FK new`, `$FK make`). The quickstart adds the two
look-before-you-pay checkpoints.

Spending is safe by default:
- every paid call is capped by `caps` in `plan.json`;
- every call is logged to the film's `cost.log`;
- an output that already exists is never paid for twice.

## Make films any way you like

Mix routes inside one film: a shot can be pure code, a shader, a painted keyframe with a code camera, or a video clip.

| route | what you get | run | cost |
|---|---|---|---|
| **Code** | painted plates, characters, camera, water, particles, rigs | the canvas compositor (`FK.*`, [CANVAS](docs/CANVAS.md)); `filmkit image paint-scene NAME OUT`, `filmkit image repaint IN OUT` | $0 |
| **Shaders** | 210 real-time materials: marbling, ice, fur, terrain, liquids | `filmkit glsl fetch`, then `filmkit glsl add FILM print/11` ([GLSL_STUDIES](docs/GLSL_STUDIES.md)) | $0 |
| **Map explainer** | engraved map, ink routes, cut-out pieces, captions, music | `filmkit new NAME --style vox-map` ([below](#map-explainers-vox-map)) | $0 |
| **Image layers** | photo dot portraits, baked clay stills and turntables | `filmkit image dots PHOTO OUT.map.txt`, `filmkit image sculpt-stills CASE OUT` ([IMAGE](docs/IMAGE.md)) | $0 |
| **Image models (API)** | keyframes, plates, cut-outs; the router picks the cheapest model that passes a quality floor | `filmkit image gen PROMPT OUT [--route flare]` (APIMart) | $0.0085 an image (gpt-image-2) to about $0.10 (flare) |
| **Gemini images** | Nano Banana and Gemini image models, direct | `GEN_PROVIDER=gemini` ([IMAGE_TOOLS](docs/IMAGE_TOOLS.md#google-gemini-direct-api)) | about $0.04 an image |
| **ChatGPT Instant** | many keyframes or cut-out sheets in one batch, in your signed-in Chrome | `python3 -m filmkit.gen.chatgpt req.txt --out art/in` ([skill](skills/chatgpt-images/SKILL.md)) | $0 on a ChatGPT plan |
| **Video models (API)** | a clip only where a shot needs real motion; the router picks the cheapest that passes | `Gen().video(...)`, cheapest by `route.video_plan` ([DESIGN](docs/DESIGN.md#model-routing)) | $0.15 (6 s) to $0.60 (8 s) a clip |
| **Google Flow** | Veo clips from text, frames, or a character sheet that keeps the character | `python3 -m filmkit.gen.flow clips.txt --out art/flow --credit-cap 30` ([skill](skills/google-flow/SKILL.md)) | about $0.25 a clip in plan credits |
| **Realistic footage** | live-action looks and recurring characters, checked for drift, cut in code | [recipes/video-model-film.md](recipes/video-model-film.md) | as the video route |
| **3D props** | a rigid prop on a plate's perspective (optional, 1 GB) | `filmkit.model3d` over sand3d ([IMAGE_TOOLS](docs/IMAGE_TOOLS.md#3d-props)) | $0 |
| **Sound** | wind, river and cue effects; a music bed made in code; -16 LUFS | built into `make`; map films: `python3 -m filmkit.cut.music FILM --mux` | $0 |

The two signed-in routes (ChatGPT, Flow) are optional and drive your own Chrome: connect it and keep the rules in [docs/CHROME.md](docs/CHROME.md).

### Operator Chrome

Use the `operator-chrome` skill (via Claude in Chrome) **only** when a route requires a signed-in site such as ChatGPT Instant or Google Flow; for everything else, use the headless browser or code/API routes.

- **Stop at login pages.** Never type, read, or save passwords, 2FA codes, or tokens, and never click through CAPTCHAs or consent walls. Report the page and wait for the operator.
- **Never overwrite drafts.** Wait for the composer to settle and read its text before typing; if anything is already there, stop and report it instead of clearing or editing it.
- **Close tabs when done.** Reuse one tab group per session, close every tab you opened when the task finishes (on success, failure, or stop), and delete temporary chats or projects you created unless asked to keep them.

Full setup, worker flags, and cleanup checklist: [docs/CHROME.md](docs/CHROME.md).

![A GLSL study as a layer: a marbled book cover drawn by a shader in real time, $0](docs/img/glsl_study_sheet.jpg)

*A shader route: one of the 210 GLSL studies drawn on a book cover, in real time, for $0.*

## Map explainers (vox-map)

An engraved paper map, marker-ink routes, cut-out halftone pieces, typewriter titles and typed captions, timed to a
script. All drawn in code, so it costs nothing.

1. Write `script.txt`, one sentence per line (each line is a beat), then `$FK new strait --style vox-map --script script.txt`.
2. Edit `strait/story.json`: map, labels, camera, elements. Every field: [STORY.md](docs/styles/vox-map/STORY.md).
3. `python3 -m filmkit.styles.vox_map.build strait`, then open `strait/review/sheet.jpg`.
4. `FILMKIT_HOME=$PWD/film-kit bash strait/render.sh`.
5. `python3 -m filmkit.cut.music strait --mux` adds a code-made music bed under the effects:
   `strait/out/final.mp4`.

More:
- [EXTRAS.md](docs/styles/vox-map/EXTRAS.md): captions, credits, end card, your own pieces, and the same film in another language with the same timing.
- [NOTES.md](docs/styles/vox-map/NOTES.md): notes on the source brief.
- Map outlines come from Natural Earth 1:110m and are approximate, so cite your facts in the film's folder.

## How it works

`new --brief` turns brief lines into `plan.json`: one shot per beat, with framing, clip flags, beat times, palette, camera, light and sound bed. `make` then runs these stages in order; each one skips work whose output exists, so a re-run is free.

| stage | what happens | you look at |
|---|---|---|
| `plan` | tiers filled by rule, schema checks, lint and blocking warnings, clip lengths snapped to the model; writes `timeline.json`, `manifest.json` and a `shots/<id>.js` per shot | plan warnings, `tier_curve.tsv` |
| `keys` | one character reference, then per shot an empty plate and the subject and props on magenta, keyed to alpha (one retry when the model paints a scene instead) | `review/keys.jpg` |
| `clips` | a video clip from the shot's plate, only for flagged shots, inside `caps.video` | |
| `sheet` | a free contact sheet of every shot | `review/sheet.jpg` |
| `render` | the full film through Playwright, frame count checked, inside `caps.renders` | `out/film.mp4` |
| `audio` | wind or river bed plus cue effects, film look, a 720p copy and a poster | `out/final.mp4` |
| `review` | frame count, duration, black frames, pose pops, palette jumps, spend; a strip against a reference with `--ref` | `review/strip.jpg` |
| `report` | spend, renders and every failed check | `REPORT.md` |

Four rules, learned over six hand-built cuts of one film:
1. **Keyframes first, and cheap.** Look at every keyframe before paying for video.
2. **Code owns what is rigid.** Trains, rails, walls and props are drawn in code. A video model only gets what deforms
   (faces, hands, cloth, animals).
3. **Review strips, not the playing video.** Timestamped contact sheets, checked against a reference at every cut.
4. **Judge blind.** New cuts are ranked against a hidden copy of the old one, so a judge who cannot tell them apart is caught.

Why each rule exists, with numbers: [docs/LESSONS.md](docs/LESSONS.md). Blind gate scores for each kit version:
[docs/SCORES.md](docs/SCORES.md).

## What else is in the box

| you want | use | more |
|---|---|---|
| best-of-k keyframes and must_show checks | `FILMKIT_JUDGE='python3 -m filmkit.judges.cli_judge' FILMKIT_JUDGE_CLI=claude` (or `agy`) | [judge](docs/IMAGE_TOOLS.md#best-of-k-keyframes-the-judge) |
| one frame, no model: film grain, halation, chroma in under 2 s | `filmkit image finish IN OUT` | [IMAGE_TOOLS](docs/IMAGE_TOOLS.md) |
| a plate painted in code, as far, mid and foreground layers | `filmkit image paint-scene platform OUT --layers DIR` (16-25 s at 2048x1152) | [code painting](docs/IMAGE_TOOLS.md#code-painting) |
| brush strokes that follow the forms of any frame | `filmkit image repaint IN OUT` | [code painting](docs/IMAGE_TOOLS.md#code-painting) |
| real-time shader material (marbling, ice, fur, terrain), 210 studies | `filmkit glsl fetch` once, then `filmkit glsl list`, `filmkit glsl add FILM print/11` | [GLSL_STUDIES](docs/GLSL_STUDIES.md) |
| a procedural shader world (terrain, water, fog, atmosphere), 21 modules | `filmkit shader fetch`, `filmkit shader search TERM`, `filmkit shader bundle FILM NAME FUNCS...` | [SHADER_SKILLS](docs/SHADER_SKILLS.md) |
| a rigid 3D prop on a plate's perspective (optional, 1 GB) | `filmkit.model3d` over sand3d | [IMAGE_TOOLS](docs/IMAGE_TOOLS.md#3d-props) |
| a code-made music bed under a map film's effects | `python3 -m filmkit.cut.music FILM --mux` | [STORY.md](docs/styles/vox-map/STORY.md) |
| a check that a generated clip keeps its character | `python3 -m filmkit.review.drift SHEET CLIP OUT.jpg` | [video-model-film](recipes/video-model-film.md) |
| a shot written by hand | the canvas compositor (`FK.*`) | [CANVAS](docs/CANVAS.md) |
| the cost of a run before you pay, and a one-shot pilot | `filmkit make NAME --dry`, `filmkit make NAME --shot ID` | [PRIOR_ART](docs/PRIOR_ART.md) |
| art that is kept when its prompt changes (`--redo` archives it to `art/rejected/`) | stale-art keys, on by default | [PRIOR_ART](docs/PRIOR_ART.md) |
| props that sit on their surface to the pixel (wheel on rail, foot on ground) | `python3 -m filmkit.review.align SRC CONTACTS.json` | [enter-occluder](recipes/enter-occluder.md) |
| a mix at -16 LUFS with a measured review row | built into `make` | [PRIOR_ART](docs/PRIOR_ART.md) |

![finish before/after](docs/img/finish_before_after.jpg)

*`finish` on three generated plates: before (left) and after (right).*

## Agent skills

Eight skills ship in [`skills/`](skills/README.md). Link one into your agent's skills folder
(Claude Code: `ln -s $PWD/film-kit/skills/<name> ~/.claude/skills/<name>`).

| skill | use it for |
|---|---|
| [code-animation](skills/code-animation/SKILL.md) | the build method: keyframes, clips only where needed, the compositor, review |
| [cinematic-grammar](skills/cinematic-grammar/SKILL.md) | camera, cuts, focus, depth and colour |
| [chatgpt-images](skills/chatgpt-images/SKILL.md) | $0 keyframes and cut-out sheets from ChatGPT Instant |
| [google-flow](skills/google-flow/SKILL.md) | Veo clips from Flow plan credits, with a credit cap |
| [map-explainer](skills/map-explainer/SKILL.md) | a map-and-collage explainer from a script, in any language |
| [film-reach](skills/film-reach/SKILL.md) | frame 0, shape, captions and the post, for films going to X (v2, graded by source) |
| [match-cut](skills/match-cut/SKILL.md) | a match-cut video from open-licence stills, credits included |
| [dolly](skills/dolly/SKILL.md) | a flat UI screenshot filmed as a product-reveal shot with a simulated macro lens (outside tool) |

## Extend it

Each route has one seam, so adding yours changes nothing else. Details: [docs/EXTEND.md](docs/EXTEND.md).
- **An image or video API:** subclass `Provider` (about 30 lines), then `GEN_PROVIDER=your_module:YourClass`.
- **A model the router can pick:** one row in `filmkit/gen/models.json`.
- **A look:** one entry in `filmkit/styles/looks.json`, then `look: <name>` in a brief.
- **A style pack:** a folder in `filmkit/styles/`, like `vox_map`.
- **A judge for best-of-k:** any command that reads JSON and prints JSON (`FILMKIT_JUDGE`).
- **A shader:** any study from glsl-studies (`filmkit glsl add`).

## Docs map

| read | when |
|---|---|
| [QUICKSTART.md](QUICKSTART.md) | making a film from a brief, step by step |
| [INDEX.md](INDEX.md) | you have a problem and want the tool for it |
| [recipes/](recipes/README.md) | walk cycles, rigid vehicles, ChatGPT and Flow batches, realistic footage, porting an old film, the full hand-built method |
| [docs/CINEMATIC_GRAMMAR.md](docs/CINEMATIC_GRAMMAR.md) | camera, depth, focus and colour rules for a shot |
| [docs/DESIGN.md](docs/DESIGN.md) | modules, pipeline, model routing and costs |
| [docs/CHROME.md](docs/CHROME.md) | your signed-in Chrome as a route: connect, rules, cleanup |
| [docs/LESSONS.md](docs/LESSONS.md) | what each film and each outside source taught the kit |
| [docs/LOOKS.md](docs/LOOKS.md) | the look library: 29 mug looks, print looks, sticker finishes and film styles, each reusable on any subject (`filmkit/looks_fx.py`) |
| [docs/SCORES.md](docs/SCORES.md) | blind gate scores, kit versions against a hand-built reference |
| [docs/PRIOR_ART.md](docs/PRIOR_ART.md) | why not HyperFrames, Remotion, Motion Canvas or Manim; credits |
| [docs/TOOLS.md](docs/TOOLS.md) | 14 outside tools (three.js, Blender, Bullet, Tone.js, FFmpeg, dolly, Inception-City...): licence, fit, use or skip |
| [docs/DIRECTOR_BRIEF.md](docs/DIRECTOR_BRIEF.md) | the prompt for a lead agent: finish line, tier budget, kit-fault protocol, brief syntax |
| [skills/](skills/README.md) | eight agent skills ([above](#agent-skills)) |
| [docs/EXTEND.md](docs/EXTEND.md) | add a provider, model, look, style pack, judge or skill |
| [CHANGELOG.md](CHANGELOG.md) | what changed and when |

## Credits

**End card.** Add `"endcard"` to a film's `timeline.json`; `filmkit new NAME` with no brief writes one by default: the last seconds show the film's title, then Chimeric Labs, `chimericlabs.xyz` in large type and `github.com/chimera-defi/filmkit` (add one line per credited model in `lines`) ([`filmkit/helpers/endcard.js`](filmkit/helpers/endcard.js); `"endcard": false` opts out). No disclaimer line.

Ideas and code we build on. Licences are from each project's repository; full notes in
[docs/PRIOR_ART.md](docs/PRIOR_ART.md) and [docs/TOOLS.md](docs/TOOLS.md).

**Pulled in at run time (not bundled)**
- [0xSero/ascii-art](https://github.com/0xSero/ascii-art) (MIT): pinned photo-to-dot sampler; lattice data is fetch-only, and the canvas helper is an independent draw.
- [gokayfem/image-to-sculpt](https://github.com/gokayfem/image-to-sculpt) (MIT): pinned numpy/scipy clay rasterizer for baked meshes; no generation or Blender required.
- [gokayfem/glsl-studies](https://github.com/gokayfem/glsl-studies) (MIT): the shader studies, fetched at a pinned commit; each copied study keeps its notice.
- [shader-skills](https://github.com/gokayfem/shader-skills) (MIT): shader functions fetched at a pinned commit; each film bundle keeps its licence and credits pointer.
- [sand3d](https://github.com/Sandflow-ai/sand3d) (Apache-2.0): optional 3D props.
- [Playwright](https://github.com/microsoft/playwright) (Apache-2.0) and Chrome or Chromium: frame capture.
- [FFmpeg](https://ffmpeg.org/) (LGPL-2.1+): encode, cut, grade and mix.
- [Pillow](https://python-pillow.org/), [NumPy](https://numpy.org/), [Requests](https://requests.readthedocs.io/): image work and API calls.

**Shipped in the repo**
- [Inception-City](https://github.com/msavastano/Inception-City) (MIT): the fold algebra for the opt-in `inception` helper; demo `examples/inception_city`.
- [Natural Earth](https://www.naturalearthdata.com/) 1:110m land (public domain): map outlines.
- Fonts: [Anton](https://github.com/googlefonts/AntonFont) and [Libre Caslon](https://github.com/thundernixon/Libre-Caslon) (SIL OFL 1.1), Permanent Marker and Special Elite (Apache-2.0); licence files sit beside them in `filmkit/styles/vox_map/fonts/`.

**Generation services (your own account)**
- [APIMart](https://apimart.ai/): image and video models through one API (default provider).
- [Google Gemini API](https://ai.google.dev/): Gemini and Nano Banana images.
- [ChatGPT](https://chatgpt.com/) Instant images and [Google Flow](https://labs.google/fx/tools/flow) (Veo) clips, driven in your signed-in browser by Claude in Chrome.

**Ideas only (no code or text copied)**
- fofr.ai, "Painting 1990s anime scenes in Python": flat planes, one camera, one sun.
- Hertzmann, "Painterly Rendering with Curved Brush Strokes of Multiple Sizes" (SIGGRAPH 1998): the repaint strokes.
- [The Last Page](https://github.com/ChetasLua/the-last-page) (ChetasLua): form-following strokes, read for ideas only.
- [claude-make-an-anime](https://github.com/makevoid/claude-make-an-anime) (makevoid, MIT): stale-art keys, pre-spend table, loudness, plan lint.
- [ViMax](https://github.com/HKUDS/ViMax) (HKUDS, MIT): best-of-k with a vision judge. PhyDetEx: yes/no defect checklists.
- [ai-filmmaking-pipeline](https://github.com/JBORRAi/ai-filmmaking-pipeline) (JBORRAi): blocking first, one-camera rule.
- [agentiquette.dev](https://www.agentiquette.dev/): beats as feelings, a dead-zone follow rig, restraint.
- A public Vox-style map explainer prompt (author unnamed): the brief behind the map pack.

## Working on the kit

**Fast loop (12-06).** Python runs through `uv` (scripts carry their own deps: `uv run --script examples/tools_v2/make.py`), the render driver runs under `bun` (`render.sh` picks bun, else node; `FK_JS=node` forces node), and a full render is one browser with `JOBS` workers pulling 30-frame chunks, each encoded at final settings. Where it stays Node: `node --test tests/*.test.js` (`bun test` is a different runner and fails one test) and Playwright itself, which Bun only drives. Measured on 12 threads: tools_v2 `build.sh both` 988.6 s to 309.2 s; a still takes 1.6 s, an 8-frame sheet 2.5 s. Rust: no port; the cost is canvas raster inside Chrome, audio is 1.6 s.

1. Build in your own `git worktree`.
2. Run the tests: `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q -n auto --dist=loadscope tests/` and `node --test tests/*.test.js` (offline; one renders a 3 s demo; Node stays here because `bun test` is a different runner and fails one test). `--no-project` matches CI by keeping the filmkit package out of the test env; without it `test_scaffold` fails because the scaffolded scripts find the installed kit, and pip/setuptools are what `test_package`'s wheel check builds with.
   CI runs both on every PR ([tests.yml](.github/workflows/tests.yml)).
3. Land with a visible merge (`git merge --no-ff`, or a PR merged with `--merge`) and add a line to [CHANGELOG.md](CHANGELOG.md).

MIT licence ([LICENSE](LICENSE)).
