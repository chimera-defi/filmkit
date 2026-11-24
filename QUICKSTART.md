# Quickstart: idea to published short

One page. Problem -> tool: `INDEX.md`. The details live in `recipes/cut9-method.md` (whole method), `docs/CANVAS.md` (compositor API) and
`docs/DESIGN.md` (routing, pipeline). Cut 9 (43.8 s) cost $1.09 in generation.

## 1. Idea -> film dir
```bash
FK=path/to/film-kit/bin/filmkit                  # runs from any directory, no install (or: pip install -e path/to/film-kit)
$FK doctor                                       # what this machine has (key shown as present/missing only)
$FK new myfilm --brief brief.md                  # brief.md, plan.json, timeline, manifest, one shot file per beat
$EDITOR myfilm/plan.json                         # shots, prompts, camera, props, caps (fields: the "_doc" key)
$FK make myfilm --until keys                     # art (paid, capped, ~3 min: run it in the background) -> myfilm/review/keys.jpg
$FK make myfilm --until sheet                    # free contact sheet -> look at myfilm/review/sheet.jpg
$FK make myfilm                                  # clips are paid and take minutes: run it as `nohup ... > make.log 2>&1 &` and `tail -f make.log`; render (capped), sound, review, REPORT.md
```
A brief is `key: value` lines (`title`, `seconds`, `style`, `character`, `size`, `fps`, `sound`) and one `-` line per shot;
a shot line may start with `Wide:`, `Medium:` or `Close:` (framing, subject size) and end with `(clip: what moves)` (one veo clip).
A walk or run verb in the character's clause (`The girl walks left along the bridge`) makes a gait: one pose sheet per gait becomes a cycle, a wide shot lets her cross a near-still frame, medium and close shots walk her in place waist-up while the camera pans (`left` turns her round). Check `review/keys.jpg`: the gait sheet must show 8 whole poses, one per cell.
`(act: lifts the lantern, hair moves)` makes a clip of the character herself (veo from a keyframe that shows her; she has no sprite in that shot).
The film renders before any art exists (placeholder plates), so `--until sheet` works at once. Shot files are `FK.auto({...})`
(helper `auto`) and follow plan.json while their first line is the `made from plan.json` marker; delete that line before
hand-editing a file and `make` leaves it alone. Extra sprites (a lantern, a bird) go in a shot's `props`. Finished art is kept: delete a
bad png and re-run `make --only keys`. Film scripts find the kit through `$FILMKIT_HOME` or `import filmkit` (no baked path).
`python3 -m filmkit new myfilm --seconds 8` (no brief) still makes the one-shot procedural example: `bash myfilm/render.sh`.
Art from an earlier film: `python3 -m filmkit import ../old/manifest.json myfilm ids...` (copies files, converts engine anchors).
What a shot can draw from code alone, layer by layer: `examples/code_only`.
Write the finish line first (duration, look, "three reviewers PASS on the same render"), then the shots and cues in
`timeline.json` (`python3 -m filmkit.timeline myfilm/timeline.json` validates gaps, overlaps, files, cues).

## 2. Keyframes (one per shot, refs for identity)
```python
from filmkit.gen import Gen        # key: GEN_API_KEY or ~/secrets/apimart_api_key; never printed
Gen(out='myfilm/art').image('lake', 'hand-painted lake at dawn, no text')  # route.pick -> gpt-image-2, ~$0.01
# same character in every shot: pass its sheet, e.g. refs=['myfilm/art/char.png']
```
Look at every keyframe at full size before spending on video. Outputs are cached by name, costs go to `cost.log`.

## 3. Shots: cheapest motion that passes
Camera move over the still (free) -> code motion in the compositor (free) -> a video clip only where code reads fake.
`Gen().video('lake_v', prompt, image='myfilm/art/lake.png')` (veo3.1-fast, $0.14 per 8 s), then play it as a clip layer
(`manifest.json` "clips", `FK.clip`) so code keeps timing, camera and overlays. Register art in `manifest.json` "images".
A take with a one-frame pose swap or a move held on threes: `python3 -m filmkit.cut.seam take.mp4 fixed.mp4 --between 59 60`
(chain pairs for threes; `--hard x,y,w,h` on eyes). Check with `filmkit.review.pops`.

## 4. Render
`bash myfilm/render.sh` (3 parallel chunks, frame-count checked) -> `myfilm/out/film.mp4`; `bash myfilm/audio/make.sh`
-> `out/track.wav` from cue events. Stills while working:
`node filmkit/canvas/render.js --project myfilm --still s.jpg --t 2` (or `--sheet` for a contact sheet; `--shot ID`
for one shot alone, `--lock` to hold the camera still when judging small motion).

