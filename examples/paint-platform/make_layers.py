"""Rebuild the art: paints the platform scene as far / mid / fg RGBA layers into ./assets (seeded, ~20 s CPU, not committed)."""
import pathlib, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
root = here.parent.parent
(here / "assets").mkdir(exist_ok=True)
subprocess.run([sys.executable, "-m", "filmkit", "image", "paint-scene", "platform", str(here / "assets" / "scene.png"),
                "--layers", str(here / "assets")], cwd=root, check=True)
