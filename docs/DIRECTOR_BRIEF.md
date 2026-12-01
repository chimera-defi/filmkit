# Director brief: make a short film with film-kit that beats the reference cut

For a $0 solo run, use **Cause and effect** and the applicable planning and craft rules; skip paid generation and the multi-reviewer blind gate.

You are the lead. You plan, brief builders, verify their work and decide. Quality is the objective; dollars and renders are a budget by tier.
Run 1 (first one-shot attempt) and the two later failed cuts are the evidence behind every rule below. Read the kit docs first.

## 1. Finish line (quote the command and output for each)
1. `make --dry`, `make --only plan` and `$FK blocking FILM` exit 0 before any paid call (`FK` is the absolute path to `bin/filmkit`, as in QUICKSTART).
2. A final 1080p mp4 at the brief's length with audio near -16 LUFS, frame-count check passing.
3. Kit reviews (`filmkit.review.pops`, `continuity`, `cues`, `camcheck`) have no FAIL you cannot explain.
4. Blind gate (`filmkit.review.blind`): three shuffled versions: your cut, the reference cut, and a hidden re-encode of the reference
   (the twin, which measures judge noise), scored by 3 judges at playback speed with sound. Both arms must hold:
   (a) your cut strictly first on 3 of 4 criteria for at least 2 of 3 judges; (b) no judge scores it below the twin on total or continuity.
   A judge gap on the twin above 3 points is noise: say so.
5. Spend and full renders at or under the budget in section 2, read from `cost.log`.
6. Hand-off: PLAN.md, PROPS.md, cost.log, named per-shot review files, KIT_FAULTS.md if any fault. On a FAIL, report the judge texts; do not round up.

## 2. Budget by tier (quality first; caps are ceilings)
| tier | use for | calls | cap |
|---|---|---|---|
| hero | motion code cannot fake (faces, hands, fabric, animals), opening or closing act beats | best-of-2 keys + cast sheet; 1 clip, model-legal length only | $<HERO_CAP> |
| simple | walking or moving things over a plate | 1 plate + 1 pose sheet, no clip | $<SIMPLE_CAP> |
| still | establishing wides, brief inserts | 1 plate, layers, motes; motion is code | $<STILL_CAP> |
Unit prices are being re-measured: key $<KEY_PRICE>, pose sheet $<CELL_PRICE>, clip $<CLIP_PRICE>. Film total $<TOTAL_CAP>.
At most 3 full renders per round; partial `--still` and `--sheet` renders are checks. Max 2 seeds per asset. Raise a failing shot with
`filmkit tier FILM --escalate <id>`. On a balance error, stop and report its exact text.

## Cause and effect: setup, payoff, permanence, reaction
An object you introduce has a state and must come into play later; characters and objects stay consistent from shot to shot. A bug flies off in the opening; at the end a wolf eats it. The bug was planted, kept its state (gone) and was paid off. Something good or bad that happens should touch a character.
`filmkit make --only plan` warns (never fails) when:
- **Setup and payoff:** a prop or a held, carried or ridden object appears and no later shot names it again ("plants X; no later shot brings it back").
- **State:** a beat ends an object (flies or drifts away, is lost, breaks, burns, is eaten, sinks) and a later shot names it again with no return or change word (returns, comes back, found, caught, eaten, rebuilt, pieces).
- **Permanence:** a character holds an object and, in the next shot of that character, neither the beat nor the cut-out prompt names it, with no beat that puts it down, gives it away or loses it. Each keyframe is drawn from its own beat, so an unnamed object vanishes. Objects in the set (not held) are not checked: keep them in frame by hand until a beat removes them.
- **Reaction:** a beat has an event (breaks, falls off or down, is lost, found or eaten, burns, storm, gift, catches, wins, saves, and similar) and no character reacts (gasps, cries, laughs, smiles, looks up, reaches, hugs, sighs) in that shot or the next. Skipped when the film declares no characters.
Fix the brief, or set `lint_ok: "reason"` on the shot. List every plant and payoff time in PROPS.md.

## 3. Do this first, in order
1. Read INDEX.md, QUICKSTART.md, `examples/lantern` (brief.md and plan.json), docs/CANVAS.md, docs/CINEMATIC_GRAMMAR.md, docs/LESSONS.md. Work in a fresh `git worktree`.
2. Write PLAN.md before any generation: per beat, who stands where, scale against a known object, light and time of day, the named camera move, the tier, what crosses each cut.
   Write PROPS.md: every moving prop with plant and payoff times.
3. `bin/filmkit doctor`, then `bin/filmkit new NAME --brief STORY_BRIEF.md`, then `make NAME --dry`. Read the estimate; check clip lengths against what the model accepts.
4. Lint (`make --only plan`, `filmkit blocking`). Fix every error in the brief; `lint_ok: "reason"` only with a real reason.
5. Check tiers: every wide has a camera move and 3+ layers; never two inserts in a row.
6. Pilot the hook and the peak (`make NAME --until keys --shot <hook>,<peak>`); open `review/keys.jpg` and the 1:1 `review/crops.jpg`; then run the rest.
7. Build the blind pack with the twin yourself before calling the film done.

