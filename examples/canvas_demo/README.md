# canvas_demo

A 3 s, 1280x720, 30 fps pond scene that exercises every feature of the filmkit canvas compositor
(see `docs/CANVAS.md`): multiplane camera with parallax over six depths, plate, tinted sprites with contact shadow,
rig (breath, blink, sway, neck-pivot head), reed sway, water ripple, petals, motes, splash on a cue, a clip layer,
grade, vignette, a built-in `src`+`move` shot, a dissolve, a fade-in and an end fade.

All art is generated, nothing binary is committed:

    python3 examples/canvas_demo/make_assets.py                 # PIL + ffmpeg lavfi -> assets/ (gitignored)
    python3 -m filmkit.timeline examples/canvas_demo/timeline.json   # prints "timeline ok"
    PW=/path/to/node_modules/playwright filmkit/canvas/render.sh examples/canvas_demo out.mp4 3
    PW=... node filmkit/canvas/render.js --project examples/canvas_demo --sheet sheet.jpg --times 0.2,0.7,1.3,1.6,2.4,2.9
