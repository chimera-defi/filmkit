---
name: code-animation
description: Use when asked to make or recreate a short animated film, motion piece, explainer clip or "Ghibli-style" video in code (canvas + Playwright + ffmpeg), when mixing generated keyframes and video-model clips (veo, kling) with code motion, when choosing the cheapest image or video model for a shot, or when adding character motion, parallax, water, particles or a grade to such a video.
license: MIT
compatibility: Requires Python 3.9+ (Pillow, requests, numpy), ffmpeg, Node with Playwright and Chrome; a generation key only for paid keyframes and clips; `python3 -m filmkit doctor` checks
---

# Code-made animated shorts

Before writing a brief, read examples/lantern (brief.md and the plan.json it makes): copy the mechanics, not the story or style.

Everything reusable lives in the film-kit repo (this skill ships inside it). Read a checkout of its latest release tag,
and build in your own `git worktree` (a shared checkout may be on someone else's branch). Start
there instead of writing an engine: the compositor, generation clients, review tools and the method are already
built and tested, and rewriting them cost most of the time on earlier films.

## What to open
- `INDEX.md` first: one screen, problem -> tool, recipe or skill. `CHANGELOG.md` says what is new.
- `README.md`: install and test commands.
- `QUICKSTART.md`: a film from a brief in two commands (`bin/filmkit new NAME --brief brief.md`, then `bin/filmkit make NAME`),
  the brief format and the checkpoints. `make` plans, generates keys and clips under caps, animates characters, renders, mixes and reviews.
- `recipes/cut9-method.md`: the step order for a new film (reference strip and defects table, keyframes first,
  per-shot motion decision, strips against the reference, three-reviewer loop).
- `examples/code_only`: every layer a shot can draw from code alone, switched on one at a time with captions.
- `docs/CANVAS.md`: the compositor API (`FK.shot`, camera layers, plate, sprite, clip layer, water, petals,
  splash, rig) and the renderer. `examples/canvas_demo` is a complete 3 s shot using every feature.
- `docs/DESIGN.md`: model routing and cost table from our bench (`filmkit.gen.route`), the ffmpeg edit path.
- `examples/code_only`: an 18 s shot that is 100 % code (no image file) and switches its nine layers on in turn; read
  it to see each technique alone.
- An older film on its own engine: `recipes/port-old-film.md` (port with no visual change, prove it with
  `filmkit.review.same`, only then change shots).
- Camera, cuts, focus, depth and colour: `docs/CINEMATIC_GRAMMAR.md`. What each film taught: `docs/LESSONS.md`.
- Motion on an interactive page rather than a rendered film: `live-web-page.md` beside this file.

## Film helpers
Generic helpers are opt-in. Name them in the manifest (`"helpers": ["look", "rail"]`):
- `filmkit/helpers/look.js` (`formShade`, `haze`, `shafts`, `dapple`, `LIGHT`);
- `rail.js`;
- `fold.js` (`bakeCycle`, `fold`);
- `face.js`;
- `particles.js` (petals, motes, splash).

Pre-blurred plates come from `FK.plate({blur})` and `FK.blurred`. Example: `examples/film_helpers`. Keep film-only
helpers in the film's own `lib/`.

## Style packs
- **vox-map** (map-and-collage explainer: engraved paper map, marker routes, cut-out halftone pieces, typewriter titles):
  `python3 -m filmkit new NAME --style vox-map --script script.txt`, edit `story.json`, then follow the film's README.txt
  (build, render, mux). Words are timed from the voice (`--voice`) or a syllable model. Cite the facts in the film's
  folder; Natural Earth coasts are approximate. Mux with plain ffmpeg, not `finish.sh` (its grade shifts the palette).
  Notes and known gaps: `docs/styles/vox-map/NOTES.md`.

## Single images and code painting
- `python3 -m filmkit image gen|edit|key|finish|paint-scene|crop-review`; route choice with cost and speed:
  `docs/IMAGE_TOOLS.md`. Draft free (ChatGPT batch) or with gpt-image-2; flare only where faces or style must be best.
- `finish` every frame, generated or coded, so they share one film surface (seed per frame for video).
- Rigid geometry (rails, walls, vehicles) can be painted in code (`filmkit.paint`, `docs/IMAGE_TOOLS.md` "Code painting") or rendered as a
  3D prop (`filmkit.model3d`, optional, `docs/SAND3D_ASSESSMENT.md`); anything that deforms stays generated.
- Before accepting a frame, look at `review/crops.jpg` (1:1 crops) as well as the scaled sheet.

## Staffing (when an agent team builds a film)
Measured on earlier films:
- Spend the strongest model only where taste decides: the plan review, and one seat on the reviewer panel and the blind
  gate. On one film that seat alone caught 3 of the blocking items.
- The orchestrator runs on a strong mid-cost model, not the top one. A top-tier main loop once spent most of a
  rebuild's budget.
- The planner writes tasks with owned files, the frozen API and one acceptance still per task.
- Builders run on a cheaper model: at most 3 at once, on disjoint files, with stills-only checks and short reports.
  Renders, re-rolls, strips and crop extraction are shell steps (`render.sh`, `strip.sh`), not model work.
- Look at one contact sheet per check, not dozens of stills; every image read costs context.
- One run per cut. A/B-test a single shot only, never two parallel full runs.
- Recycle a long-running orchestrator at a landed round (handoff, fresh session) once its context is large.

Audio comes from a seeded Python script mixed to about -16 LUFS (`filmkit.cut.audio` places cue-locked sounds).

## Taste
- Natural and hand-made, not AI-slop: small visible motion, soft grain, no glow stacks.
- More pictures and more motion beat clever effects. Every moving object has a part in the story: keep a
  `PROPS.md` with plant time and payoff time per object.
- Our own twist, and better than the reference wherever we can.
- Privacy: no host, domain, IP or email in outputs.

## Motion decision per shot (cheapest that passes)
Camera move over a still (free) -> code motion in the compositor (rigs, parallax layers, water, particles; free)
-> a video-model clip only where code motion reads as fake: faces, hands, fabric, animals moving. A clip costs
8-14x a keyframe; play it as a clip layer so code still owns timing, camera and overlays.

## Blocking lint (runs with the plan lint; `filmkit blocking FILM`)

`filmkit/blocking.py` runs inside the plan lint (`make --only plan`, `estimate`) and as `python -m filmkit blocking FILM` (exit 1 on errors). Each is deterministic and free.

1. **Occlusion (error):** a beat, subject or prop prompt that has an enterable occluder (tunnel, cave, door, gate, arch, fence, tree, wall, bridge) with an entering verb (enters, into, through, behind, under, past, emerges) needs an `fg` layer or a `clip`. Cut 14 drew the train over the tunnel; docs/CANVAS.md:119.
2. **Support (warn):** a train, cart, car, boat, wagon or sled prop needs `motion` still or drift-left/right and `y` 0.55 to 0.95; cut 14's train floated.
3. **Direction (warn):** neighbouring shots on the same plate must not reverse a pan or a walk `dir` (180-degree rule) unless the later shot has `cutaway`.
4. **Focal (warn):** push then pull on the same subject with amounts over 2x apart changes the lens feel.
5. **Muted test (warn):** every shot needs a camera move, a moving subject or prop, an fx or a clip, or it is a dead shot.

Override: `lint_ok: "reason"` on the shot clears all five, and the reason is printed. Negation ("no tunnel", "without a gate") is ignored. Ideas from JBORRAi and studio-motion-director-skill, credited in PRIOR_ART.md.

### How to choose a tier
`make plan` sets `tier` per shot: `hero` (a clip, or an act/entrance beat on the first or last shot: real motion, best-of-2 keys),
`simple` (a walking subject or moving props over a plate), `still` (a plate the camera must move: push, floor 0.04 of frame/s, motes).
Set `tier` in plan.json to override; it only fills what you left out. If review fails a shot, `filmkit tier FILM --escalate s3`
raises it one tier instead of hand-editing. Recipe: recipes/shot-tiers.md.

## Characters that walk
`make` does this by itself:
- A walk or run verb in a beat gives the subject a gait. One pose sheet per gait is checked by `cells.grid_ok` (with
  one retry), cut into cycle frames, and driven by `FK.auto`. Medium and close shots get a tracking camera.
- `(act: ...)` on a beat makes an acting clip: veo from a keyframe that shows the character.
- Pilot first: `make FILM --until keys --shot <hook id>,<peak id>`, look at review/keys.jpg, then run the rest.

By hand, the rules are the same. A 2-frame swap or one pose slid along the ground reads as a puppet and shows in any close shot. Ask for one 8-pose cell sheet (one
gpt-image-2 call, about $0.01), then `filmkit.cut.cells` + `FK.rig.walk(dist)` + `FK.rig.strips` (tail): the frame comes from distance
travelled, never from time, so feet stay planted and a stop lands on a pose. Recipe: `recipes/walk-cycle.md`. Check four consecutive
frames of the close shot before a full render.
Sniffs, head dips and turns to camera are their own 4-cell pose sheets sliced with `cells --ref <walk frame>` (same scale and feet as
the walk) and swapped near-hard (a dissolve shows two heads); walk in on a phase offset so the stop lands on frame 0. Align pose cells on the hind paw (`cells --align`). A painted prop
(leaf), with `FK.castShadow` for a shadow cast from its own alpha silhouette, is a keyed sprite from one image call, not a polygon. Projects list moved helpers in the manifest: `"helpers": ["look","particles"]`.

## Proving a new cut is better
- A generated take that moves "on threes" reads as a pose swap: `filmkit.cut.seam` puts in-betweens on the stepped
  stretch, and `FK.clip(.., {rate: 0, map})` lets code pick the source frame, so a
  landing can be timed to a cue.
- `filmkit.review.pops CUT.mp4 --timeline T --k 1.7 --floor 3 --near 0.2` on the old cut first (it must flag the defect you know),
  then on the new one. `--lock` stills for breathing and other small motion.
- Blind ranking: `filmkit.review.blind` packs with shuffled labels, three judges on three models, the label key kept
  by the lead. Give every seam a strip at the film's frame rate (a 4 or 15 fps strip cannot show in-betweens), put one
  cut in twice to measure each judge, and re-open the frames behind every defect a judge lists before acting on it.
- A camera move faster than the grammar's 5-8 % a second reads as "the background morphs" on strips and as a pop to
  the detector. Keep the subject readable by where it starts, not by a fast zoom.

## Traps
- Top-level `function` names in classic shot scripts collide across files and the later one silently wins.
  Wrap each shot in an IIFE or prefix names.
- Stills can pass while a full render fails: check the render log for the first error; `render.sh` stops on a
  failed chunk or a frame-count mismatch.
- Builders claim more than they checked: re-open every cited still yourself and mark the rest UNVERIFIED.
- Cutout limbs tear at the joint past a few degrees: keep `FK.rig.part` angles small (2-5 degrees), swap leg
  frames locked to the motion instead of rotating far.
- Trains and vehicles: draw on a measured rail line and clip at a tunnel mouth; never translate through stone.
- Rigid objects (trains, cars, boats) morph in video-model clips, and more keyframes do not fix it: veo first+last-frame mode always
  renders 8 s and invents in between (3 probes on one film: a second train, or a restart of the whole approach). Code the object along measured geometry (camera fitted to the
  plate, sprite drawn in true perspective) over an empty plate; generate only what deforms. `recipes/rigid-vehicle.md`.
- Subtle motion (breathing, blinks) is invisible on a moving camera: judge it from locked-camera crops (`render.js --lock`).
- A generated take with a one-frame pose swap or a move held on threes: repair it with `filmkit.cut.seam` (flow in-betweens,
  `--hard` box on eyes), never with a frame `map` that holds frames (that once hid a pop and showed a see-through sleeve).
  A costume detail the take dissolves (e.g. a rolled sleeve for 9 frames): `seam --hold` keeps it from the last good frame, moved
  with the set's drift; check a strip of every 4th frame for a frozen-patch look.
- Porting a shot from an older engine: `docs/PORTING.md`, and prove it with a still-diff against the old render (mean <= 3/255,
  no 240x180 block above 6/255) before changing anything; a missing haze band or form shadow shows as blocks of 13-16.
- Automated checks before any reviewer round: `filmkit.review.pops`, `.continuity`, `.cues` (on the effects stem).
- Image generation through a signed-in ChatGPT browser session (`filmkit.gen.chatgpt`) only when the user asks and is signed in.
- Reviewers on three models can all hit a usage limit at once: check limits before a review round.
- Costs: read each film's `cost.log` (every paid call is logged) plus the agent's own usage report.

## Existing tools (licences and quality on painted art not verified)
Search before building something new. HyperFrames (Apache-2.0, deterministic Chrome+ffmpeg) or Revideo/Motion
Canvas for a timeline harness; DepthFlow (depth-map parallax; check its LICENSE); Iki or Inochi2D (mesh-deform
puppets, would fix knees where cutout rigs tear); Meta Animated Drawings (humanoid rig plus BVH motion).
