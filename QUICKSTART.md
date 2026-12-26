# Quickstart: brief to finished film

**Two commands make a film: `filmkit new` and `filmkit make`.** This page adds the two places to look before you pay,
and what to do when a shot is wrong. For a tool by problem, see [INDEX.md](INDEX.md).

**Contents:** [Set up](#1-set-up) · [Write a brief](#2-write-a-brief) · [Make it](#3-make-it) · [Fix a shot](#4-fix-a-shot) ·
[Review and publish](#5-review-and-publish) · [By hand](#6-by-hand-without-make)

## 1. Set up

```bash
git clone https://github.com/chimera-defi/filmkit.git film-kit   # once; skip if you already have a checkout
uv sync --frozen --project film-kit  # once: installs Pillow, numpy, scipy, requests into film-kit/.venv
export PATH="$PWD/film-kit/.venv/bin:$PATH"  # python3 finds the kit's dependencies
FK=$PWD/film-kit/bin/filmkit # runs from any folder
KIT=$PWD/film-kit            # use an absolute path for both KIT and FK
export PYTHONPATH="$KIT${PYTHONPATH:+:$PYTHONPATH}"  # for module commands below
$FK doctor                   # Python modules, node, ffmpeg, Playwright, Chrome, key present or missing
```

- **Key:** `GEN_API_KEY`, else `~/secrets/apimart_api_key` (mode 600). It is never printed or logged.
- **Playwright or Chrome not found:** set `PW` to a Playwright install and `CHROME` to a browser binary.
  On a machine without Playwright, run `bun add playwright`.
- **Inter font missing (`doctor` reports `inter` `MISS`):** install it (`sudo apt install fonts-inter` on Debian/Ubuntu). Films that ask for Inter fail loudly at render without it.

## 2. Write a brief

A brief is `key: value` lines, then one `-` line per beat (shot). Example: [examples/brief.md](examples/brief.md). Save your own as `brief.md` in the folder where you run `$FK new` (any path works with `--brief`).

```text
title: The fox at the river
seconds: 22 s
style: hand-painted watercolour anime background art, soft morning light, no text
character: a small red fox, side view, white chest, bushy tail
sound: river
palette: cool teal mist, one warm orange accent per shot
avoid: 3D render, photo, text
- Wide: (0:00-0:07) A fox wakes in a meadow of tall grass as the mist lifts.
- It trots along the river bank, past drifting petals.
- Close: It stops at the water and looks at its reflection. (clip: ripples spread, ears twitch)
- The fox looks up at the hills where the sun is rising. (act: lifts its head, tail sways)
```

| you write | what it does |
|---|---|
| `title`, `seconds`, `style`, `character`, `size`, `fps`, `sound` | film settings |
| `look: papercut` (or `ink-wash`, `storybook-gouache`; default `watercolour-anime`) | sets generated art prompts, grade and effects; the free placeholder route ignores it; presets live in `filmkit/styles/looks.json` |
| `palette:` | a colour script, added to every image prompt |
| `avoid:` | a "must not look like" list, added to every image prompt |
| `Wide:`, `Medium:` or `Close:` at the start of a beat | framing and subject size |
| `(0:00-0:07)` right after the framing | the beat keeps this length; untimed beats share what is left of `seconds` |
| `character: id = a boy in a red cap` (repeat the line) | several characters, each with its own sprite sheet; a beat that names one casts it, `(who: boy, girl)` sets the cast, a beat naming none has no figure; `(scale: .5)` or `small`/`tiny` sizes the figure against the plate |
| `character: a boy in a red cap` | without `id =`, an id is made from the description |
| setting words in a beat | keyed subject and prop prompts must not name a setting; put it in the plate prompt instead. The word list is `SETTING` in [filmkit/lint.py](filmkit/lint.py) |
| `(clip: what moves)` at the end | one paid video clip for this shot |
| `(act: lifts the lantern, hair moves)` | a clip of the character herself (from a keyframe that shows her; no sprite in that shot) |
| a walk or run verb (`The girl walks left along the bridge`) | a gait: one pose sheet becomes a cycle |

How gaits play: a wide shot lets her cross a near-still frame. Medium and close shots walk her in place, waist-up,
while the camera pans. `left` right after the verb turns her round.

## 3. Make it

1. **Plan.** `$FK new myfilm --brief brief.md` writes `plan.json`, the timeline, the manifest and one shot file per beat.
   A brief can set spend ceilings with a header line such as `caps: total 4, video 3` (defaults $2 and $1.80).
   Edit `myfilm/plan.json` if you like (its `"_doc"` key lists the fields: shots, prompts, `refs`, `keys`, `clips`, camera, props, caps).
   Pin a video model across the film with `"clips": {"model": "veo3.1-fast"}` (or `kling-v3 (std)`, `seedance-2.5`), or set `"min_motion": 3.5` to keep low-motion models off action clips; pin per shot with `shot.clip.model`. Any external reference PNGs listed in `shot.refs` are hashed into stale keys and disclosed automatically under `External art`.
2. **Keys (paid, about 3 min).** `$FK make myfilm --until keys`, then open `myfilm/review/keys.jpg`.
   - Every keyframe should look right at full size before you pay for video.
   - A gait sheet must show 8 whole poses, one per cell.
3. **Sheet (free).** `$FK make myfilm --until sheet` (it skips the paid clips), then open `myfilm/review/sheet.jpg`.
   With your own brief, the free route draws placeholder plates only, not the story's characters or action. For a free story film, write `shots/*.js` with the canvas compositor; see [examples/code_only](examples/code_only) and [docs/CANVAS.md](docs/CANVAS.md). A worked free story film: [examples/firefly](examples/firefly).
4. **Everything else.** `$FK make myfilm` runs clips (paid, minutes), render (capped), sound, review and `REPORT.md`.
   Run it in the background so a tool timeout does not kill it:
   ```bash
   nohup $FK make myfilm > make.log 2>&1 &
   tail -f make.log
   ```
   A killed run resumes a paid clip from the task id saved in `art/*.inflight`.

`--only X` runs one stage, `--until X` runs through X, and `--from X` starts at X. After a hand-drawn render, run `$FK make myfilm --only audio`, then `--only review` and `--only report` (each with `$FK make myfilm`) for free.

Write the finish line before step 1: duration, look, and for example "three reviewers PASS on the same render".

## 4. Fix a shot

| problem | do this |
|---|---|
| a bad keyframe | delete its png in `art/`, run `$FK make myfilm --only keys` (finished art is kept) |
| a shot you want to write by hand | delete the first line of its shot file (the `made from plan.json` marker); `make` then leaves it alone |
| an extra sprite (a lantern, a bird) | add it to the shot's `props` in `plan.json` |
| shot files did not follow a plan edit | only files that still carry the marker follow the plan; `FK.auto({...})` is the helper that draws them |
| a generated take has a one-frame pose swap, or moves on threes | `python3 -m filmkit.cut.seam take.mp4 fixed.mp4 --between 59 60` (chain pairs for threes; `--hard x,y,w,h` on eyes), then check with `filmkit.review.pops` |
| art from an earlier film | `$FK import ../old/manifest.json myfilm ids...` (copies files, converts engine anchors) |
| a scene needs a stronger camera, depth or focus | [docs/CINEMATIC_GRAMMAR.md](docs/CINEMATIC_GRAMMAR.md) |

Film scripts find the kit through `$FILMKIT_HOME` or `import filmkit`; no path is baked in.

## 5. Review and publish

Every film ends on the standard end card: the credited models, `github.com/chimera-defi/filmkit`, Chimeric Labs and `chimericlabs.xyz` (`filmkit/helpers/endcard.js`; `filmkit new` writes the `"endcard"` block). A recut of a film the operator liked also passes the Recut Ratchet in `BOOT_DETAIL.md`.

1. **Strips.** `bash myfilm/review/strip.sh [out/film.mp4] [reference.mp4]` writes `review/strip.jpg` (4 fps, timestamps)
   and, with a reference, `review/compare.jpg`. Read them yourself first.
2. **Automatic checks** on the render:
   - `filmkit.review.pops`: pose pops;
   - `filmkit.review.continuity`: palette jumps at cuts;
   - `filmkit.review.cues` on the effects stem: sound on cue.
3. **Reviewers.** The three-reviewer loop and its stop rule: [filmkit/review/README.md](filmkit/review/README.md).
4. **Finish.** `bash $KIT/filmkit/cut/finish.sh myfilm/out/film.mp4 myfilm/out/track.wav myfilm/out/final.mp4` (grade, grain,
   audio mux), plus a 720p copy and a poster frame. `make` does this for you.

Posting anywhere public is your call.

## 6. By hand, without `make`

For a film you build shot by shot (the hand-built method: [recipes/method.md](recipes/method.md)).

1. **Timeline.** Shots and cues in `timeline.json`; validate gaps, overlaps, files and cues with
   `python3 -m filmkit.timeline myfilm/timeline.json`.
2. **Keyframes**, one per shot, with references for identity:
   ```python
   from filmkit.gen import Gen          # key from GEN_API_KEY or ~/secrets/apimart_api_key; never printed
   Gen(out='myfilm/art').image('lake', 'hand-painted lake at dawn, no text')   # route.pick -> gpt-image-2, about $0.01
   # same character in every shot: refs=['myfilm/art/char.png']
   ```
   Outputs are cached by name and costs go to `cost.log`.
3. **Motion, cheapest first:** a camera move over the still (free), then code motion in the compositor (free), then a
   video clip only where code reads fake: `Gen().video('lake_v', prompt, image='myfilm/art/lake.png')`. `route.video_plan` picks the cheapest quality >= 4.0 model covering the shot (`MiniMax-Hailuo-2.3-Fast` $0.1488/6 s for `<= 6 s`, or `kling-v3 (std)` $0.336/5 s with `min_motion >= 3.5` and `<= 5 s`; `veo3.1-fast` $0.60/8 s for `7–8 s`, verified on ApiMart 2026-11-26). Pin `veo3.1-fast`, `kling-v3 (std)`, or `seedance-2.5` ($1.089/5 s, $1.737/8 s at 720p; note `seedance-2.5` needs ApiMart `image_with_roles` + `resolution` payload) via `plan.json` `clips.model` or `shot.clip.model`. `make` asks for the shortest length the model accepts that covers the shot, and `--dry` prices that length. Play it as a clip layer (`manifest.json` `"clips"`, `FK.clip`) so code keeps timing, camera and
   overlays. Register art in `manifest.json` `"images"`.
4. **Render.** `bash myfilm/render.sh` (a pool of 3 browser workers on 30-frame chunks, frame count checked; `JOBS=$(nproc)` is faster) writes `myfilm/out/film.mp4`;
   `bash myfilm/audio/make.sh` writes `out/track.wav` from the cue events.
5. **Stills while working:** `bun $KIT/filmkit/canvas/render.js --project myfilm --still s.jpg --t 2` (Bun drives it; `node` works too). Add `--sheet` for a
   contact sheet, `--shot ID` for one shot alone, `--lock` to hold the camera still when judging small motion.

Starting points:
- `$FK new myfilm --seconds 8` (no brief) makes a one-shot procedural example: `bash myfilm/render.sh`.
- `examples/code_only` shows what a shot can draw from code alone, layer by layer.
- A hand-built 43.8 s film cost $1.09 in generation. Model prices and quality: [docs/DESIGN.md](docs/DESIGN.md#model-routing).
