import io, pathlib, subprocess, sys, tempfile, unittest
import numpy as np
from PIL import Image
from filmkit.paint import cam, finish, ink, scene, texture
from filmkit import image_cli

class Paint(unittest.TestCase):
    def test_determinism(self):
        a = texture.voronoi_flagstones(120, 90, 30, 3, 4); b = texture.voronoi_flagstones(120, 90, 30, 3, 4)
        self.assertTrue((a[0] == b[0]).all() and (a[1] == b[1]).all())
        rgb = np.full((64, 64, 3), .5, np.float32); m = np.ones((64, 64), np.float32)
        self.assertEqual(texture.gouache(rgb, m, 5, dabs=10).tobytes(), texture.gouache(rgb, m, 5, dabs=10).tobytes())
        im = Image.fromarray((np.random.default_rng(0).random((48, 64, 3)) * 255).astype(np.uint8))
        self.assertEqual(finish.finish(im, 2).tobytes(), finish.finish(im, 2).tobytes())
        self.assertEqual(scene.paint_scene("platform", 256, 144, 1).image.tobytes(), scene.paint_scene("platform", 256, 144, 1).image.tobytes())
    def test_homography_and_behind(self):
        c = cam.Camera((1, -6, 1.6), (0, 4, 1), 55, 640, 360); H = c.plane_h((0, 5, 0), (4, 0, 0), (0, -10, 0), 400, 100)
        for uv, P in (((0, 0), (0, 5, 0)), ((400, 0), (4, 5, 0)), ((400, 100), (4, -5, 0)), ((0, 100), (0, -5, 0))):
            v = H @ [*uv, 1]; px, py, _ = c.project(np.array(P, float)); self.assertLess(np.hypot(v[0] / v[2] - px, v[1] / v[2] - py), .5)
        o, d = cam.warp(np.ones((100, 400, 4), np.float32), H, 640, 360, c.fl)
        self.assertTrue((o[..., 3][d == 0] == 0).all()); self.assertTrue((o[..., 3] > .5).any())
        behind = c.plane_h((0, -20, 0), (4, 0, 0), (0, -5, 0), 40, 10); self.assertEqual(cam.warp(np.ones((10, 40, 4), np.float32), behind, 640, 360)[0][..., 3].max(), 0)
        self.assertIsNone(c.clip_seg((0, -9, 1), (0, -8, 1)))
    def test_finish_types(self):
        rgb = Image.new("RGB", (80, 60), (200, 120, 90)); rgba = Image.new("RGBA", (80, 60), (200, 120, 90, 77))
        self.assertIs(finish.finish(rgb, 1, 0), rgb)
        o = finish.finish(rgb, 1); self.assertEqual((o.size, o.mode), (rgb.size, "RGB"))
        o = finish.finish(rgba, 1); self.assertEqual(o.mode, "RGBA"); self.assertEqual(set(np.asarray(o)[..., 3].ravel()), {77})
    def test_kernel_and_voronoi(self):
        for r in (3, 7.8): self.assertAlmostEqual(float(ink.disc_kernel(r).sum()), 1, 5)
        ids, edge = texture.voronoi_flagstones(200, 150, 40, 1, 5); self.assertGreaterEqual(len(np.unique(ids)), 2); self.assertGreater(edge.max(), .9); self.assertLess(edge.min(), .1)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            src = pathlib.Path(d, "a.png"); Image.fromarray((np.random.default_rng(1).random((900, 1200, 3)) * 255).astype(np.uint8)).save(src)
            self.assertEqual(image_cli.crop_review(src, pathlib.Path(d, "c.jpg"), 3, (600, 450))[0], 1800); self.assertTrue(pathlib.Path(d, "c.jpg").exists())
        for sub in ("gen", "edit", "key", "finish", "paint-scene", "crop-review"):
            r = subprocess.run([sys.executable, "-m", "filmkit", "image", sub, "-h"], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)
    def test_finish_modes_and_tiny_strength(self):
        base = Image.fromarray((np.random.default_rng(2).random((60, 80, 3)) * 255).astype(np.uint8))
        for m in ("L", "P", "LA", "I;16", "RGBA"):
            im = base.convert("L").convert("I;16") if m == "I;16" else base.convert(m)
            o = finish.finish(im, 1); self.assertEqual((o.mode, o.size), (im.mode, im.size), m)
        bright = Image.new("RGB", (80, 60), (235, 225, 215)); o = np.asarray(finish.finish(bright, 1, .02), float) - np.asarray(bright, float)
        self.assertLess(np.abs(o).max(), 3)
    def test_crop_review_small_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            for w, h in ((1280, 720), (160, 90)):
                src = pathlib.Path(d, "a.png"); Image.fromarray((np.random.default_rng(1).random((h, w, 3)) * 255).astype(np.uint8)).save(src)
                self.assertGreater(image_cli.crop_review(src, pathlib.Path(d, "c.jpg"), 3, (600, 450))[0], 0)
    def test_cli_errors_alpha_jpg_chatgpt(self):
        run = lambda *a: subprocess.run([sys.executable, "-m", "filmkit", "image", *a], capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as d:
            a, o = pathlib.Path(d, "a.png"), pathlib.Path(d, "o.png"); Image.new("RGBA", (64, 48), (200, 100, 50, 90)).save(a)
            self.assertEqual(run("finish", str(a), str(o)).returncode, 0); r = Image.open(o); self.assertEqual(r.mode, "RGBA"); self.assertEqual(set(np.asarray(r)[..., 3].ravel()), {90})
            for args in (("finish", d + "/nope.png", str(o)), ("paint-scene", "nonesuch", str(o)), ("crop-review", str(a), str(o), "--size", "big")):
                r = run(*args); self.assertEqual(r.returncode, 2, args); self.assertNotIn("Traceback", r.stderr); self.assertEqual(len(r.stderr.strip().splitlines()), 1)
            self.assertEqual(run("crop-review", str(a), str(o), "--n", "5").returncode, 2)
            j = pathlib.Path(d, "o.jpg"); image_cli._save(Image.new("RGBA", (8, 8), (1, 2, 3, 4)), j); self.assertEqual(j.read_bytes()[:2], b"\xff\xd8")
            from unittest import mock
            def fake(argv):                                    # stands in for the Chrome worker: no live call
                req = pathlib.Path(argv[0]).read_text(); name = req.splitlines()[1].split(":")[0]; self.assertIn("[attach", req)
                Image.new("RGB", (8, 8), (9, 9, 9)).save(pathlib.Path(argv[2], name + ".png"))
            with mock.patch("filmkit.gen.chatgpt.main", fake):
                self.assertEqual(image_cli.main(["gen", "a fox", d + "/fox.jpg", "--route", "chatgpt", "--ref", str(a)]), 0)
            self.assertEqual(pathlib.Path(d, "fox.jpg").read_bytes()[:2], b"\xff\xd8")

if __name__ == "__main__": unittest.main()


class Model3D(unittest.TestCase):
    def test_clear_error_without_bpy(self):
        import importlib.util
        if importlib.util.find_spec("bpy"): self.skipTest("bpy installed")
        from filmkit import model3d
        with self.assertRaisesRegex(RuntimeError, "pip install sand3d"):
            model3d.render(lambda: None, "x.png", None)
