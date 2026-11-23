# Pending docs C: review tools (pops, continuity, cues)

All take a rendered video (cues: video or wav) plus the timeline JSON. Frames are read through an ffmpeg rawvideo pipe at
reduced width (480 px gray for pops, 320 px rgb for continuity). Frame times use the video's own frame rate; the timeline
supplies seconds only (cut 10's timeline says fps 60 but the video is 30 fps).

## pops: one-frame jumps (pose swaps)
`python3 -m filmkit.review.pops VIDEO --timeline T.json [--box x,y,w,h] [--only id,id] [--k 3] [--floor 1] [--json o.json] [--strict]`
- Mean abs diff of consecutive frames. A frame is flagged when diff > max(k x median of its +-20 neighbours in the same
  shot, floor). Cut frames are excluded and instead listed (3 frames each side). A 5 fps pass (frames 0.2 s apart) is printed
  to catch slow jumps. Exit 0 always; `--strict` exits 1 if anything is flagged.
- `--box` (1080p px) restricts the diff to a region. Use it for character pops: a pose swap in a 1920x1080 frame moves ~2% of
  the pixels and vanishes in the whole-frame mean. Pair it with `--only` because the box is only valid for the shots that show
  the character in it.
- Reading flags: a decaying series every 3rd frame after a jump is the character settling on 3s, not extra pops. Intentional hits
  (stamp press), post-cut settles and camera moves also flag; look at the frames.

## continuity: palette drift between shots
`python3 -m filmkit.review.continuity VIDEO --timeline T.json [--allow id,id] [--crops c.json --sheet out.jpg] [--json o.json]`
`python3 -m filmkit.review.continuity VIDEO --every 1`   (no timeline: per-slice stats, no flags)
- Per shot, 6 frames from inside the shot (0.25 s off each edge): mean luma, mean saturation (HSV), median Lab a*, b*,
  luma 5th/95th percentile (black/white point). Adjacent deltas above LIM flag unless the incoming shot is in `--allow`.
- Defaults luma 0.10, sat 0.15, a* 8, b* 20, black 0.10, white 0.10 are set from the reference's own shot-to-shot spread
  (ref.mp4 cuts move b* by up to 28, luma 0.13, sat 0.14), so they flag only moves larger than normal cutting does.
- crops.json = {"boy": [[t,x,y,w,h],...]}; `--sheet` writes one row per name at a common height with time labels.

## cues: audio onset vs timeline cue
`python3 -m filmkit.review.cues MEDIA --timeline T.json [--window .3] [--fps 30] [--tol 3] [--floor .5] [--json o.json]`
- Audio to mono 16 kHz, 10 ms hop log-energy, positive difference. Per cue, the strongest onset within +-window; offset in
  frames at --fps; PASS if |offset| <= tol frames; "no onset" if the strongest is below --floor (soft sounds).
- Strongest-in-window can latch onto a louder neighbouring sound (e.g. bell_land picks the beetle_land landing 0.2 s earlier);
  read the onset time column, not just the status.

## Tests
`tests/test_review_tools.py`: synthetic jump frame flagged and clean video not; colour change flagged unless allowed; wav clicks
at known times give offsets of at most 1 frame, silent cue gives "no onset".
