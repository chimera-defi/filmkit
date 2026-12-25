# Look library: every look we made for the mug, written for any subject

A look is a way a picture is drawn: palette, line and texture, light. The mug went through 29 of them
(`examples/shrek_mug`, `examples/tools_v2`); this page names each one so another subject can wear it.
Code first: `filmkit/looks_fx.py` holds the recipes that are pure pixel maths and cost nothing. The
rest are model prompts: paste the clause after `Style:` and put your subject where it says `<subject>`.

## Use a look on any subject
```bash
# code look: subject.png is RGBA (any size). Writes RGB.
python3 -m filmkit.looks_fx --list
python3 -m filmkit.looks_fx halftone subject.png out.png 0.0
# model look: edit your own base image (flat magenta background so it keys out afterwards)
python3 -m filmkit image edit base.png "Re-render this exact <subject>, same composition and position, plain flat magenta #ff00ff background. Style: <clause from the table>" out.png
```
In Python: `from filmkit.looks_fx import apply; frame = apply('vhs', rgb, alpha, t=0.5)` with `rgb` HxWx3 and `alpha` HxW float32
in 0..1. `t` animates the look (noise, tracking, flicker); a still uses `t=0`.

How the mug films used them: the subject art (a model edit, about $0.0085 a call) is keyed, then the code look draws the
background and the post (`styles_fx.py`: each `s_<slug>(c) -> (bg, rgb, alpha, post)`). Model clause and code recipe
together make the full look; either works alone.

Proof: [docs/img/looks_fx_sheet.jpg](img/looks_fx_sheet.jpg) runs all 14 code looks on one subject at t=0.5, in `LOOKS` order
(halftone, dither, ascii, pixel8 / pixeldoom, vhs, noir, found / holo, vaporwave, deepfried, claymation / impressionist, futurist).
The subject there is a rectangular sticker, so each look also treats its white border; a cut-out subject gets the look on the silhouette only.

Generalising rules, learned on the mug:
- Keep one base image and edit it per look: the subject stays on model through all 29 (`examples/shrek_mug/README.md`).
- A look that needs the subject's own geometry (mouth, eyes, fixed centres) is marked **mug-tied** below; copy the
  idea, re-aim the point.
- A thing the viewer must read keeps its real colour (a mug turned into pure ASCII was unreadable).
- Code looks run on any size; the mug code assumed 1280x720, `looks_fx` reads the size from the input.
- Cheap first: try the code look on a frame, then spend on the model clause only if the code version is not enough.

## A. The 29 mug looks, in film order
Frames: `examples/tools_v2/assets/mugs/NN_<slug>.png` (the die-cut art, one per row), `examples/shrek_mug/sheet.jpg`
(all 29 labelled), `examples/tools_v2/glyph_sheet.jpg`. Model clause: `examples/shrek_mug/tools/styles.py` (gpt-image-2
edit). Code recipe: `examples/shrek_mug/tools/styles_fx.py` line range; **in lib** = in `filmkit/looks_fx.py`.

