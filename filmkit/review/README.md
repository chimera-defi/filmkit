# filmkit/review: evidence and reviewers

Reviewers judge strips, not the playing video, so the strips are the evidence. Read-only reviewers, same prompt, three models, a stop rule: see `recipes/cut9-method.md`.

| tool | use |
|---|---|
| `strip.py ref.mp4 cut.mp4 out.jpg` | reference vs cut, whole film, stacked: rhythm and palette order |
| `strip.sh in.mp4 t0 t1 fps out.jpg [cols] [w]` | one window with timestamps burned in; 2 fps for the whole film in 11 s chunks, 4-6 fps for a beat, 10-30 fps for a single action |
| `camcheck.py in.mp4 timeline.json out.jpg` | first | last frame of every shot with a grid; a fixed background feature on different cells means the camera moved |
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