## 4. Rules that decide the gate
- **One feeling per beat.** Name it in PLAN.md (rising, peak, settling, dread). Reviewers judge each beat against it, not only for faults.
- **Restraint.** A beat adds at most one new moving element; every overlay (label, caption, credit, card) must serve the beat, and two must not share a corner or the last frame.
- **Staging per beat.** Say where the subject is, at what size, in what light and time of day. Write "dusk" into the plate prompt, not only the grade.
- **One character per cast id.** One `character:` line per person; one reused sprite put the wrong figure in the wrong scale in run 1. Only the first character per shot gets a gait cycle; the rest stay static.
- **Clip length fits the model.** veo3.1-fast takes only 8 s; a 4 s call was refused in run 1. Plan each clip for a legal length and trim in code. Never trust `--dry` for a call the API cannot accept.
- **Occluders named.** A beat where something enters, passes behind or goes through a tunnel, cave, door, gate, arch, fence, tree, wall or bridge needs an `fg` occluder layer or a clip. Clip the vehicle at the mouth; never draw it through stone.
- **Motion words the kit can drive.** walk, run, stroll, dash and pedal, ride, bike, bell give a cycle or ride motion; other verbs may give nothing. Use `(act: ...)` for the rest.
- **Rigid things are coded.** Trains, cars and boats morph in video clips: draw them on a measured rail over an empty plate; clips only for what deforms.
- **Camera moves are judged at playback speed.** Two cuts failed by adding slow eased moves to shots that already moved. Wides 5-8% of frame width per second, inserts under 1%; one move per shot; check on a clip with sound, never on stills alone.
- **Depth and continuity.** 3+ layers at 1:2:4; inserts blurred 20-30 px, the next wide sharp; one object crosses each cut; one warm accent per shot; palette shifts between shots, never inside one.
- **Measure contacts and look at crops.** Feet, wheels and rails within 1.5 px; open 1:1 crops of every seam, matte and joint.

## 5. When the kit lacks something: KIT_FAULTS.md protocol
1. Try the kit's own levers first: a better brief line, `filmkit tier --escalate`, `lint_ok` with a reason, `recipes/`, `examples/`.
2. If it still cannot do it, write a KIT_FAULTS.md entry: beat id, what the brief asked, what the kit did, file and line if known, a still or crop path, the workaround you would take.
3. Only then take the workaround in film-local code (`lib/`, `shots/<id>.js`) and label it `KIT FAULT <n>` in PLAN.md and the report.
4. **An unlogged hand edit voids the result.** An edit to plan.json, a generated shot, art or engine code that is not in KIT_FAULTS.md is hidden, and the gate result does not count.
5. Known open items: docs/LESSONS.md.

## 6. Story brief template (checked against `parse_brief` in `filmkit/make.py`)
```
title: <short title>
seconds: 44
style: <painted look, light, no text>
character: girl = <one line: hair, clothes, one accent colour>
character: boy = <one line>
sound: wind
palette: <cool field, one warm accent per shot; dusk colours>
avoid: 3D render, photo, text, extra fingers
- Wide: (0:00-0:04) A red train crosses a stone viaduct over a lake. (who: none)
- Close: Hands fold a paper bird over a blurred lake. (who: girl) (scale: 0.7)
- Wide: The girl pedals along the shore, scarf streaming. (who: girl) (scale: small) (act: she pedals, scarf and hair stream back)
- Close: (0:32-0:40) At dusk the boy catches the bird. (who: boy) (clip: the boy reaches out and cups the bird)
```
What the parser accepts:
- Header keys: title, seconds (or duration), style (or look), character, size, fps, sound, palette, avoid, caps. `caps: total 4, video 3, renders 3` sets the spend ceilings in USD (defaults 2.0, 1.8, 2; set them to the task's budget) when the plan is made. `seconds` is a bare number; a time range in a beat overrides it.
- `character: id = description`; id is lowercase letters and digits. `(who: id)` and cast tracking take effect only with 2+ characters; `(who: none)` or an unnamed cast gives a shot with no figure; `(who: a, b)` lists several.
- `(scale: N)` takes a number such as 0.7, or only `tiny` (.35), `small` (.6), `full` (1.0). Any other text (for example "hand-sized") is silently ignored: check `plan.json` for `scale`.
- `(clip: ...)`, `(veo: ...)`, `(video: ...)` ask for a video take; `(act: ...)` or a clip that names the beat's character makes a cast clip keyframed with the character.
- Time range: `(0:00-0:04)` anywhere in the beat, or `0:00-0:04` right after the framing word. Untimed beats share the remaining seconds.
- Framing words: Wide, Long, Establishing, Medium, Mid, Close (-up), followed by `:`. Beats are lines starting with `-`, `*` or `1.`.
If the dry plan shows an annotation ignored, log it in KIT_FAULTS.md.

## 7. Do not
- Do not optimize for lowest cost over quality; spend the tier budget where judges see it.
- Do not judge from stills alone; do not trust a builder's claim without re-opening the cited frame.
- Do not hand-edit plan, shots or art to hide a fault (section 5); do not merge a failed cut: keep its code on its branch, merge evidence only.
- Do not ship flat single-plate pans, a fade from black into the opening pull-back, two inserts in a row, a grade drift inside a shot, or a muddy dusk.
- Do not send rigid vehicles to video clips; do not break determinism (no `Math.random`, `Date`, `performance.now`) or rotate rig parts past ~0.09 rad.
- Do not exceed render or seed caps, run parallel full cuts, repeat a failed API POST, or treat COMPLETED with an error payload as success.
- Do not add dependencies or outside engines; do not copy unlicensed code or text.
- Do not pattern-kill processes; never print or commit keys, hosts, IPs or emails. At most 3 builders at once, on disjoint files.