| # | look | what defines it | model clause (replace the object with `<subject>`) | code recipe |
|---|---|---|---|---|
| 01 | photoreal | glossy ceramic, studio light, dark slate; firefly dots on a dim green field, vignette | glossy photoreal ceramic, studio lighting on a dark slate surface | styles_fx 13-24 (fbm grain, 40 fireflies, vignette .6) |
| 02 | claymation | pastel pink-to-mint, thumbprint noise, 8 Hz jitter, sagging melt toward the bottom | handmade melting claymation plasticine, visible thumbprints, sagging and dripping like warm clay | 26-35; **in lib** `claymation` |
| 03 | vhs | navy-violet field, rolled row bands, red/blue channel split, scanlines, grain, PLAY and timecode | 1990s glitch VHS tape capture, heavy chroma bleed, tracking errors, scanline noise, cyan and magenta ghosting | 37-55; **in lib** `vhs` |
| 04 | bodyhorror | blood-dark red field with pulsing veins, 38 px organic warp, hue drift to flesh | body-horror mutation, wet flesh, veins and teeth through the glaze, fleshy pink and green | 57-67 |
| 05 | vaporwave | purple-to-pink sky, striped sun (yellow to magenta), cyan perspective grid, 5 px channel shift | vaporwave, pink and cyan neon, glossy neon chrome glaze with a glowing rim | 69-84; **in lib** `vaporwave` |
| 06 | deepfried | orange sunburst, contrast x2.2, saturation x2.4, posterize 7, JPEG q6, red glow on eyes | deep-fried meme image, oversaturated, crushed contrast, jpeg artifacts, laser eyes, lens flares | 86-104; **in lib** `deepfried` (**mug-tied**: eye glow) |
| 07 | cosmic | black-violet-cyan nebula spiral, 500 stars, bloom (blur 14 screened .6) | the surface replaced by a window into deep space: nebulae, stars, galaxy swirls | 106-116 |
| 08 | pixel8 | sky blue, green ground, 16-colour palette, 5 px blocks, 4x4 Bayer dither | 8-bit pixel art, chunky pixels, 16-colour NES palette, dithering | 120-136; **in lib** `pixel8` |
| 09 | oilscream | blood-orange swirl sky, wavy sway, blur plus posterize 9 plus grain (thick paint) | thick expressionist oil painting, swirling blood-orange sky, stretched wavy shapes | 138-147 |
| 10 | anime | cream-to-orange speed-line rays, 30-point starburst, invert flash, onomatopoeia | anime key frame, cel shaded with bold outlines, explosion flames, speed lines, impact flashes | 149-166 |
| 11 | stopmotion | warm dark brown, felt noise, 6 Hz rotation and shift jitter, desaturate .7, spotlight cone | creepy stop-motion puppet, felt and wire texture, harsh spotlight, dead-eyed stare | 168-179 (**mug-tied** pivot) |
| 12 | cubist | ochre, olive, brown; 26 Voronoi cells each offset in turn; cell borders | cubist painting, fractured into overlapping angular planes, ochre brown and olive | 181-197 |
| 13 | psyswirl | six-fold rainbow spiral, twist 1.2 around a pivot, hue turning 3 per s, bloom | psychedelic swirl, rainbow spirals, kaleidoscopic fractals, fluorescent | 199-208 (**mug-tied** pivot) |
| 14 | noir | true grey, contrast up, moving venetian-blind stripes (x1 against x.35), spotlight, grain, vignette | film noir black and white, hard venetian-blind shadows, deep chiaroscuro | 210-221; **in lib** `noir` |
| 15 | cyberchrome | indigo night, 14 dark towers with cyan, magenta, amber windows, rain, magenta sweep on bright parts | cyberpunk, liquid mirror chrome with cyan and orange neon reflections | 223-239 |
| 16 | baroque | crimson-black with gold frame, rosettes, sunbursts, sparkle glyphs, hue shift to gold | baroque painting, ornate gold filigree, pearls, jewels, dramatic candlelight | 241-269 |
| 17 | rupture | cream paper with red, blue, yellow, black blocks; image split at x about 60% and slid apart; red crack | abstract art, split into flat geometric colour shapes, bold primary blocks, a jagged crack | 271-294 (**mug-tied** split) |
| 18 | surreal | peach-to-blue sky, sand floor, 4 nested copies at half scale, hue per level, anchored at the mouth | surreal dreamscape, smaller copies nested inside the mouth and ears, impossible perspective | 296-317 (**mug-tied**: mouth) |
| 19 | impressionist | blue, lilac, gold haze, soft blotches, jitter 14 px, light blur | impressionist painting, soft broken dabs of colour, hazy light, pastel garden | 319-330; **in lib** `impressionist` |
| 20 | expressionist | orange against blue stripes, posterize 6, thick dark outline ring, sway 18 px | german expressionist woodcut-painting, angular, clashing orange and blue, thick black outlines | 332-347 |
| 21 | futurist | cream ground with red, black, orange, blue streaks; 8 ghost copies with hue steps and horizontal blur | italian futurist, motion multiple-exposure, repeated in streaking motion, speed lines | 349-367; **in lib** `futurist` |
| 22 | dada | newsprint cream, ransom-note tiles, halftone dot grid, cut-out cells pasted rotated | dada photo collage, torn paper, newsprint, ransom-note letters, halftone dots | 369-404 |
| 23 | maximalist | rainbow checker, 12 tiled copies with hue per tile, dots and glitter glyphs, saturation x1.5 | maximalist overload, patterns, polka dots, stripes, flowers, jewels, glitter, clashing neon | 406-428 (**mug-tied** centre) |
| 24 | minimalist | off-white, one flat colour silhouette at half scale, one line, one falling drop | extreme minimalism, a tiny flat single-colour silhouette, nothing else | 430-441 |
| 25 | found | night-vision green, spotlight falloff, focus blur, grain .15, blinking REC dot | found-footage handheld camcorder, blown-out flashlight glare, grainy, night-vision green, REC | 443-459; **in lib** `found` |
| 26 | mecha | navy-teal field, hex mask, three rotating cyan arcs, amber SYNC readout, sparks | giant mecha transformation, metallic armour panels, bolts, hydraulics, glowing HUD | 461-482 |
| 27 | holo | black-blue grid, iridescent rainbow from luma, 10% dropout, row glitches, scanlines, bloom | holographic projection, translucent iridescent rainbow, flickering glitch blocks and scanlines | 484-498; **in lib** `holo` |
| 28 | pixeldoom | fire gradient black to red to yellow, 4 px blocks, 12-colour palette, HUD bar | retro 90s first-person-shooter pixel art, low-resolution, hellish red and brown, flames | 500-515; **in lib** `pixeldoom` |
| 29 | terror | black void, up to 260 blinking eye ovals, fisheye .22, desaturate, vignette that closes in | pure existential terror, dilated pupils, bloodshot eyes, drained colour, a black void closing in | 517-537 (**mug-tied** centre) |

