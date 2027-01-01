"""Synthetic tests for review/align: sub-pixel pans, slides and rolling on textured frames (numpy + PIL, temp dir)."""
import contextlib, io, json, pathlib, subprocess, tempfile, unittest
from unittest import mock
import numpy as np
from PIL import Image
from filmkit.review import align

W, H, N = 300, 160, 10

def texture(seed, h=400, w=500, sigma=1.5):
    f = np.fft.fft2(np.random.RandomState(seed).randn(h, w))
    ky, kx = np.meshgrid(np.fft.fftfreq(h), np.fft.fftfreq(w), indexing="ij")
    t = np.fft.ifft2(f * np.exp(-2 * (np.pi * sigma) ** 2 * (kx ** 2 + ky ** 2))).real
    return 128 + 60 * t / t.std()

def sample(t, X, Y):
    x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X - x0, Y - y0
    a, b, c, d = t[y0, x0], t[y0, x0 + 1], t[y0 + 1, x0], t[y0 + 1, x0 + 1]
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy

def render(out, pan, slide, size=40, p0=(40, 60)):
    """pan(i), slide(i) -> (x, y) world offsets; prop is a soft-edged textured square."""
    bg, pt = texture(1), texture(2)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float64)
    for i in range(N):
        px, py = pan(i); sx, sy = slide(i)
        f = sample(bg, X + 20 + px, Y + 20 + py)
        cx, cy = p0[0] + sx - px + size / 2, p0[1] + sy - py + size / 2  # prop centre in the frame
        a = np.clip(.5 + size / 2 - np.abs(X - cx), 0, 1) * np.clip(.5 + size / 2 - np.abs(Y - cy), 0, 1)
        f = f * (1 - a) + sample(pt, X - cx + 100, Y - cy + 100) * a
        Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGB").save(out / f"frame_{i:05d}.png")

