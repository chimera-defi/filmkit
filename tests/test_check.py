"""filmkit.check: ffprobe/ffmpeg parsing and verdict rows (offline except lavfi-generated clips)."""
import json, pathlib, shutil, subprocess, sys, tempfile, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import check

FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")


def _probe_json(**kw):
    r = mock.Mock(returncode=0, stderr="")
    r.stdout = json.dumps(kw)
    return r


class FpsParse(unittest.TestCase):
    def test_fps(self):
        self.assertEqual(check._fps("0/0"), 0.0)
        self.assertEqual(check._fps("30/1"), 30.0)
        self.assertAlmostEqual(check._fps("30000/1001"), 29.970, places=3)
        self.assertEqual(check._fps("25"), 25.0)
        self.assertEqual(check._fps(""), 0.0)
        self.assertEqual(check._fps(None), 0.0)


class ProbeFailures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_file(self):
        res = dict((n, ok) for n, ok, _ in check.check_mp4(self.d / "nope.mp4"))
        self.assertEqual(res, {"file": False})

    @unittest.skipUnless(FFMPEG, "ffprobe missing")
    def test_ffprobe_error(self):
        bad = self.d / "bad.mp4"; bad.write_bytes(b"not a video")
        res = dict((n, ok) for n, ok, _ in check.check_mp4(bad))
        self.assertFalse(res["ffprobe"])
        self.assertNotIn("video", res)

    def test_invalid_json(self):
        f = self.d / "x.mp4"; f.write_bytes(b"x")
        r = mock.Mock(returncode=0, stderr="", stdout="{oops")
        with mock.patch.object(check, "_run", return_value=r):
            res = check.check_mp4(f)
        rows = dict((n, (ok, d)) for n, ok, d in res)
        self.assertFalse(rows["ffprobe"][0])
        self.assertIn("invalid JSON", rows["ffprobe"][1])

    def test_na_duration_does_not_crash(self):
        f = self.d / "x.mp4"; f.write_bytes(b"x")
        info = {"streams": [{"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p",
                             "r_frame_rate": "30/1", "width": 640, "height": 360, "duration": "N/A"}],
                "format": {"duration": "N/A"}}
        r = _probe_json(**info)
        with mock.patch.object(check, "_run", return_value=r), \
             mock.patch.object(check, "_frame_stats", return_value=(48.0, 7.0)):
            res = check.check_mp4(f)
        rows = dict((n, (ok, d)) for n, ok, d in res)
        self.assertFalse(rows["duration"][0])          # recorded as FAIL, not a crash
        self.assertTrue(rows["video"][0])

    def test_stream_duration_fallback(self):
        f = self.d / "x.mp4"; f.write_bytes(b"x")
        info = {"streams": [{"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p",
                             "r_frame_rate": "30/1", "width": 640, "height": 360, "duration": "4.5"}],
                "format": {}}
        r = _probe_json(**info)
        with mock.patch.object(check, "_run", return_value=r), \
             mock.patch.object(check, "_frame_stats", return_value=(48.0, 7.0)):
            res = check.check_mp4(f)
        rows = dict((n, (ok, d)) for n, ok, d in res)
        self.assertTrue(rows["duration"][0])
        self.assertIn("4.50s", rows["duration"][1])


@unittest.skipUnless(FFMPEG, "ffmpeg/ffprobe missing")
class RealClip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); cls.d = pathlib.Path(cls.tmp.name)
        cls.mp4 = cls.d / "clip.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc2=s=320x180:r=30:d=2", "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2",
                        str(cls.mp4)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def rows(self, **kw):
        return dict((n, (ok, d)) for n, ok, d in check.check_mp4(self.mp4, **kw))

    def test_av_rows_pass(self):
        r = self.rows()
        for k in ("duration", "video", "audio", "frame0"):
            self.assertTrue(r[k][0], f"{k}: {r[k][1]}")
        self.assertNotIn("ffprobe", r)   # ffprobe/file rows only appear on failure
        self.assertIn("h264", r["video"][1]); self.assertIn("30.00fps", r["video"][1])
        self.assertIn("48000Hz", r["audio"][1])
        self.assertIn("loudness", r)   # row always present; sine loudness may legitimately fail the ±2 LU window

    def test_style_steel_runs(self):
        r = self.rows(style="steel")
        self.assertIn("steel_luma", r)

    def test_ex_dir_verify_math_and_symlink_heuristic(self):
        ex = self.d / "ex"; ex.mkdir()
        (ex / "verify_math.py").write_text("import sys; sys.exit(0)\n")
        (ex / "make.py").write_text("import os\nos.symlink('../x', 'y')\n")
        r = self.rows(ex_dir=ex)
        self.assertTrue(r["verify_math"][0])
        self.assertFalse(r["make_symlinks"][0])
        (ex / "make.py").write_text("import os\nos.symlink(os.path.relpath('a'), 'y')\n")
        r = self.rows(ex_dir=ex)
        self.assertTrue(r["make_symlinks"][0])
        (ex / "verify_math.py").write_text("import sys; sys.exit(3)\n")
        r = self.rows(ex_dir=ex)
        self.assertFalse(r["verify_math"][0])

    def test_main_exit_codes(self):
        with self.assertRaises(SystemExit) as cm:
            check.main([str(self.mp4)])
        self.assertIn(cm.exception.code, (0, 1))   # loudness may legitimately fail on a sine


if __name__ == "__main__":
    unittest.main()

class MalformedProbe(unittest.TestCase):
    def test_bad_fps_and_sample_rate_do_not_crash(self):
        self.assertEqual(check._fps("N/A"), 0.0)
        self.assertEqual(check._fps("30/1,"), 30.0)
        self.assertEqual(check._fps("junk"), 0.0)
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "x.mp4"; f.write_bytes(b"x")
            info = {"streams": [{"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p",
                                 "r_frame_rate": "N/A", "width": 640, "height": 360, "duration": "4.5,"},
                                {"codec_type": "audio", "codec_name": "aac", "sample_rate": "N/A", "channels": "2"}],
                    "format": {"duration": "4.5,"}}
            r = _probe_json(**info)
            with mock.patch.object(check, "_run", return_value=r):
                res = check.check_mp4(f)
            rows = dict((n, ok) for n, ok, _ in res)
            self.assertFalse(rows["video"])
            self.assertFalse(rows["audio"])
            self.assertTrue(rows["duration"])

    def test_malformed_format_and_stream_entries_report_error(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "x.mp4"; f.write_bytes(b"x")
            for info in ({"streams": [], "format": "bad"}, {"streams": ["bad"], "format": {}}):
                r = _probe_json(**info)
                with mock.patch.object(check, "_run", return_value=r):
                    rows = dict((n, ok) for n, ok, _ in check.check_mp4(f))
                self.assertFalse(rows["ffprobe"])
