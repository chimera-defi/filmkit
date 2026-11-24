# film-kit

Turn a ten-line brief into a short hand-painted-looking animated film: image-model keyframes, code camera and parallax,
a video-model clip only where a shot needs real motion, then render, sound and an automatic review. One agent, a few turns.

![The Lantern Keeper: a 24 s film made from a 9-line brief by a fresh agent with this kit, $0.28 in generation](docs/lantern.jpg)

*The Lantern Keeper*, 24 s, made from a 9-line brief by a fresh agent that had only this repo: 25 turns, 11 minutes,
$0.28 in image and video generation, one render. All three blind judges scored it above our earlier cold-start film;
against the 44 s hand-built film it still trailed on motion.

Since v0.3, `make` animates characters itself: walk and run verbs become gait cycles, and `(act: ...)` becomes an acting
clip. In a blind gate against that hand-built film, a fresh agent's 26 s film now wins on continuity and polish and ties
on motion for two of four judges. It still loses on depth, so it does not yet pass. Numbers and method:
[docs/coldstart](docs/coldstart/README.md).

## Quickstart
```bash
git clone <this repo> film-kit && FK=$PWD/film-kit/bin/filmkit     # no install; or pip install -e film-kit
$FK new myfilm --brief film-kit/examples/brief.md                    # plan.json, timeline, one shot file per beat
$FK make myfilm                                                     # keys -> clips -> sheet -> render -> sound -> review -> REPORT.md
```
Needs Python 3 (Pillow, requests, numpy), ffmpeg, node with Playwright and a Chrome; `$FK doctor` says what is missing.
Generation uses an APIMart key from `GEN_API_KEY` or `~/secrets/apimart_api_key` (mode 600; never printed or logged).
Every paid call is capped by `caps` in plan.json, logged to the film's `cost.log`, and never repeated for an output that exists.
The step-by-step loop (look at `review/keys.jpg` and `review/sheet.jpg` before the one render) is in [QUICKSTART.md](QUICKSTART.md).

## What it does
| stage | what happens | you look at |
|---|---|---|
| `new --brief` | brief lines -> plan.json: one shot per beat, framing (`Wide:` / `Close:`), `(clip: ...)` flags, optional `(0:00-0:07)` beat times, `palette:` and `avoid:` lines (added to every image prompt), camera, light, sound bed | plan.json |
| `keys` | one character reference, then per shot an empty plate, a subject and props on magenta, keyed to alpha (retried when the model paints a scene) | review/keys.jpg |
| `clips` | a veo clip from the shot's plate, only for flagged shots, inside `caps.video` | |
| `sheet` | a free contact sheet of every shot from the canvas compositor | review/sheet.jpg |
| `render` | the full film through Playwright, frame-count checked, inside `caps.renders` | out/film.mp4 |
| `audio` | wind or river bed plus cues, film look, 720p copy and poster | out/final.mp4 |
| `review` | frame count, duration, black frames, pops, palette continuity, spend; a strip against a reference with `--ref` | review/strip.jpg |
| `report` | REPORT.md with spend, renders and every failed check | REPORT.md |

Shots are `FK.auto({...})` files that follow plan.json until you take one over by hand; the compositor API for hand shots
is in [docs/CANVAS.md](docs/CANVAS.md). Problem -> tool: [INDEX.md](INDEX.md). Design and model routing:
[docs/DESIGN.md](docs/DESIGN.md). Full hand-built method (cut 9, 44 s): [recipes/cut9-method.md](recipes/cut9-method.md). The kit was extracted from the
2026-11 Ghibli Claude film; that film's art, clips and briefs live in their own repo, ghibli-claude-engine.

## Without generation
```bash
python3 -m unittest discover tests && node --test                          # offline; renders a 3 s canvas demo
python3 examples/canvas_demo/make_assets.py                                # procedural art and a small clip
bash filmkit/canvas/render.sh examples/canvas_demo demo.mp4 3              # 3 parallel chunks
bash filmkit/cut/finish.sh demo.mp4 "" final.mp4                           # film look; pass a track.wav to mux sound
python3 -m filmkit.review.strip demo.mp4 final.mp4 compare.jpg             # before | after
```
Set `PW` to a Playwright install and `CHROME` to a browser binary only if `doctor` cannot find them.

## Images without a model
`python3 -m filmkit image` covers the single-image jobs: `gen`, `edit`, `key`, `finish`, `paint-scene` and `crop-review`.
- `finish` gives any frame the same film surface (halation, chroma, grain) in under 2 s, offline.
  ![finish before/after](docs/img/finish_before_after.jpg)
- `paint-scene` paints a plate in code (numpy and Pillow, about 18 s at 2048x1152) and can write it as far, mid and
  foreground layers for parallax; [examples/paint-platform](examples/paint-platform) uses one in a shot. Method:
  [docs/PAINT.md](docs/PAINT.md), after fofr.ai's "Painting 1990s anime scenes in Python".
- Optional rigid 3D props through `filmkit.model3d` (sand3d over Blender): [docs/SAND3D_ASSESSMENT.md](docs/SAND3D_ASSESSMENT.md).

Which route to use for which job, with cost and speed: [docs/IMAGE_TOOLS.md](docs/IMAGE_TOOLS.md).

## Style packs
`python3 -m filmkit new NAME --style vox-map --script script.txt` scaffolds a map-and-collage explainer: an engraved
paper map, marker ink routes, cut-out halftone pieces and typewriter titles, timed to the narration's words (or to a
syllable model when there is no voice yet). Edit `story.json`, then build, render and mux as the film's README says.
Notes on what the pack does and where it departs from its brief: [docs/styles/vox-map/NOTES.md](docs/styles/vox-map/NOTES.md).
Map outlines come from Natural Earth 1:110m and are approximate; cite your facts in the film's folder.

## Prior art
HyperFrames, Remotion, Motion Canvas, Manim, Lottie and the hosted video tools each cover part of this; none does
brief -> painted layers -> capped generation -> review for this look, so the kit keeps its own small pieces.
The comparison, with links: [docs/PRIOR_ART.md](docs/PRIOR_ART.md).

## Working on the kit
Build in your own `git worktree`, land with `git merge --no-ff`, add a line to [CHANGELOG.md](CHANGELOG.md).
Cold-start and earlier friction, each row with its fix or open status: [docs/FRICTION_STATUS.md](docs/FRICTION_STATUS.md).
The agent skill `skills/code-animation` points agents at this kit; link it into `~/.claude/skills` (the agent-skills repo's
`install.sh` does this); `cinematic-grammar` lives in agent-skills itself.

MIT licence ([LICENSE](LICENSE)).
