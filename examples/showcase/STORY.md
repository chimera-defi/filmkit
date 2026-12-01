# The Lantern Thief (showcase, 4:5 1080x1350, 24 fps, about 55 s)

**Spine:** a fox steals a girl's lantern, and the chase runs through every kind of picture until they reach somewhere real,
where the fox gives it back at a lake of floating lanterns.

**Cast (one sheet, held across every style):** Mia, about nine, short black bob, yellow raincoat, red rubber boots. A red fox
with a white-tipped tail and white chest. **Tracked object:** a round orange paper lantern with a candle (state: unlit -> lit
-> stolen -> carried lit through every world -> returned -> set on the water).

**Cause and effect:** she lights it (setup); the fox snatches it (event) and she gasps (reaction); she chases (cause of every
world change: each seam happens mid-chase on a shared frame); the fox stops at the lake and sets it at her boots (payoff); she
laughs, kneels, and sets it on the water among the others (release); they sit together (quiet end).

| # | s | style (caption) | beat | made with |
|---|---|---|---|---|
| 0 | 1.4 | (split) | cold open: ONE porch frame in five styles as five slices; "One story. Five styles." | 3 single-ref restyles of the flat keyframe + a code halftone |
| 1a | 4.5 | flat cartoon | Mia lights the lantern she holds; the fox rises, eyes on the flame | keyframe (edit of the flat key), kling-v3 |
| 1b | 5 | flat cartoon | the fox leaps, grabs the handle, runs; Mia gasps | kling-v3 |
| s1 | 1 | -> painted anime | brush reveal on Mia's gasp frame | single-ref restyle + code wipe |
| 2a | 4 | painted anime | Mia turns and runs off the porch after the fox | kling-v3 from the seam frame |
| 2b | 5 | painted anime | wide: the fox over a stone bridge, lantern glowing, Mia behind | keyframe + kling-v3 |
| s2 | 1 | -> action anime | reveal on 2b's last frame | single-ref restyle + code wipe |
| 3a | 4.5 | action anime | night rooftops: the fox leaps a gap, Mia leaps after | keyframe + kling-v3 |
| 3b | 3.4 | action anime | the lantern swings at camera and its light fills the frame | keyframe + kling-v3 |
| 4 | 6 | shaders, drawn live | inside the light: marbled paper, agate, a maple leaf, rain rings on a pond; the code-drawn lantern tumbles through and each material opens from its light | 4 glsl-studies (MIT) + canvas |
| s4 | 1 | -> live action | the pond becomes a real dusk lake | code wipe |
| 5a | 5 | live action | the fox carries the lantern along the shore to Mia (seen from behind) | keyframe + kling-v3 |
| 5b | 5 | live action | the fox sits by the lantern at her boots; she crouches and lifts it | keyframe + kling-v3 |
| 5c | 5 | live action | the lantern on the water among the others; girl and fox sit side by side (quiet end) | keyframe + kling-v3 |
| 6 | 3.5 | credits | "Made with FilmKit", model credits, not-affiliated line | code |

Tried and not used: veo3.1-fast for 5a-5c (returned 16:9, cropping lost the fox), Hailuo for 1b (duplicated lanterns).

Captions: style name at each style's first frame, 54 px, light strip, out of the bottom 150 px. No dialogue, no speech.
Sound: code-made music bed (filmkit.cut.music) with a section per style; a whoosh per seam, a soft lake bed at the end; -15 LUFS.
Frame 0: the five-style split (x-reach: sells "multi-style" fastest).
