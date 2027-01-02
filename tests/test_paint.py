import json, pathlib, subprocess, sys, tempfile, types, unittest
import numpy as np
from PIL import Image
from filmkit.paint import cam, finish, ink, scene, texture, strokes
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
    def test_scene_contract(self):
        r = scene.paint_scene("platform", 64, 36, 1)
        self.assertEqual((r.image.mode, r.image.size), ("RGB", (64, 36)))
        self.assertEqual((r.array.shape, r.array.dtype), ((36, 64, 3), np.float32))
        self.assertTrue((r.array >= 0).all() and (r.array <= 1).all())
        self.assertEqual(sorted(r.layers), ["far", "fg", "mid"])
        for n, l in r.layers.items():
            self.assertEqual((l.shape, l.dtype), ((36, 64, 4), np.float32))
            self.assertTrue((l[..., 3] >= 0).all() and (l[..., 3] <= 1).all())
        self.assertTrue((r.layers["far"][..., 3] == 1).all())
    def test_scene_mid_layer_alpha_stays_bounded(self):
        l = scene.paint_scene("platform", 100, 100, 1).layers["mid"][..., 3]
        self.assertTrue((l >= 0).all() and (l <= 1).all())
    def test_scene_rejects_invalid_dimensions(self):
        for bad in ((64.5, 36, 1), (64.0, 36, 1), (float("nan"), 36, 1), (float("inf"), 36, 1), (True, 36, 1), (-1, 36, 1), (64, -1, 1)):
            with self.subTest(bad=bad), self.assertRaises(ValueError): scene.paint_scene("platform", *bad)
        self.assertEqual(scene.paint_scene("platform", int(np.int64(64)), 36, 1).image.size, (64, 36))
    def test_scene_rejects_oversized_dimensions(self):
        limit = Image.MAX_IMAGE_PIXELS or 89_478_485; side = int(limit ** .5) + 1
        for w, h in ((65536, 1), (1, 65536), (side, side)):
            with self.subTest(w=w, h=h), self.assertRaises(ValueError): scene.paint_scene("platform", w, h, 1)
    def test_scene_rejects_invalid_name(self):
        for bad in ([], {}, None, 1, "nope"):
            with self.subTest(bad=bad), self.assertRaises(KeyError): scene.paint_scene(bad, 16, 16, 1)
    def test_scene_rejects_invalid_seed(self):
        for bad in (1.5, "1", None, True, -1, np.nan):
            with self.subTest(bad=bad), self.assertRaises(ValueError): scene.paint_scene("platform", 16, 16, bad)
        self.assertEqual(scene.paint_scene("platform", 16, 16, int(np.int64(2))).image.size, (16, 16))
    def test_homography_and_behind(self):
        c = cam.Camera((1, -6, 1.6), (0, 4, 1), 55, 640, 360); H = c.plane_h((0, 5, 0), (4, 0, 0), (0, -10, 0), 400, 100)
        for uv, P in (((0, 0), (0, 5, 0)), ((400, 0), (4, 5, 0)), ((400, 100), (4, -5, 0)), ((0, 100), (0, -5, 0))):
            v = H @ [*uv, 1]; px, py, _ = c.project(np.array(P, float)); self.assertLess(np.hypot(v[0] / v[2] - px, v[1] / v[2] - py), .5)
        o, d = cam.warp(np.ones((100, 400, 4), np.float32), H, 640, 360, c.fl)
        self.assertTrue((o[..., 3][d == 0] == 0).all()); self.assertTrue((o[..., 3] > .5).any())
        behind = c.plane_h((0, -20, 0), (4, 0, 0), (0, -5, 0), 40, 10); self.assertEqual(cam.warp(np.ones((10, 40, 4), np.float32), behind, 640, 360)[0][..., 3].max(), 0)
        self.assertIsNone(c.clip_seg((0, -9, 1), (0, -8, 1)))
    def test_tiny_far_panel_warps(self):
        c = cam.Camera((0, 0, 0), (0, 1, 0), 55, 640, 360); H = c.plane_h((0, 200, 0), (.5, 0, 0), (0, 0, .5), 64, 64)
        o, d = cam.warp(np.ones((64, 64, 4), np.float32), H, 640, 360, c.fl)
        self.assertGreater((o[..., 3] > .5).sum(), 0); self.assertGreater((d > 0).sum(), 0)
    def test_warp_mip_level_matches_the_pixel_it_shades(self):
        c = cam.Camera((0, 0, 1.6), (0, 10, 1.6), 60, 64, 64); H = c.plane_h((-50, .1, 0), (100, 0, 0), (0, 500, 0), 200, 200)
        u, v = np.meshgrid(np.arange(200), np.arange(200)); p = np.zeros((200, 200, 4), np.float32)
        p[..., 0] = (u // 8 + v // 8) % 2; p[..., 3] = 1
        o, _ = cam.warp(p, H, 64, 64, c.fl); seen = o[32:34, 20:44]
        self.assertTrue((seen[..., 3] > .99).all())
        self.assertLess(float(seen[..., 0].std()), .05)     # the horizon rows are minified far past mip 4; a lod shifted from the coarse grid aliases
    def test_warp_box_origin_on_vanishing_line(self):
        import warnings
        c = cam.Camera((0, 0, 1.6), (0, 1, 1.6), 60, 64, 64); fl = c.fl
        Ytop, Ybot = fl * 1.6 / (48.3 - 32), fl * 1.6 / (55 - 32)
        H = c.plane_h((-10, Ytop, 0), (20, 0, 0), (0, Ybot - Ytop, 0), 400, 1000)
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)
            o, _ = cam.warp(np.ones((1000, 400, 4), np.float32), H, 64, 64, fl)
        self.assertGreater(float(o[48:55, :, 3].sum()), 400)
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
    def test_crop_review_single_column_detail_not_nan(self):
        import warnings
        with tempfile.TemporaryDirectory() as d:
            a = np.zeros((600, 1, 3), np.uint8)
            a[:100] = np.arange(100, dtype=np.uint8)[:, None, None] * 2   # detail in the top crop only
            src = pathlib.Path(d, "thin.png"); Image.fromarray(a).save(src)
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter("always", RuntimeWarning)
                size = image_cli.crop_review(src, pathlib.Path(d, "c.jpg"), 3, (600, 450))
            self.assertEqual(ws, []); self.assertGreater(size[0], 0)
            out = np.asarray(Image.open(pathlib.Path(d, "c.jpg")).convert("L"))
            crop_row = out[600 + 20:600 + 20 + 450]
            self.assertGreater(int(crop_row.max()) - int(crop_row.min()), 0)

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
            spaced = pathlib.Path(d, "my ref.png"); Image.new("RGB", (8, 8)).save(spaced); link = pathlib.Path(d, "ref.png"); link.symlink_to(spaced)
            with mock.patch("filmkit.gen.chatgpt.main", fake):
                with self.assertRaises(SystemExit): image_cli.main(["gen", "a fox", d + "/fox.jpg", "--route", "chatgpt", "--ref", str(link)])


