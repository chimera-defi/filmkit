# HyperFrames next to FilmKit (optional lane)

[HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0, tested here at CLI 0.10.42) renders an HTML page to video by seeking a paused GSAP timeline frame by frame, so a render is the same every time. Its agent skills (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`) install separately; the kit bundles nothing from it ([PRIOR_ART](../docs/PRIOR_ART.md)).

**Use it for** title cards, kinetic type, caption tracks, lower thirds, charts and transitions, where HTML and CSS are faster than `FK.*` text. **Keep in FilmKit** painted shots, the parallax camera, rigs, water and the render pool.

## Pipeline (worked example: [examples/hyperframes_demo](../examples/hyperframes_demo/), 6 s, 1920x1080, $0)
1. `npx hyperframes init DIR --skip-skills`, then put the film's palette and font in `:root` (the starter is black and sans-serif on purpose).
2. Write the composition: every timed element has `class="clip"`, `data-start`, `data-duration`; one paused timeline registered as `window.__timelines["main"]`. No `Date.now()`, unseeded `Math.random()`, network fetches or `repeat: -1`.
3. `npx hyperframes lint`, then `check --json` (the gate: lint, layout, contrast). Errors block; warnings such as `nested_structure_needs_subcomposition` are style advice for Studio editing.
4. `npx hyperframes snapshot --at 0,1.5,3` and read the PNGs. Frame 0 must already hold the complete title.
5. `npx hyperframes render --quality looks -o out.mp4` (`draft` to iterate, `delivery` for the final; `--docker --strict` when the render must reproduce on another host). The demo renders in about 6 s.
6. `ffprobe` the file for the size and duration, then `python3 -m filmkit.check out.mp4`.

## Overlay on a FilmKit cut
Render the overlay with a transparent root as `--format mov` (ProRes 4444, large) or `--format webm` (small), then:
`bin/hf_overlay.sh BASE.mp4 lt.mov OUT.mp4 [START_S]` (keeps base audio; `START_S` delays the overlay). Both alpha formats were checked on the demo cut. A webm overlay needs the libvpx-vp9 decoder (the script sets it) or its alpha is dropped. Source: [overlay/index.html](../examples/hyperframes_demo/overlay/index.html).

## What upstream adds that the kit lacks (reach for it, do not rebuild it)
| Need | HyperFrames command | Note |
|---|---|---|
| a named effect, transition, caption style, chart | `catalog`, `add` (about 450 registry blocks) | search before hand-building |
| captions from speech | `transcribe`, then its captions reference | no caption route in the kit |
| voice, cut timing to music | `tts`, `beats`, `normalize-audio` | `beats` gives a beat grid for kinetic type |
| grades, grain, vignette on footage | `media-treatment` | not CSS filters |
| many variants | `render --batch rows.json -o "renders/{name}.mp4"` | |
| alpha clip for AE or Nuke | `render --format png-sequence` | |

Needs Node 22+ and ffmpeg. The CLI sends usage telemetry unless opted out: set `HYPERFRAMES_NO_TELEMETRY=1` and `DO_NOT_TRACK=1` before unattended runs. Run it through the skill's launcher (`node <SKILLS>/hyperframes/scripts/plugin-cli.mjs <command>`), never a project's own scripts.
