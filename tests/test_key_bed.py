"""filmkit.cut.key (chroma key, alpha fade) and audio beds."""
import unittest, tempfile, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from PIL import Image, ImageDraw
from filmkit.cut import key, audio, cells

def temp_path(case):
    tmp = tempfile.TemporaryDirectory()
    case.addCleanup(tmp.cleanup)
    return pathlib.Path(tmp.name)

class KeyBed(unittest.TestCase):
    def test_key_and_fade(self):
        d = temp_path(self); im = Image.new("RGB", (100, 100), (255, 0, 255))
        im.paste((200, 120, 40), (30, 30, 70, 70)); im.save(d / "a.png")
        size = key.key(d / "a.png", d / "b.png", pad=0); out = Image.open(d / "b.png")
        self.assertLessEqual(size[0], 44); self.assertEqual(out.getpixel((size[0] // 2, size[1] // 2))[3], 255)
        Image.new("RGB", (10, 10), (9, 9, 9)).save(d / "c.png"); key.fade_alpha(d / "c.png", d / "d.png", 0.2, 0.6)
        o = Image.open(d / "d.png"); self.assertEqual(o.getpixel((5, 0))[3], 0); self.assertEqual(o.getpixel((5, 9))[3], 255)
    def test_fade_alpha_rejects_non_finite_bounds(self):
        d = temp_path(self); src = d / "a.png"; Image.new("RGB", (10, 10), (9, 9, 9)).save(src)
        for args in ((float("nan"), 0.6), (0.2, float("inf")), (0.2, 0.6, (0, float("nan"))), (0.2, 0.6, (0,))):
            with self.subTest(args=args), self.assertRaises(ValueError): key.fade_alpha(src, d / "b.png", *args)
        self.assertFalse((d / "b.png").exists())
    def test_spill(self):
        """A dark gap tinted by the key (90,20,90) keeps full alpha by default and is cleared with spill; skin is kept."""
        d = temp_path(self); im = Image.new("RGB", (60, 20), (255, 0, 255))
        im.paste((90, 20, 90), (10, 5, 25, 15)); im.paste((236, 180, 150), (30, 5, 50, 15)); im.save(d / "a.png")
        key.key(d / "a.png", d / "b.png", pad=0, trim=False); key.key(d / "a.png", d / "c.png", pad=0, trim=False, spill=40)
        b, c = Image.open(d / "b.png"), Image.open(d / "c.png")
        self.assertEqual(b.getpixel((17, 10))[3], 255); self.assertLess(c.getpixel((17, 10))[3], 170)
        self.assertEqual(c.getpixel((40, 10)), (236, 180, 150, 255))
    def test_spill_on_a_pale_key_colour(self):
        """Spill finds the key channels of ff80ff (R, B), not only channels above 200 and below 55."""
        d = temp_path(self); im = Image.new("RGB", (60, 20), (255, 128, 255))
        im.paste((90, 20, 90), (10, 5, 25, 15)); im.paste((236, 180, 150), (30, 5, 50, 15)); im.save(d / "a.png")
        key.key(d / "a.png", d / "b.png", key="ff80ff", tol=40, pad=0, trim=False, spill=40, require=0)
        b = Image.open(d / "b.png")
        self.assertLess(b.getpixel((17, 10))[3], 170); self.assertEqual(b.getpixel((40, 10)), (236, 180, 150, 255))
    def test_key_validates_colour_and_amounts(self):
        d = temp_path(self); src = d / "a.png"; Image.new("RGB", (8, 8), (255, 0, 255)).save(src)
        for bad in ("ff00f", "ff00ff00", "+f00ff", "ff00fg", 123):
            with self.subTest(key=bad), self.assertRaises(ValueError): key.key(src, d / "b.png", key=bad, require=0)
        for kw in (dict(tol=-1, require=0), dict(tol=float("inf"), require=0), dict(pad=-1, require=0),
                   dict(spill=-2, require=0), dict(require=-1)):
            with self.subTest(kw=kw), self.assertRaises(ValueError): key.key(src, d / "b.png", **kw)
    def test_output_refuses_a_symlinked_directory(self):
        d = temp_path(self); src = d / "a.png"; Image.new("RGB", (8, 8), (9, 9, 9)).save(src)
        outside = d / "outside"; (outside / "sub").mkdir(parents=True); (d / "out").symlink_to(outside)
        for run in (lambda: key.key(src, d / "out/sub/k.png", require=0, trim=False),
                    lambda: key.feather(src, d / "out/sub/f.png"),
                    lambda: key.fade_alpha(src, d / "out/sub/a.png", 0.2, 0.6)):
            with self.assertRaises(ValueError): run()
        self.assertEqual(list((outside / "sub").iterdir()), [])
    def test_bed(self):
        b = audio.bed("wind", 2.0); self.assertEqual(len(b), 2 * audio.SR); self.assertGreater(max(map(abs, b)), 0.01)
        self.assertLess(abs(b[0]), 0.01)

class Cells(unittest.TestCase):
    def test_cells_and_strip_usage(self):
        import subprocess
        d = temp_path(self); sh = Image.new("RGB", (200, 100), (255, 0, 255))
        for i in range(4): sh.paste((200, 100, 30), (i * 50 + 10, 20 + i * 2, i * 50 + 40, 70))
        sh.save(d / "s.png"); c = cells.build(d / "s.png", d, "f", cols=4, rows=1)
        self.assertEqual(len(c["frames"]), 4); self.assertGreater(c["stride"], 0)
        sizes = {Image.open(f).size for f in c["frames"]}; self.assertEqual(len(sizes), 1)
        r = subprocess.run([sys.executable, "-m", "filmkit.review.strip"], capture_output=True, text=True, cwd=pathlib.Path(__file__).parents[1])
        self.assertIn("Usage", r.stderr); self.assertNotIn("Traceback", r.stderr)

    def test_feather_fades_cut_edges_but_not_kept_ones(self):   # a plant cut at the image edge showed a hard line in frame
        d = temp_path(self); im = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        im.paste((40, 160, 60, 255), (0, 0, 100, 100)); im.save(d / "a.png")
        cuts = key.feather(d / "a.png", d / "b.png", keep=("bottom", "right")); out = Image.open(d / "b.png")
        self.assertEqual(sorted(cuts), ["left", "top"])
        self.assertEqual(out.getpixel((0, 50))[3], 0); self.assertEqual(out.getpixel((50, 0))[3], 0)        # cut sides fade to 0
        self.assertEqual(out.getpixel((99, 50))[3], 255); self.assertEqual(out.getpixel((50, 99))[3], 255)  # off-screen sides stay
        self.assertEqual(out.getpixel((50, 50))[3], 255)

    def test_ref_registration_and_key_edge(self):
        d = temp_path(self)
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

    def test_ref_scale_and_alignfx_must_be_valid(self):
        d = temp_path(self); ref = Image.new("RGBA", (120, 80), (0, 0, 0, 0)); ref.paste((200, 100, 30, 255), (0, 10, 120, 80)); ref.save(d / "ref.png")
        sh = Image.new("RGB", (200, 100), (255, 0, 255))
        for i in range(4): sh.paste((200, 100, 30), (i * 50 + 10, 20, i * 50 + 40, 70))
        sh.save(d / "s.png")
        for kw in (dict(scale=0), dict(scale=-1), dict(scale=float("inf")), dict(scale=float("nan")),
                   dict(scale=1.0, align=d / "ref.png", alignfx=float("nan")), dict(scale=1.0, align=d / "ref.png", alignfx=float("inf")),
                   dict(scale=1.0, align=d / "ref.png", alignfx=-0.1), dict(scale=1.0, align=d / "ref.png", alignfx=1.5)):
            with self.subTest(kw=repr(kw)), self.assertRaises(ValueError): cells.build(d / "s.png", d / "o", "p", cols=4, rows=1, ref=d / "ref.png", **kw)

    def test_align_without_a_foot_contact_patch_raises(self):
        d = temp_path(self); ref = Image.new("RGBA", (120, 80), (0, 0, 0, 0)); ref.paste((200, 100, 30, 255), (0, 10, 120, 80)); ref.save(d / "ref.png")
        empty = Image.new("RGBA", (120, 80), (0, 0, 0, 0)); empty.save(d / "empty.png")
        sh = Image.new("RGB", (200, 100), (255, 0, 255))
        for i in range(4): sh.paste((200, 100, 30), (i * 50 + 10, 20, i * 50 + 40, 70))
        sh.save(d / "s.png")
        with self.assertRaises(ValueError): cells.build(d / "s.png", d / "o", "p", cols=4, rows=1, ref=d / "ref.png", scale=1.0, align=d / "empty.png")
        self.assertFalse((d / "o" / "p_0.png").exists())

    def test_align_feet_on_hind_paw(self):
        d = temp_path(self); ref = Image.new("RGBA", (120, 80), (0, 0, 0, 0))
        ref.paste((100, 60, 20, 255), (20, 60, 32, 80)); ref.paste((200, 100, 30, 255), (10, 10, 110, 60)); ref.save(d / "ref.png")
        sh = Image.new("RGB", (400, 100), (255, 0, 255))
        for i, hx in enumerate((10, 30, 22, 40)):                              # same fox, hind paw planted at a different x per cell
            sh.paste((200, 100, 30), (i * 100 + 5, 10, i * 100 + 95, 70)); sh.paste((100, 60, 20), (i * 100 + hx, 70, i * 100 + hx + 12, 95))
        sh.save(d / "s.png")
        c = cells.build(d / "s.png", d, "a", cols=4, rows=1, ref=d / "ref.png", scale=1.0, align=d / "ref.png", alignfx=0.5)
        hind = [cells.contacts(Image.open(f))[0] - c["fx"] * Image.open(f).width for f in c["frames"]]
        self.assertLess(max(hind) - min(hind), 1.5, hind)                      # hind paw on one anchor-relative x in every cell
        self.assertGreater(max(abs(v) for v in c["align_dx"]), 5)              # and the shift was needed

class OnKeyTest(unittest.TestCase):
    def test_scene_in_vignette_scores_low(self):
        from filmkit.cut.key import on_key
        d = temp_path(self); a, b = d / "a.png", d / "b.png"
        im = Image.new("RGB", (400, 400), (255, 0, 255)); ImageDraw.Draw(im).ellipse([150, 120, 250, 380], fill=(200, 90, 30))
        im.save(a)                                                   # a small sprite on the key
        im = Image.new("RGB", (400, 400), (255, 0, 255)); ImageDraw.Draw(im).ellipse([20, 20, 380, 380], fill=(90, 160, 80))
        im.save(b)                                                   # a painted scene filling the frame
        self.assertGreater(on_key(a), .55); self.assertLess(on_key(b), .55)

    def test_key_refuses_an_image_without_the_key_colour(self):
        from filmkit.cut.key import key
        d = temp_path(self)
        a = d / "a.png"; Image.new("RGB", (64, 64), (10, 10, 10)).save(a)
        with self.assertRaises(ValueError): key(a, d / "b.png")
        key(a, d / "b.png", require=0)                  # cells pass require=0 on purpose

    def test_transparent_background_counts_as_key(self):            # a model answering a keyed ref with alpha
        from filmkit.cut.key import key, on_key
        d = temp_path(self)
        a = d / "a.png"; im = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); im.paste((200, 90, 30, 255), (20, 20, 44, 44))
        im.save(a); self.assertGreater(on_key(a), .55)
        key(a, d / "b.png"); self.assertEqual(Image.open(d / "b.png").getpixel((0, 0))[3], 0)
