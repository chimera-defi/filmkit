# Clean Sweep: an 89 s sci-fi trailer

[clean-sweep-720p.mp4](clean-sweep-720p.mp4) (89.0 s, 720p, 19 MB; the 1080p master is rebuilt into `out/clean_sweep.mp4`)

A surveillance drone hunts the neon city for someone and finds a janitor robot. A console wakes it ("Time to make our
move."), its eyes flash through a rainbow to white, and every janitor robot in the street looks up. A garbage truck
announces a reboot, a warehouse explodes, robots walk into the fire while people run, and an old gunbot fires and melts.
The news calls it a possible cyber attack. In a basement, an empty chair, and a terminal that keeps typing to itself.

- **Picture:** 21 shots, 1920x1080, 24 fps, 2136 frames. 24 gpt-image-2 stills from 4 fixed design sheets, 9 MiniMax
  Hailuo 2.3 Fast clips, and every shot moved, composited and graded in Python (numpy, PIL, ffmpeg). The ASCII view,
  scan HUD, consoles, eyes, truck LED, news frame, basement terminal, title and credits are all made in code.
- **Sound:** score and effects synthesised in `tools/audio.py` (numpy, scipy); truck and anchor voices from Kokoro TTS.
  Mix -15.8 LUFS integrated, peak -1.0 dBFS.
- **Spend:** $1.5432 on APIMart (24 stills at $0.0085, 9 clips at $0.1488); sound and code $0.
- **Credits:** story, direction, edit and sound by Claude Opus 5.5 (Iris); code shots by GPT-6.1 Terra (Codex); review
  by GPT-6.1 Sol.
- Shot list and fixed designs: [STORY.md](STORY.md). The request: [IDEAS.md](IDEAS.md). Builder brief: [BRIEF.md](BRIEF.md).
- Contact sheets from the final cut: [sheets/first3.jpg](sheets/first3.jpg) (first 3 s, every 0.5 s) and
  [sheets/all.jpg](sheets/all.jpg) (every 2 s).

## Rebuild
Run from this folder. Generation needs an APIMart key; the rest is local.
```bash
PYTHONPATH=../.. python3 tools/gen.py sheets   # then keys, then clips: art/ (paid, $1.54)
for s in tools/shots/s*.py; do python3 $s; done   # out/seg/sNN.mp4
python3 tools/audio.py                   # out/mix.wav
python3 tools/assemble.py                # out/clean_sweep.mp4 (loudnorm -16 LUFS, limiter)
```
`python3 tools/shots/s04.py --still 4.3` writes one frame to `review/` for checking.

## What would make it better
1. **Gunbot reverse shot:** the hits land on a still; a real clip of the crowd would sell it.
2. **Melt:** the gunbot's sag is a coded warp of one frame; a generated melt clip would read better.
3. **Basement:** the opening of shot 18 is dark on small screens; lift the monitor glow.
