# glsl_study: one glsl-studies shader as a whole shot

A 6 s shot drawn by the "Combed marbling bands" study from [gokayfem/glsl-studies](https://github.com/gokayfem/glsl-studies)
(MIT; licence, notices and credit in `glsl/NOTICE.md`). `uOpen` goes from 0 to 1, so the combed bands travel. A slow
push-in draws the shader larger than the frame, and a credit line sits at the bottom right. No art and no spend.

`glsl/` was made with `python3 -m filmkit glsl add examples/glsl_study print/11`. See [docs/GLSL_STUDIES.md](../../docs/GLSL_STUDIES.md)
for other studies.

```bash
bash filmkit/canvas/render.sh examples/glsl_study out.mp4 2     # 180 frames, about 80 s on a software GPU
```
