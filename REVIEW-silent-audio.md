# Independent render review

VERDICT: fix — f9aa2f751751507b35c25676565d7a68610737fa drops audible cues when integrated loudness is unavailable.

Reviewed dd9741f708 through the requested tip. The worktree started one commit later at 3fdd5b0ee411bd624024016def6e3ddd6f0930f6, which only adds uv.lock.

At the reviewed tip, synthesize_audio passes None to finish_film for a 250 ms tone. FFmpeg reports −70 LUFS despite a −18.1 dBFS true peak. Both presets then omit the stream. Commit 06cf5bc5b351cc6591f473f29c715d1390ffcf7b checks the peak, pads audible cues and retries normalization. If integrated loudness remains unavailable, final checks still require AAC for a finite peak and skip the LUFS target.

The original 20 render tests passed. After the fix all 23 targeted tests and six subtests passed, including the empty-events regression. Both manual renders below returned zero with AAC at −16 LUFS. No new tests added. Full Python and Node suites omitted per scope.

## Review and verification commands

```bash
git diff dd9741f708 f9aa2f751751507b35c25676565d7a68610737fa -- filmkit/render.py tests/test_render.py
git diff --stat f9aa2f7 HEAD
uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -v tests/test_render.py
ffmpeg -hide_banner -nostats -f lavfi -i sine=duration=0.25 -af ebur128=peak=true -f null - 2>&1 | tail -14
ffmpeg -hide_banner -nostats -f lavfi -i anullsrc=d=0.25 -af ebur128=peak=true -f null - 2>&1 | tail -3
uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -v tests/test_render.py tests/test_loud.py
uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python - <<'PY'
import pathlib, runpy, subprocess, tempfile
from filmkit import render, check
make = runpy.run_path("tests/test_render.py")["make_film"]
for preset in ("final", "draft"):
    with tempfile.TemporaryDirectory() as d:
        film = make(pathlib.Path(d), w=160, h=90, fps=30, duration=2.0)
        (film / "out").mkdir(exist_ok=True)
        subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i","sine=duration=0.25",film/"out/track.wav"],check=True)
        rc = render.main([str(film),"--preset",preset,"--jobs","1"])
        path = film / "out" / ("final.mp4" if preset=="final" else "draft/draft.mp4")
        print(preset,rc,check.probe(path)["audio_codec"],render.loud.levels(path))
PY
git diff --check
```
