# showcase: one story through many kinds of picture (58 s, 4:5)

A fox steals a girl's lantern. The chase runs through a flat TV cartoon, painted anime, action anime, live
shaders, a clay sculpt, a dot-lattice lantern, real photographs in a match cut and live action, and ends at a real lake where the fox gives the lantern back. The same three characters
(girl, fox, lantern) stay on model in every style, and the lantern is tracked from unlit to on the water.
Story and shot list: [STORY.md](STORY.md). Credits: [credits.md](credits.md). `recut/` holds before and after stills (`opening_after.jpg`, one frame every 0.4 s: steady cuts, the empty ring, the lantern igniting, the light opening; tension: calm 0 to 2.5 s, missed beat at 2.5 s, spike at the ignition 3.3 s, release 4 to 4.9 s); `OUT=name.mp4 OPENING=dots python3 assemble.py` writes the dot-scatter variant. Contact sheet: [sheet.jpg](sheet.jpg).

| style | how it is made |
|---|---|
| flat cartoon, painted anime, action anime | gpt-image-2 keyframes from one cast sheet, kling-v3 image-to-video |
| shaders, drawn live | a dusk valley and lake built by the lantern's own light from [shader-skills](../../docs/SHADER_SKILLS.md) functions (MIT), plus a code-drawn lantern, `seg4/` |
| opening match cut | Jupiter, the Sun, a silver coin (NASA and Commons, public domain) and a clay lantern at 0.625 s each, then a held empty ring, then the film's lantern igniting in the same circle, all locked at one centre and size by the [match-cut](../../skills/match-cut/SKILL.md) skill, `opening.py` and `opening.json` |
| clay lantern | a lantern mesh baked in code and rendered by [image-to-sculpt](../../docs/IMAGE.md) (gokayfem, MIT), `sculpt/` |
| lantern fan-out | the lit lantern's light opens as a disc onto the cold open (`OPENING=light`, default) or turns into dots that scatter (`OPENING=dots`), `opening.py` |
| end-card lantern | a dot-lattice lantern drawn with the [ascii-art](../../docs/IMAGE.md) technique (MIT), `endmark/` |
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
python3 -m filmkit shader fetch                       # shader-skills at its pinned commit
python3 -m filmkit shader bundle seg4 world atmosphereSky erodedFbm heightFog waterWaveD fresnelDielectric   # seg4/glsl/world.glsl from world.scene.glsl
bash "$KIT/filmkit/canvas/render.sh" seg4 "$PWD/art/seg4.mp4" 3   # 180 frames of the lantern flight, $0
bash "$KIT/filmkit/canvas/render.sh" endmark "$PWD/art/endmark.mp4" 3   # the end-card lantern, $0
python3 -m filmkit image fetch sculpt
python3 sculpt/make_case.py build/lantern_case && python3 -m filmkit image sculpt-stills build/lantern_case art/sculpt --every 2   # clay stills, $0
mkdir -p art/opening && cp "$KIT"/examples/match_cut/0{2,3,5}_*.jpg art/opening/   # public-domain opening images (credits.md)
python3 assemble.py                                   # build/ and lantern_thief_4x5.mp4 (x264 two-pass, under 10 MB)
```

The original run spent about $5.47 in total, including tries that were not used (veo3.1-fast $1.80, Hailuo $0.15, early
looks and seams). The shader-skills licence and credits are in `seg4/glsl/NOTICE.md` after `shader bundle`; `recut/` holds before and after stills of the shader beat (old: a tour of four materials, new: the flight that builds the lake).
