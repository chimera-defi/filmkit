# Google Flow video clips in one batch (`filmkit.gen.flow`)

1. **What it gives (measured 2026-11-25, Google AI Plus plan):** `Veo 3.1 Lite` in the Google Flow web app (`https://labs.google/fx/tools/flow`) produces 8 s, 720p (`1280x720`) image-to-video clips for **10 Flow plan credits** (~$0.25/clip, $0.0316/s in plan credits, not an API bill — compared to $0.60/clip billed on ApiMart `veo3.1-fast` on 2026-11-26). Two bench runs (`boy`, `wolf`): 92 s and <= 56 s (median 74 s, 10 s polls), quality 3.5/5 (identity 4.5, motion 2.5, clean 3.5), small Veo watermark. Use it when plan credits are available and subtle motion is acceptable.
2. **Flow Music is a separate site:** `https://flowmusic.app` (Starter plan, same Google account, **separate sign-in**) runs Lyria 3.5 (~77 s for a 2:56 instrumental track; credit delta was not visible on the page). It is not driven by `filmkit.gen.flow`.
3. **Browser automation routes (choose the right one for your host):**
   - **Linux host driving operator's Mac Chrome (working route here): `claude -p --chrome` (`operator-chrome` skill).** `mcp__claude-in-chrome__*` tools only exist inside a `--chrome` session:
     - New tmux session: `crss spawn NAME DIR [--model M] -- --chrome`.
     - Existing tmux session: add `--chrome` to `ARGS=(...)` in `~/.local/state/crss/NAME.env`, then `crss restart NAME`.
     - One-off CLI batch: `python3 -m filmkit.gen.flow REQUESTS --out DIR` launches ONE `claude -p --chrome --model haiku --effort low` worker automatically. If `select_browser` returns `"Claude in Chrome requires permission"`, stop and have the operator approve on the Mac (never retry in a loop).
   - **macOS with Aside: `gstack-browse`.** `aside repl` drives the user's real signed-in browser directly (open a new tab, never touch other tabs, STOP on sign-in wall, ask once before spending credits on a non-local site). On Linux without Aside, gstack's `$B` fallback is headless Chromium with no Google login session, and Google login/anti-bot gates block headless auth — so use `claude -p --chrome` on Linux.
   - **Local Playwright-over-CDP:** only works when Chrome runs on the same machine as the script (`--remote-debugging-port=9222`) with a manual sign-in.
4. **Requests file format:** line 1 is the shared style/camera header prepended to every clip; each following line is `name: prompt` (Text-to-Video) or `name: prompt [frame /abs/start.png]` / `name: prompt [frame /abs/start.png /abs/end.png]` (Frames-to-Video). `#` lines are comments.
   - **Remote-host frame upload caveat:** `file_upload` reads paths on the machine running Chrome. When Chrome runs on the operator's Mac and the agent runs on Linux, start/end frames must exist at the given path on the Mac (or be staged/uploaded by the operator first); if `file_upload` fails, the worker logs `FAIL <name> upload: ...` and continues.
5. **Run:**
   ```bash
   # Preview the exact worker brief (no browser, no credits):
   python3 -m filmkit.gen.flow clips.txt --out art/flow --credit-cap 30 --dry

   # Live batch (requires FLOW_INBOX pointing at synced Chrome Downloads):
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
