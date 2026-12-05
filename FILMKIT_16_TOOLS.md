# 16 open-source tools for a film kit that doesn't look like generic AI output

Evaluated 2026-12-05 for the film-kit pipeline *scene > cutout > effects > design polish > export*.
Facts below were read from each repo with `gh api` (licence file or SPDX field, README, last push, star count on the day);
"tried" means I ran it here (see the last section). Nothing is graded on hearsay. Where I could not read something, it says so.

## The 16, one line each

Columns: what it does · licence (read from the repo) · fit for a pro-looking pipeline · integration difficulty · cost.

| # | Tool | What it does | Licence | Fit | Setup | Free / self-hosted |
|---|---|---|---|---|---|---|
| 1 | [HyperFrames](https://github.com/heygen-com/hyperframes) (heygen-com) | HTML/CSS/JS + GSAP, Three.js, Lottie seeked frame by frame into a deterministic MP4; CLI, Studio app, agent skills. Pushed today, 96k stars | Apache-2.0 | **High.** Every frame is code, so nothing drifts or hallucinates; registry of ~450 blocks | Low: skills already installed here; CLI runs through the skill launcher (`npx` fetch of the pinned release) | Local render free. Studio app has a free plan; Pro is $25/month; HeyGen-hosted media is paid and not needed |
| 2 | [Remotion](https://github.com/remotion-dev/remotion) | Same idea in React: videos as components, render to MP4 | "Remotion License" (custom, source-available): free for individuals, for-profit orgs up to 3 employees, non-profits and evaluation; larger companies need a paid licence | Medium-high: equally deterministic, bigger React ecosystem, but we already have HyperFrames | Medium: React + bundler + Chromium | Free for us under the small-team tier; licence needs a re-read if the team grows |
| 3 | Blender MCP: [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) (formerly `blender-mcp`, 37k stars) | An LLM drives a running Blender through an add-on + MCP server (modelling, materials, scenes); `uvx mcp-for-blender setup` | GPL-3.0 (add-on); Blender itself is GPL | **High for true 3D** (path-traced metal, real reflections), but slow on CPU: this host has 12 cores and no GPU | High: **no `blender` binary found here** (only empty `~/.cache/blender` and `~/.config/blender`; `docs/TOOLS.md` already files Blender as "document only, no GPU"). The add-on needs a live Blender window. Headless alternative: `bpy` 4.5 needs Python 3.11 in a venv (952 MB, 33 s install in the 2026-11-24 sand3d spike; host Python is 3.12) | Free. Other contenders seen: `bpy-dev/blender-mcp` (community build of Blender Lab MCP, GPL-3.0, 102 stars), `EL4CTEO/rust-blender-mcp` (Apache-2.0) |
| 4 | [three.js](https://github.com/mrdoob/three.js) | WebGL/WebGPU 3D: PBR materials, environment maps, post-processing; r187 | MIT | **High.** Glossy 3D labels, light sweeps, camera moves inside HyperFrames, deterministic through the `hf-seek` protocol | Low: `npm i three`, ESM import map | Free |
| 5 | [lottie-web](https://github.com/airbnb/lottie-web) (airbnb) | Plays After Effects/Bodymovin vector animations in the browser | MIT | Medium: crisp vector icon and UI motion; not glossy or 3D. Quiet repo (last push 2025-09-01, no GitHub releases); HyperFrames also supports dotLottie | Low in HyperFrames (`autoplay:false`, push to `window.__hfLottie`) | Free |
| 6 | [rembg](https://github.com/danielgatis/rembg) | Background removal to alpha PNG; CLI and library, ONNX models | MIT for the code. **Models carry their own terms**: the default in current versions is `bria-rmbg` (1.02 GB download); its licence is not stated in the rembg README and its Hugging Face card is gated (401 without login), so **not verified**: treat it as non-commercial until read. `u2net` (176 MB) from the U-2-Net project is the lighter alternative | Medium-high: the *cutout* stage for photos or generated art; code-made stickers already have alpha | Low: `pip install "rembg[cpu,cli]"` in a venv | Free, CPU works (83 s for a 400 px image including the 1 GB model download; `u2net` on a 1440x540 JPEG took about 20 s) |
| 7 | [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | Upscaler / restorer for stills and video (incl. anime models) | BSD-3-Clause | Low-medium: only for generated or low-res raster art; vector and 3D renders don't need it. Last push 2024-08-06 | Medium: PyTorch, or the portable `ncnn-vulkan` build, which wants a Vulkan GPU (none here) | Free |
| 8 | [EffectCraft](https://github.com/storytold/effectcraft) (storytold) | After-Effects-style compositor in pure Rust: 308 effects, 3D cameras, expressions, render queue, CLI + MCP, H.264/ProRes out, Lottie import/export. Self-described "young and moving fast" | MIT OR Apache-2.0 (both licence files present) | Medium, watch: scriptable effects pass without FFmpeg, but unproven to us | Medium-high: release binary or a Rust 1.95 build | Free |
| 9 | [MengTo/Skills](https://github.com/MengTo/Skills) | Agent skills: *No AI Design Slop*, *Image to Code*, 3D skills, and the **procedural-film** set (eight Three.js film skills: direction, camera blocking, transitions, glass refraction, dot grids, 3D realism) | MIT | **High for taste.** The procedural-film and 3D skills are exactly our look | Low: copy chosen skill folders | Free |
| 10 | [unslop](https://github.com/heydamir/unslop) (heydamir) | Claude/Codex skill that finds AI-UI tells (purple gradients, glows, emoji labels) and redesigns; can make a story video, needs Playwright + ffmpeg | CC-BY-4.0 (attribution required) | Medium: UI-focused; useful as a final "tells" pass on title and end cards | Low: `claude plugin install unslop --marketplace heydamir/unslop` | Free |
| 11 | [ComfyUI](https://github.com/comfyanonymous/ComfyUI) (now Comfy-Org) | Node-graph engine for diffusion and other models: textures, mattes, upscale, image-to-image | GPL-3.0 | Medium: good for generated texture/plate steps; wrong tool for deterministic layout. Needs a GPU for sensible speed | High: Python 3.12+, torch, multi-GB models; nothing installed here | Free, self-hosted |
| 12 | [Remotion Skills](https://github.com/remotion-dev/skills) | Fourteen agent skills for Remotion (create, markup, captions, maps, render, license...) | **No licence file or licence field found in the repo** | Low for us: only useful if we adopt Remotion | Low | Free to read; reuse rights unclear |
| 13 | [Impeccable](https://github.com/pbakaus/impeccable) (pbakaus) | Design vocabulary for agents (`bolder`, `quieter`, `polish`, `critique`, `audit`) plus a deterministic slop detector (62 rules, no LLM, no key) | Apache-2.0 | **High for the polish stage** when scenes are HTML (HyperFrames scenes are); web-UI oriented, so judge video motion by eye | Low: `npx impeccable install`, then `/impeccable init` | Free, no account |
| 14 | [Taste Skill](https://github.com/Leonxlnx/taste-skill) (Leonxlnx) | Art-direction skill: deals a palette and font pairing per page kind, hero layouts, copy linter, a checker that renders at 1440 down to 390 wide | MIT | Medium: the palette/font dealer and phone-width checker transfer; page, shader and scroll parts don't | Low: Node scripts, nothing else to install | Free |
| 15 | [Hallmark](https://github.com/Nutlope/hallmark) (Together AI) | Anti-slop design skill: fifty "material" themes, tiered gates (Floor / Reflex), browser lint, redesign and audit | MIT | Low-medium: strong for web pages; its themes are page-shaped. Last push 2026-11-11 | Low: `npx skills add nutlope/hallmark` | Free |
| 16 | [FFmpeg](https://github.com/FFmpeg/FFmpeg) | Encode, mux, grade, grain, scale, contact sheets, loudness | LGPL-2.1+; GPL-2+ when built with `--enable-gpl` (the 6.1.1 build here has it plus libx264) | **High:** the export stage and every check | None: installed | Free |

## Overlaps

- **Frame engines:** HyperFrames, Remotion, EffectCraft all make video from code or a graph. One is enough for the spine: HyperFrames. EffectCraft is a possible later compositing pass, not a second spine.
- **Anti-slop design skills:** Impeccable, Taste Skill, Hallmark, unslop, MengTo's *No AI Design Slop* overlap on banned defaults (purple gradients, Inter-everything, glow, emoji icons, nested cards). They are all page-oriented. Take Impeccable's detector and vocabulary and MengTo's film skills; the rest are second opinions.
- **Remotion Skills** only pays off with Remotion.
- **3D:** three.js (realtime, deterministic, in-frame) vs Blender (path-traced, heavy). Use three.js by default; Blender only for a hero shot three.js can't carry.
- **Raster clean-up:** rembg (cut) + Real-ESRGAN (upscale) + ComfyUI (generate) are the same family for generated images. We mostly draw in code, so they are occasional.

## Strongest 7, plus Lottie as the eighth in the film's grid

1. **HyperFrames**: the spine, deterministic render, registry blocks.
2. **three.js**: glossy material, light sweeps, camera, inside HyperFrames.
3. **FFmpeg**: grade, grain, mux, ffprobe, contact sheets.
4. **MengTo/Skills (procedural-film, 3D, No AI Design Slop)**: the nearest thing to a "how to shoot it" playbook.
5. **Impeccable**: slop detector and critique on HTML scenes and cards.
6. **rembg**: cutouts when a photo or generated plate must become a sticker.
7. **Blender + MCP**: the escape hatch for a hero 3D shot; needs install.
8. **Lottie** (optional, in the grid): vector motion when an After Effects asset already exists; the showcase film shows it as the effects-stage pick.

## Skips (for now)

Remotion and its skills (duplicate engine; custom licence), Real-ESRGAN (no raster to upscale; no GPU), ComfyUI (no GPU, heavy), EffectCraft (watch it, not proven), Hallmark and Taste Skill (page-shaped; Impeccable covers the same ground), unslop (a late-stage check only).

## Recommended stack, in workflow order

| Stage | Tool | Note |
|---|---|---|
| Direction, shots | cinematic-grammar, film-reach, MengTo *direct-procedural-short-films* + *block-first-person-camera-motion* | one spine in a line; named camera move per shot |
| Scene / 3D | three.js inside HyperFrames (Blender only for a hero shot) | PBR, dark studio environment, strips for highlights |
| Cutout | code-made alpha first; rembg for photos | check alpha edges at 100 % |
| Effects | HyperFrames registry blocks, GSAP, three.js shaders; lottie-web when an After Effects asset exists | light sweeps, peel, float; motion a pure function of time |
| Design polish | Impeccable `critique` + slop detector, MengTo *No AI Design Slop*, `clean-copy` | run on scene HTML and cards |
| Export | `hyperframes render`, then FFmpeg (grade, loudness, mux, ffprobe) | the film-kit `finish.sh` already does grade and grain |
| Review | contact sheets at 390 and 1280, catchy pass (`HOST.md`), independent reviewer | |

## Use now vs needs setup

- **Use now:** HyperFrames (skills installed; CLI via the skill launcher), three.js (npm, MIT), FFmpeg 6.1.1, Node 24, Python 3.12, uv, Chrome, rembg (venv, CPU), Claude/Codex lanes.
- **Needs setup:** Blender (+ MCP add-on, or `bpy` in a venv), ComfyUI and Real-ESRGAN (GPU wanted; none here), EffectCraft (release binary or Rust build), Impeccable / MengTo skills / unslop (copy or plugin install; none is installed yet).
- **Agent skills to install first:** (1) Impeccable (`npx impeccable install`, no account), (2) MengTo `procedural-film` + `no-ai-design-slop` + `3d-realism` folders, (3) unslop only if a card needs a late "tells" pass. Install each into the film-kit project (`.claude/skills/`), not globally, so the kit stays portable.

## Tried here (2026-12-05)

- **Used to make the showcase film** (`examples/tools16/`, 33 s): HyperFrames (spine, `check`, `snapshot`, render, headless WebGL with no GPU works), three.js r187 (vendored, core files only: no addons, so the environment is built with `PMREMGenerator.fromScene` of emissive strips), FFmpeg 6.1.1 (vignette, grain, loudnorm, mux, contact sheets).
- **rembg**: ran in a throwaway venv on CPU. The default model pulled a 1 GB Bria file (83 s for a 400 px image); `u2net` took about 20 s on a 1440x540 JPEG and left partial, ghosted edges on an illustration. Good for photos, not for flat art that already has alpha. Model cache and venv deleted afterwards.
- **Not installed or run**: Blender (+ MCP), ComfyUI, Real-ESRGAN, EffectCraft, Remotion, and the skill packs (read from their repos only).
- Film, build and render steps: `examples/tools16/README.md`.
