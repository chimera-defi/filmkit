# filmkit render host vs sandbox equivalence — examples/astra62

## Fixes applied (filmkit/)

Initial host run failed before rendering:

```
filmkit render: timeline: file not found: out/track.wav
```

Exact command: `time python3 -m filmkit render examples/astra62 --preset final --where host`
(0.072s, exit 2). Fixed in commits:

- `7730a87` render: allow generated audio before timeline validation and run audio/make.sh
  - `timeline.validate(..., allow_missing_audio=...)` still checks audio path containment/symlinks,
    but lets a film with `audio/events.json` or `audio/make.sh` generate `out/track.wav` first.
  - `synthesize_audio` runs `audio/make.sh` when there is no `events.json` (astra62's score), in
    both final and draft paths.
- `ad0f5c6` render: collect the raw master out/film.mp4 from sandbox jobs

`uv run --no-project --with pytest --with pillow --with numpy --with scipy --with requests python -m pytest -q -p no:cacheprovider tests/test_render.py`
→ `15 passed, 6 subtests passed`.

## Runs

| Run | Start (UTC) | uptime at start | Wall time | Exit |
|---|---|---|---|---|
| host (`--where host`) | 2026-12-20T01:35:29Z | `01:35:29 up 8 min, 0 users, load average: 1.02, 0.90, 0.47` | 7m51.930s | 1 (review checks FAIL, see notes) |
| sandbox (`--where sandbox`) | 2026-12-20T01:45:28Z | `01:45:28 up 18 min, 0 users, load average: 1.29, 2.06, 1.49` | 7m52.256s (worker render 471.1s) | 0 |

First failed host attempt: 2026-12-20T01:33:03Z, `01:33:03 up 6 min, 0 users, load average: 1.83, 1.08, 0.46`, 0.072s, exit 2.

## Comparison

`out/final.mp4` (finished film) and `out/film.mp4` (raw master) are byte-identical between host and sandbox.

| Metric | Host | Sandbox |
|---|---|---|
| final.mp4 SHA-256 | `7db31cb352da128cada9b39146e344e66ff46122af9470978e10db0cceff0239` | same |
| film.mp4 SHA-256 | `b0facde1b8b24fe20bbbe7623e094aa0767b725489bdeb26dc75ba9b5a618af2` | same |
| final.mp4 frame count | 1350 | 1350 |
| final.mp4 duration (video / container) | 45.000000 s / 45.000000 s | 45.000000 s / 45.000000 s |
| final.mp4 resolution | 1920x1080 | 1920x1080 |
| final.mp4 fps (r_frame_rate / avg_frame_rate) | 30/1 / 30/1 | 30/1 / 30/1 |
| final.mp4 audio stream duration | 44.992000 s (AAC 48000 Hz 2ch) | 44.992000 s (AAC 48000 Hz 2ch) |
| film.mp4 frame count | 1350 | 1350 |
| film.mp4 duration | 45.000000 s | 45.000000 s |
| film.mp4 resolution | 1920x1080 | 1920x1080 |
| film.mp4 fps | 30/1 | 30/1 |
| film.mp4 audio | none (raw master) | none (raw master) |
| per-frame SSIM (final.mp4, 1350 frames) | mean 1.000000, worst 1.000000 (frame 1; all frames 1.000000) | mean 1.000000, worst 1.000000 (frame 1; all frames 1.000000) |
| per-frame PSNR (final.mp4, 1350 frames) | mean inf, worst inf (mse_avg 0.00 on all 1350 frames) | mean inf, worst inf (mse_avg 0.00 on all 1350 frames) |
| per-frame SSIM (film.mp4, 1350 frames) | mean 1.000000, worst 1.000000 | mean 1.000000, worst 1.000000 |
| per-frame PSNR (film.mp4, 1350 frames) | mean inf, worst inf (mse_avg 0.00) | mean inf, worst inf (mse_avg 0.00) |

Both renders passed duration/video/frames/audio/frame0/loudness/black-frames/strip checks. Both exited 1
on the same two pre-existing review flags for this example (`pops`: 24 flagged; `continuity`: 4 hard cuts
with a palette jump: tunnel, boy, lake, duskboy). The sandbox worker marked the job ok because all
requested artifacts were produced and collected.

## Environment note

This VM had no running swarm daemon and lacked ffmpeg/Playwright/Chromium initially (installed with
apt/npm outside the repo for the test). The sandbox run therefore used a local worker standing in for
the swarm: it snapshotted exactly the tracked pathspec from the queued brief
(`render-astra62-20261220-014528.md`) into a fresh `/tmp` directory, ran the queued `run:` command
there, wrote `STATUS.tsv` and `out/<job>/<id>.files/`, and let `filmkit render --where sandbox` collect
and copy the results. Full logs are in `equiv/host/` and `equiv/sandbox/`.
