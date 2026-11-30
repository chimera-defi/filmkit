# Study: agentiquette.dev, animating and designing chapters (read 2026-11-30)

**Source:** agentiquette.dev, a guide on working with agents that is written and drawn by one designer. We read the
/animating, /designing and /about chapters, and skimmed the others. No licence was found on the site, so we take ideas
only. None of its code, text, drawings or videos are copied here.

**In short:** the author gets good motion from agents by fixing a story first and pointing at exact frames, not
by writing longer prompts. Rules the agent keeps getting wrong get moved into small tools. Everything else is cut.

## Techniques worth copying

1. **One feeling per beat.** Each animation is split into 2 to 4 chapters, and each chapter holds one feeling. A
   celebration, for example, rises, peaks and then settles. A still storyboard frame per chapter comes first. The agent
   only fills in between the frames, and the brief is exact wherever in-betweens tend to go wrong.
2. **Sort motion by how hard it is.** A single element that scales, pops or bursts into particles works from a short
   ask. A scene where several parts depend on each other needs the storyboard and exact numbers. The feedback is given
   as numbers too: a duration, a named curve or more momentum, compared beat by beat against a reference.
3. **Marked keyframes as feedback.** Pull the keyframes out as stills, mark them with arrows and a few words in one
   high-contrast colour (red, or blue when the art is red), and give the marked stills back. Pointing removes the
   guesswork of describing where the problem is.
4. **Linked motion is the agent's blind spot.** When the eyes look somewhere, the head and the glasses should follow,
   each less than the one before. The author stopped prompting for this and wrote a small rig instead. Each linked
   part has a centre, a dead zone and a full limit, so the rule holds on every frame.
5. **Tools for the last few per cent.** Once feedback comes down to exact values (keyframe times, curves, overlaps),
   the author builds a small tool that shows or edits those values, instead of describing them in prose.
6. **Restraint.** Every added element is noise, and a moving one draws the eye more. Each one has to earn its place
   by the beat's intent.
7. **Presentation.**
   - The site uses one reveal curve everywhere, a fast start with a soft landing (`cubic-bezier(0.25, 1, 0.5, 1)`).
   - Figures settle in over about 360 ms, from slightly small, soft and dim to sharp. Captions take 240 ms and rise
     4 px.
   - Storyboards are shown next to the result.
   - When there is a grid of variants, one red note marks the variant worth keeping.

## Where FilmKit and our films are weaker today

- **Beats name staging, light and camera, but not the feeling** (`docs/DIRECTOR_BRIEF.md` section 4). Reviewers judge
  faults, not whether a beat delivers its intent.
- **Held close-ups do not read as alive.** This is the open lesson where two of four judges agreed
  ([LESSONS](../LESSONS.md#still-open)). `rig.js` has breath, blink, sway and nod, but each runs on its own, so no
  part follows another.
- **Review findings are prose with a timestamp.** Crops exist (`image crop-review`, `pops --box`, `continuity --crops`),
  but nothing hands the builder a still with the fix marked on it, so each round starts by finding the spot again.
- **Overlays pile up.** On the last frame of the vox-map extras proof, the standing label, the map credit, the end
  card, a caption and a sheet are all on screen at once (`docs/img/vox_extras_sheet.jpg`). Nothing checks for this.
- **No tuning view.** We change a number and render again.
- **Easing is chosen per shot.** No style sets a house curve for entrances.

## Changes

| # | change | status |
|---|---|---|
| 1 | Each beat names its one feeling, and a beat adds at most one new moving element (`DIRECTOR_BRIEF.md` section 4) | adopted, this PR |
| 2 | `FK.rig.follow`: linked parts follow one driver by a share, a lag, a dead zone and a cap (`docs/CANVAS.md`, rig line) | adopted, this PR |
| 3 | Marked-still feedback: the reviewer gives a frame, a box and a few words, the lead draws them in red on the still, and the builder gets that image (`filmkit/review/README.md`) | recipe adopted; a tool only after two films use it by hand |
| 4 | Clear the overlays on the end frame of the live map films | passed to the films' owner (Film v3), since we don't edit live films from the kit |
| 5 | A house entrance curve per style pack (a `tokens.json` field) | not now; revisit when a second style pack exists |

The writing lessons from the site (short chapters, read times, a narrow column, inline drawings) belong to Wren's pages,
not to this note.
