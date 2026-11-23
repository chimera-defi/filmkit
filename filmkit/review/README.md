# filmkit/review: evidence and reviewers

Reviewers judge strips, not the playing video, so the strips are the evidence. Read-only reviewers, same prompt, three models, a stop rule: see `recipes/cut9-method.md`.

| tool | use |
|---|---|
| `strip.py ref.mp4 cut.mp4 out.jpg` | reference vs cut, whole film, stacked: rhythm and palette order |
| `strip.sh in.mp4 t0 t1 fps out.jpg [cols] [w]` | one window with timestamps burned in; 2 fps for the whole film in 11 s chunks, 4-6 fps for a beat, 10-30 fps for a single action |
| `camcheck.py in.mp4 timeline.json out.jpg` | first | last frame of every shot with a grid; a fixed background feature on different cells means the camera moved |
| `same.py A B --times 1,2 [--map tA:tB]` | port parity: mean abs RGB diff of frames of two videos or stills; exit 1 above `--tol` |
| `pops.py film.mp4 --timeline t.json` | one-frame pops: frame-diff series, cuts must spike, dissolves must not, any other spike is a POP; `--dense`, `--crop`, `--sheet` |
| `cues.py track.wav timeline.json` | audio onset vs timeline cue time; `--stills film.mp4 dir` adds the picture at each cue |
| `continuity.py film.mp4 timeline.json boxes.json --out dir` | Lab drift per shot group and per crop set (delta E), contact strips |
| `blind.py spec.json --out dir --reviewers a,b` | blind strip packs: shuffled labels per reviewer, no names or times, key in `KEY.json` |
| `review_tmpl.txt` | one reviewer prompt with `{STORY}`, `{REFERENCE_NOTES}`, `{CHECKLIST}`, `{PREVIOUS_FINDINGS}`, `{IMAGES}`; fill with sed or Python, save as `rN_prompt.txt` |
| `reviewers.sh N prompt.txt [dir]` | launch haiku, opus, fable in the background; `reviewers.sh N --done [dir]` prints each verdict |

Evidence set per render (cut 9 used all of it; the film-specific scripts were `mkstrips.sh`, `mkbreath.sh`, not ported):
- Whole film at 2 fps in chunks, plus the reference's strips of the same beats.
- Every cut boundary: last frame before | first frame after, side by side (loop over `timeline["shots"]`, same code as camcheck).
- Crops at 8 fps for what is small: a sleeping animal, legs on pedals, a hand.
- Locked-camera evidence for subtle motion (breathing, an ear flick): render the shot with its camera move removed and add a 20 px grid, so a few pixels of motion can be read against a fixed background.
- 10-30 fps strips for a single action (a landing, a blink, a bite). Reviewers asked for these whenever 2-4 fps could not settle a point.
- Full-resolution stills of each hard beat.
Name files `TAG_*.jpg` per round so a reviewer never reads last round's image.
