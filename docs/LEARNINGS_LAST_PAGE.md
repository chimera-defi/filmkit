# Learnings from The Last Page

[The Last Page](https://github.com/ChetasLua/the-last-page) (ChetasLua, read at commit c41fef3, 2026-11-24) is a 65 s,
2048x1152, 24 fps anime short. Everything in it is painted, animated and scored in Python: numpy, opencv, pycairo,
scipy, numba and Pillow, with no image models and no image files. The repo has **no LICENSE file, so all rights are
reserved**. We read its README, PROMPT.md, docs/CONTRACT.md and engine modules for ideas only. We did not copy or vendor
any of its code or text, and we did not run its code. We compare it by reading its code and docs, not by watching its
film.

## What it does better than the kit or cut 12

- **One look, every frame.** Backgrounds, cels, effects and title are all code, so nothing drifts between shots the way
  model keyframes can. Our cut 12 and `make` films get their look from generated plates.
- **Brushwork that follows the form.** Its gouache repaints a guide picture with real strokes. Stroke direction comes
  from the image's edges, strokes go coarse to fine where the canvas still differs from the guide, and a label image
  stops paint crossing a silhouette. Before this change, `filmkit.paint` had only global texture (fbm mottle, flat dabs, paper tooth).
- **A frame budget.** Its contract says a frame costs under 2.5 s of CPU, with a target under 1 s, and every frame is a pure
  function of its number. Plates are painted once and cached as float16. Workers pipe raw frames into one ffmpeg encode.
  Its README reports about 7 minutes for the whole film on an 18-core M5 Pro, with plates already cached.
- **Hand-drawn timing in code.** Drawings are on twos and threes, with key poses, holds, smears and line boil seeded by
  drawing index. The fox alone has about 1,400 lines of drawing and acting code.
- **A synthesised score and sound.** About 3,350 lines of audio code write the score and effects, locked to the shots. Our
  kit has beds and cue effects.
- **A crew contract.** `docs/CONTRACT.md` sets a colour script in hex per shot, a frame timeline per shot, owners for
  each engine file, and a QA protocol. Each round, the owner names the three things that look least like a film still,
  checks 1:1 crops on at least six frames and strips of consecutive frames, and repeats this for at least four rounds.

## What it does worse, or what it costs

- **Bespoke size.** The engine (`lp/`) is about 7,700 lines and the shot files about 11,900 more, all for one
  film. Little of it carries to another film without rewriting. The kit turns a ten-line brief into a film.
- **No models means every character is hand-coded.** A new character or a new brief means new drawing code. The kit
  generates a character sheet and walk cycles from one line of text.
- **Heavy environment.** It needs conda-forge (pycairo has no macOS wheel), numba and 18 cores shared by eight parallel
  lanes. The kit needs Pillow, numpy, requests, ffmpeg and a browser.
- **No pipeline around it.** It has no brief parser, cost log, spend cap or automated review. Its QA is a manual protocol.
- **Not reusable.** It has no licence. We can learn from it but cannot ship any of it.

## What we adopted

1. **Stroke repaint** (`filmkit.paint.strokes.repaint`, `filmkit image repaint IN OUT [--labels L.png]`). Strokes are curved,
   follow the form, go coarse to fine and are clipped by labels. This is the public technique from Hertzmann (1998),
   implemented by an agent that saw only a technique-level spec. It applies to code-painted plates and to generated
   frames alike. First proof on the `platform` plate: the marks follow the stair edges and posts, but at 1:1 many read as
   short blocks, and the bristle streaks are faint.
2. **Timed beats in the brief.** A beat can carry its own range, such as `- Wide: (0:00-0:07) ...`. Timed beats keep their
   length, and untimed beats share what is left of `seconds:`.
3. **A colour script in the brief.** A `palette:` line is added to every image prompt.
4. **A "must not look like" list.** An `avoid:` line is added to every image prompt.
5. **A measured frame budget** (below), rather than a guess.

Briefs without the new lines parse exactly as before (`docs/coldstart/brief.md` and `brief3.md` checked).

Not adopted:
- **numba:** our per-frame time is spent in FFT blurs and image resampling, which numba does not speed up.
- **pycairo:** it is a new dependency, and Pillow plus our supersampled ink already cover it.
- **The synthesised score:** it is large and specific to one film.
- **The eight-lane crew contract:** the kit is built for one agent.

The brief format stays at key lines plus one bullet per beat, rather than their long brief, contract, shots and tools
structure. Ours is parsed by code and has to stay short enough for a fresh agent to write in one go. Their structure is
mainly a contract between parallel agent lanes.

## Render time on our host

The host is 12 cores, no GPU, and was shared with other sessions (load average 1.6 to 5.7). We rendered a code-painted
parallax shot at 2048x1152: three cached RGBA plates (far, mid, fg), each zoomed and panned per frame, then composited,
then `finish()`.

| measure | result |
|---|---|
| paint the `platform` plates once | 16.2 s |
| one frame, one process | 1.74-1.89 s (`finish` 1.23-1.29 s, plate warps 0.52 s, compositing 0.13 s) |
| `finish` by step | halation 0.57 s, grain 0.22 s, corner fringing and vignette 0.20 s, YIQ 0.16 s, tape 0.08 s, tone 0.08 s |
| throughput, 2 / 4 / 8 / 12 workers | 0.93 / 1.47 / 1.60 / 1.59 fps |
| 1,560 frames (65 s) at 12 workers | **16.3 min**, about 0.7 GB RSS per worker |
| stroke repaint of one 2048x1152 plate (default radii 16, 8, 4) | 31.0 s, one core, once per plate |

**Verdict: no, not on this host.** 1,560 frames take about 16 minutes against their 7. Per frame we are inside their
budget (about 1.9 s of CPU against their 2.5 s cap), but throughput stops growing at 4 workers. Every `finish` step is a
full-frame float32 pass, so the render is memory-bound, not compute-bound. Halation on a half-size copy changed pixels by
at most 0.1 of an 8-bit level but saved only 0.16 s a frame, so we kept it as it is. To reach about 3.7 fps, the next step
would be fewer full-frame passes (fusing the per-pixel steps, or float16), not numba on the current code. Stroke repaint
runs once per plate, never per frame, so it does not change the per-frame number.
