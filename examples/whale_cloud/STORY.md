# Whale Cloud film: spines

Ask (ASKS 388): the operator liked the live page ("Good job. Cute whale."). Make the short film from that scene: the breach at its best, trippy and magical, the night look (aurora, stars, glowing whale) as the payoff, no clouds riding the back. 14 s + 4 s end card, 16:9, 24 fps, sound in code.

1. **Sun to moon (chosen).** The whale leaps at sunset; at the top of the arc, hanging on the sun, the sky turns: the sun slows and becomes the moon, stars come in, the whale lights teal and magenta. It falls into a night deck, and the camera tilts up to the aurora. One idea, escalating: warm, then magic.
2. **Night swim.** Open already at night, the glowing whale breaching three times, the third one bigger. Pretty, but the turn from day to night is lost and "trippy" has no cause.
3. **Chase the sun.** Camera follows the whale through a full sunset-to-night day in one orbit. More camera work, and the hang on the sun (the page's best frame) gets no time.

Why 1: the page's best frame is the whale covering the sun at the apex; making that frame the moment the world changes gives the film a cause (the leap) and an effect (the night) on screen.

Build: `render.js` film mode maps film seconds to scene seconds (slow into the hang), sweeps time of day from sunset to night across the apex, raises aurora gain, and tilts the camera up from 10.27 to 13.34 s (about 3.07 s). `audio.py` writes the sound: calm bed, boom on the breach and on the re-entry, a shimmer through the turn. `render.js` reuses validated frames with matching settings in `--dir`, so a stopped render resumes.
