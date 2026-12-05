# Google Flow video clips in one batch (`filmkit.gen.flow`)

1. **What it gives (measured 2026-11-25, Google AI Plus plan):** `Veo 3.1 Lite` in the Google Flow web app (`https://labs.google/fx/tools/flow`) produces 8 s, 720p (`1280x720`) image-to-video clips for **10 Flow plan credits** (~$0.25/clip, $0.0316/s in plan credits, not an API bill — compared to $0.60/clip billed on ApiMart `veo3.1-fast` on 2026-11-26). Two bench runs (`boy`, `wolf`): 92 s and <= 56 s (median 74 s, 10 s polls), quality 3.5/5 (identity 4.5, motion 2.5, clean 3.5), small Veo watermark. Use it when plan credits are available and subtle motion is acceptable.
2. **Flow Music is a separate site:** `https://flowmusic.app` (Starter plan, same Google account, **separate sign-in**) runs Lyria 3.5 (~77 s for a 2:56 instrumental track; credit delta was not visible on the page). It is not driven by `filmkit.gen.flow`.
3. **Browser automation routes (choose the right one for your host):**
   - **Connected Chrome via Claude (`claude --chrome`):** `mcp__claude-in-chrome__*` tools only exist inside a `--chrome` session. Start interactive `claude` with `--chrome`, or run a one-off batch with `python3 -m filmkit.gen.flow REQUESTS --out DIR` (which passes `--chrome` to `claude -p --model haiku --effort low` automatically). Probe `list_connected_browsers` in order or set `FLOW_BROWSER=<id>`. If `select_browser` returns `"Claude in Chrome requires permission"`, stop and approve the browser prompt (never retry in a loop).
   - **Local Playwright-over-CDP:** works when Chrome runs on the same machine as the script (`--remote-debugging-port=9222`) with a manual sign-in. Headless Chromium without an existing Google session is blocked by Google sign-in/anti-bot gates.
4. **Requests file format:** line 1 is the shared style/camera header prepended to every clip; each following line is `name: prompt` (Text-to-Video) or `name: prompt [frame /abs/start.png]` / `name: prompt [frame /abs/start.png /abs/end.png]` (Frames-to-Video) or `name: prompt [ingredients /abs/sheet.png ...]` (Ingredients-to-Video, 1-3 character sheets; keeps a character's look across clips: rules and the drift check in [video-model-film.md](video-model-film.md)). `#` lines are comments.
   - **Remote-host frame upload caveat:** `file_upload` reads paths on the machine running Chrome. When Chrome runs on one machine (say a Mac) and the agent on another (say a Linux host), start/end frames must exist at the given path on the Mac (or be staged there first); if `file_upload` fails, the worker logs `FAIL <name> upload: ...` and continues.
5. **Run:**
   ```bash
   # Preview the exact worker brief (no browser, no credits):
   python3 -m filmkit.gen.flow clips.txt --out art/flow --credit-cap 30 --dry

   # Live batch (requires FLOW_INBOX pointing at synced Chrome Downloads; on our host that is FlowDrop's
   # /home/agents/drop-inbox, see media-route.md; FLOW_WAIT=180 s is how long it waits for the last file):
   FLOW_INBOX=/path/to/synced/downloads \
   python3 -m filmkit.gen.flow clips.txt --out art/flow [--project URL] [--model "Veo 3.1 Lite"] [--aspect 16:9] [--credit-cap 30]
   ```
6. **Environment variables:**
   - `FLOW_URL` (default `https://labs.google/fx/tools/flow`)
   - `FLOW_BROWSER` (optional browser id from `list_connected_browsers`; without it the worker probes connected browsers in order and picks the first signed in to Flow)
   - `FLOW_INBOX` (directory where downloaded `.mp4` clips land; required for non-`--dry` runs because `javascript_tool` returns cap near 1k chars and cannot pass an MP4 back through the page)
   - `FLOW_MODEL` (default `Veo 3.1 Lite`, 10 credits/clip), `FLOW_ASPECT` (default `16:9`), `FLOW_CREDIT_CAP` (optional max Flow credits per batch).
7. **Guardrails baked into the worker brief:**
   - **Outputs per prompt = 1:** Flow can default to 2 outputs (doubling credit burn). The worker verifies `1` output, model, and aspect in Flow's settings before generating, and stops if it cannot confirm `1`.
   - **Credit check:** reads balance before and after each clip (`DONE <name> credits=<before>-><after>`) and stops with `STOP credits:` if `--credit-cap` / `FLOW_CREDIT_CAP` would be exceeded or balance is too low.
   - **Composer & gate rules:** never clears existing prompt text (`STOP composer:`), never types credentials or bypasses login/CAPTCHA/consent walls (`STOP page:`), chains two 10 s `computer wait`s per poll (`computer wait` max is 10 s), and closes only the tab it opened.
8. **Output & logs:** worker transcript goes to `<out>/flow_worker.log`. Downloaded `.mp4` files in `FLOW_INBOX` are matched to each `SENT <name> <time>` window and copied atomically to `<out>/<name>.mp4`.
9. **Tests:** `python3 -m unittest tests.test_flow` (parse, brief guardrails, credit cap, log parsing, MP4 inbox matching; offline, no browser).
