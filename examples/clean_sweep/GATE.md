# AI-tell gate (12-05)

A blind gpt-6.1-sol read of frames from the cut. It produced the README's realism scores, and the ship bar is 8.

| run | file | frames at (s) | score |
|---|---|---|---|
| v1 | v1 720p cut | 2.5 11.5 14.0 25.0 37.5 47.0 56.8 64.0 | 3.9 |
| v2 | `out/clean_sweep.mp4`, before the c07s retake | same 8 | 6.6 |
| v2, 12 frames | same file | the 8 above + 19.5 40.0 58.4 75.0 | 6.8 |

```bash
mkdir -p gate && i=1; for t in 2.5 11.5 14.0 25.0 37.5 47.0 56.8 64.0; do
  ffmpeg -v error -y -ss $t -i out/clean_sweep.mp4 -frames:v 1 -q:v 3 gate/f$i.jpg; i=$((i+1)); done
codex exec --skip-git-repo-check -m gpt-6.1-sol -c model_reasoning_effort=medium --cd gate --sandbox read-only \
  "$(sed -n '/^PROMPT$/,/^END$/p' GATE.md | sed '1d;$d')" -i f1.jpg,f2.jpg,f3.jpg,f4.jpg,f5.jpg,f6.jpg,f7.jpg,f8.jpg </dev/null
```
For the 12-frame run, add the four extra times and change "These 8 frames (f1..f8, in order)" to "These 12 frames (f1..f12, in order)".

PROMPT
You are a film colourist and VFX supervisor. These 8 frames (f1..f8, in order) come from one 89-second sci-fi trailer. Ignore the on-screen titles and HUD/terminal graphics (they are deliberate overlays). For each frame score 1-10 how much it reads as live-action film footage (10 = indistinguishable from a real shot film) versus AI-generated or CG imagery (1 = obvious). For each frame name every concrete visible tell (malformed hands/faces/limbs, melted objects, impossible geometry, pasted-on compositing, plastic sheen, oversaturation, mismatched light, text gibberish), with where in the frame it is. Then give an overall score and the single fix that would raise it most. Be strict and specific; plain text, under 350 words.
END