class Model3D(unittest.TestCase):
    def test_clear_error_without_bpy(self):
        import importlib.util
        if importlib.util.find_spec("bpy"): self.skipTest("bpy installed")
        from filmkit import model3d
        with self.assertRaisesRegex(RuntimeError, "pip install sand3d"):
            model3d.render(lambda: None, "x.png", None)

class V05Round2(unittest.TestCase):
    def test_canopy_tint_direction(self):
        a = scene.paint_scene("platform", 256, 144, 1).array; reg = a[26:45, 100:174, :3].reshape(-1, 3).mean(0)   # canopy underside strip
        self.assertGreater(reg[0], reg[1]); self.assertGreater(reg[1], reg[2])        # warm: R > G > B
        self.assertLess(abs(reg[1] / reg[0] - .8747), .005, reg); self.assertLess(abs(reg[2] / reg[0] - .7250), .006, reg)   # [1, .9, .8] tint; without it G/R is .885, B/R .741
    def test_gen_edit_scratch_and_same_stem(self):
        from unittest import mock
        calls = []; tc = self
        def img(self, tag, prompt, refs=(), model=None, **k):
            dest = pathlib.Path(self.out, tag + ".png"); tc.assertFalse(dest.exists()); calls.append(prompt)
            Image.new("RGB", (8, 8), (len(calls) * 40, 0, 0)).save(dest); return dest
        with tempfile.TemporaryDirectory() as d, mock.patch("filmkit.gen.gen.Gen.image", img):
            for pr in ("one", "two"): self.assertEqual(image_cli.main(["gen", pr, d + "/foo.jpg"]), 0)
            self.assertEqual(sorted(x.name for x in pathlib.Path(d).iterdir()), [".filmkit-image", "foo.jpg"])   # no stray png beside OUT
            self.assertEqual(len(list(pathlib.Path(d, ".filmkit-image").glob("foo-*.png"))), 2)        # cache keyed by request: resumable, never reused for a new prompt
            self.assertEqual(calls, ["one", "two"]); self.assertGreater(Image.open(d + "/foo.jpg").getpixel((1, 1))[0], 60)   # second prompt really ran
            a = pathlib.Path(d, "a.png"); Image.new("RGB", (8, 8)).save(a)
            r = subprocess.run([sys.executable, "-m", "filmkit", "image", "edit", str(a), "x", d + "/a.jpg"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2); self.assertEqual(len(calls), 2)
    def test_edit_symlinked_src_same_target_refused(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); target = d / "a.png"; Image.new("RGB", (8, 8), (1, 2, 3)).save(target)
            link = d / "link.png"; link.symlink_to(target)
            with mock.patch("filmkit.gen.gen.Gen.image", side_effect=AssertionError("must not run")):
                with self.assertRaises(SystemExit): image_cli.main(["edit", str(link), "x", str(target)])
            self.assertEqual(Image.open(target).getpixel((0, 0)), (1, 2, 3))
    def test_finish_palette_and_modes(self):
        pal = [200, 120, 90, 10, 10, 10, 250, 250, 250] + [0] * 759; im = Image.new("P", (16, 16), 0); im.putpalette(pal)
        r = finish.finish(im, 1, .02); self.assertEqual(r.mode, "P"); self.assertEqual(r.convert("RGB").getpixel((3, 3)), (200, 120, 90))
        self.assertEqual(finish.finish(Image.new("La", (16, 16), (100, 255)), 1, .5).mode, "LA")
        self.assertEqual(finish.finish(np.full((16, 16, 1), 100, np.uint8), 1, .5).shape, (16, 16, 1))
    def test_cli_bad_files(self):
        run = lambda *a: subprocess.run([sys.executable, "-m", "filmkit", "image", *a], capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as d:
            t, a = pathlib.Path(d, "t.txt"), pathlib.Path(d, "a.png"); t.write_text("x"); Image.new("RGB", (16, 16)).save(a)
            for args in (("finish", str(t), d + "/o.png"), ("finish", str(a), d + "/o.xyz")):
                r = run(*args); self.assertEqual(r.returncode, 2, args); self.assertNotIn("Traceback", r.stderr)
            self.assertEqual(run("finish", str(a), d + "/new/sub/o.png").returncode, 0)
    def test_cli_truncated_image_is_clean_error(self):
        run = lambda *a: subprocess.run([sys.executable, "-m", "filmkit", "image", *a], capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as d:
            a, t = pathlib.Path(d, "a.png"), pathlib.Path(d, "t.png"); Image.new("RGB", (64, 64), (1, 2, 3)).save(a)
            data = a.read_bytes(); t.write_bytes(data[:len(data) // 2])
            for args in (("crop-review", str(t), d + "/c.jpg"), ("repaint", str(t), d + "/r.png")):
                r = run(*args); self.assertEqual(r.returncode, 2, args); self.assertNotIn("Traceback", r.stderr)
    def test_refuses_symlinked_output_and_layers_dirs(self):
        from unittest import mock
        run = lambda *a: subprocess.run([sys.executable, "-m", "filmkit", "image", *a], capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); outside = d / "outside"; outside.mkdir()
            link = d / "link"; link.symlink_to(outside, target_is_directory=True)
            src = d / "a.png"; Image.new("RGB", (16, 16), (1, 2, 3)).save(src)
            r = run("finish", str(src), str(link / "o.png"))
            self.assertEqual(r.returncode, 2); self.assertIn("symlinked output dir", r.stderr); self.assertEqual(list(outside.iterdir()), [])
            (outside / "sub").mkdir()
            r = run("finish", str(src), str(link / "sub" / "o.png"))
            self.assertEqual(r.returncode, 2); self.assertIn("symlinked output dir", r.stderr); self.assertEqual(list((outside / "sub").iterdir()), [])
            fake = types.SimpleNamespace(image=Image.new("RGB", (8, 8)), layers={"far": np.zeros((8, 8, 4), np.float32)}, seconds=0.0)
            with mock.patch("filmkit.paint.scene.paint_scene", return_value=fake):
                with self.assertRaises(SystemExit): image_cli.main(["paint-scene", "platform", str(d / "scene.png"), "--layers", str(link)])
                with self.assertRaises(SystemExit): image_cli.main(["paint-scene", "platform", str(d / "scene.png"), "--layers", str(link / "sub")])
            self.assertFalse((d / "scene.png").exists()); self.assertEqual(list(outside.iterdir()), [outside / "sub"]); self.assertEqual(list((outside / "sub").iterdir()), [])

    def test_crop_review_skip_is_info(self):
        from unittest import mock
        from filmkit import make
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d); (f / "review").mkdir(); (f / "out").mkdir(); (f / "out/film.mp4").write_text("")
            ns = lambda rc, err="": subprocess.CompletedProcess([], rc, "", err)
            run = lambda cmd, f: ns(1, "boom") if cmd[0] == "ffmpeg" and "-ss" in cmd else ns(0)
            p = {"fps": 24, "seconds": 1, "shots": [{"id": "a"}], "caps": {"total": 9, "video": 9}}
            tl = {"shots": [{"id": "a", "start": 0, "end": 1, "in": {"type": "cut"}}]}
            with mock.patch.object(make, "run", run), mock.patch.object(make, "probe", lambda *a, **k: "24" if "nb_read_frames" in a else "1.0"), \
                 mock.patch.object(make.timeline, "load", lambda x: tl), mock.patch.object(make.pops, "analyse", lambda *a: {"flags": []}), \
                 mock.patch.object(make.continuity, "seg_stats", lambda *a: {k: 0 for k in make.continuity.LIM}):
                ok, msg = make.s_review(f, p, argparse_ns())
            chk = json.loads((f / "review/checks.json").read_text()); row = [c for c in chk if c[0] == "crop-review"][0]
            self.assertTrue(ok); self.assertIsNone(row[1]); self.assertIn("crop-review INFO (skipped", msg); self.assertNotIn("crop-review PASS", msg)

def argparse_ns():
    import argparse; return argparse.Namespace(ref=None)

if __name__ == "__main__": unittest.main()


class Repaint(unittest.TestCase):
    def setUp(self): self.g = np.random.default_rng(1).random((72, 128, 3)).astype(np.float32) * .3 + .35
    def test_determinism_shape_range(self):
        a, b = strokes.repaint(self.g, seed=3), strokes.repaint(self.g, seed=3)
        self.assertTrue((a == b).all()); self.assertEqual((a.shape, a.dtype), (self.g.shape, np.float32)); self.assertTrue(0 <= a.min() and a.max() <= 1)
        self.assertFalse((a == strokes.repaint(self.g, seed=4)).all())
    def test_labels_respected(self):
        g = np.zeros((72, 128, 3), np.float32); g[:, :64] = (1, 0, 0); g[:, 64:] = (0, 0, 1); lab = np.zeros((72, 128), int); lab[:, 64:] = 1
        o = strokes.repaint(g, labels=lab, seed=2); self.assertTrue((o[:, :64, 0] > o[:, :64, 2]).all()); self.assertTrue((o[:, 64:, 2] > o[:, 64:, 0]).all())
    def test_mask_respected(self):
        m = np.zeros((72, 128), np.float32); m[:, 64:] = 1; o = strokes.repaint(self.g, mask=m, seed=2)
        self.assertTrue((o[:, :64] == self.g[:, :64]).all()); self.assertFalse((o[:, 64:] == self.g[:, 64:]).all())
    def test_cli_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            src, lab, out = (pathlib.Path(d, n) for n in ("a.png", "l.png", "o.png")); Image.fromarray((self.g * 255).astype(np.uint8)).save(src)
            l = np.zeros((72, 128, 3), np.uint8); l[:, 64:] = (255, 0, 0); Image.fromarray(l).save(lab)
            self.assertEqual(image_cli.main(["repaint", str(src), str(out), "--labels", str(lab), "--seed", "1"]), 0); self.assertEqual(Image.open(out).size, (128, 72))
            with self.assertRaises(SystemExit): image_cli.main(["repaint", str(src) + "x", str(out)])

class PaintDefects(unittest.TestCase):
    def test_finish_strength_above_one_does_not_invert_highlights(self):
        from filmkit.paint import finish
        ramp = np.tile(np.linspace(0, 1, 256, dtype=np.float32), (8, 1))[..., None].repeat(3, -1)
        off = dict(halation=0, ca=0, grain=0, yiq=0, tape=0)
        for out in (finish.finish(ramp, 7, 2.0, **off), finish.finish(ramp, 7, tone=2.0, **off)):
            lum = out.mean(-1)[0]
            self.assertFalse((np.diff(lum) < -1e-6).any(), "a brighter input must not come out darker")
        for tone in (51.0, 60.0, 100.0):
            lum = finish.finish(ramp, 7, tone=tone, **off).mean(-1)[0]
            self.assertFalse((np.diff(lum) < -1e-6).any(), "lift must saturate with the rest of tone")
        np.testing.assert_array_equal(finish.finish(ramp, 7, 2.0), finish.finish(ramp, 7, 1.0))
        names = ("halation", "ca", "tone", "grain", "yiq", "tape")
        for name in names:
            kw = {n: 0.0 for n in names}; kw[name] = 2.0
            one = dict(kw); one[name] = 1.0
            np.testing.assert_array_equal(finish.finish(ramp, 7, **kw), finish.finish(ramp, 7, **one))
        white = np.ones((16, 16, 3), np.float32)
        self.assertTrue((finish.finish(white, 1, ca=10.0, halation=0, tone=0, grain=0, yiq=0, tape=0) > .7).all())

    def test_finish_rejects_malformed_amounts(self):
        from filmkit.paint import finish
        im = Image.new("RGB", (4, 4), (120, 120, 120))
        bad = (float("nan"), float("inf"), -1, -0.5, True, np.bool_(True), "1", [1.0], 1 + 2j)
        for v in bad:
            with self.subTest(v=repr(v)), self.assertRaises(ValueError):
                finish.finish(im, 1, v)
            for name in ("halation", "ca", "tone", "grain", "yiq", "tape"):
                with self.subTest(name=name, v=repr(v)), self.assertRaises(ValueError):
                    finish.finish(im, 1, **{name: v})
        self.assertIs(finish.finish(im, 1, 0), im)

    def test_finish_preserves_transparency_key_alpha(self):
        from filmkit.paint import finish
        rgb = Image.new("RGB", (2, 2), (0, 0, 0)); rgb.putpixel((1, 1), (200, 100, 50)); rgb.info["transparency"] = (0, 0, 0)
        gray = Image.new("L", (2, 2), 0); gray.putpixel((1, 1), 200); gray.info["transparency"] = 0
        for im in (rgb, gray):
            out = finish.finish(im, 1)
            self.assertEqual(out.mode, "RGBA")
            a = np.asarray(out)[..., 3]
            self.assertEqual(int(a[0, 0]), 0); self.assertEqual(int(a[1, 1]), 255)

    def test_finish_16bit_endian_modes_keep_full_range(self):
        from filmkit.paint import finish
        ref = finish.finish(Image.fromarray(np.full((16, 16), 40000, np.uint16)), 1)
        for mode, dt in (("I;16B", ">u2"), ("I;16L", "<u2")):
            im = Image.frombytes(mode, (16, 16), np.full((16, 16), 40000, dt).tobytes())
            out = finish.finish(im, 1)
            self.assertEqual(out.mode, mode)
            np.testing.assert_array_equal(np.asarray(out, dtype=np.uint16), np.asarray(ref, dtype=np.uint16))

    def test_prism_shadow_rejects_malformed_inputs(self):
        from filmkit.paint import comp, light
        c = cam.Camera((1.2, -6, 1.6), (.15, 3.95, 1), 55, 64, 36); S = light.sun(184, 11)
        for rect, z0, z1, sun in (((0, 1, 0, 1), 0, 1, [np.nan, 0, -1]), ((0, 1, 0, 1), 0, 1, [1, 2, np.inf]),
                                  ((0, 1, 0), 0, 1, S), ((0, np.nan, 0, 1), 0, 1, S), ((0, 1, 0, 1), 0, np.inf, S), ((0, 1, 0, 1), np.complex128(1 + 2j), 1, S)):
            with self.subTest(rect=repr(rect), sun=repr(sun)), self.assertRaises(ValueError):
                comp.prism_shadow(c, ink.Ink(64, 36), rect, z0, z1, sun)
        ik = ink.Ink(64, 36); comp.prism_shadow(c, ik, (0, 1, 0, 1), 0, 1, S)
        self.assertGreater(float(ik.result()[..., 3].sum()), 0)

    def test_over_preserves_straight_rgb_at_tiny_alpha(self):
        from filmkit.paint import comp
        dst = np.zeros((2, 2, 4), np.float32); src = np.full((2, 2, 4), (1, 0, 0, 1e-5), np.float32)
        o = comp.over(dst, src)
        self.assertTrue((np.abs(o[..., :3] - (1, 0, 0)) < 1e-5).all())
        self.assertTrue((np.abs(o[..., 3] - 1e-5) < 1e-9).all())

    def test_over_uint8_preserves_dtype_and_does_not_wrap(self):
        from filmkit.paint import comp
        dst = np.full((4, 6, 4), 255, np.uint8); src = np.full((4, 6, 4), 128, np.uint8)
        o = comp.over(dst, src)
        self.assertEqual((o.shape, o.dtype), (dst.shape, np.uint8))
        self.assertTrue((o[..., :3] == 191).all() and (o[..., 3] == 255).all())
        self.assertGreaterEqual(int(o.min()), 0); self.assertLessEqual(int(o.max()), 255)

    def test_voronoi_id_int32_and_zero_mortar(self):
        from filmkit.paint import texture
        import warnings
        ids, edge = texture.voronoi_flagstones(40, 40, 10, 0, 0)
        self.assertEqual((ids.dtype, edge.dtype), (np.int32, np.float32))
        self.assertTrue((edge == 0).all())
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)
            ids, edge = texture.voronoi_flagstones(40, 40, 10, 0, 2)
        self.assertEqual(ids.dtype, np.int32)

    def test_zero_size_arrays_keep_shape(self):
        from filmkit.paint import cam, finish, ink, strokes, texture
        c = cam.Camera((1.2, -6, 1.6), (.15, 3.95, 1), 55, 64, 36)
        H = c.plane_h((0, 5, 0), (4, 0, 0), (0, -10, 0), 4, 2)
        for shp in ((0, 0, 4), (0, 4, 4), (4, 0, 4)):
            o, d = cam.warp(np.zeros(shp, np.float32), H, 64, 36, c.fl)
            self.assertEqual((o.shape, d.shape, o.dtype, d.dtype), ((36, 64, 4), (36, 64), np.float32, np.float32))
        o, d = cam.warp(np.ones((2, 4, 4), np.float32), H, 0, 0)
        self.assertEqual((o.shape, d.shape), ((0, 0, 4), (0, 0)))
        self.assertEqual(texture.gblur(np.zeros((0, 5, 2), np.float32), 1.0).shape, (0, 5, 2))
        self.assertEqual(texture.gouache(np.zeros((0, 5, 3), np.float32), np.zeros((0, 5), np.float32), 1).shape, (0, 5, 3))
        self.assertEqual(texture.fbm(0, 5, ((2, 1),), 1).shape, (0, 5))
        self.assertEqual(ink.bokeh(np.zeros((0, 5, 4), np.float32), 1).shape, (0, 5, 4))
        self.assertEqual(strokes.repaint(np.zeros((0, 5, 3), np.float32)).shape, (0, 5, 3))
        self.assertEqual(finish.finish(np.zeros((0, 5, 3), np.uint8), 1).shape, (0, 5, 3))
        self.assertEqual(finish.finish(np.zeros((5, 0, 1), np.float32), 1).shape, (5, 0, 1))
        self.assertEqual(ink.Ink(0, 5).result().shape, (5, 0, 4))
        self.assertEqual(ink.Ink(5, 0).result().shape, (0, 5, 4))
        ink.stroke(ink.Ink(8, 8), [], 1, 1, (1, 0, 0))
        self.assertEqual(ink.catmull_rom([]).shape, (0, 2))

    def test_tiny_repaint_radii_and_offcanvas_stroke(self):
        from filmkit.paint import strokes
        for shp in ((1, 1, 3), (1, 5, 3), (5, 1, 3)):
            g = np.random.default_rng(0).random(shp).astype(np.float32)
            o = strokes.repaint(g, radii=(2, 4), seed=1)
            self.assertEqual((o.shape, o.dtype), (shp, np.float32))
            self.assertTrue(np.isfinite(o).all() and 0 <= o.min() and o.max() <= 1)
        g = np.random.default_rng(1).random((32, 32, 3)).astype(np.float32) * .3 + .35
        self.assertTrue((strokes.repaint(g, radii=(4, 16), seed=1) == strokes.repaint(g, radii=(16, 4), seed=1)).all())
        self.assertTrue((strokes.repaint(g, radii=(0,), seed=1) == g).all())
        canv = np.zeros((10, 10, 3), np.float32)
        strokes._stroke(canv, [(15, 15), (16, 16)], 2, (1, 0, 0), np.random.default_rng(0), None, None, None)
        strokes._stroke(canv, [(-5, -5), (-4, -4)], 2, (1, 0, 0), np.random.default_rng(0), None, None, None)
        self.assertTrue((canv == 0).all())

    def test_small_repaint_samples_strokes_when_spacing_exceeds_size(self):
        from filmkit.paint import strokes
        g = np.random.default_rng(0).random((3, 40, 3)).astype(np.float32)
        o = strokes.repaint(g, radii=(4,), seed=1, angle=0.0)
        self.assertFalse(np.allclose(o, strokes._blur(g, 2, None)))

    def test_tiny_repaint_radius_keeps_grid_bounded(self):
        from filmkit.paint import strokes
        g = np.random.default_rng(0).random((16, 16, 3)).astype(np.float32)
        o = strokes.repaint(g, radii=(1e-6,), seed=1)
        self.assertEqual((o.shape, o.dtype), (g.shape, np.float32))
        self.assertTrue(np.isfinite(o).all() and 0 <= o.min() and o.max() <= 1)

    def test_finish_tiny_grain_and_degenerate_light_camera(self):
        from filmkit.paint import cam, finish, light
        for fov in (0, 180, 360, -10, float("nan"), float("inf"), True, np.bool_(True), np.array(True), np.array([55.0]), "55"):
            with self.subTest(fov=repr(fov)), self.assertRaises(ValueError):
                cam.Camera((1, 0, 1), (0, 1, 1), fov, 64, 36)
        o = finish.finish(np.full((1, 1, 3), 128, np.uint8), 1)
        self.assertLess(abs(int(o[0, 0, 0]) - 128), 30)
        self.assertEqual(finish.finish(np.zeros((4, 4, 3), np.float64), 1).dtype, np.float64)
        c = cam.Camera((0, 0, 0), (0, 0, 0), 55, 16, 9)
        self.assertTrue(np.isfinite(c.R).all())
        c = cam.Camera((0, 0, 0), (0, 0, 1), 55, 16, 9)
        self.assertTrue(np.isfinite(c.project(np.array([0., 0., 5.]))[0]))
        c0 = cam.Camera((1, 0, 1), (0, 1, 1), 55, 0, 0)
        s = light.shadow_on_floor(c0, lambda x, y: np.ones_like(x, bool), light.sun(0, 0), 1, 0, 2)
        self.assertEqual(s.shape, (0, 0))
        c = cam.Camera((1.2, -6, 1.6), (.15, 3.95, 1), 55, 64, 36)
        s = light.shadow_on_floor(c, lambda x, y: np.ones_like(x, bool), light.sun(0, 0), 1, 0, 2)
        self.assertTrue(np.isfinite(s).all() and (s == 0).all())

    def test_light_rejects_bad_inputs(self):
        from filmkit.paint import cam, light
        c = cam.Camera((1.2, -6, 1.6), (.15, 3.95, 1), 55, 64, 36)
        quad = [(-1.5, 5, 3.1), (2.6, 5, 3.1), (2.6, 5.7, 3.1), (-1.5, 5.7, 3.1)]
        for bad in (float("nan"), float("inf"), True, "11", 91, -91):
            with self.subTest(el=bad), self.assertRaises(ValueError): light.sun(0, bad)
        s = light.sun(184, 11)
        for bad in (float("nan"), float("inf"), [1, 2]):
            with self.subTest(s=bad), self.assertRaises(ValueError): light.shadow_on_floor(c, lambda x, y: x, bad, 1)
        for kw in (dict(n=0), dict(n=-1), dict(n=2.5), dict(n=True), dict(length=float("nan")), dict(length=-1),
                   dict(quad=quad[:3]), dict(quad=[(float("nan"), 5, 3.1), *quad[1:]])):
            args = {**dict(cam=c, quad=quad, s=s, length=16), **kw}
            with self.subTest(kw=kw), self.assertRaises(ValueError): light.beam(**args)

    def test_beam_clips_quad_at_near_plane(self):
        from filmkit.paint import cam, light
        c = cam.Camera((0, 0, .5), (0, 1, .5), 60, 64, 36)
        quad = [(-.5, 3, 0), (.5, 3, 0), (.5, -1, 1), (-.5, -1, 1)]
        m = light.beam(c, quad, [0, -1, 0], .5, 5)
        self.assertTrue(np.isfinite(m).all() and m.max() > .2)

    def test_beam_fills_aperture_when_viewed_along_axis(self):
        from filmkit.paint import cam, light
        c = cam.Camera((0, -2, 0), (0, 1, 0), 60, 64, 36)
        quad = [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)]
        m = light.beam(c, quad, [0, 1, 0], 4, 5)
        self.assertGreater(float(m[18, 32]), .2)
    def test_beam_zero_length_is_empty(self):
        from filmkit.paint import cam, light
        c = cam.Camera((1.2, -6, 1.6), (.15, 3.95, 1), 55, 64, 36)
        quad = [(-1.5, 5, 3.1), (2.6, 5, 3.1), (2.6, 5.7, 3.1), (-1.5, 5.7, 3.1)]
        m = light.beam(c, quad, light.sun(184, 11), 0, 5)
        self.assertEqual((m.shape, m.dtype), ((36, 64), np.float32))
        self.assertTrue((m == 0).all())

    def test_ink_rejects_invalid_dimensions_and_scale(self):
        from filmkit.paint import ink
        for bad in ((8.5, 8, 2), (8, 8.0, 2), (True, 8, 2), (8, True, 2), (-1, 8, 2), (8, -1, 2), (8, 8, 0), (8, 8, -1), (8, 8, 2.0), (8, 8, True),
                    (65536, 1, 1), (1, 65536, 1), (10001, 10001, 1), (100, 100, 1000)):
            with self.subTest(bad=bad), self.assertRaises(ValueError): ink.Ink(*bad)
        self.assertEqual(ink.Ink(int(np.int64(4)), 4).result().shape, (4, 4, 4))

    def test_bokeh_rejects_bad_shape_and_nonfinite_params(self):
        from filmkit.paint import ink
        rgba = np.zeros((8, 8, 4), np.float32)
        for bad in (np.zeros((8, 8), np.float32), np.zeros((8, 8, 3), np.float32), np.zeros((8, 8, 5), np.float32)):
            with self.subTest(shape=bad.shape), self.assertRaises(ValueError): ink.bokeh(bad, 1)
        for kw in (dict(r=0), dict(r=-2), dict(r=float("nan")), dict(r=float("inf")), dict(r=True),
                   dict(r=1, fringe=float("nan")), dict(r=1, fringe=float("inf")), dict(r=1, fringe="1")):
            with self.subTest(kw=kw), self.assertRaises(ValueError): ink.bokeh(rgba, **kw)
        self.assertTrue(np.isfinite(ink.bokeh(rgba, 1, fringe=0)).all())

    def test_disc_kernel_covers_full_support(self):
        from filmkit.paint import ink
        for r in (.5, 1, 2.5, 3, 7.8):
            k = ink.disc_kernel(r)
            with self.subTest(r=r):
                self.assertAlmostEqual(float(k.sum()), 1, 5)
                self.assertTrue((k[0] == 0).all() and (k[-1] == 0).all() and (k[:, 0] == 0).all() and (k[:, -1] == 0).all())

    def test_disc_kernel_rejects_oversized_radius(self):
        from filmkit.paint import ink
        with self.assertRaises(ValueError): ink.disc_kernel(1e6)
        with self.assertRaises(ValueError): ink.bokeh(np.zeros((8, 8, 4), np.float32), 1e6)

    def test_bokeh_keeps_uniform_rgba_at_borders(self):
        from filmkit.paint import ink
        u = np.full((32, 32, 4), (.8, .4, .2, 1), np.float32)
        for r in (1, 3.5, 7.8):
            with self.subTest(r=r):
                self.assertTrue(np.allclose(ink.bokeh(u, r), u, atol=1e-4))

    def test_roof_scalar_and_array(self):
        from filmkit.paint import comp
        self.assertEqual(float(comp.roof(7.0)), 1.0)
        self.assertEqual(float(comp.roof(9.0)), 0.0)
        self.assertEqual(float(comp.roof(34.0)), 0.0)
        self.assertEqual(comp.roof([7.0, 9.0, 34.0]).tolist(), [1.0, 0.0, 0.0])

    def test_zero_scene_and_scalar_lerp(self):
        from filmkit.paint import comp, scene
        r = scene.paint_scene("platform", 0, 0, 1)
        self.assertEqual(r.image.size, (0, 0))
        self.assertEqual(r.array.shape, (0, 0, 3))
        self.assertEqual({k: v.shape for k, v in r.layers.items()}, {"far": (0, 0, 4), "mid": (0, 0, 4), "fg": (0, 0, 4)})
        l = comp.lerp((.2, .3, .4), (.8, .7, .6), .5)
        self.assertEqual(l.shape, (3,)); self.assertTrue(np.allclose(l, [.5, .5, .5]))

    def test_gblur_large_sigma_keeps_impulse_energy(self):
        from filmkit.paint import texture
        for h, w, sigma in ((64, 64, 20), (64, 64, 32), (256, 256, 12), (256, 256, 20), (100, 300, 12)):
            a = np.zeros((h, w), np.float32); a[h // 2, w // 2] = 1
            total = float(texture.gblur(a, sigma).sum())
            self.assertTrue(.9 < total < 1.1, (h, w, sigma, total))

    def test_repaint_validates_shapes_and_finite_inputs(self):
        from filmkit.paint import strokes
        g = np.zeros((8, 8, 3), np.float32)
        for kw in (dict(labels=np.zeros((4, 4), int)), dict(labels=np.full((8, 8), np.nan)),
                   dict(mask=np.ones((4, 4), np.float32)), dict(mask=np.ones((8, 8, 3), np.float32)),
                   dict(angle=np.nan), dict(angle=np.zeros((3, 3))), dict(radii=(float("inf"),)), dict(radii=(float("nan"),))):
            with self.subTest(kw=repr(kw)), self.assertRaises(ValueError): strokes.repaint(g, **kw)
        with self.assertRaises(ValueError): strokes.repaint(np.zeros((8, 8), np.float32))
        for kw in (dict(mask=np.full((8, 8), np.nan, np.float32)), dict(mask=np.full((8, 8), np.inf, np.float32))):
            with self.subTest(kw=repr(kw)), self.assertRaises(ValueError): strokes.repaint(g, **kw)
        for bad in (np.nan, np.inf):
            with self.subTest(guide=bad), self.assertRaises(ValueError): strokes.repaint(np.full((8, 8, 3), bad, np.float32))

    def test_repaint_rejects_complex_inputs(self):
        from filmkit.paint import strokes
        g = np.zeros((8, 8, 3), np.float32)
        with self.assertRaises(ValueError): strokes.repaint(np.full((8, 8, 3), .5 + 1j))
        for kw in (dict(mask=np.full((8, 8), .5 + 1j)), dict(angle=np.complex64(.5 + 1j))):
            with self.subTest(kw=repr(kw)), self.assertRaises(ValueError): strokes.repaint(g, **kw)

    def test_texture_rejects_invalid_scales_shapes_and_nonfinite(self):
        from filmkit.paint import texture
        rgb = np.zeros((8, 8, 3), np.float32); m = np.ones((8, 8), np.float32)
        for fn in (lambda: texture.fbm(8, 8, ((0, 1),), 1), lambda: texture.fbm(8, 8, ((-2, 1),), 1),
                   lambda: texture.fbm(8, 8, ((np.nan, 1),), 1), lambda: texture.fbm(8.5, 8, ((2, 1),), 1),
                   lambda: texture.gblur(rgb, float("nan")), lambda: texture.gblur(rgb, float("inf")),
                   lambda: texture.gblur(rgb, -1), lambda: texture.voronoi_flagstones(8, 8, 0, 1, 2),
                   lambda: texture.voronoi_flagstones(8, 8, np.nan, 1, 2),
                   lambda: texture.voronoi_flagstones(8, 8, 4, 1, np.inf),
                   lambda: texture.voronoi_flagstones(-1, 8, 4, 1, 2),
                   lambda: texture.voronoi_flagstones(8.5, 8, 4, 1, 2),
                   lambda: texture.gouache(rgb, np.ones((4, 4), np.float32), 1),
                   lambda: texture.gouache(np.full((8, 8, 3), np.nan, np.float32), m, 1),
                   lambda: texture.gouache(np.full((8, 8, 3), np.inf, np.float32), m, 1),
                   lambda: texture.gouache(rgb, m, 1, strength=np.nan),
                   lambda: texture.gouache(rgb, m, 1, dabs=-1),
                   lambda: texture.gouache(rgb, m, 1, dabs=1.5)):
            with self.assertRaises(ValueError): fn()
