import pathlib, shutil, subprocess, tempfile, unittest
from filmkit.cut import camera

@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg missing")
class CameraAspect(unittest.TestCase):
    def test_square_still_is_cover_fitted_not_stretched(self):
        from PIL import Image, ImageDraw
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t); src = d / "circle.png"; out = d / "out.png"
            im = Image.new("RGB", (200, 200), "white")
            ImageDraw.Draw(im).ellipse([40, 40, 160, 160], fill="black")
            im.save(src)
            vf = camera.zoompan((1, 1, .5, .5, .5, .5), 1, 320, 180, 30)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", vf, "-frames:v", "1", str(out)], check=True)
            im = Image.open(out).convert("L"); px = im.load()
            xs = [x for y in range(im.height) for x in range(im.width) if px[x, y] < 100]
            ys = [y for y in range(im.height) for x in range(im.width) if px[x, y] < 100]
            w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
            self.assertGreater(h, 170, f"circle squashed: {w}x{h}")
            self.assertLess(abs(w - h), 15, f"circle not round: {w}x{h}")

if __name__ == "__main__":
    unittest.main()
