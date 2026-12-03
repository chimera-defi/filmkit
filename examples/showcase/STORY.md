# The Lantern Thief (showcase, 4:5 1080x1350, 24 fps, about 59 s)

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
| 0a | 2.5 | match cut, "Follow the light" | Jupiter, Sun, silver coin, clay lantern (3 build steps): four hard cuts at 0.625 s, the circle locked at one centre and size, a slight breathing scale | match-cut skill, NASA and Commons public-domain images, image-to-sculpt clay stills |
| 0b | 2.4 | the late beat | empty ring held 0.8 s (pulse out), the film's lantern ignites in the circle, flicker hold 0.5 s, then its light opens as a disc over the cold open in 1.1 s (variant B: the lantern turns to dots that scatter) | code, shader-style glow / ascii-art dot lattice |
| 0 | 1.4 | (split) | cold open: ONE porch frame in five styles as five slices; "One story. Many styles." (the film as a whole uses more: cartoon, painted, action anime, live shaders, clay sculpt, dot-lattice, photographs, live action) | 3 single-ref restyles of the flat keyframe + a code halftone |
| 1a | 4.5 | flat cartoon | Mia lights the lantern she holds; the fox rises, eyes on the flame | keyframe (edit of the flat key), kling-v3 |
| 1b | 5 | flat cartoon | the fox leaps, grabs the handle, runs; Mia gasps | kling-v3 |
| s1 | 1 | -> painted anime | brush reveal on Mia's gasp frame | single-ref restyle + code wipe |
| 2a | 4 | painted anime | Mia turns and runs off the porch after the fox | kling-v3 from the seam frame |
| 2b | 5 | painted anime | wide: the fox over a stone bridge, lantern glowing, Mia behind | keyframe + kling-v3 |
| s2 | 1 | -> action anime | reveal on 2b's last frame | single-ref restyle + code wipe |
| 3a | 4.5 | action anime | night rooftops: the fox leaps a gap, Mia leaps after | keyframe + kling-v3 |
| 3b | 3.4 | action anime | the lantern swings at camera and its light fills the frame | keyframe + kling-v3 |
| 4 | 6 | shaders, drawn live | the lantern's light builds the world it runs through: in black only its glow exists; sky and far ridges appear where the light reaches, mist and mid ridges as it dives, then a lake; it touches the water, rings spread, its reflection comes up (the pond the seam wipes to the real lake) | shader-skills (MIT) scene + canvas |
| s4 | 1 | -> live action | the pond becomes a real dusk lake | code wipe |
| 5a | 5 | live action | the fox carries the lantern along the shore to Mia (seen from behind) | keyframe + kling-v3 |
| 5b | 5 | live action | the fox sits by the lantern at her boots; she crouches and lifts it | keyframe + kling-v3 |
| 5c | 5 | live action | the lantern on the water among the others; girl and fox sit side by side (quiet end) | keyframe + kling-v3 |
| 6 | 3.5 | credits | a dot-lattice lantern fills in over the title, "Made with FilmKit", model and tool credits (shader-skills by gokayfem, ascii-art by 0xSero), not-affiliated line | code + ascii-art technique (MIT) |

Tried and not used: veo3.1-fast for 5a-5c (returned 16:9, cropping lost the fox), Hailuo for 1b (duplicated lanterns).

Captions: style name at each style's first frame, 54 px, light strip, out of the bottom 150 px. No dialogue, no speech.
Sound: code-made music bed (filmkit.cut.music) with a section per style; a whoosh per seam, a soft lake bed at the end; -15 LUFS.
Frame 0: Jupiter with "Follow the light" (round, big, the circle breathing); the porch-frame split follows at about 4.9 s.

**Tension curve, opening (written before the build, 12-03):** calm and steady (four round things, one every 0.625 s, 0 to 2.5 s) -> a missed beat (the circle holds empty for 0.8 s, the pulse drops out, 2.5 s) -> spike (the lantern ignites, first warm colour in the film, 3.3 s) -> flicker hold (0.5 s) -> release (its light opens onto the porch, 3.8 to 4.9 s).

**Beat plan, opening (12-03):**
1. Pattern: a metronome of four hard cuts, 0.625 s each (one beat at 96 bpm): Jupiter, the Sun, a silver coin, the clay lantern (three build steps inside its beat). Cool, pale, metal; the same circle, centre and size every time; a soft tick per cut; caption "Follow the light" from frame 0.
2. Break: the fifth beat is late. The circle holds empty (a faint ring of light on dark) for 0.8 s and the pulse drops out.
3. Ignition: the film's own lantern (unlit, the match beside it) lights in that same circle, the first warm colour, with a 0.5 s flicker hold; the world around it stays dark.
4. Release: the light opens outward over 1.1 s and reveals the cold open's five slices (variant B: the lantern turns to dots that scatter).
5. Setup and payoff: the clay lantern is the same lantern before it exists; she lights it here and the ring of light returns as the shader beat's first glow.
6. Credits name every opening image, the clay sculpt and the match-cut skill.
