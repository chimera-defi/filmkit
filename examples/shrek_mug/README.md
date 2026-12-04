# shrek_mug: one object, 29 renderers (56 s, 16:9)

A possessed green ogre-face ceramic mug is pushed through 29 picture
styles in order, from photoreal ceramic to pure terror, getting more grotesque as it goes. It opens on a mesh cut
through FilmKit looks (counted n/8), then a dark-horror scene: a pale man at a CRT watches the mug on his screen, grows hair, and
the mug bursts out. The film ends with the mug swallowing a glowing orb, then a credits card.
Contact sheet: [sheet.jpg](sheet.jpg). Poster: [poster.jpg](poster.jpg). Cut: `shrek_mug_v5.mp4` (854 px wide copy).

## How it is made
| part | how |
|---|---|
| mug in 29 styles | one gpt-image-2 edit of a single base mug per style (`tools/gen2.py`, `tools/styles.py`), on flat magenta, keyed with `tools/prep.py`. A tier suffix makes the mug more grotesque at cuts 2-9, 10-19 and 20-29. |
| code-drawn looks (glitch, pixel, ASCII, halftone, ...) | numpy and PIL in `tools/styles_fx.py`, `tools/renderers.py`, helpers in `tools/fx.py` ($0) |
| intro | mesh cut, then the CRT room, bald-to-hairy man and the mug leaving the screen (`tools/intro.py`) |
| drool | an ooze metaball field: drip cycles of grow, stretch, detach, fall under gravity, retract; lip body, tears, a pool with splash bumps (`slime()` in `tools/render.py`) |
| camera | six moves, one per cut (push, pull, whip-pan with motion blur, roll, punch-in, orbit), `cam2()`; shake grows over the film |
| sound | numpy synth, a four-hit beat grid per cut (`tools/audio.py`), loudnorm to -16 LUFS |

## Make it
```bash
export KIT=/abs/path/to/film-kit PYTHONPATH=$KIT
cp -r $KIT/examples/shrek_mug ./shrek_mug && cd shrek_mug && mkdir art
# put the base mug at art/mug_1.png: a mug on flat magenta #ff00ff. Mouth, eye and crop positions are hard-coded
# for our mug (render.py, intro.py), so another mug needs those edited. Then
python3 tools/gen2.py && python3 tools/gen_intro2.py     # paid: gpt-image-2 at about $0.0085 a call, about $0.33 for the 39 calls; the project's total spend was $0.68
python3 tools/prep.py && python3 tools/prep2.py          # key the magenta out into art/k/ and art/k2/
python3 tools/render.py tl                               # writes timeline.json (43.7 s montage, 1349 frames with intro)
python3 tools/audio.py && python3 tools/intro_audio.py   # audio_raw.wav, audio_intro_raw.wav
F=frames bash tools/runall.sh                            # 12 parallel workers, 1280x720 at 24 fps
(cd art && ffmpeg -i audio_intro_raw.wav -af atempo=1.36 intro_fast.wav)     # intro audio, same 1.36 as the picture clock
(cd art && ffmpeg -i intro_fast.wav -i audio_raw.wav -filter_complex '[0][1]concat=n=2:v=0:a=1,loudnorm=I=-16' audio.wav)   # inputs are mono 44.1 kHz wavs in art/
ffmpeg -framerate 24 -i frames/f%05d.png -i art/audio.wav -c:v libx264 -pix_fmt yuv420p -crf 24 -c:a aac -ar 48000 -b:a 160k out.mp4
```
The two audio ffmpeg lines run inside `art/` (the mux reads `art/audio.wav`); scipy is required. `art/` is not committed (generated). The scripts read `timeline.json` and `art/` from the current directory and the kit from `$KIT`.

## What worked, what to reuse
- **Speed is a number, so measure it.** Operators said "faster" twice before it landed. Mean frame-to-frame change
  (numpy mean abs diff of consecutive 1280x720 montage frames, against the first 58.2 s cut) went 14.7 to 23.4 (+59 %, measured at full size; a re-measure on the scaled 854 px copy read 21.7-27.6 depending on scale) when holds dropped from about 2.0 s to 1.05-1.4 s, every
  cut got a camera move and the white flash was replaced by a two-frame chroma tear. Report that number.
- **Compress an intro by time-scaling the clock, not by cutting.** `frame_u8(t * 1.36)` plus `atempo=1.36` on its audio
  kept every beat and shortened 17 s to 12.5 s with picture and sound in step.
- **One base image, edit per style.** Editing the same mug with a style prompt kept the object on model through 29
  looks; a magenta background keys cleanly for code-drawn camera moves.
- **A drawn thing the viewer must read gets its real colour.** The mug on the CRT was an unreadable ASCII smudge; the
  real colour mug that blends to ASCII late reads at once.
- **Ooze needs gravity and a pool.** Two stiff stalks read as sticks. Varying thickness, a bulb that stretches before
  it detaches, a falling drop and a pool where it lands read as slime.
- **Don't invent new characters when asked for one object.** Cartoon and extra characters were rejected twice; the
  mug in different renderers, plus the one creepy human, was the brief.
- Rough spot: the noir cut (14) is very dark and striped.

Credits: Images: GPT Image 2. Film, motion, sound: Claude Sonnet 5.5. FilmKit.
