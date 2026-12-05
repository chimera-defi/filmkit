# SPEC: "Sixteen tools" showcase (film-kit tools16)

GOAL: a stranger sees eight glossy die-cut stickers land on a dark brushed-metal slab, one per recommended tool, and ends on
the finished grid: the stack for videos that don't look generic. Last line: "All links in the description".
OUTPUT: HyperFrames, 1920x1080 (16:9 master; decided: the grid is 4 x 2 and "all links in the description" points at a long-form
upload, so no 4:5 crop; the reference post could not be found by search), 30 fps, 33.0 s = 990 frames.
SOUND: made in code after the render (`audio/make.py`, numpy), muxed with FFmpeg: a low bed (55 Hz drone + filtered air, -28 LUFS-ish),
a soft vinyl "tack" thud on each landing (about 10 dB over the bed, bed ducked 0.25 s), a paper-peel rasp under each peel,
a rising sweep into the pull-back, a single settle note on the grid. Heard by nobody; measured with `hyperframes audio`/ffmpeg `ebur128`.
RENDER-PATH FACTS (proved 2026-12-05): headless Chrome draws WebGL with no GPU; the page draws on the `hf-seek` event; Inter loads by name.
Archivo Black must be awaited (`document.fonts.load('900 190px "Archivo Black"')` inside a `window.__hf.buildReady` promise) before canvas textures are drawn.
IMPORTS: only `./lib/three/three.module.js` (+ `three.core.js`) are vendored. NO addons: no RoomEnvironment, no EffectComposer, no RectAreaLight.
Build the environment with `PMREMGenerator.fromScene` of a small scene of emissive strip meshes. GSAP comes from the scaffold CDN tag.
SPINE: each tool is a sticker peeled onto the slab; the camera visits them in workflow order and the finished grid is
the payoff (cause: a sticker lands; effect: the slab fills; the last pull-back shows all eight in a clean 4 x 2 grid).

## LOOK (numbers, not adjectives)
- Slab: brushed steel, base colour #17181b, metalness 1.0, roughness 0.42 with horizontal brush streaks (seeded noise
  texture, 2048 px, anisotropy 0.6), slight wear scratches at 3 % opacity, one machined edge visible at the far border.
  NOT a black void: the surface fills the whole frame, edge to edge, and carries visible highlight gradient.
