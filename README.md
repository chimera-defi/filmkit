# film-kit

[Films and pages](#films-and-pages-made-with-it) · [Pick a path](#pick-a-path) · [Map explainers](#map-explainers-vox-map) · [How it works](#how-it-works) · [What else](#what-else-is-in-the-box) · [Docs](#docs-map) · [Working on the kit](#working-on-the-kit)

**Make short animated films in code: a hand-painted story film from a ten-line brief, or a map-and-collage explainer from a
script.**

- Image models paint the keyframes. Code moves the camera and the characters.
- A video model is used only where a shot needs real motion.
- The kit renders, adds sound and checks the result.
- One agent, a few turns, under a dollar of generation. Map films cost $0.

```bash
git clone https://github.com/chimera-defi/film-kit.git && film-kit/bin/filmkit doctor   # says what is missing; never prints a key
```

![The Lantern Keeper: a 24 s film made from a 9-line brief by a fresh agent with this kit, $0.28 in generation](docs/lantern.jpg)

*The Lantern Keeper*: 24 s, from a 9-line brief, by a fresh agent that had only this repo. 25 turns, 11 minutes,
$0.28 of image and video generation, one render.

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
- Python 3.10+ with Pillow, numpy and requests
- ffmpeg
- Node 18+ with Playwright, and Chrome or Chromium

No install step: `bin/filmkit` runs from any folder. After the clone, set `FK=$PWD/film-kit/bin/filmkit`.

| path | cost | time | you get |
|---|---|---|---|
| **A. Free story film** (no key) | $0 | a few minutes | a 22 s film from the example brief, drawn with placeholder art |
| **B. Real story film** | about $0.20 for the example brief | 10-20 min | the same brief with painted keyframes, sound and a review |
| **C. Map explainer** | $0 | under a minute to run for a 14 s film; a fresh agent's first film took 10 min | a map-and-collage film from a script, with captions and music ([below](#map-explainers-vox-map)) |

**A. Free story film, no key** (run from the folder you cloned into)
1. `$FK new fox --brief film-kit/examples/brief.md`
2. `$FK make fox --only sheet`, then open `fox/review/sheet.jpg` (a contact sheet of every shot).
3. `FILMKIT_HOME=$PWD/film-kit bash fox/render.sh` renders 660 frames. The film is `fox/out/film.mp4`.

**B. Real story film:** set an APIMart key in `GEN_API_KEY` (or save it in `~/secrets/apimart_api_key`, mode 600),
then follow [QUICKSTART.md](QUICKSTART.md). Two commands do it all (`$FK new`, `$FK make`). The quickstart adds the two
look-before-you-pay checkpoints.

Spending is safe by default:
- every paid call is capped by `caps` in `plan.json`;
- every call is logged to the film's `cost.log`;
- an output that already exists is never paid for twice.

## Map explainers (vox-map)

An engraved paper map, marker-ink routes, cut-out halftone pieces, typewriter titles and typed captions, timed to a
script. All drawn in code, so it costs nothing.

1. `$FK new strait --style vox-map --script script.txt` (one sentence per line; each line is a beat).
2. Edit `strait/story.json`: map, labels, camera, elements. Every field: [STORY.md](docs/styles/vox-map/STORY.md).
3. `PYTHONPATH=$PWD/film-kit python3 -m filmkit.styles.vox_map.build strait`, then open `strait/review/sheet.jpg`.
4. `FILMKIT_HOME=$PWD/film-kit bash strait/render.sh`.
5. `PYTHONPATH=$PWD/film-kit python3 -m filmkit.cut.music strait --mux` adds a code-made music bed under the effects:
   `strait/out/final.mp4`.

More:
- [EXTRAS.md](docs/styles/vox-map/EXTRAS.md): captions, credits, end card, your own pieces, and the same film in another language with the same timing.
- [NOTES.md](docs/styles/vox-map/NOTES.md): notes on the source brief.
- Map outlines come from Natural Earth 1:110m and are approximate, so cite your facts in the film's folder.

## How it works

`make` runs these stages in order. Each one skips work whose output exists, so a re-run is free.

| stage | what happens | you look at |
|---|---|---|
| `new --brief` | brief lines become `plan.json`: one shot per beat, with framing, clip flags, beat times, palette, camera, light and sound bed | `plan.json` |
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
| real-time shader material (marbling, ice, fur, terrain), 210 studies | `filmkit glsl fetch` once, then `glsl list`, `glsl add FILM print/11` | [GLSL_STUDIES](docs/GLSL_STUDIES.md) |
| a rigid 3D prop on a plate's perspective (optional, 1 GB) | `filmkit.model3d` over sand3d | [IMAGE_TOOLS](docs/IMAGE_TOOLS.md#3d-props) |
| a code-made music bed under a map film's effects | `python3 -m filmkit.cut.music FILM --mux` | [STORY.md](docs/styles/vox-map/STORY.md) |
| a shot written by hand | the canvas compositor (`FK.*`) | [CANVAS](docs/CANVAS.md) |
| the cost of a run before you pay, and a one-shot pilot | `filmkit make NAME --dry`, `--shot ID` | [PRIOR_ART](docs/PRIOR_ART.md) |
| art that is kept when its prompt changes (`--redo` archives it to `art/rejected/`) | stale-art keys, on by default | [PRIOR_ART](docs/PRIOR_ART.md) |
| props that sit on their surface to the pixel (wheel on rail, foot on ground) | `filmkit.review.align` | [PRIOR_ART](docs/PRIOR_ART.md) |
| a mix at -16 LUFS with a measured review row | built into `make` | [PRIOR_ART](docs/PRIOR_ART.md) |

![finish before/after](docs/img/finish_before_after.jpg)

*`finish` on three generated plates: before (left) and after (right).*

## Docs map

| read | when |
|---|---|
| [QUICKSTART.md](QUICKSTART.md) | making a film from a brief, step by step |
| [INDEX.md](INDEX.md) | you have a problem and want the tool for it |
| [recipes/](recipes/README.md) | walk cycles, rigid vehicles, porting an old film, the full hand-built method |
| [docs/CINEMATIC_GRAMMAR.md](docs/CINEMATIC_GRAMMAR.md) | camera, depth, focus and colour rules for a shot |
| [docs/DESIGN.md](docs/DESIGN.md) | modules, pipeline, model routing and costs |
| [docs/LESSONS.md](docs/LESSONS.md) | what each film and each outside source taught the kit |
| [docs/SCORES.md](docs/SCORES.md) | blind gate scores, kit versions against a hand-built reference |
| [docs/PRIOR_ART.md](docs/PRIOR_ART.md) | why not HyperFrames, Remotion, Motion Canvas or Manim; credits |
| [docs/TOOLS.md](docs/TOOLS.md) | 12 outside tools (three.js, Blender, Bullet, Tone.js, FFmpeg...): licence, fit, use or skip |
| [docs/DIRECTOR_BRIEF.md](docs/DIRECTOR_BRIEF.md) | the prompt for a lead agent: finish line, tier budget, kit-fault protocol, brief syntax |
| [skills/](skills/) | two agent skills: `code-animation` (the build method) and `cinematic-grammar` (camera, cuts, focus, depth, colour). Link them into your agent's skills folder (for Claude Code, `~/.claude/skills/<name>`) |
| [CHANGELOG.md](CHANGELOG.md) | what changed and when |

## Working on the kit

1. Build in your own `git worktree`.
2. Run the tests: `python3 -m unittest discover -s tests` and `node --test tests/*.test.js` (offline; one renders a 3 s demo).
3. Land with a visible merge (`git merge --no-ff`, or a PR merged with `--merge`) and add a line to [CHANGELOG.md](CHANGELOG.md).

MIT licence ([LICENSE](LICENSE)).