class Align(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = pathlib.Path(tmp.name)

    def run_c(self, **kw):
        c = dict(name="c", t0=0, t1=(N - 1) / 30, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100], **kw)
        return align.analyse(str(self.d), [c], strips=str(self.d / "s"))[0]

    def test_pan_locked(self):
        render(self.d, lambda i: (.37 * i, .21 * i), lambda i: (0, 0))
        self.assertLess(self.run_c()["max"], .25)
        self.assertTrue((self.d / "s" / "c.jpg").exists())

    def test_slide(self):
        render(self.d, lambda i: (0, 0), lambda i: (.5 * i / (N - 1), 0))
        self.assertAlmostEqual(self.run_c()["max"], .5, delta=.2)

    def test_frame_dir_with_glob_chars_in_path(self):
        d = self.d / "frames[1]"; d.mkdir()
        render(d, lambda i: (0, 0), lambda i: (.5 * i / (N - 1), 0))
        c = dict(name="c", t0=0, t1=(N - 1) / 30, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])
        self.assertAlmostEqual(align.analyse(str(d), [c])[0]["max"], .5, delta=.2)

    def test_strip_name_cannot_escape_the_strip_dir(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        for bad in ("../escaped", "a/b", "..", ".hidden", "a\\b", "a\nb"):
            with self.subTest(name=bad), self.assertRaises(ValueError):
                align.analyse(str(self.d), [dict(name=bad, t0=0, t1=(N - 1) / 30, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])], strips=str(self.d / "s"))
        self.assertFalse((self.d / "escaped.jpg").exists())

    def test_trailing_slash_symlink_strips_dir_is_refused(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        out = self.d / "outside"; out.mkdir()
        link = self.d / "link"; link.symlink_to(out)
        c = dict(name="c", t0=0, t1=(N - 1) / 30, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])
        for s in (str(link) + "/", str(link) + "/."):
            with self.subTest(s=s), self.assertRaisesRegex(ValueError, "symlinked strips"):
                align.analyse(str(self.d), [c], strips=s)
        self.assertEqual(list(out.iterdir()), [])

    def test_symlinked_parent_of_strips_dir_is_refused(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        out = self.d / "outside"; out.mkdir()
        link = self.d / "link"; link.symlink_to(out)
        c = dict(name="c", t0=0, t1=(N - 1) / 30, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])
        with self.assertRaisesRegex(ValueError, "symlinked strips"):
            align.analyse(str(self.d), [c], strips=str(link / "sub"))
        self.assertEqual(list(out.iterdir()), [])

    def test_float_boxes_still_write_strips(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        c = dict(name="c", t0=0, t1=(N - 1) / 30, prop=[46.0, 66.0, 28.0, 28.0], surface=[170.0, 20.0, 100.0, 100.0])
        r = align.analyse(str(self.d), [c], strips=str(self.d / "s"))[0]
        self.assertLess(r["max"], .25)
        self.assertTrue((self.d / "s" / "c.jpg").exists())

    def test_roll_normal(self):
        render(self.d, lambda i: (0, 0), lambda i: (30 * i / (N - 1), 2 * i / (N - 1)))
        r = self.run_c(normal=90)
        self.assertAlmostEqual(r["max"], 2.0, delta=.3)
        self.assertTrue(r["over"])

    def test_empty_or_reversed_frame_slice_is_a_clean_error(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        bad = dict(name="c", t0=10, t1=11, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])
        for c in (bad, dict(bad, t0=-1, t1=0), dict(bad, t0=0.2, t1=0.1)):
            with self.subTest(c=c), self.assertRaisesRegex(ValueError, "no frames"):
                align.analyse(str(self.d), [c])
        j = self.d / "c.json"; j.write_text(json.dumps([bad]))
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(align.main([str(self.d), str(j)]), 2)
        self.assertNotIn("Traceback", err.getvalue())
        self.assertIn("align:", err.getvalue())

    def test_single_frame_contact_is_not_a_pass(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        c = dict(name="c", t0=0, t1=0, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])
        with self.assertRaisesRegex(ValueError, "two frames"):
            align.analyse(str(self.d), [c])

    def test_unequal_frame_sizes_are_reported(self):
        Image.new("RGB", (100, 80), (0, 0, 0)).save(self.d / "frame_00000.png")
        Image.new("RGB", (90, 80), (0, 0, 0)).save(self.d / "frame_00001.png")
        c = dict(name="c", t0=0, t1=1 / 30, prop=[10, 10, 20, 20], surface=[50, 30, 30, 30])
        with self.assertRaisesRegex(ValueError, "unequal sizes"):
            align.analyse(str(self.d), [c])

    def test_contacts_must_be_a_nonempty_list(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        for contacts in ({}, [], None, "x", [1]):
            with self.subTest(contacts=contacts), self.assertRaises(ValueError):
                align.analyse(str(self.d), contacts)
        j = self.d / "c.json"
        err = io.StringIO()
        for text in ("{}", "[]"):
            j.write_text(text)
            with contextlib.redirect_stderr(err):
                self.assertEqual(align.main([str(self.d), str(j)]), 2)
        self.assertNotIn("Traceback", err.getvalue())

    def test_bad_boxes_are_rejected(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        good = dict(name="c", t0=0, t1=(N - 1) / 30, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])
        for key, box in (("prop", [46, 66, 0, 28]), ("prop", [46, 66, 28, 0]), ("prop", [-5, 66, 28, 28]),
                         ("surface", [270, 20, 100, 100]), ("prop", [46, 66, 300, 28]),
                         ("prop", [46, 66, 28, 200]), ("prop", [500, 500, 20, 20])):
            with self.subTest(box=box), self.assertRaisesRegex(ValueError, "box"):
                align.analyse(str(self.d), [dict(good, **{key: box})])

    def test_non_finite_parameters_are_rejected(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        good = dict(name="c", t0=0, t1=(N - 1) / 30, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])
        for kw in ({"tol": float("nan")}, {"fps": 0}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                align.analyse(str(self.d), [good], **kw)
        for normal in (float("nan"), float("inf")):
            with self.subTest(normal=normal), self.assertRaises(ValueError):
                align.analyse(str(self.d), [dict(good, normal=normal)])

    def test_video_load_rejects_empty_and_reversed_ranges(self):
        c = dict(name="c", t0=0, t1=1, prop=[10, 10, 20, 20], surface=[50, 30, 30, 30])
        with mock.patch.object(align.pops, "probe", return_value=(100, 80, 30.0)), \
             mock.patch.object(align.subprocess, "run", return_value=mock.Mock(stdout=b"")) as run:
            with self.assertRaisesRegex(ValueError, "no frames"):
                align.load("v.mp4", c, 30, 0)
            run.reset_mock()
            with self.assertRaisesRegex(ValueError, "before t0"):
                align.load("v.mp4", dict(c, t0=1, t1=0), 30, 0)
            run.assert_not_called()

    def test_cli_reports_probe_failure_cleanly(self):
        render(self.d, lambda i: (0, 0), lambda i: (0, 0))
        c = dict(name="c", t0=0, t1=(N - 1) / 30, prop=[46, 66, 28, 28], surface=[170, 20, 100, 100])
        j = self.d / "c.json"; j.write_text(json.dumps([c]))
        err = io.StringIO()
        with mock.patch.object(align.pops, "probe", side_effect=subprocess.CalledProcessError(1, ["ffprobe"])), \
             contextlib.redirect_stderr(err):
            self.assertEqual(align.main(["v.mp4", str(j)]), 2)
        self.assertEqual(len(err.getvalue().strip().splitlines()), 1)
        self.assertNotIn("Traceback", err.getvalue())

if __name__ == "__main__":
    unittest.main()
