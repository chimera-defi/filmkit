# sand3d assessment (spike, 2026-11-24)

[sand3d](https://github.com/Sandflow-ai/sand3d) (Apache-2.0, v1.7.0, first public release 2026-11-04) is a Python
vocabulary for building 3D assets on top of Blender's `bpy`. We checked whether it is worth using as a 3D-to-sprite
route for props. The budget was one hour and $0. All numbers come from commands run on a 12-core Linux host with no GPU.

**Verdict: wrap.** It stays an optional dependency, behind `filmkit.model3d` (65 lines).
- Use it for rigid props whose perspective or turning has to be right, such as a carriage on rails, a lantern that
  turns or a cart crossing a frame.
- Don't use it for anything that deforms, like characters, cloth, water or foliage. Those stay as generated art plus
  code motion (see `recipes/rigid-vehicle.md` for the same split).

## Install

| item | value |
|---|---|
| host Python | 3.12 (bpy 4.5 wheels need 3.11, so the spike used a separate 3.11 venv) |
| `pip install sand3d` | 33 s wall, exit 0, no compiler needed |
| venv size | 952 MB (bpy 4.5.17 LTS, sand3d 1.7.0, numpy 1.26.4) |
| headless | works; prints harmless `EGL Error (0x3009): EGL_BAD_MATCH` lines |
| licence | sand3d is Apache-2.0; bpy is Blender (GPL). The kit only imports it at run time if the user installed it, and never bundles it. |

## Speed and memory (Workbench, CPU)

| job | time | peak RSS |
|---|---|---|
| build the two props (sand3d verbs) | 0.2-1.0 s | |
| 16-view turntable, 512 px | 0.6-1.0 s per frame (first frame 1.2-4.5 s) | 476-530 MB |
| one 2048x1152 view through a paint camera | 1.3-1.6 s | |
| gouache + `finish()` over a 2048x512 sheet | 1.2 s | |

Over four runs, the s/frame figures moved by about 2x with host load.

## Determinism

- Two runs of the same build gave pixel-identical frames (max difference 0 on all 32).
- The PNG bytes differ because of metadata, so compare pixels, not file hashes.
- `s3d.fingerprint()` was stable across runs (`95c4850c75e76153`).

## Quality against our gouache look
![Turntable after gouache + finish](img/sand3d_turntable.jpg)

![Left: sand3d carriage through the plate camera. Right: hand-projected boxes](img/sand3d_vs_code.jpg)


- **Lighting.** STUDIO lighting reads as dark plastic. FLAT lighting with object outlines gives exact palette colours
  and a clean cel shape, and it takes gouache and `finish()` well: the turntable sheet looks painted after a one-second pass.
- **Composited into a shot.** We rendered a carriage through the same pinhole camera as the code-painted `platform`
  plate (`filmkit.paint.cam.Camera`), on the plate's rails. It sits right:
  - perspective, the curved roof and occlusion are all correct;
  - the alpha mask exactly matches the same render aimed with Blender's track-to constraint (IoU 1.0).
- **Against hand code.** A hand-projected box carriage in the same spot took more code and still got the face order
  wrong. Occlusion is where 3D pays.
- **Weak spots:**
  - FLAT shading hides cut-through windows (the interior has the same colour as the hull), so openings need a dark
    inner material;
  - the props are geometric and need the paint pass to stop looking like CAD.

## Traps found

- **Depth range.** sand3d works in millimetres. A Blender camera with `clip_end = 1e7` loses depth precision, and
  coplanar-ish parts tear (ragged stripes). `model3d` sets a bounded clip range.
- **Camera match.** Our `Camera.R` rows are right, up and forward. Blender cameras look down -Z, so the camera matrix
  columns are (right, up, -forward), with the horizontal FOV from `2·atan(w / 2 / fl)`.
- **Missing bpy.** The wrapper checks for bpy before anything else. Without it, the call raises a `RuntimeError` that says how to install it.

## Recipe

```python
# python3.11 -m venv v && v/bin/pip install sand3d pillow   (1 GB; not part of the kit's deps)
import sand3d as s3d
from filmkit import model3d
from filmkit.paint.cam import Camera
def build():                                   # millimetres, +Z up
    body = s3d.box("body", 9000, 2600, 2600); s3d.material(body, "painted_metal", color="#2f5d62")
    return s3d.at(s3d.group("car", body), x=5517, y=16500, z=-230, rz=90)
cam = Camera((1.2, -6, 1.6), (.15, 3.95, 1.0), 55, 2048, 1152)   # the plate's camera, metres
model3d.render(build, "art/car.png", cam)        # RGBA sprite, aligned to the plate
model3d.turntable(build, "art/car_views", n=16)  # for a prop that turns
```

Then paint it: run `filmkit.paint.texture.gouache` on the sprite's RGB with its alpha as the mask, add a little mist
for its depth, composite it between the plate's far and mid layers, and run `finish()` on the frame.