## 5. Strip review
`bash myfilm/review/strip.sh [out/film.mp4] [reference.mp4]` -> `review/strip.jpg` (4 fps, timestamps) and, with a
reference, `review/compare.jpg`. Read them yourself first, then the three-reviewer loop: `filmkit/review/README.md`.
Automated checks on the render: `filmkit.review.pops` (pose pops), `filmkit.review.continuity` (palette jumps at cuts),
`filmkit.review.cues` on the effects stem (sound on cue).

## 6. Publish
`bash filmkit/cut/finish.sh myfilm/out/film.mp4 myfilm/out/track.wav myfilm/out/final.mp4`
(grade, grain, audio mux), plus a 720p copy and a poster frame. Posting anywhere public is the operator's call.

## Which technique for which problem (every tool: [INDEX.md](INDEX.md))
| problem | technique | where |
|---|---|---|
| a wide feels like a pan over one picture | 3+ layers by depth (1 : 2 : 4), camera travels | `FK.camera`, skill `cinematic-grammar` |
| face, hands, fabric, animal motion | video clip as a layer, code does the rest | `Gen.video`, `FK.clip`, `cut9-method.md` step 5 |
| a train, car or boat morphs in a video model | code the rigid object in fitted perspective over an empty generated plate | `recipes/rigid-vehicle.md` |
| a character must walk with planted feet | one 8-pose sheet ($0.01) -> cells -> `FK.rig.walk` by distance | `recipes/walk-cycle.md` |
| vehicle on a track, through a tunnel | ride a rail by arc length, clip at the mouth | `FK.rail` (helper `rail`) |
| breathing, blinks, sway, limbs | rig helpers, small angles | `FK.rig.*` |
| card or paper becomes a bird | fold + decal-baked cycle | `FK.fold`, `FK.bakeCycle` (helper `fold`) |
| expression change on painted art | strokes coloured from the art | `FK.face.*` (helper `face`) |
| flat-lit sprites, no air | form shadow, haze, shafts, dappled shade | helper `look` |
| rack focus | pre-blurred plate copies (manifest `"blur"`) | `FK.plate({blur})`, `FK.blurred` |
| water, petals, splash, dust | shimmer strips, particles pure in t | `FK.water`, helper `particles` |
| does it match the reference? | strips side by side, 3 blind reviewers | `filmkit/review` |
| a generated take reads as pose swaps (moves "on threes") | in-betweens for the stepped stretch, code picks the frame | `filmkit.cut.seam`, `FK.clip(.., {rate: 0, map})` |
| is the new cut really better? | pop scan with a control, blind ranking with a twin | `filmkit.review.pops`, `filmkit.review.blind` |
| an older film on its own engine | port with no visual change, prove it, then improve | `recipes/port-old-film.md` |
Helpers are opt-in: list them in `manifest.json` `"helpers": ["look", "rail", ...]`; film-only code in `"libs"`.
A small complete film that is 100 % code and switches its layers on one by one: `examples/code_only`.

## Costs (bench, `filmkit/gen/models.json`; `route.pick(kind, min_quality)` picks the cheapest that passes)
| kind | model | quality /5 | cost | note |
|---|---|---|---|---|
| image | gpt-image-2 | 4.5 | $0.0085 / image | default pick; verified live |
| image | gpt-image-2.5-flare | 4.5 | $0.0261 / image | |
| image | gpt-image-2.6-flare | 5 | $0.0265 / image | best; 13 s |
| image | gpt-image-2.6-sunburst | 5 | $0.0265 / image | 30 s |
| video | veo3.1-fast | 4.00 | $0.14 per 8 s | default pick; natural blink; verified live |
| video | MiniMax-Hailuo-2.3-Fast | 4.17 | $0.20 per 8 s | most faithful, little motion |
| video | kling-v3 (std) | 4.33 | $0.54 per 8 s | liveliest |
| video | kling-v4-flash | 4.00 | $0.69 per 8 s | slight face and scene shift |
| video | veo3.1-quality | 4.00 | $1.00 per 8 s | 7x fast, no better here |
| video | wan2.6-i2v-flash | 2.83 | $0.13 per 8 s | cheapest; shapes drift |
All rows: `python3 -c "from filmkit.gen import route; print(route.table('video'))"`. Small samples: judge your own takes.
