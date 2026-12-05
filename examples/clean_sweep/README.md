# Clean Sweep: an 89 s sci-fi trailer

[clean-sweep-720p.mp4](clean-sweep-720p.mp4) (89.0 s, 720p, 18 MB; the 1080p master is rebuilt into `out/clean_sweep.mp4`)

A surveillance drone hunts a grey, rain-wet city for someone and finds a janitor robot. A console wakes it ("Time to make our
move."), it drops its broom, its eyes flash through a rainbow to white, and every janitor robot in the street looks up. A
garbage truck announces a reboot, a building explodes, people run while the robots walk into the smoke, burning robots come
out of a warehouse, and an old gunbot fires and melts. The news calls it a possible cyber attack. In an empty basement, a
terminal keeps typing to itself.

- **Look (v2, 12-05):** live-action, not game render. Every still is prompted as a frame from a film shot on an ARRI Alexa 35
  with anamorphic lenses and Kodak Vision3: overcast or motivated light, muted palette, grime, ordinary people. v1 used an
  "Unreal Engine 5 render" prompt and read as AI slop.
- **Picture:** 21 shots, 1920x1080, 24 fps, 2136 frames. 27 gpt-image-2 stills from 4 design sheets; 10 clips in the cut (4 Kling 3,
  4 Seedance 2.5 for the broom drop, gunbot, melt and fire, 2 MiniMax Hailuo 2.3 Fast); every shot moved, composited and graded in Python
  (numpy, PIL, ffmpeg). The drone chase, ASCII view, scan HUD, consoles, eyes, truck LED, news frame, basement terminal, title
  and credits are made in code.
- **Sound:** score and effects synthesised in `tools/audio.py` (numpy, scipy); truck and anchor voices from Kokoro TTS.
  Mix -16.0 LUFS integrated, true peak -0.8 dBFS.
- **Spend:** $8.67 on APIMart in all: v2 $6.90 in 39 calls against a $9.00 / 40-call budget, v1 $1.54, look probe $0.23.
  Per-shot table and the usage-API reconciliation: [SPEND.md](SPEND.md).
- **Realism check ([GATE.md](GATE.md)):** a blind gpt-6.1-sol read of frames from the cut, scoring each 1-10 for "reads as live-action footage".
  Same 8 frames: v1 3.9, v2 6.6; 12 frames including 4 code-heavy shots: 6.8. The remaining tells are in the generated
  motion: robot hands fused to broom handles, loosely built joints, and a game-cinematic look on the gunbot.
  A seedance retake of the broom drop (s07) scored 7/10 on hands against kling 5/10 and is in the cut.
- **Credits:** story, direction, edit and sound by Claude Opus 5.5 (Iris); code shots by GPT-6.1 Terra (Codex) and Claude
  Opus 5.5; review by GPT-6.1 Sol.
- Shot list and fixed designs: [STORY.md](STORY.md). The request: [IDEAS.md](IDEAS.md). Builder brief: [BRIEF.md](BRIEF.md).
- Contact sheets from the final cut: [sheets/first3.jpg](sheets/first3.jpg) (first 3 s, every 0.5 s) and
  [sheets/all.jpg](sheets/all.jpg) (every 2 s).

## Rebuild
Run from this folder. Generation needs an APIMart key; the rest is local. Calls skip any file already in `art/`.
```bash
PYTHONPATH=../.. python3 tools/gen.py sheets    # art/sheet_*.png (paid; v2 in all $6.90)
PYTHONPATH=../.. python3 tools/gen.py keys      # art/k*.png; k19b runs after k19, which it references
PYTHONPATH=../.. python3 tools/gen.py clips     # art/c*.mp4 (c12 is unused: s12 plays c12b)
mkdir -p art/vo
npx -y hyperframes tts "Error noticed in operating system. Running reboot." --voice am_adam --output art/vo/truck.wav
npx -y hyperframes tts "Breaking news. Across the city, janitorial robots have stopped working. The cause is unknown. Officials believe it was a cyber attack." --voice af_heart --output art/vo/anchor.wav
for s in tools/shots/s*.py; do python3 $s; done  # out/seg/sNN.mp4
python3 tools/audio.py                           # out/mix.wav
python3 tools/assemble.py                        # out/clean_sweep.mp4 (loudnorm -16 LUFS, limiter)
```
`python3 tools/shots/s04.py --still 4.3` writes one frame to `review/` for checking.

## What would make it better
1. **Robot hands and joints:** kling fuses fingers into broom handles. The s07 probe on seedance-2.5 lifted hands from 5 to
   7/10; the 4 robot-heavy kling clips left (c06, c09, c12b, c14) would cost $4.36 more at $1.089 per 5 s.
2. **Interactive light:** fire and muzzle flash light the robots less than they light the ground; a code pass that adds
   flicker light from the flame regions onto the figures would help the fire shots.
3. **Gunbot design:** its bevelled armour reads as a game cinematic; a plainer, industrial sheet would sell it better.
