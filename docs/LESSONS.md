# Lessons: what each film and each outside source taught the kit

**The short version:** paint keyframes first and look before paying for video; let code own anything rigid; review
strips, not the playing film; judge blind against a hidden copy of the last cut. The kit's films now win on continuity
and polish but still lose to the hand-built reference film on depth.

**Contents:** [Six rules](#six-rules) · [The hand-built film](#the-hand-built-film) ·
[Cold starts](#cold-starts-a-fresh-agent-with-only-the-kit) · [Two leads on one film](#two-leads-on-one-film) ·
[Outside sources](#outside-sources) · [Still open](#still-open) · [Map films](#map-films-vox-map-2026-11-30) ·
[Re-cuts](#re-cuts-of-a-rendered-film-2026-12-03)

## Six rules

| # | rule | where it came from |
|---|---|---|
| 1 | **Keyframes first, cheaply.** Look at each one at full size before any video spend. | first hand-built cut: identity held "by construction" once the character sheet went in as a reference |
| 2 | **Code owns rigid objects.** Video models morph trains, cars and props; generate only what deforms. | second cut: three veo probes ($0.42) all morphed the train; a coded train over a $0.03 empty plate won every judge |
| 3 | **Review strips, not the playing video.** Check every cut boundary against the reference before any reviewer sees it. | first cut: rounds 3 to 5 spent reviewer time on a grade jump and a one-frame pop that `continuity.py` and `pops.py` now flag |
| 4 | **Judge blind, with a hidden twin of the old cut.** A judge who cannot tell the old cut from its twin is noise. | the two-leads A/B and the last two cuts |
| 5 | **Block only on faults that are new or worse.** A fresh "list every fault" pass never comes back clean. | last cut: three full-size passes found 10 medium, then 1 high, then 2 high and 17 medium faults, mostly in untouched shots |
| 6 | **Prove a port before improving it.** No visual change first, measured; then change shots one at a time. | the engine port; the ported film renders bit-exact from the kit |

## The hand-built film

One 44 s film, rebuilt six times on the same engine. About 90 % of the picture is code: camera, parallax, shadows, the
train, overlays and timing. Painted keyframes come from an image model; a few video clips cover hair, cloth and faces.

| step | what changed | what it taught |
|---|---|---|
| 1 | 43.8 s, $1.09 of generation (4 keyframes $0.39, 5 veo takes $0.70, 3 used); review rounds 1 to 5 failed, 6 and 7 passed | the whole method: [recipes/method.md](../recipes/method.md) |
| 2 | the train coded in fitted perspective over an empty plate | rule 2: [recipes/rigid-vehicle.md](../recipes/rigid-vehicle.md) |
| 3 | all 13 shots ported onto the kit, each within 3/255 of the old engine; two leads built it at once | rule 6 and the A/B lessons below; [recipes/port-old-film.md](../recipes/port-old-film.md) |
| 4 | renders bit-exact from the kit (1314 of 1314 frames identical) | the bar every cold start is judged against |
| 5 | fixed ten small faults in step 4; failed the blind gate twice | judges split on one matter of taste: how big the bird is when it enters a shot |
| 6 | the bird enters at 1.5x its perched size, fully in frame; three full-size fault passes, each fault fixed or left with a reason; $0.10 of new images | rule 5, and the ship rule below |

The step 5 and 6 figures come from the film's own fault and gate notes, which are not in this repo.

**The last gate, honestly.** Opus and Fable put step 6 first on all four criteria, Sonnet on two, and Haiku tied all three
versions. The strict scorer said FAIL (3 of 4 criteria for only 1 of 3 counted judges). It shipped under a looser rule
the maintainer set: no judge ranks it below the hidden twin of the previous cut, and at full size it is not below that
cut. No judge did.

Judge traps from these rounds:
- Haiku as a sheet judge tends to call versions identical. Check with a pixel diff before trusting a tie (on three
  sheets the new-vs-old difference was 1.5 to 3.5, against 0.9 to 1.3 between the old cut and its twin).
- Judges spot a twin made of identical files. Re-encode it, and for a hard control also crop, shift colour and offset
  time (rule: git history).
- Big packs can go unread. In one gate (2026-12-01; 75 images per judge), Opus read them all, but Haiku's image
  reads hit a request limit after 48 and it gave no scores. Sonnet chose to stop at 28, so its scores are partial. Keep
  a pack well under 48 images (40 is a guess from this one gate), ask each judge to say how many it read, and count a
  judge with no score sheet as not passing, as `score_gate` and the scorer for that gate both do.
- Name one render per cut. Two different renders once shared one cut number (one on the page, a later one with new
  takes), so later sessions could not tell which one a verdict was about. Give every render its own name and
  record its commit and hash.

## Cold starts: a fresh agent with only the kit

A fresh agent got a fresh clone, a short brief and a $1 cap. Every gate is blind and against the reference film. Full runs and
scores: see git history.

| version | turns, time, generation | depth | motion | continuity, polish | result |
|---|---|---|---|---|---|
| v0.2 | 25 turns, 10.7 min, $0.28 | 5-7 | 3-5 | 4-6 | beat the earlier fox film 3 of 3 |
| v0.3 | 25 turns, 19.7 min, $0.59 | 6-7 (reference: 8-9) | 5-6 (reference: 4-7) | 6-9 (reference: 5-6) | |

What moved the scores:
- **Motion** rose when `make` learned gaits (walk and run verbs become pose-sheet cycles) and acting clips (`(act: ...)`).
  Held close-ups between clips still read as still.
- **Depth** did not move enough. See [Still open](#still-open).

## Two leads on one film

Two leads rebuilt the same film on the kit at once. A neutral blind rank put the original film first, the Opus-led rebuild second,
and the Fable-led rebuild third (richest beats, fidelity 8, but a flat wolf head layered into the bike, an off-model dusk
boy and a semi-transparent wolf).

| kind | lesson |
|---|---|
| added | a pass limit per check, written before the work; three checks were then reported FAIL, not as bare numbers |
| added | a hidden twin of the old cut in one blind round; judges spotted it by identical files, so re-encode its strips |
| added | new material ($0.1655: one veo take, three images) removed a pose swap, but the new boy read off-model |
| hurt | restaging the ride away from the reference: one own judge put the cut last on fidelity in all three rounds |
| hurt | judging on a pack you built: the own judges all said best overall; the neutral rank said third |
| hurt | shots the own judges liked were not re-opened (wolf head behind the bike, see-through wolf); both were named |
| hurt | about 3 h and 4 renders against 2 h and 3, and duplicate kit tools that took two merges and a cull |
| keep | prove a port or a kit change with `review.same`, and save its output as a log when it runs |
| keep | before deleting a duplicate tool, move it into the film that uses it and re-prove the film (16 stills, 0.000) |
| next | one lead owns the kit branch; the blind pack is agreed, and built by neither lead, before the films are |

## Outside sources

Ideas only, never code or text. Credits and licences: [PRIOR_ART.md](PRIOR_ART.md).

| source | what we learned | what the kit does with it |
|---|---|---|
| fofr.ai, "Painting 1990s anime scenes in Python" | paint each plane flat and warp it through one metric camera; one sun vector; depth bands with tapered ink; gouache dabs; a 35mm finish; audit 1:1 crops | `filmkit.paint`, `image paint-scene`, `image finish`, `image crop-review` ([code painting](IMAGE_TOOLS.md#code-painting)) |
| The Last Page (unlicensed: read, never copied) | a 65 s film painted entirely in code keeps one look on every frame; brushwork should follow the form; a per-frame CPU budget; a colour script and a "must not look like" list per film | stroke repaint, `palette:` and `avoid:` brief lines, timed beats; it costs about 19,600 lines for one film, which the kit avoids  (assessment: git history)) |
| A public Vox-style map explainer brief | one map is one shot, so continuity is free; ink drawn in screen space; cues tied to words | the vox-map style pack, with the brief's gaps fixed ([notes](styles/vox-map/NOTES.md)) |
| sand3d (Apache-2.0) | 3D pays where occlusion matters: a hand-projected box carriage got the face order wrong | **wrap, rigid props only**: optional `filmkit.model3d`; anything that deforms stays generated ([traps](IMAGE_TOOLS.md#3d-props)) |
| agentiquette.dev, animating and designing chapters (no licence found: ideas only) | one feeling per beat, storyboard before motion; marked keyframes as feedback; linked parts kept in step by a small rig with a dead zone and a cap; restraint, because motion draws the eye | brief rules on feeling and restraint, `FK.rig.follow`, marked-still recipe in `filmkit/review/README.md` ([note](notes/agentiquette.md)) |
| Hertzmann, SIGGRAPH 1998 | coarse-to-fine curved strokes placed where the canvas differs from the guide | `filmkit.paint.strokes.repaint` |

Render speed, measured against The Last Page's budget: a code-painted 2048x1152 frame costs about 1.9 s of CPU, inside
its 2.5 s cap, but throughput stops growing at 4 workers (memory-bound), so 65 s takes about 16 minutes on 12 cores.

## Still open

**Depth.** The reference film gets its depth from hand-placed layers that overlap: foreground leaves crossing a character, hands and
props in front of faces, clips with parallax baked in. The kit's plates are one painting with one keyed subject and one
soft foreground strip. Closing the gap needs per-shot depth planning (a mid-ground layer, overlap between subject and
foreground, a camera move that shows the parallax), not more cycles.

**Motion in held shots.** Walk cycles read as motion; held close-ups between clips do not, for two of four judges.

## Builders and paid calls
- Headless `agy` denies shell commands and reads outside its working directory: give it a workable sandbox first.
- Every builder lane (Sonnet, Neon) shipped defects an independent review caught; none was merge-ready unreviewed.
- Free an in-flight marker only on a provable refusal (4xx, no task id, connect failure); a timeout after the POST may still be billed.
- A plan-hash approval file is ceremony when the agent that writes the plan can also write the approval; a pre-spend table and cap do the work.
- A judge that abstains or returns no score fails the gate; a task id that later returns 404 (expired) counts as failed, never as done.
- A keys redo that moves whole shots to a dearer model can spend the budget without a film: two look tests (2026-11-29) spent $2.96 and
  stopped at keys. Redo only the faulted layers, and keep keyed cut-outs on the model that keys cleanly.
- Read the plate prompts in `plan.json` before paying for keys: a parser slip ("A small red, on a rocky island") made every plate
  miss the subject, and three paid rounds faulted the art for it. After a re-plan, `make --only keys --redo` re-buys only the
  frames whose prompts changed; the loop then reviews them. If the loop stops at keys, `make --from clips` still finishes the film.

## Map films (vox-map, 2026-11-30)
From the third Claude v Neon map film (157 s in English and Spanish; 12 boats, 10 cannon shots, a counter, all on the extras hooks).
- **Tie effects to the cause.** Cue a sink at the shot's cue plus its flight time (`"fired+20"`), not at a separate beat
  offset. Separate offsets drifted, and boats sank before the shell landed.
- **Cue hits on the word.** Fire on `"fired"` or `"barrage"`, not on `beat:N+2`, so the shot lands with the caption and
  survives translation (the cue table maps the word).
- **Long captions shrink.** The pack fits each beat on one strip, so a 60+ character line comes out small (Spanish lines
  run about 25 % longer). Keep lines short, or draw two-line captions yourself: a film-local element type
  (`FK.vox_.elements`, EXTRAS.md "Film extensions") listed last in `elements`, so nothing covers it.
- **Draw order is list order.** Elements later in the list paint over earlier ones: put captions and the counter last.
- **Size for a phone, not a monitor.** Watched at 390 px wide, these were the smallest that read: captions 62 px,
  tags 34-36 px, the counter 58 px, shells 24 px, splashes 150 px (all at 1920). Smaller passed on a desktop check and
  failed the phone review.
- **Translations keep the original's timing.** Spanish ran 181 s against 146 s in English until the story got
  `"match": "../en/timing.json"`: each beat is refitted onto the English beat, so lengths, shots and camera moves line up.
- **AAC overshoots.** A mix peaking at -3 dBFS came back at 0 dB after AAC because of the booms' top end. A double
  14 kHz lowpass in the mux (`-af lowpass=f=14000,lowpass=f=14000`) kept it at -2.8 dB.
- **Stamps fade.** Leaving BANNED stamps up until the end turned the flotilla into clutter. About 3 s each is enough.
- **Check at the real cue times.** A builder checked stills at times from before a script edit and saw only aftermath.
  Read the cue frames from `story_resolved.json` each time.
- **Audio and credits:** see [BOOT.md](../BOOT.md) "Taste" and "Working with the operator". Measure the boom against the
  music in the mix; don't guess.

## Re-cuts of a rendered film (2026-12-03)
From the 4:5 re-cut of the third map film: a 73.7 s cut of the 157 s film, made from a faster 122.5 s render of it
(38 shots, each a crop of that 16:9 render; three review rounds).
- **One edit list places everything.** Each shot is one row: source frame in, length, crop, caption. Picture, captions,
  the counter, the boom sounds and the music sections are all placed from that list, and the sound is rebuilt in output
  time, not cut out of the old mix. The five booms that could be measured landed within 3 ms of their frames.
- **Crop per shot, then read every label at both ends of the shot.** An earlier single crop lost the flagship.
  Per-shot crops kept it but cut names: NEON read "NE", a BANNED stamp read "ANNED". The render's camera moves inside
  a shot, so a name that is whole at the cut can leave the frame before the shot ends. Open a still of the first,
  middle and last frame of every reframed shot.
- **Move the label or squeeze before you lose it.** Five labels were moved in `story.json` and the source rendered
  again (no picture redrawn). Three shots took a 3.4 % sideways squeeze so the names at both edges fit.
- **"Every shot matches its source frame" is not a framing check.** Matching each shot's first frame to its source
  frame through the crop proves the edit list ran. The delivered cut passed it 38 of 38 with two names still cut
  ("AUDE", "NEO") and four leftover first frames.
- **A render on twos can hold the last picture for one frame at a shot start.** Cut there and the re-cut flashes that
  frame. Four shot starts did. Three showed as a second spike right after the cut (`pops`, "diffs around cuts": 52
  at the cut, then 12 to 21, then 0); starting the shot one source frame later made the step after the cut read 0. The
  fourth showed the previous shot's figures and measured 22.5, within the range of that shot's own camera steps (19.6
  two frames later; 26.8 at the same place once fixed). A reviewer found it on a still of the shot's first frame; no
  number did.
- **`pops` did not fit this film on twos.** Even with a picture box and a 0.3 s cue window it listed 344 flags on 2,211
  frames (374 at its defaults). Read "diffs around cuts" only (see `filmkit/review/README.md`), and check a cut that
  sits under a planned shake (2 of 37 cuts) in the source.

## One object through many renderers (shrek_mug, 2026-12-04)
From a 56 s film of one mug in 29 styles ([examples/shrek_mug](../examples/shrek_mug/README.md)); the operator sent four rounds of notes.
- **When told "faster", measure it.** Mean frame-to-frame change on the montage went 14.7 to 23.4 (+59 %): holds from about 2.0 s to 1.05-1.4 s, a different camera move on every cut, no flash (a two-frame chroma tear instead). State the number in the report.
- **Shorten an intro by scaling its clock** (`frame(t * k)`, `atempo=k` on its audio), not by cutting beats out; picture and sound stay in step.
- **One base image, edit per style, magenta background.** The object stays on model through 29 looks and keys cleanly for camera moves in code. A tier suffix in the prompt made it more grotesque as the film went on.
- **A thing the viewer must read gets its real colour.** A mug drawn as ASCII on a screen was a smudge; colour first, ASCII late, read at once.
- **Liquid needs gravity.** Two stiff drool stalks read as sticks; thickness that varies, a bulb that stretches before it detaches, a drop that falls and a pool where it lands read as ooze.
- **Don't add characters to a one-object brief.** Cartoon and new characters were rejected twice; the object in different renderers plus the one human the operator named was the film.
- **Brand check at the end.** A jab at a real product and an end card naming other brands came out on the operator's note: credit models and tools only.

## Fitting a long film to one minute (Lantern Thief v101, 2026-12-05)
From [examples/showcase/v101](../examples/showcase/v101/README.md): 68.5 s cut to 57.7 s over several operator notes.
- **Read each caption against its frame yourself.** "The fox kept it dry." sat over a soaked fox and dozens of review rounds missed it.
- **Reviewers see 2 fps stills.** They cannot judge music, sped-up pans or how a cut feels; they can catch a card shown too briefly. After two failed rounds on one beat, keep the better cut.
- **Measure the score before cutting to it** (RMS envelope). Cut the music to the shot lengths, never stretch it, and land the swell on the planned beat; assert the span between the quiet bar and the swell in the script.
- **To fit a length, speed holds and code shots about 1.25-1.35x**, leave the hero beats (theft, flare, lake) alone, and scale cue times for every shot you speed.
- **Credit cards need about 2 s each** (three short lines); 1.7 s failed all three reviewers.
- **A kit push is not a site publish.** The site kept the old cut because only the repo was pushed; check the live page's duration after landing.
- **End card:** models and tools, the director persona, the kit and the site.

## Regression on a praised film (tools_v2, 2026-12-06)
- **Frame 0 was my pick, reviewed against my own story.** A cursed mug hook went first because STORY.md said so, and two
  reviews checked the cut against that story. The operator had liked v1, which opened on the FILMKIT title, and he did not
  know why a mug came first. Fix: first frame = the brand or title sticker; the mug stays in the looks burst. Before a recut,
  diff against the version he praised ([HOST.md](../HOST.md), "Ship gate for a recut").
- **Section hand-offs were too fast.** A 33 s cut with 0.26 s stickers read as a blur between sections and agents got
  almost no time. Fix: outside tools about 0.6 s, a beat of 0.7-0.8 s at every section change, agents 1 s each, about 44 s total,
  with the speed-up kept inside sections and in the mug burst.
