# filmkit/review: evidence and reviewers

Reviewers judge strips, not the playing video, so the strips are the evidence. Read-only reviewers, same prompt, three models, a stop rule: see `recipes/method.md`.

| tool | use |
|---|---|
| `strip.py ref.mp4 cut.mp4 out.jpg` | reference vs cut, whole film, stacked: rhythm and palette order |
| `strip.sh in.mp4 t0 t1 fps out.jpg [cols] [w]` | one window with timestamps burned in; 2 fps for the whole film in 11 s chunks, 4-6 fps for a beat, 10-30 fps for a single action |
| `camcheck.py in.mp4 timeline.json out.jpg` | first | last frame of every shot with a grid; a fixed background feature on different cells means the camera moved |
| `same.py A B --times 1,2 [--map tA:tB]` | port parity: mean abs RGB diff of frames of two videos or stills; exit 1 above `--tol` |
| `blind.py spec.json --out dir --reviewers a,b` | blind strip packs: shuffled labels per reviewer, no names or times, key in `KEY.json` |
| `review_tmpl.txt` | one reviewer prompt with `{STORY}`, `{REFERENCE_NOTES}`, `{CHECKLIST}`, `{PREVIOUS_FINDINGS}`, `{IMAGES}`; fill with sed or Python, save as `rN_prompt.txt` |
| `reviewers.sh N prompt.txt [dir]` | launch opus, sonnet, haiku in the background (`FILMKIT_REVIEWERS` overrides); `reviewers.sh N --done [dir]` prints each verdict |
| `python3 -m filmkit.review.pops VIDEO --timeline T [--box x,y,w,h] [--only ids] [--k 3] [--floor F] [--near S] [--json out] [--strict]` | one-frame jumps: consecutive-frame mean diff above k x the local median of its shot; cut frames listed, not flagged; a 5 fps pass for slow jumps. Use `--box` + `--only` for a character (a pose swap moves ~2 % of a 1080p frame). Every cut is checked too: a hard cut must spike, a dissolve or fade must not (`cuts: N of M as planned`). Preset for takes on threes and fast camera laws: `--k 1.7 --floor 3 --near 0.2`; `--near` moves flags within S seconds of a timeline cue to an events list (a stamp hit is not a pop) |
| `python3 -m filmkit.review.continuity VIDEO --timeline T [--allow ids] [--crops c.json --sheet o.jpg] [--de 15]` | per shot luma, saturation, Lab a*/b*, black and white point; flags adjacent jumps above limits set from the reference's own cuts unless the incoming shot is in `--allow`; crop sheet one row per character; with crops it prints the Lab distance (delta E) of each crop from the row's first and flags a row above `--de` |
| `python3 -m filmkit.review.cues EFFECTS.wav --timeline T [--swell ids] [--tol 3] [--require-all]` | per cue, the nearest audio onset above the floor within the window; PASS within tol frames. Run on the effects stem (music onsets mask cues); `--swell` cues (fade-ins) are listed, not scored unless `--require-all` (every cue must have an onset, exit 1 if not) |
| `python3 -m filmkit.review.drift SHEET.png CLIP.mp4 OUT.jpg [--times 1,4,7]` | character drift: the sheet beside the clip at three times, plus a 7-feature score card (2 same, 1 changed, 0 different); held = 12 of 14 or more with no 0 |
| `python3 -m filmkit.review.align SRC contacts.json [--fps 30] [--t0 S] [--tol 1.5] [--strips DIR] [--json o] [--strict]` | contact slip: prop box vs surface box, tracked by sub-pixel phase correlation (both follow, so camera moves cancel); `normal` deg keeps only the component off the surface (rolling along it is allowed); max, frame, mean, frames over tol; `--strips` writes a 1:1 crop of every frame per contact. SRC is an mp4 or a PNG dir |
| `notes.html` (`?film=path.mp4`) | static edit-notes page: play, pause, type a note, export timestamped JSON or text for the agent; [docs/EDIT_NOTES.md](../../docs/EDIT_NOTES.md) |

Evidence set per render (one film used all of it; the film-specific scripts were `mkstrips.sh`, `mkbreath.sh`, not ported):
- Whole film at 2 fps in chunks, plus the reference's strips of the same beats.
- Every cut boundary: last frame before | first frame after, side by side (loop over `timeline["shots"]`, same code as camcheck).
- Crops at 8 fps for what is small: a sleeping animal, legs on pedals, a hand.
- Locked-camera evidence for subtle motion (breathing, an ear flick): render the shot with its camera move removed and add a 20 px grid, so a few pixels of motion can be read against a fixed background.
- 10-30 fps strips for a single action (a landing, a blink, a bite). Reviewers asked for these whenever 2-4 fps could not settle a point.
- Full-resolution stills of each hard beat.
Name files `TAG_*.jpg` per round so a reviewer never reads last round's image.

## Marked stills: point, don't describe
- A reviewer gives each finding as a frame number, a box `x,y,w,h` and at most eight words. The lead draws the box
  and the words in one high-contrast colour (red, or blue on red art) on that frame's still, then gives the builder
  the marked stills with the finding list. The builder then knows where the problem is without searching for it.
- For linked motion (eyes and head, a hat on a nod), mark two frames: the driver's pose and the follower that lags or
  doesn't follow. The fix is usually `FK.rig.follow`, not a new prompt.
- Draw with Pillow (`ImageDraw.rectangle`, `ImageDraw.text`). It becomes a kit tool only after two films use it.

## Blind ranking of several cuts
- `blind.py` packs are the whole evidence: reviewers read only their pack folder; `KEY.json` stays with the lead.
- Beat strips at 4 fps hide in-betweens: a take that was fixed from stepped to smooth looks the same as before. Give
  every seam its own strip at the film's frame rate (30 fps, about half a second).
- A fast camera move reads as "the background morphs" on a strip. If two reviewers say so, the move is too fast for the
  shot (one ride went from zoom 1.7 -> 1 in 2.3 s to 1.35 -> 1 in 3.5 s); the grammar skill's 5-8 % a second holds.
- Measure the judges: put one cut in the spec twice under two names. A reviewer that scores the twins more than a
  point apart, or praises in one what it faults in the other, is noise on that criterion; report it, do not hide it.
  In one round all three judges saw that the twin's files were identical, so it measured little. Re-encode the twin's
  strips (other quality, 1 px crop) or it is only a check that the judge opened the files.
- A fix made after a blind round can add a defect: a dusk grade left an ungraded box behind the cat, where a
  clip overlay was drawn after the grade. After any new grade, open a still of every overlay in that shot.
- `pops.py` at the default `k 3` misses stepped motion under a moving camera (ratio about 2); run the preset on an
  older cut with a known defect first. It does not see a swap when a large moving object shares the crop.
- At 5 fps the "cuts must spike" ratio fails on shots with large motion inside the shot: read the cut differences
  (above 50 on 0..255 is a cut), not the PASS/FAIL column.
- One film animated on twos filled the flag list (344 flags on its 73.7 s re-cut with a picture box and a cue window,
  374 at the defaults). Read "diffs around cuts" instead: the fourth number is the cut and the fifth is the step out
  of the new shot's first frame. A fifth number of 12 to 21 where the fixed cut read 0 was a first frame left over from
  the previous picture. A shot that moves on its second frame reads high there too, so open the still:
  `docs/LESSONS.md`, "Re-cuts of a rendered film".
