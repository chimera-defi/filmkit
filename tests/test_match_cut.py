"""Match-cut skill: circle detection and alignment on synthetic images (offline)."""
import json, pathlib, subprocess, sys, tempfile, unittest
import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/match-cut/scripts"))
import matchcut

CASES = [("a.png", (900, 700), (300, 250, 120), (200, 60, 40)),
         ("b.png", (800, 1000), (500, 620, 200), (240, 200, 60)),
         ("c.png", (1000, 800), (650, 300, 90), (20, 40, 200))]


def make(path, size, circ, colour, seed):
    rng = np.random.default_rng(seed)
    bg = np.clip(rng.normal(110, 25, (size[1], size[0], 3)), 0, 255).astype(np.uint8)
    im = Image.fromarray(bg)
    cx, cy, r = circ
    ImageDraw.Draw(im).ellipse((cx - r, cy - r, cx + r, cy + r), fill=colour)
    im.save(path)


class MatchCut(unittest.TestCase):
    def test_detect_and_render(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            items = []
            for i, (name, size, circ, col) in enumerate(CASES):
                make(t / name, size, circ, col, i)
                cx, cy, r, conf = matchcut.detect_circle(matchcut.load(t / name))
                self.assertLess(abs(cx - circ[0]), 6, name); self.assertLess(abs(cy - circ[1]), 6, name)
                self.assertLess(abs(r - circ[2]), 0.06 * circ[2] + 3, name)
                self.assertGreater(conf, 0.7)
                items.append({"file": name, "source_url": "https://example.org/" + name, "licence": "CC0", "title": name, "creator": "test"})
            (t / "manifest.json").write_text(json.dumps(items))
            out = t / "o.mp4"
            matchcut.render(t / "manifest.json", out, seconds=1.5, size=(216, 270))
            self.assertGreater(out.stat().st_size, 0)
            self.assertIn("https://example.org/a.png", (t / "credits.md").read_text())
            for k, ts in enumerate((0.1, 0.6, 1.2)):
                png = t / f"x{k}.png"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", str(out), "-frames:v", "1", str(png)], check=True)
                f = Image.open(png).convert("RGB")
                self.assertEqual(f.size, (216, 270))
                cx, cy, r, _ = matchcut.detect_circle(f)
                self.assertLess(abs(cx - 108), 5); self.assertLess(abs(cy - 135), 5)
                self.assertLess(abs(r - 0.34 * 216), 5)


if __name__ == "__main__":
    unittest.main()
