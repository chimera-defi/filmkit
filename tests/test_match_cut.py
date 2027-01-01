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
    def test_landing(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            for i, (name, size, circ, colour) in enumerate(CASES[:2]):
                make(t / name, size, circ, colour, i)
            make(t / "half.png", (450, 350), (150, 125, 60), CASES[0][3], 2)
            cmd = [sys.executable, matchcut.__file__, "landing", str(t / "a.png")]
            for other, args, code, offset, ratio in (
                ("half.png", [], 0, 0.0, 1.0),
                ("b.png", [], 1, 0.462, 1.458),
                ("b.png", ["--tol", "0.5"], 0, 0.462, 1.458),
            ):
                with self.subTest(other=other, args=args):
                    result = subprocess.run(cmd + [str(t / other)] + args, capture_output=True, text=True)
                    self.assertEqual(result.returncode, code, result.stderr)
                    self.assertEqual(len(result.stdout.splitlines()), 1)
                    status, shift, scale = result.stdout.split()
                    self.assertEqual(status, "FLAG" if code else "OK")
                    self.assertAlmostEqual(float(shift.removeprefix("offset=")), offset, delta=0.02)
                    self.assertAlmostEqual(float(scale.removeprefix("radius_ratio=")), ratio, delta=0.04)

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

    def test_hold_and_mask(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            items = []
            for i, (name, size, circ, col) in enumerate(CASES):
                make(t / name, size, circ, col, i)
                items.append({"file": name, "source_url": "u", "hold": (1.0, 0.5, 0.5)[i], "mask": 1.3})
            (t / "m.json").write_text(json.dumps(items))
            out = t / "o.mp4"
            matchcut.render(t / "m.json", out, seconds=2.0, size=(216, 270))
            # holds 1.0 : 0.5 : 0.5 of 2 s -> cuts at 1.0 s and 1.5 s
            def mean_at(ts):
                png = t / f"h{ts}.png"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", str(out), "-frames:v", "1", str(png)], check=True)
                return np.asarray(Image.open(png).convert("RGB"), np.float32)
            a, b = mean_at(0.9), mean_at(1.1)
            self.assertGreater(np.abs(a - b).mean(), 3)  # cut near 1.0 s, not at 0.67 s
            self.assertLess(np.abs(mean_at(0.6) - mean_at(0.8)).mean(), 3)  # same picture before the cut
            f = mean_at(0.3)
            self.assertLess(f[:4, :4].mean(), 8)  # corners painted black by the mask

    def test_dissolve_blends_across_the_cut(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            for i, name in ((0, "a.png"), (2, "c.png")):
                _, size, circ, col = CASES[i]
                make(t / name, size, circ, col, i)
            (t / "d.json").write_text(json.dumps([
                {"file": "a.png", "source_url": "u"}, {"file": "c.png", "source_url": "u"}]))
            out = t / "d.mp4"
            subprocess.run([sys.executable, matchcut.__file__, "render", "--manifest", str(t / "d.json"),
                            "--out", str(out), "--seconds", "1.5", "--size", "216x270", "--dissolve", "0.25"],
                           check=True, capture_output=True)
            def frame_at(ts):
                png = t / f"d{ts}.png"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", str(out), "-frames:v", "1", str(png)], check=True)
                return np.asarray(Image.open(png).convert("RGB"), np.float32)
            a, early, mid, b = frame_at(0.1), frame_at(0.45), frame_at(0.65), frame_at(0.95)
            self.assertLess(np.abs(early - a).mean(), 3)      # before the 0.25 s dissolve starts at 0.5 s
            self.assertGreater(np.abs(a - b).mean(), 10)
            self.assertGreater(np.abs(mid - a).mean(), 4)     # mid-dissolve is a real blend
            self.assertGreater(np.abs(mid - b).mean(), 4)

    def test_invalid_circle_override_falls_back_to_detection(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            make(t / "a.png", (900, 700), (300, 250, 120), (200, 60, 40), 0)
            im = matchcut.load(t / "a.png")
            self.assertEqual(matchcut.circle_for({"circle": [300, 250, 120]}, im), (300.0, 250.0, 120.0, 1.0))
            detected = matchcut.detect_circle(im)
            for bad in ([0, 0, 0], [float("nan"), 250, 120], ["x", 250, 120], [1, 2], 5, {"cx": 300}, "300,250,120"):
                with self.subTest(circle=bad):
                    self.assertEqual(matchcut.circle_for({"circle": bad}, im), detected)

    def test_load_applies_exif_orientation(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            im = Image.new("RGB", (600, 400), (30, 30, 30))
            d = ImageDraw.Draw(im)
            d.ellipse((200, 100, 400, 300), fill=(230, 230, 230))
            d.rectangle((0, 0, 50, 50), fill=(255, 0, 0))
            exif = Image.Exif(); exif[274] = 6
            im.save(t / "o.jpg", exif=exif)
            loaded = matchcut.load(t / "o.jpg")
            self.assertEqual(loaded.size, (400, 600))
            self.assertGreater(loaded.getpixel((390, 10))[0], 200)
            self.assertLess(loaded.getpixel((10, 10))[0], 100)
            cx, cy, r, _ = matchcut.detect_circle(loaded)
            self.assertLess(abs(cx - 200), 6); self.assertLess(abs(cy - 300), 6)

    def test_mask_outside_only_outside(self):
        im = Image.new("RGB", (100, 100), (200, 200, 200))
        m = np.asarray(matchcut.mask_outside(im, (100, 100), 50, 50, 20, 1.2))
        self.assertEqual(tuple(m[50, 50]), (200, 200, 200)); self.assertEqual(tuple(m[0, 0]), (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
