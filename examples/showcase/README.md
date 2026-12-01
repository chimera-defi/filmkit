# showcase: one story through five kinds of picture (55 s, 4:5)

A fox steals a girl's lantern. The chase runs through a flat TV cartoon, painted anime, action anime, a reel of live
shaders and live action, and ends at a real lake where the fox gives the lantern back. The same three characters
(girl, fox, lantern) stay on model in every style, and the lantern is tracked from unlit to on the water.
Story and shot list: [STORY.md](STORY.md). Contact sheet: [sheet.jpg](sheet.jpg).

| style | how it is made |
|---|---|
| flat cartoon, painted anime, action anime | gpt-image-2 keyframes from one cast sheet, kling-v3 image-to-video |
| shaders, drawn live | four [glsl-studies](../../docs/GLSL_STUDIES.md) materials (MIT) and a code-drawn lantern, `seg4/` |
| live action | gpt-image-2 keyframes, kling-v3 |
| style changes | the outgoing clip's last frame, restyled with that frame as the ONLY reference, then a code brush wipe |
| cold open, captions, credits, music | code (`assemble.py`, `filmkit.cut.music`) |

What worked and what didn't:
- A restyle with two references re-added objects that had left the frame (the fox and lantern back on the porch).
  One reference and an "Edit this image: change ONLY the art style ... do not add or remove anything" prompt kept
  the composition, pose and expression.
- The cold open is one frame (`look_flat`) restyled three times plus a code halftone, cut into five slices, so the
  slices line up into one picture.
- veo3.1-fast returned 16:9 from a 4:5 keyframe; the 4:5 crop lost the fox. kling-v3 keeps the keyframe's aspect.
- Kling clips are 24 fps, so the master is 24 fps; at 30 fps every fourth frame repeats on pans.

## Make it

```bash
KIT=/abs/path/to/film-kit; export PYTHONPATH=$KIT
cp -r "$KIT/examples/showcase" ./showcase && cd showcase
python3 gen.py                                        # paid, about $3.30, writes art/ and cost.log
python3 -m filmkit glsl fetch
for s in print/11 minerals/01 leaves/02 liquids/14; do python3 -m filmkit glsl add seg4 $s; done
bash "$KIT/filmkit/canvas/render.sh" seg4 "$PWD/art/seg4.mp4" 3   # 180 frames of shader reel, $0
python3 assemble.py                                   # build/ and lantern_thief_4x5.mp4 (x264 two-pass, under 10 MB)
```

The original run spent about $5.47 in total, including tries that were not used (veo3.1-fast $1.80, Hailuo $0.15, early
looks and seams). The shader studies' licence and credits are in `seg4/glsl/NOTICE.md` after `glsl add`.
