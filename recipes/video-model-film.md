# Realistic footage and recurring characters with video models

**Use it when a film needs real motion everywhere (live-action looks, people, handheld camera), or the same character
across many clips.** Code still does the cut, the titles, the sound and the checks. Cost: $0.15-0.60 a clip on APIMart,
or about $0.25 a clip in Google Flow plan credits.

## Pick the route
| need | route | cost a clip | notes |
|---|---|---|---|
| realistic clip from a still you approved | `Gen().video(tag, prompt, image=still)` | $0.15 (Hailuo, 6 s) to $0.60 (veo3.1-fast, 8 s) | `route.video_plan` picks the cheapest model at quality 4.0+; pin a model with `model=` |
| best motion on hard action | `Gen().video(..., model="seedance-2.5")` | $1.74 (8 s) | top quality on our bench (4.5) |
| the same character in many clips | Flow, Ingredients mode: `[ingredients /abs/sheet.png]` | 10 credits (~$0.25) | the sheet is the only reference; two sheets for a two-shot |
| a clip from start and end frames | Flow, `[frame /abs/a.png /abs/b.png]` | 10 credits | when the shot must land on a set frame |
| no key and no plan credits | stills with code camera moves (`filmkit.cut.render`) | $0 | a still with a slow push often reads as well as a clip |

Model data: `filmkit/gen/models.json`; full table `python3 -c "from filmkit.gen import route; print(route.table('video'))"`.
Video bench: 15 image-to-video models compared, in the README's pages table.

Defaults: let `route.video_plan` pick the cheap first try. Use `seedance-2.5` at 720p for face or hand shots,
or when the cheap clip fails. This comes from `research/video-model-bench` and is a small sample.

## Steps
1. **Stills first.** Make every opening frame as a still (`filmkit image gen PROMPT OUT --route flare` for photoreal
   faces, or `skills/chatgpt-images` at $0) and look at all of them before paying for any clip.
2. **For a recurring character,** make one character sheet (front, side, back; outfit named), then use it as the only
   Flow ingredient for every clip of that character (`skills/google-flow`).
3. **Generate under a cap.** `Gen(cap=3.0)` refuses a call that would pass the cap; Flow takes `--credit-cap`.
4. **Check drift on every character clip:** `python3 -m filmkit.review.drift sheet.png clip.mp4 drift.jpg` makes a
   sheet | 1 s | 4 s | 7 s board and prints the 7-feature card. "Held" = 12 of 14 or more with no 0.
   Have a second reviewer score from their own frames: one rater ran 3-4 points high on a close-up.
5. **Cut in code.** List the clips in a `timeline.json` (`"clip": "flow/wave.mp4"` per shot) and run
   `python3 -m filmkit.cut.render timeline.json out/film.mp4`. Titles, captions and overlays can go on top with the
   canvas compositor (`FK.clip` plays a clip as a layer, docs/CANVAS.md).
6. **Sound in code:** `filmkit.cut.audio` for cue effects, `filmkit.cut.loud` for -16 LUFS.

## Prompt rules that held (Flow Ingredients, 10 clips, two characters, 2026-11-30)
- Light the set, not the character, and name the outfit in every prompt. With both, the flat fill held in 6 of 6 clips.
- Eyes drift first. Say the eye style ("dot pupils, no coloured irises"); that fixed the redo.
- Keep the whole character in frame. Extreme close-ups and distant walk-ins drifted (hair tint, build, age).
- Two characters: "they never cross, overlap or pass each other". The first two-shot redo without it overlapped.
- Ask for a plain set. "No on-screen text" alone still gave gibberish lettering on background screens.
- No similes with objects. "Hands apart and together like playing an accordion" drew an accordion. Describe the motion itself.
- Say "no dialogue, no speech" in every prompt when the film has no voice; the clip audio is dropped in the cut anyway.
- One output per prompt and no retries by default: a redo is a new data point, not a replacement.

## Shots with several references
From the [Mirage breakdown](../docs/breakdowns/mirage.md); taken from the authors' log, not yet tested on our routes.

- These are for Seedance takes that accept many references. The Flow Ingredients route keeps its single character sheet.
- Attach a sheet for each character and key prop in the shot, plus one location reference. Attach nobody else: an unused
  face sheet can leak onto another character.
- A changed prompt gets one take. Run more once that take shows the change worked.
- Draft small and print only the picked take.
- Write screen direction into every cut ("she always faces left toward him").
- Describe the look you want. Naming an unwanted visual ("no scar") can bring it in. This is about things in the picture: the
  "no dialogue", "never cross" and "no coloured irises" lines above held in our own tests and stay.
- After a scripted run, compare the prompt stored with the job against your file.
- Tell every session which odd details are deliberate.

## What this route is not for
Rigid things (rails, wheels, walls) and exact choreography: code them over a plate (`recipes/rigid-vehicle.md`,
`recipes/walk-cycle.md`). A video model morphs what should stay rigid.
