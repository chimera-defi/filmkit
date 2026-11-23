# layers: an 18 s film made 100% in code that shows its own layers switching on

One painted-paper landscape (1280x720, 30 fps), no image, video or font file. It starts as flat fills and gains one
technique at a time; each enters with a vertical wipe (0.6 s, new look left of the line, old look right) and a caption.
`scene(g, t, on, FK)` in `shots/layers.js` draws everything; every technique is gated by its flag in `on`.

| cue (s) | technique | `FK` calls |
|---|---|---|
| start | flat fills, linear pan | `camera`, `camMatrix` (all layers depth 1), `noise`, `rail`, `at`, `prog` |
| `parallax` 2.8 | per-layer depth .04 to 1.7 | `camera().layer(depth)` |
| `shading` 5.8 | gradients, flank shade, haze, cast shadow, soffit, rippled reflection | `haze`, `dapple`, `rail.place` |
| `particles` 8.8 | petals, motes, wind grass, steam, glints, gulls, paper bird | `petals`, `motes`, `glints`, `spline`, `keys`, `noise` |
| `camera` 11.8 | eased push-in following the bird, blurred foreground | `prog`, `spline`, `blurred` |
| `grade` 14.6 | warm soft-light, bloom, vignette, grain | `grade`, `vignette`, `hash`, `mk` |
`captions_off` 16.6 fades the captions; `end_fade` 17.4 to 18.0. Chimes at the five stage cues.

    export PW=<path to playwright>; cd <film-kit>
    node filmkit/canvas/render.js --project examples/layers --sheet examples/layers/out/sheet.jpg --times 1,3.1,6.1,9.1 --cols 4
    bash filmkit/canvas/render.sh examples/layers examples/layers/out/layers_raw.mp4 1
    bash examples/layers/audio/make.sh   # out/track.wav, then mux with ffmpeg
