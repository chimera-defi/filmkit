# film-kit

**Turn a ten-line brief into a short, hand-painted-looking animated film.** Image models paint the keyframes, code moves
the camera and the characters, a video model is used only where a shot needs real motion, and the kit renders, adds
sound and reviews the result. One agent, a few turns, under a dollar of generation.

![The Lantern Keeper: a 24 s film made from a 9-line brief by a fresh agent with this kit, $0.28 in generation](docs/lantern.jpg)

*The Lantern Keeper*: 24 s, made from a 9-line brief by a fresh agent that had only this repo. 25 turns, 11 minutes,
$0.28 of image and video generation, one render.

**Contents:** [Make your first film](#make-your-first-film) · [How it works](#how-it-works) · [How good is it](#how-good-is-it) ·
[What else is in the box](#what-else-is-in-the-box) · [Docs map](#docs-map)

## Make your first film

You need Python 3.10+ (with Pillow, numpy, requests), ffmpeg, Node 18+ with Playwright, and a Chrome or Chromium.
No install step: the `bin/filmkit` script runs from any folder.

```bash
git clone https://github.com/chimera-defi/film-kit.git
FK=$PWD/film-kit/bin/filmkit
$FK doctor                                               # says what is missing; never prints a key
```

Then pick a path:

| path | cost | time | you get |
|---|---|---|---|
| **A. Free, no key** | $0 | a few minutes | a 22 s film from the example brief, drawn with placeholder art |
| **B. Real film** | about $0.20 for the example brief | 10-20 min | the same brief with painted keyframes, sound and a review |

**A. Free, no key** (run from the folder you cloned into)
1. `$FK new fox --brief film-kit/examples/brief.md`
2. `$FK make fox --only sheet`, then open `fox/review/sheet.jpg` (a contact sheet of every shot)
3. `FILMKIT_HOME=$PWD/film-kit bash fox/render.sh` renders 660 frames with placeholder art. The film is `fox/out/film.mp4`.

**B. Real film:** set an APIMart key in `GEN_API_KEY` (or save it in `~/secrets/apimart_api_key`,
mode 600), then follow [QUICKSTART.md](QUICKSTART.md). Two commands do it all (`$FK new`, `$FK make`); the
quickstart adds the two look-before-you-pay checkpoints.

Spending is safe by default:
- every paid call is capped by `caps` in `plan.json`;
- every call is logged to the film's `cost.log`;
- an output that already exists is never paid for twice.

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

The rules behind the stages, learned over six hand-built cuts of one film (cuts 9 to 14):
1. **Keyframes first, and cheap.** Look at every keyframe before paying for video.
2. **Code owns what is rigid.** Trains, rails, walls and props are drawn in code; a video model only gets what deforms
   (faces, hands, cloth, animals).
3. **Review strips, not the playing video.** Timestamped contact sheets, checked against a reference at every cut.
4. **Judge blind.** New cuts are ranked against a hidden copy of the old one, so a judge who cannot tell them apart is caught.

Why each rule exists, with numbers: [docs/LESSONS.md](docs/LESSONS.md).

## How good is it

Honest status: a fresh agent's film beats our earlier cold-start film on every judge, and still trails the hand-built film.

Every gate below is blind and against **cut 12**, a 44 s film we built by hand on the same engine. Scores are out of 10.

| | v0.2 (Lantern Keeper) | v0.3 (walk cycles, acting clips) | cut 12 |
|---|---|---|---|
| depth | 5-7 | 6-7 | 8-9 |
| motion | 3-5 | 5-6 (ties cut 12 for two judges in run 3) | 4-7 |
| continuity, polish | 4-6 | 6-9; above cut 12 for every judge in the final run | 5-6 |
| result | beat the earlier fox film, 3 of 3 judges | **failed** the cut 12 gate | |

What still loses is depth: cut 12 has hand-placed layers that overlap the characters (leaves crossing a face, a hand in
front of a prop). The kit's plates are one painting with one subject and a soft foreground strip. Runs, judges and the
pass rules: [docs/coldstart](docs/coldstart/README.md).

## What else is in the box

| you want | use | more |
|---|---|---|
| best-of-k keyframes and must_show checks | `FILMKIT_JUDGE='python3 -m filmkit.judges.cli_judge' FILMKIT_JUDGE_CLI=claude` (or `agy`) | [judge](docs/IMAGE_TOOLS.md#best-of-k-keyframes-the-judge) |
| one frame, no model: film grain, halation, chroma in under 2 s | `filmkit image finish IN OUT` | [IMAGE_TOOLS](docs/IMAGE_TOOLS.md) |
| a plate painted in code, as far, mid and foreground layers | `filmkit image paint-scene platform OUT --layers DIR` (16-25 s at 2048x1152) | [code painting](docs/IMAGE_TOOLS.md#code-painting) |
| brush strokes that follow the forms of any frame | `filmkit image repaint IN OUT` | [code painting](docs/IMAGE_TOOLS.md#code-painting) |
| a rigid 3D prop on a plate's perspective (optional, 1 GB) | `filmkit.model3d` over sand3d | [SAND3D_ASSESSMENT](docs/SAND3D_ASSESSMENT.md) |
| a map-and-collage explainer timed to narration | `filmkit new NAME --style vox-map --script script.txt` | [vox-map notes](docs/styles/vox-map/NOTES.md) |
| a shot written by hand | the canvas compositor (`FK.*`) | [CANVAS](docs/CANVAS.md) |
| the cost of a run before you pay, and a one-shot pilot | `filmkit make NAME --dry`, `--shot ID` | [ANIME_PLUGIN_ASSESSMENT](docs/ANIME_PLUGIN_ASSESSMENT.md) |
| art that is kept when its prompt changes (`--redo` archives it to `art/rejected/`) | stale-art keys, on by default | [ANIME_PLUGIN_ASSESSMENT](docs/ANIME_PLUGIN_ASSESSMENT.md) |
| props that sit on their surface to the pixel (wheel on rail, foot on ground) | `filmkit.review.align` | [ANIME_PLUGIN_ASSESSMENT](docs/ANIME_PLUGIN_ASSESSMENT.md) |
| a mix at -16 LUFS with a measured review row | built into `make` | [ANIME_PLUGIN_ASSESSMENT](docs/ANIME_PLUGIN_ASSESSMENT.md) |

![finish before/after](docs/img/finish_before_after.jpg)

*`finish` on three generated plates: before (left) and after (right).*

The vox-map pack draws an engraved paper map, marker-ink routes, cut-out halftone pieces and typewriter titles. Map
outlines come from Natural Earth 1:110m and are approximate, so cite your facts in the film's folder.

## Docs map

| read | when |
|---|---|
| [QUICKSTART.md](QUICKSTART.md) | making a film from a brief, step by step |
| [INDEX.md](INDEX.md) | you have a problem and want the tool for it |
| [recipes/](recipes/README.md) | walk cycles, rigid vehicles, porting an old film, the full hand-built method |
| [docs/CINEMATIC_GRAMMAR.md](docs/CINEMATIC_GRAMMAR.md) | camera, depth, focus and colour rules for a shot |
| [docs/DESIGN.md](docs/DESIGN.md) | modules, pipeline, model routing and costs |
| [docs/LESSONS.md](docs/LESSONS.md) | what each film and each outside source taught the kit |
| [docs/PRIOR_ART.md](docs/PRIOR_ART.md) | why not HyperFrames, Remotion, Motion Canvas or Manim; credits |
| [docs/TOOLS.md](docs/TOOLS.md) | 12 outside tools (three.js, Blender, Bullet, Tone.js, FFmpeg...): licence, fit, use or skip |
| [docs/DIRECTOR_BRIEF.md](docs/DIRECTOR_BRIEF.md) | the prompt for a lead agent: finish line, tier budget, kit-fault protocol, brief syntax |
| [docs/NEON_VS_SONNET.md](docs/NEON_VS_SONNET.md) | two build lanes compared on three kit tasks (n=1 each) |
| [CHANGELOG.md](CHANGELOG.md) | what changed and when |

Everything else in `docs/` is evidence behind those pages: cold-start runs, review rows, friction status, parity proofs.

## Working on the kit

1. Build in your own `git worktree`.
2. Run the tests: `python3 -m unittest discover -s tests` and `node --test tests/*.test.js` (offline; one renders a 3 s demo).
3. Land with `git merge --no-ff` and add a line to [CHANGELOG.md](CHANGELOG.md).

Open and closed friction from every cold start: [docs/FRICTION_STATUS.md](docs/FRICTION_STATUS.md).
Two agent skills ship in `skills/`: `code-animation` (the build method) and `cinematic-grammar` (camera, cuts, focus, depth, colour); link them into your agent's skills folder (for Claude Code, `~/.claude/skills/<name>`) so agents find the kit.

MIT licence ([LICENSE](LICENSE)).
