"""filmkit.cut.key (chroma key, alpha fade) and audio beds."""
import unittest, tempfile, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from PIL import Image
from filmkit.cut import key, audio

class KeyBed(unittest.TestCase):
    def test_key_and_fade(self):
        d = pathlib.Path(tempfile.mkdtemp()); im = Image.new("RGB", (100, 100), (255, 0, 255))
        im.paste((200, 120, 40), (30, 30, 70, 70)); im.save(d / "a.png")
        size = key.key(d / "a.png", d / "b.png", pad=0); out = Image.open(d / "b.png")
        self.assertLessEqual(size[0], 44); self.assertEqual(out.getpixel((size[0] // 2, size[1] // 2))[3], 255)
        Image.new("RGB", (10, 10), (9, 9, 9)).save(d / "c.png"); key.fade_alpha(d / "c.png", d / "d.png", 0.2, 0.6)
        o = Image.open(d / "d.png"); self.assertEqual(o.getpixel((5, 0))[3], 0); self.assertEqual(o.getpixel((5, 9))[3], 255)
    def test_spill(self):
        """A dark gap tinted by the key (90,20,90) keeps full alpha by default and is cleared with spill; skin is kept."""
        d = pathlib.Path(tempfile.mkdtemp()); im = Image.new("RGB", (60, 20), (255, 0, 255))
        im.paste((90, 20, 90), (10, 5, 25, 15)); im.paste((236, 180, 150), (30, 5, 50, 15)); im.save(d / "a.png")
        key.key(d / "a.png", d / "b.png", pad=0, trim=False); key.key(d / "a.png", d / "c.png", pad=0, trim=False, spill=40)
        b, c = Image.open(d / "b.png"), Image.open(d / "c.png")
        self.assertEqual(b.getpixel((17, 10))[3], 255); self.assertLess(c.getpixel((17, 10))[3], 170)
        self.assertEqual(c.getpixel((40, 10)), (236, 180, 150, 255))
    def test_tween(self):
        """In-betweens replace the held frames of a stepped take; key frames and length stay."""
        import subprocess, shutil
        from filmkit.cut import tween
        if not shutil.which("ffmpeg"): self.skipTest("no ffmpeg")
        d = pathlib.Path(tempfile.mkdtemp())
        for i in range(10):                                   # a square that jumps 12 px every 3rd frame
            f = Image.new("RGB", (160, 96), (40, 60, 90)); f.paste((230, 200, 80), (20 + 12 * (i // 3), 30, 52 + 12 * (i // 3), 62))
            f.save(d / f"{i:02d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-framerate", "24", "-i", str(d / "%02d.png"), "-crf", "4", "-pix_fmt", "yuv420p",
                        str(d / "a.mp4")], check=True)
        s0 = tween.scan(str(d / "a.mp4")); self.assertEqual(tween.tween(str(d / "a.mp4"), str(d / "b.mp4"), 0, 9), 10)
        s1 = tween.scan(str(d / "b.mp4")); self.assertEqual(len(s1), 10)
        self.assertLess(s0[1], .05); self.assertGreater(s0[3], 1)             # held, then a jump
        self.assertLess(max(s1[1:]), .8 * max(s0[1:])); self.assertGreater(min(s1[1:]), .1)   # every frame moves a little
    def test_bed(self):
        b = audio.bed("wind", 2.0); self.assertEqual(len(b), 2 * audio.SR); self.assertGreater(max(map(abs, b)), 0.01)
        self.assertLess(abs(b[0]), 0.01)

class Cells(unittest.TestCase):
    def test_cells_and_strip_usage(self):
        import subprocess
        from filmkit.cut import cells
        d = pathlib.Path(tempfile.mkdtemp()); sh = Image.new("RGB", (200, 100), (255, 0, 255))
        for i in range(4): sh.paste((200, 100, 30), (i * 50 + 10, 20 + i * 2, i * 50 + 40, 70))
        sh.save(d / "s.png"); c = cells.build(d / "s.png", d, "f", cols=4, rows=1)
        self.assertEqual(len(c["frames"]), 4); self.assertGreater(c["stride"], 0)
        sizes = {Image.open(f).size for f in c["frames"]}; self.assertEqual(len(sizes), 1)
        r = subprocess.run([sys.executable, "-m", "filmkit.review.strip"], capture_output=True, text=True, cwd=pathlib.Path(__file__).parents[1])
        self.assertIn("Usage", r.stderr); self.assertNotIn("Traceback", r.stderr)

    def test_ref_registration_and_key_edge(self):
        from filmkit.cut import cells, key
        d = pathlib.Path(tempfile.mkdtemp())
        ref = Image.new("RGBA", (120, 80), (0, 0, 0, 0)); ref.paste((200, 100, 30, 255), (0, 10, 120, 80)); ref.save(d / "ref.png")
        sh = Image.new("RGB", (200, 100), (255, 0, 255))
        for i in range(4): sh.paste((200, 100, 30), (i * 50 + 10, 20, i * 50 + 40, 70 - i * 6))   # pose cells of differing height
        sh.save(d / "s.png"); c = cells.build(d / "s.png", d, "p", cols=4, rows=1, ref=d / "ref.png")
        self.assertEqual(len({Image.open(f).size for f in c["frames"]}), 1)
        # a pixel exactly at the key tolerance must not divide by zero
        c2 = cells.build(d / "s.png", d, "q", cols=4, rows=1, ref=d / "ref.png", scale=0.5)
        self.assertAlmostEqual(c2["scale"], 0.5)                                  # fixed scale for a sheet whose cell 0 is not full-body
        im = Image.new("RGB", (8, 8), (255, 0, 255)); im.putpixel((4, 4), (200, 100, 30)); im.putpixel((3, 4), (255, 70, 255))   # distance 70 == tol
        im.save(d / "e.png"); key.key(d / "e.png", d / "e_out.png", trim=False); self.assertTrue((d / "e_out.png").exists())

    def test_align_feet_on_hind_paw(self):
        from filmkit.cut import cells
        d = pathlib.Path(tempfile.mkdtemp()); ref = Image.new("RGBA", (120, 80), (0, 0, 0, 0))
        ref.paste((100, 60, 20, 255), (20, 60, 32, 80)); ref.paste((200, 100, 30, 255), (10, 10, 110, 60)); ref.save(d / "ref.png")
        sh = Image.new("RGB", (400, 100), (255, 0, 255))
        for i, hx in enumerate((10, 30, 22, 40)):                              # same fox, hind paw planted at a different x per cell
            sh.paste((200, 100, 30), (i * 100 + 5, 10, i * 100 + 95, 70)); sh.paste((100, 60, 20), (i * 100 + hx, 70, i * 100 + hx + 12, 95))
        sh.save(d / "s.png")
        c = cells.build(d / "s.png", d, "a", cols=4, rows=1, ref=d / "ref.png", scale=1.0, align=d / "ref.png", alignfx=0.5)
        hind = [cells.contacts(Image.open(f))[0] - c["fx"] * Image.open(f).width for f in c["frames"]]
        self.assertLess(max(hind) - min(hind), 1.5, hind)                      # hind paw on one anchor-relative x in every cell
        self.assertGreater(max(abs(v) for v in c["align_dx"]), 5)              # and the shift was needed