- Light: warm key strip (#ffd9a8, intensity 3.0) upper left, cool rim strip (#9cc4ff, 1.2) from behind, two soft white
  strips overhead in the environment map; `scene.environmentRotation.y` turns with time so highlights sweep across the
  slab (one full sweep per 8 s). Contact shadow under each sticker (blurred, opacity 0.55, offset 0.02 world units).
- No bloom, no glow, no lens flare, no particles, no purple/blue gradients, no glass cards, no pills, no "01/02" labels,
  no corner HUD. Vignette 8 % and film grain 2.5 % are added in FFmpeg, not in the page.
- Sticker: die-cut vinyl, rounded-rect 64 px radius, 22 px bone-white (#efe9dc) border, 0.012 thick, clearcoat 1.0 with
  clearcoatRoughness 0.12, faint orange-peel normal noise; the back (visible while peeling) is matte grey backing paper.
  Size on the slab: 2.6 x 1.8 world units; grid pitch 3.1 x 2.3; camera focal length 35 mm equivalent.
- Palette, one dominant colour per sticker, never gradients: ink #0e0f12, signal orange #ff5a1f, bone #efe9dc,
  brass #c8a24a, forest #1d4a38, oxblood #7b1e2b, cobalt #1f43c9 (flat, small areas only), chalk #d9dde2.
- Type: wordmarks in Archivo Black (tracking -2 %, 190 px on the 1024 px sticker texture); caption in Inter 800, 96 px at
  1920 wide (5 % of the width), tracking -1 %, white #f4f1ea, soft shadow 0 4 24 rgba(0,0,0,.55); credits in Inter 600 44 px.
  No monospace caps labels, no italics.

## OBJECTS (what each sticker shows, drawn in code, so it reads without a label)
| # | tool | sticker colour / finish | glyph (drawn in canvas 2D) | caption (<= 40 chars, whole, not typed) |
|---|---|---|---|---|
| 1 | HyperFrames | ink, holographic iridescent foil (MeshPhysical iridescence 1.0) | a film-frame bracket around a play triangle | Videos that don't look generic |
| 2 | three.js | bone, matte, ink type | a wireframe cube in perspective with three highlighted edges | Real light. Real reflections. |
| 3 | Blender + MCP | signal orange, gloss | a torus ring orbiting a sphere dot | Hero 3D, driven by a prompt |
| 4 | rembg | chalk, matte | a dashed cut line round a solid silhouette with a checkerboard corner | Clean cutouts, one command |
| 5 | Lottie | brass, brushed-foil finish (metalness .8) | a bezier curve with keyframe diamonds | Vector motion that stays crisp |
| 6 | Impeccable | oxblood, gloss | a crosshair over a ticked checkmark | Catches the tells before you ship |
| 7 | MengTo Skills | forest, gloss | a clapperboard | Film direction as agent skills |
| 8 | FFmpeg | cobalt border band on bone, matte | a film strip with a play head | Grade. Mux. Clean MP4. |
Wordmarks are plain typography (names as written in each repo), no borrowed logos.

## CAMERA (world units, slab centred at 0,0; grid row 1 y=+1.15, row 2 y=-1.15; columns x = -4.65, -1.55, +1.55, +4.65)
Order along the grid: row 1 left to right = 1 HyperFrames, 2 three.js, 3 Blender, 4 rembg; row 2 left to right = 5 Lottie,
6 Impeccable, 7 MengTo, 8 FFmpeg. Each shot: camera 0.9 unit above the target at a 52-58 degree pitch, a slow lateral
drift of 0.35 units per beat, shallow depth cue by dimming and slightly blurring (CSS-free: fog + lower env on far
stickers; no post blur required).
- 0.00-3.40  Shot 1 (HyperFrames). Frame 0: sticker already mid-peel (curl 55 %), caption up, light moving. Peel
  completes by 1.3 s, settles with one soft bounce (damping 0.55), float 0.04 units, specular sweep across the foil.
- 3.40-5.90, then every 2.5 s: shots 2..8 (ends 20.90). Travel 0.5 s (ease-in-out cubic, camera arcs, 6 degrees of
  roll max), then peel-and-land 0.9 s (ease-out), float and light sweep 1.1 s. Caption in at +0.15 s (opacity + 14 px
  rise, 0.25 s), out at +2.2 s (opacity 0.15 s). The previous sticker is still on the slab, softly out of focus.
- 20.90-28.50 Pull-back: camera cranes up and tilts to top-down (pitch 90) over 4.0 s (ease-in-out quint), then holds
  with a very slow push 0.02 units/s so nothing is still. All eight stickers sit in the grid, each with its own
  light sweep staggered 0.25 s. At 24.4 s the line "All links in the description" fades in (whole) and holds to 28.2 s, Inter 800, 96 px.
- 28.50-33.00 Credits card over the slab (slab dims to 35 %, 4.5 s): lines in Inter 700 at 60 px, left aligned in the 80 % title-safe box:
  "Built with HyperFrames, three.js and FFmpeg" / "Blender MCP · rembg · lottie-web · Impeccable · MengTo Skills" /
  "Direction: Claude · Build: Codex gpt-6.2-sol" / "Not affiliated with any tool shown." The credits name only what built the film
  or is shown; update the build line to whoever really built what is kept.

## MOTION
- Peel: page-curl on a 48 x 48 subdivided plane, curl axis sweeping diagonally; progress p 1 -> 0 (ease-out quart); the
  curled part rolls around a cylinder of radius 0.18 shrinking to 0; sticker height above slab 0.35 -> 0.
- Float after landing: y = 0.02 + 0.015 * sin(2 pi t / 3.2); rotation Z +-0.6 degree; both pure functions of time.
- Everything is a pure function of timeline time `t` (seek protocol). No Math.random; seeded mulberry32 for noise.

## BANNED (starts from the skill list, plus)
void ground with small floating things, glow/bloom, neon, particles, gradients as fills, glass cards, pills, corner HUD,
"01/02" labels, all-centred stacks, everything fading at once, text drifting while read, logo docked in a corner,
any "AI-made" / "parody" / "not verified" strip.

## QA frames (check.json + snapshot + contact sheet at 390 wide)
t=0.0 (poster: sticker + caption), 0.5 (motion), 1.0, 2.2 (HyperFrames landed), 4.4 (three.js mid-peel), 9.4, 14.4, 19.4,
21.0, 24.0, 25.5 (grid + line), 29.0 (credits). Each caption readable at 390 wide; no frame dim or grey; every sticker
legible; wordmarks not clipped by the die-cut border.
