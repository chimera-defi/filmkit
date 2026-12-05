# Sixteen tools — build notes

## Built

- `index.html` is the 1920 × 1080, 30 fps, 33 s HyperFrames composition `main`. One WebGL plate sits under timed DOM captions, the link line and credits. GSAP moves the text up 14 px on entry, then leaves it still.
- `scene.js` exports all eight shot, peel and landing times. It prepares the Canvas 2D prints, brushed textures and strip-light PMREM once, then draws at load and on `hf-seek`. The decals have 48 × 48 subdivisions per face, a cylinder curl, grey backing, a 0.012-unit edge, contact shadows, and a single damped rebound before the float. The steel and highlights are rendered in Three.js, not added as graphic fills.
- The variable Latin Inter font and its OFL license are the only added assets. The composition uses the scaffold GSAP URL and the existing vendored Three.js. No renders, snapshots or scratch files were retained.

## Decisions and limits

- A literal lens height of 0.9 units above the slab at 35 mm and a 52–58° pitch crops a 2.6-unit sticker. Close shots use a 2.40-unit base standoff plus the specified 0.90-unit lift, for 3.30 units total. The bevel enters at the far border during the crane. Distance fog and reduced reflections provide the far-sticker depth cue without post blur.
- The first caption is already up at 0.00 s and fades from 3.10 to 3.25 s. The link line enters at 24.40 s, holds through 28.20 s and clears at 28.35 s. The credits begin at 28.50 s with 0.09 s line stagger and follow the credits beat's Inter 700 at 60 px. The tools credit is horizontally fitted to the 1,536 px column without changing its type size or wrapping it. Captions honor the explicit x=96 and use an 80%-of-frame-width field, not the x=192 inset of a centered 80% box. Their bottom margin is 174 px at rest and 160 px during entry.
- The 0.04-unit lift is the rebound peak. The steady float uses the shared SPEC formula, which peaks at 0.035 units above the sticker's resting transform.
- Archivo Black is requested at 900/190 px before the print canvases are drawn. No local Archivo Black file was found and the HyperFrames font resolver could not be exercised here, so its use is unverified. If unavailable at runtime, the wordmarks fall back to the vendored Inter 900. The build credit identifies Codex GPT-6 without an unverified serving variant.
- Sound synthesis, mix/loudness measurement, FFmpeg vignette and grain, and MP4 muxing are post-render steps and were not performed. There is no rendered contact sheet, browser layout check, or visual sign-off on the poster or payoff.

## Commands and results

Run from `proj/` unless noted.

| Command | Result |
| --- | --- |
| `cat proj/SPEC.md` from `tools16/`, then the four requested HyperFrames skill/reference reads, then `cat ../STORY.md` from `proj/` | Read. The first story lookup from `tools16/` returned `cat: ../STORY.md: No such file or directory`. The lookup from `proj/` succeeded. |
| `node --check scene.js` | Exit 0 on the final module. |
| `python3 -` (inline source and typography assertions) | Final pass. Verified the root, single canvas, allowed module, all eight shot intervals, clip bounds, and text widths against the vendored variable Inter. The longest caption measured 1,519.9 px, and the fitted tools credit measured 1,503.8 px. |
| `node --input-type=module` (inline camera and mesh assertions using the vendored Three.js, without WebGL) | Final pass. The camera is continuous at the shot and crane seams. All twelve SPEC sample times produced finite mesh data and identical positions when sought in reverse order. At 25.5 s, the grid projects to vertical pixels 214–755. |
| `node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs check` | Exit 1 before HyperFrames ran. No `check.json` or browser result. |
| `node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs snapshot --at 0,0.5,2.2,4.4` | One attempt, exit 1 before HyperFrames ran. No frames. |

The two HyperFrames invocations returned the same error verbatim. Neither was retried or bypassed.

```text
npm error code EAI_AGAIN
npm error syscall getaddrinfo
npm error errno EAI_AGAIN
npm error request to https://registry.npmjs.org/hyperframes failed, reason: getaddrinfo EAI_AGAIN registry.npmjs.org
npm error Log files were not written due to an error writing to the directory: /home/agents/.npm/_logs
npm error You can rerun the command with `--loglevel=verbose` to see the logs in your terminal
```

## Round 2

- Steel now uses seeded 2K horizontal grain, varied roughness, a sweeping reflection, a far bevel and neutral-grey fog.
- HyperFrames uses deep ink and a masked 200–600 nm iridescent foil finish that leaves the bone print clear.
- Print textures use sRGB, trilinear mipmaps and maximum anisotropy, with no bump map across the artwork.
- The 64 × 64 curl recomputes smooth normals on deformation and shares its die-cut outline with the matte backing and edge.
- Close shots leave the caption band clear without changing caption copy or timing.
- Credits use equal 60 px type with the tools list on two lines, over stickers dimmed to 20% and a full-frame fade to 12%.
- The 1.12× grid fills about 85% × 62% of the frame and keeps its slow push above the link caption.
- The steel canvas allows intentional layout overflow.
- Offline projection, seek-order and type-width checks passed. HyperFrames check, snapshots and visual sign-off are left to the director.

## Director follow-up (2026-12-05, after the independent review)
Superseded above: the build credit now reads "Codex gpt-6.2-sol" (confirmed from the Codex session headers); sound, finish, contact sheets and `check`/`snapshot` were done by the director afterwards (`../build.sh`, `../REVIEW.md`).
Archivo Black is the cached 400-weight face (`~/.cache/hyperframes/fonts/archivo-black`): the page now asks for weight 400 (900 made Chrome synthesise bold and slit every "e").
Changes: MengTo/Skills two-line pitch 190 px at 0.88 scale; stickers drop in over the 0.35 s before the peel (no one-frame pop-in); stickers and their shadows fade out before the credits and the steel stays at 55 % under them.
