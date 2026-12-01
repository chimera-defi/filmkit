---
name: google-flow
description: Use when a shot needs real motion from a video model and a Google account with Flow plan credits is signed in to Chrome, so Veo clips come from plan credits instead of a paid API; also when choosing between Flow and a billed video API for a clip.
license: MIT
compatibility: Claude Code with Claude in Chrome (`claude --chrome`), a Chrome signed in to Google Flow, a folder where Chrome downloads land (FLOW_INBOX); Python 3.10+
---

# Google Flow video clips, in one capped batch

**About $0.25 a clip in plan credits** (Veo 3.1 Lite, 8 s, 720p, 10 credits; measured 2026-11-25) against $0.60 billed
for veo3.1-fast through APIMart (2026-11-26). Quality 3.5/5 on our two-clip bench: identity holds, motion is subtle.
Use it when plan credits are there and gentle motion is enough.

## Run it
1. Requests file: line 1 is the style and camera header for every clip. Then `name: prompt` (text to video),
   `name: prompt [frame /abs/start.png]` or `name: prompt [frame /abs/start.png /abs/end.png]` (frames to video), or
   `name: prompt [ingredients /abs/sheet.png ...]` (up to 3 images Flow keeps on model: a character sheet, a prop).
2. Check the brief, free: `python3 -m filmkit.gen.flow clips.txt --out art/flow --credit-cap 30 --dry`
3. Run: `FLOW_INBOX=/where/downloads/land python3 -m filmkit.gen.flow clips.txt --out art/flow --credit-cap 30`
4. Each clip lands as `art/flow/<name>.mp4`. The worker log is `art/flow/flow_worker.log`.
5. Watch every clip before it goes in a cut. Put it in a shot with `FK.clip` (docs/CANVAS.md).

Full setup and every variable: `recipes/google-flow.md`. Connecting Chrome and the rules for driving it: `docs/CHROME.md`.
Flow is optional: a film made fully in code needs none of it.

## Guardrails the worker keeps
- One output per prompt (Flow can default to 2, which doubles the spend). It stops if it cannot confirm 1.
- Reads the credit balance before and after each clip; stops at `--credit-cap`.
- Never clears a prompt it did not type, never types credentials, never passes a login or CAPTCHA wall.
- Frames and ingredients must exist on the machine that runs Chrome.
- Prints `PROJECT <url>` for a new project. Delete it when the batch is done, or reuse it with `--project URL`.

## When not to use it
- A still with a camera move reads fine: use a keyframe and code motion (`skills/code-animation`), $0 extra.
- The shot needs exact choreography (a vehicle on rails, a walk with planted feet): code it (`recipes/`).