Grotesque tiers (`gen2.py`): clauses 2-9, 10-19 and 20-29 get an extra sentence that makes the subject stranger each
tier. Drop it for a calm subject.

## B. The print looks (any image in, paper out)
`examples/shrek_mug/tools/renderers.py`; **in lib** by name.

| look | what defines it | recipe |
|---|---|---|
| halftone | cream paper, cyan 15 degrees, magenta 75, yellow 0, 8 px pitch, dot radius from channel density, 3 degree wobble, shadows inked down | `halftone` |
| ascii | 7x12 cells, 23-glyph ramp, green terminal tint .55 on near-black, colour kept under the glyph | `ascii` |
| dither | 1-bit, 3 px blocks, 8x8 Bayer, ink-green on pale paper | `dither` |

## C. The intro looks (model only: no frames on disk)
`examples/shrek_mug/tools/gen2.py:11-16`; the stills were not committed. They reappear in `examples/shrek_mug/shrek_mug_v5.mp4` and three cells of `examples/shrek_mug/sheet.jpg`.
Four of them are also full named looks in `filmkit/styles/looks.json` (use `look: <name>` in a brief: scene prompt, sprite
sentence, ffmpeg grade and plate effects together).

| id | look.json name | what defines it | clause |
|---|---|---|---|
| L1 | `watercolour-anime` | soft light, pastel, hand-painted | Hand-painted watercolour anime, soft light, pastel |
| L2 | `papercut` | flat matte paper, scissor-cut edges, fibre, no outlines | Layered cut-paper craft look, no outlines |
| L3 | `ink-wash` | black sumi ink in graded washes on warm rice paper, one green accent | East Asian ink-wash painting look |
| L4 | `storybook-gouache` | flat simple shapes, dry-brush, warm palette | Mid-century picture-book gouache look |
| G1/G2 | (none) | glossy photoreal ceramic, then the grotesque tier | Glossy photoreal ceramic. The subject is grotesque: ... |

## D. Sticker finishes (`examples/tools_v2/lib/stickers.js`, canvas, $0)
Five finishes that turn any art into a die-cut sticker. Each runs on the art's silhouette (`it.art`) or a drawn card.

| finish | what defines it | lines |
|---|---|---|
| glossy | white border, diagonal gradient, white highlight ellipse, inner rim, a moving glint band | 64-68, 84, 140, 154-157 |
| anime | white border plus 9 px black outline, cel shadow, halftone dots, speed lines, flash on landing | 69-74, 87, 111, 127-129 |
| holo | near-black body with diagonal hatch, rainbow overlay and sweeping sheen clipped to the shape, pale grey-blue border | 75-76, 141, 147-153 |
| flat | no shine, hard offset shadow (no blur), shaded circle, big corner radius | 77-78, 130 |
| linocut | seeded jagged edge, bone fill, colour band at the bottom, gouge hatch, multiply-orange offset text, no shine | 15-23, 79-81, 114-115 |

Recipe: `FK.sticker.build(item)` then `FK.sticker.draw(g, built, T, {dim})` (see `examples/tools_v2/README.md`).

## E. Film styles (whole-film looks, not objects)
The 12 swatches of `examples/tools_v2/assets/styles/*.jpg` are frames of earlier films, cut by `examples/tools_v2/frames.py`.
Their recipes live with the film that made them:

| style | where it is defined |
|---|---|
| Painted storybook, Flat cartoon, Painted anime, Action anime, Live shaders, Photoreal, Clay sculpt, Shape cuts, Dot lattice | `examples/showcase/README.md` (the lantern thief in five styles); `skills/match-cut/SKILL.md`; `examples/showcase/endmark` |
| Sci-fi trailer | `examples/clean_sweep/BRIEF.md`; the prompt rule is in [BOOT_DETAIL.md](../BOOT_DETAIL.md) "Mistakes already paid for" (real camera and stock, not "Unreal Engine") |
| Engraved map | `filmkit/styles/vox_map`, `docs/styles/vox-map/` |
| Paper boat | `filmkit/styles/paper_theatre`, `docs/styles/paper-theatre/README.md`, and `paper-theatre` in `looks.json` |
| Storybook anime (spirit train) | `examples/astra62/` |

## Add a look
Code: one function in `filmkit/looks_fx.py` and a key in `LOOKS` (one smoke test covers every key). Model: one row in `looks.json`
(a name used as `look: <name>`) or one clause in the table above. Add its example frame under `docs/img/` and a row here.
