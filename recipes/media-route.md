# Pictures, clips and music from code, and Flow files from the Mac (`filmkit.gen.media`)

One command per need; each delivery appends a line to `DIR/media.log`. No browser, no agent clicking.

```bash
python3 -m filmkit.gen.media still "PROMPT" --out DIR [--name N] [--size 16:9]            # gpt-image-2
python3 -m filmkit.gen.media clip  "PROMPT" --out DIR [--image first_frame.png] [--seconds 3] [--res 360p]   # gemini-omni-1.2-flash
python3 -m filmkit.gen.media music "PROMPT" --out DIR [--name N]                           # flowmusic (Lyria 3.5)
python3 -m filmkit.gen.media collect --out DIR --since 'YYYY-MM-DD HH:MM:SS' --n 2 --wait 120   # Flow files from FlowDrop
# DELIVERED 2026-12-05 14:00:05 still gpt-image-2 task=task_01M9... cost=0.0085 2281713B sha256=ee1870205565 DIR/still_paperboat.png
```

A paid call needs `DIR/BUDGET` (`dollars=6 calls=40`) and is refused before it is sent when it would overrun; the same call twice returns `CACHED` (`--fresh` pays again). See `cheap-first.md`.

Key: `~/secrets/apimart_api_key` (APIMart, the route the rest of the kit uses). Check the balance first:
`GET /v1/user/balance` (402 when out).

## Measured 2026-12-05 (one call each, cost = balance delta = the task's `cost`)
| need | model | cost | time | result |
|---|---|---|---|---|
| still, 16:9 | `gpt-image-2` | $0.0085 | 20 s | 2.3 MB PNG, looked at |
| clip, 3 s, 360p, first frame from the still | `gemini-omni-1.2-flash` | $0.057 (about $0.019 a second) | 36 s | 640x360 h264 + aac, 3.0 s, frame 0 vs 2.6 s differ (mean abs diff 4.8 of 255) |
| same clip, 720p | `gemini-omni-1.2-flash` | $0.168 ($0.056 a second) | - | 1280x720 h264 + aac, 3.0 s |
| music | `flowmusic`, version `lyria-3.5` | $0.06 a track | 48 s | 181.8 s WAV, 35 MB |

- `clip`: 3 to 15 s. Measured 720p: 3 s cost $0.168 ($0.056 a second), 2.95x the 360p rate ($0.019 a second). 8 s at 720p is
  about $0.45 (estimate: rate x 8, not a call). Flow's Veo 3.1 Lite plan credits are cheaper per film clip (10 credits, about
  $0.25 for 4 to 8 s at 720p); use `media clip` when nobody can click. The default is 360p: say `--res 720p` for a film.
- Spend: `media` appends `TAG<TAB>model<TAB>cost<TAB>note` to `DIR/cost.log` (the kit's cost log format) and enforces `DIR/BUDGET`, not
  the `Gen` spend cap; check the balance (`GET /v1/user/balance`) first.
- `music`: APIMart ignores `length` (asked for 10 s, got 181.8 s at the same $0.06). Trim with ffmpeg. Instrumental
  wording goes in the prompt.
- Same engines as Flow (Lyria is Flow Music's model, Omni is Flow's newest video model), billed in dollars, not Flow credits.

## Flow's own plan credits (Veo 3.1 Lite in the Flow web app)
Still a browser job: `python3 -m filmkit.gen.flow` drives the green-profile Chrome. The files reach the host through
FlowDrop (`~/FlowDrop` on the Mac to `~/drop-inbox`, about 60 s) instead of by hand:
`FLOW_INBOX=~/drop-inbox`. After the worker ends, `flow.py` waits up to `FLOW_WAIT` s (default 180) for the files and pairs the
k-th finished clip with the k-th arrival (arrival time is not click time). If the arrival count differs from the DONE count, no
clip is named by guesswork: it prints `COUNTS DIFFER: ...`, every clip prints `FAILED: no inbox MP4`, and the files stay in the inbox for `media collect`.
One-time Mac setting that makes it automatic: green Chrome profile, Settings, Downloads, Location = `~/FlowDrop`, "Ask where
to save" off. Every download in that profile then goes to the host.
The extension cannot open `chrome://settings` ("Can't interact with browser-internal or unparseable URLs. Navigate to a web page first."), a native
folder picker is out of its reach, and the host has no way to run a command on the Mac, so this setting is a one-time hand step.
Tested 12-05 14:32 CET: one real clip (Veo 3.1 Lite, 8 s, 10 credits) downloaded in the green Chrome; nothing reached the host in 5 min.

## Not used, and why
- Gemini API key `~/secrets/gemini_api_key`: free tier, every image, video and music model answers 429 with limit 0;
  Veo 3.1 was shut down in the Gemini API on 2026-10-22 (404). Paid prices are higher than APIMart's ($0.067 a 1K image,
  $0.08 a song).
- Flow share links (anyone with the link: outward publishing) and unofficial Flow CLIs or MCP servers (a private Google API on the
  operator's account).
