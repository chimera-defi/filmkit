# astra62

final render: 1920x1080 at 30 fps, 1350 frames, 45 s
- engine: canvas, where: host, scale: 1 (native 1920x1080)
- renders: 1
- timings: prep 0.1s, render 169.6s, audio 11.0s, finish 213.9s, checks 67.9s, total 462.5s

## Checks
- PASS duration: 45.000s of 45s
- PASS video: h264 yuv420p 30.00fps 1920x1080 (expected h264 yuv420p 30fps 1920x1080)
- PASS frames: 1350 frames (expected 1350 at 30fps)
- PASS audio: aac 48000Hz 2ch (expected aac 48000Hz 2ch)
- PASS frame0: mean=155.4 std=36.5
- PASS loudness: -16.0 LUFS (target -16.0 ±2.0)
- PASS black frames: 0 outside the planned fades
- FAIL pops: 24 flagged at [13.633, 13.667, 13.7, 13.733, 13.767, 18.233, 18.267, 18.3]
- FAIL continuity: 4 hard cuts with a palette jump: ['tunnel', 'boy', 'lake', 'duskboy']
- INFO scan: 45.0s, first/rest motion 0.5, 0 flash candidates, still from []
- PASS strip: review/strip.jpg

## Files
- out/final.mp4
- out/final_720p.mp4
- out/poster.jpg
- review/checks.json
- REPORT.md
- review/strip.jpg

## Open questions
- pops: 24 flagged at [13.633, 13.667, 13.7, 13.733, 13.767, 18.233, 18.267, 18.3]. Look at the output around it.
- continuity: 4 hard cuts with a palette jump: ['tunnel', 'boy', 'lake', 'duskboy']. Look at the output around it.
