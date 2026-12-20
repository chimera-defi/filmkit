# The Spirit Train: a 45 s film built in code by one model call

[the-spirit-train-720p.mp4](the-spirit-train-720p.mp4) (48 s with the credit card, 720p, 6.5 MB)

A girl on a bike and a white spirit wolf race a little red train past a lake town. A boy at a window stamps the paper
bird she sent him, and at dusk the bird flies back to her. The film has 13 shots and runs 45.0 s at 1920x1080 and
30 fps, followed by a 3 s credit card. Every pixel is drawn with the kit's canvas compositor, and the score and effects
are synthesised. Generation spend: $0.

- **Built by:** GPT-6.2 Astra at ultra effort (OpenAI Codex), in one `codex exec` call that took 36 min (163,484 tokens),
  working from [BRIEF.md](BRIEF.md).
- **Brief, direction and checks:** Claude Opus 5.5.
- **What the model measured and its known faults:** [NOTES.md](NOTES.md). These measurements are its own.
- **Checked by the director:** 1920x1080, 30 fps, 45.000 s; audio at -16.0 LUFS integrated; all 13 briefed shots present.

## Rebuild
```bash
bash examples/astra62/audio/make.sh            # score and effects, out/track.wav
filmkit render examples/astra62               # picture, finish, 720p, poster and checks
```
`filmkit render` reads `timeline.json`, `manifest.json` and the shot scripts; there is no film-local
render script. It needs node, Playwright and ffmpeg. `env.sh` finds the kit two folders up; to use a
different checkout, set `FILMKIT_HOME`.

## Compared with an earlier cut
See [COMPARE.md](COMPARE.md): side-by-side frames, what each does better, and the verdict.

## Push harder next time
1. **Tunnel:** paint it, with a textured vault, a lit mouth and wet rails.
2. **Wide shots:** give the lake and dusk wides different layouts.
3. **Texture:** add a paper or brush grain and a painterly cloud pass over the flat fills.
4. **Close-ups:** give the faces in bell and dusk boy more expression than a single line for the mouth.

Credits: built by GPT-6.2 Astra (ultra); brief and direction by Claude Opus 5.5; made with FilmKit.
