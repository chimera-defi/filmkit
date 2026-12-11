# Blender headless spike (ASKS 207), 2026-12-11

**Verdict: wrap-only.** Blender runs headless on this CPU-only host, but it is a 1.1 GB external binary, not a Python dependency. Call it as a subprocess for 3D shots; do not adopt it into the core.

## Install route (no sudo, no account, no spend)
- `pip install bpy` FAILED in a python3.12.3 venv. Exact error: `ERROR: Could not find a version that satisfies the requirement bpy (from versions: none)` then `ERROR: No matching distribution found for bpy`. (PyPI bpy wheels target python 3.11; only 3.12 is on the host.)
- Worked: `curl -LO https://download.blender.org/release/Blender4.5/blender-4.5.17-linux-x64.tar.xz` (378 MB, 3.6 s), `tar xf` (16.6 s). Run `blender -b -P script.py -- args`.
- Size: 378 MB download, 1129 MB unpacked. Version printed: `Blender 4.5.17 LTS`.

## Measured (12 cores, Intel UHD 630 unused, scene: cube + 20 m floor + sun, 16 samples)
| Engine | 1080x1350 still | 24 frames at 854x480 |
|---|---|---|
| Cycles CPU | 11.6 s | 96.1 s (4.0 s/frame) |
| Eevee (BLENDER_EEVEE_NEXT) | 8.5 s (incl. startup) | ~99 s (about 4.3 s/frame, file mtimes frame 1 to 24) |

- Eevee works without GPU: EGL prints `Permission denied` on /dev/dri and `EGL_BAD_MATCH` but falls back to software GL; all 24 frames and the still rendered. It burns all cores (user 1m0s for an 8 s still) and is no faster than Cycles CPU, so its usual speed edge is gone here.
- Outputs are valid PNGs (still 1080x1350). Frame times are for a trivial scene; real scenes and higher samples scale up.

## Plugging in beside filmkit/canvas
- Add a `blender` shot kind: write a small bpy script per shot, run `blender -b -P shot.py -- <json>` to a PNG sequence, then feed the frames to the same ffmpeg encode step canvas shots use.
- Keep the binary outside the repo (path from an env var like `BLENDER_BIN`), gate on it being present, and prefer Cycles CPU with a low sample count plus denoise for stable output; budget about 4 s/frame at 480p before scene cost.
