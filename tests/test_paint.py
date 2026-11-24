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

if __name__ == "__main__": unittest.main()


class Model3D(unittest.TestCase):
    def test_clear_error_without_bpy(self):
        import importlib.util
        if importlib.util.find_spec("bpy"): self.skipTest("bpy installed")
        from filmkit import model3d
        with self.assertRaisesRegex(RuntimeError, "pip install sand3d"):
            model3d.render(lambda: None, "x.png", None)
