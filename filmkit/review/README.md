# filmkit/review: evidence and reviewers

Reviewers judge strips, not the playing video, so the strips are the evidence. Read-only reviewers, same prompt, three models, a stop rule: see `recipes/cut9-method.md`.

| tool | use |
|---|---|
| `strip.py ref.mp4 cut.mp4 out.jpg` | reference vs cut, whole film, stacked: rhythm and palette order |
| `strip.sh in.mp4 t0 t1 fps out.jpg [cols] [w]` | one window with timestamps burned in; 2 fps for the whole film in 11 s chunks, 4-6 fps for a beat, 10-30 fps for a single action |
| `camcheck.py in.mp4 timeline.json out.jpg` | first | last frame of every shot with a grid; a fixed background feature on different cells means the camera moved |
| `same.py A B --times 1,2 [--map tA:tB]` | port parity: mean abs RGB diff of frames of two videos or stills; exit 1 above `--tol` |
| `pops.py film.mp4 --timeline t.json` | one-frame pops: frame-diff series, cuts must spike, dissolves must not, any other spike is a POP; `--dense`, `--crop`, `--sheet` |
| `pops.py ... --fps 30 --k 1.7 --floor 3 --near 0.2` | preset for stepped takes ("on threes") and camera laws that travel in a few frames; `--near` moves flags within that many seconds of a timeline cue to an EVENTS list (a stamp hit is not a pop) |
| `cues.py track.wav timeline.json` | audio onset vs timeline cue time; `--stills film.mp4 dir` adds the picture at each cue |
| `continuity.py film.mp4 timeline.json boxes.json --out dir` | Lab drift per shot group and per crop set (delta E), contact strips |
| `blind.py spec.json --out dir --reviewers a,b` | blind strip packs: shuffled labels per reviewer, no names or times, key in `KEY.json` |
| `review_tmpl.txt` | one reviewer prompt with `{STORY}`, `{REFERENCE_NOTES}`, `{CHECKLIST}`, `{PREVIOUS_FINDINGS}`, `{IMAGES}`; fill with sed or Python, save as `rN_prompt.txt` |
| `reviewers.sh N prompt.txt [dir]` | launch haiku, opus, fable in the background; `reviewers.sh N --done [dir]` prints each verdict |
| `python3 -m filmkit.review.pops VIDEO --timeline T [--box x,y,w,h] [--only ids] [--k 3] [--strict]` | one-frame jumps: consecutive-frame mean diff above k x the local median of its shot; cut frames listed, not flagged; a 5 fps pass for slow jumps. Use `--box` + `--only` for a character (a pose swap moves ~2 % of a 1080p frame) |
| `python3 -m filmkit.review.continuity VIDEO --timeline T [--allow ids] [--crops c.json --sheet o.jpg]` | per shot luma, saturation, Lab a*/b*, black and white point; flags adjacent jumps above limits set from the reference's own cuts unless the incoming shot is in `--allow`; crop sheet one row per character |
| `python3 -m filmkit.review.cues EFFECTS.wav --timeline T [--swell ids] [--tol 3]` | per cue, the nearest audio onset above the floor within the window; PASS within tol frames. Run on the effects stem (music onsets mask cues); `--swell` cues (fade-ins) are listed, not scored |

Evidence set per render (cut 9 used all of it; the film-specific scripts were `mkstrips.sh`, `mkbreath.sh`, not ported):
- Whole film at 2 fps in chunks, plus the reference's strips of the same beats.
- Every cut boundary: last frame before | first frame after, side by side (loop over `timeline["shots"]`, same code as camcheck).
- Crops at 8 fps for what is small: a sleeping animal, legs on pedals, a hand.
- Locked-camera evidence for subtle motion (breathing, an ear flick): render the shot with its camera move removed and add a 20 px grid, so a few pixels of motion can be read against a fixed background.
- 10-30 fps strips for a single action (a landing, a blink, a bite). Reviewers asked for these whenever 2-4 fps could not settle a point.
- Full-resolution stills of each hard beat.
Name files `TAG_*.jpg` per round so a reviewer never reads last round's image.

## Blind ranking of several cuts (cut 11 lessons)
- `blind.py` packs are the whole evidence: reviewers read only their pack folder; `KEY.json` stays with the lead.
- Beat strips at 4 fps hide in-betweens: a take that was fixed from stepped to smooth looks the same as before. Give
  every seam its own strip at the film's frame rate (30 fps, about half a second).
- A fast camera move reads as "the background morphs" on a strip. If two reviewers say so, the move is too fast for the
  shot (cut 11's ride went from zoom 1.7 -> 1 in 2.3 s to 1.35 -> 1 in 3.5 s); the grammar skill's 5-8 % a second holds.
- Measure the judges: put one cut in the spec twice under two names. A reviewer that scores the twins more than a
  point apart, or praises in one what it faults in the other, is noise on that criterion; report it, do not hide it.
- `pops.py` at the default `k 3` misses stepped motion under a moving camera (ratio about 2); run the preset on an
  older cut with a known defect first. It does not see a swap when a large moving object shares the crop.
- At 5 fps the "cuts must spike" ratio fails on shots with large motion inside the shot: read the cut differences
  (above 50 on 0..255 is a cut), not the PASS/FAIL column.
