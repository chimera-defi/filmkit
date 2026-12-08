# instant_showcase: "One Idea. A Thousand Worlds." (2026-12-08)

54 s, 1920x1080, 30 fps, built entirely in code (no image, video or API call). One hand-painted look: paper grain, brush-blob shapes, painted shadows;
ivory `#f1ead8`, teal `#1f9d9a`, amber `#f2a33a`, ink `#2a2623`, plus one accent per beat. One robot (round teal eyes, blink, look, squash on landing) with an amber lantern in its chest.
The amber light is the thread: each beat starts with a brush wipe grown out of the chest light, and a spark flies to the new scene's focal circle.

| s | beat | what happens |
|---|---|---|
| 0-5 | Instant | title and robot lit at frame 0; worlds pop in a row |
| 5-12 | research | pages sweep in, margin notes, magnifier finds a highlighted line |
| 12-19 | Atlas / Sterling | map table, bar chart, compass; painted labels only |
| 19-26 | crypto | block chain, coins, lock; the robot links a block |
| 26-33 | Agent Host / SHA | machine rack, scrolling hex, nonce ticks, hash matches |
| 33-40 | meadow | clouds, wind in grass, a small ember spirit |
| 40-50 | Chimera | lion (map), goat (grass), serpent (hash blocks), coin scales; the robot passes it the light |
| 50-54 | credits | standard FilmKit end card |

Sound (`audio/make.py`, numpy only, seeded): 120 bpm so each beat change falls on a bar line; soft kick, plucked A-minor pentatonic, brushed hats, a swish on each wipe, a chime on each handoff, end swell.

```bash
bash build.sh        # -> out/instant_showcase.mp4 (about 70 s; needs uv, bun or node, ffmpeg, Playwright)
```
`make.py` writes `v169/` (git-ignored); `shots/film.js` draws every frame as a pure function of time (no `Math.random`). Look library: `docs/LOOKS.md`.

Directed by Iris: Claude Sonnet 5.5. Story and storyboard: ChatGPT Instant. Painted, animated and scored in code.
