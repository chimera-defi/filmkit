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

    def test_zero_r_frame_rate_falls_back_to_avg(self):
        f = self.d / "x.mp4"; f.write_bytes(b"x")
        info = {"streams": [{"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p",
                             "r_frame_rate": "0/0", "avg_frame_rate": "24/1", "width": 640,
                             "height": 360, "duration": "1.0", "nb_read_frames": "24"},
                            {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000", "channels": "2"}],
                "format": {"duration": "1.0"}}
        r = _probe_json(**info)
        with mock.patch.object(check, "_run", return_value=r), \
             mock.patch.object(check, "_frame_stats", return_value=(48.0, 7.0)), \
             mock.patch.object(check, "_ebur128_lufs", return_value=-16.0):
            rows = dict((n, (ok, d)) for n, ok, d in check.check_mp4(f, fps=24))
            p = check.probe(f)
        self.assertTrue(rows["video"][0], rows["video"][1])
        self.assertEqual(p["fps"], 24.0)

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

    def test_steel_luma_uses_video_duration_not_audio_tail(self):
        clip = self.d / "short_video.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                        "color=c=black:s=160x90:r=30:d=1", "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2",
                        str(clip)], check=True)
        rows = dict((n, (ok, d)) for n, ok, d in check.check_mp4(clip, style="steel"))
        self.assertTrue(rows["steel_luma"][0], rows["steel_luma"][1])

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

    def test_shot_holds_warns_long_shots_only(self):
        with tempfile.TemporaryDirectory() as d:
            good = pathlib.Path(d) / "t.json"; good.write_text(json.dumps({"shots": [{"id": "a", "start": 0, "end": 10}]}))
            self.assertEqual(check.shot_holds(good), [])
            long = pathlib.Path(d) / "t2.json"; long.write_text(json.dumps({"shots": [{"id": "a", "start": 0, "end": 18}]}))
            w = check.shot_holds(long)
            self.assertEqual(len(w), 1); self.assertIn("holds its framing 18 s", w[0])
            bad = pathlib.Path(d) / "t3.json"; bad.write_text("{oops")
            self.assertEqual(check.shot_holds(bad), [])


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

    def test_non_finite_fps_is_a_clean_failure(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "x.mp4"; f.write_bytes(b"x")
            rows = dict((n, ok) for n, ok, _ in check.check_mp4(f, timeline={"fps": float("inf")}))
            self.assertFalse(rows["timeline"])
            rows = dict((n, ok) for n, ok, _ in check.check_mp4(f, fps=float("nan")))
            self.assertFalse(rows["fps"])

    def test_malformed_format_and_stream_entries_report_error(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "x.mp4"; f.write_bytes(b"x")
            for info in ({"streams": [], "format": "bad"}, {"streams": ["bad"], "format": {}}):
                r = _probe_json(**info)
                with mock.patch.object(check, "_run", return_value=r):
                    rows = dict((n, ok) for n, ok, _ in check.check_mp4(f))
                self.assertFalse(rows["ffprobe"])


@unittest.skipUnless(FFMPEG, "ffmpeg/ffprobe missing")
class TimelineSpec(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); cls.d = pathlib.Path(cls.tmp.name)
        cls.clip24 = cls.d / "c24.mp4"
        cls.clip1080 = cls.d / "c1080.mp4"
        cls.clip_mono = cls.d / "mono.mp4"
        base = ["ffmpeg", "-y", "-v", "error"]
        subprocess.run(base + ["-f", "lavfi", "-i", "testsrc2=s=160x90:r=24:d=1",
                               "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                               "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-ar", "48000", "-ac", "2", str(cls.clip24)], check=True)
        subprocess.run(base + ["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=24:d=1",
                               "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                               "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-ar", "48000", "-ac", "2", str(cls.clip1080)], check=True)
        subprocess.run(base + ["-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=1",
                               "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                               "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-ar", "44100", "-ac", "1", str(cls.clip_mono)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def rows(self, path, **kw):
        return dict((n, (ok, d)) for n, ok, d in check.check_mp4(path, **kw))

    def test_24fps_passes_with_spec_and_fails_default(self):
        r = self.rows(self.clip24, fps=24)
        for k in ("duration", "video", "audio", "frames"):
            self.assertTrue(r[k][0], f"{k}: {r[k][1]}")
        self.assertEqual(r["frames"][1], "24 frames (expected 24 at 24fps)")
        d = self.rows(self.clip24)
        self.assertFalse(d["video"][0])
        self.assertFalse(d["frames"][0])

    def test_1080p_passes_with_size_and_fails_wrong_spec(self):
        r = self.rows(self.clip1080, fps=24, w=1920, h=1080)
        self.assertTrue(r["video"][0], r["video"][1])
        self.assertTrue(r["frames"][0], r["frames"][1])
        self.assertFalse(self.rows(self.clip1080, fps=24, w=1280, h=720)["video"][0])
        self.assertFalse(self.rows(self.clip1080)["video"][0])

    def test_mono_44k_passes_with_spec_and_fails_default(self):
        r = self.rows(self.clip_mono, audio_rate=44100, audio_channels=1)
        self.assertTrue(r["audio"][0], r["audio"][1])
        self.assertIn("44100Hz 1ch", r["audio"][1])
        d = self.rows(self.clip_mono)
        self.assertFalse(d["audio"][0])

    def test_timeline_spec_and_cli(self):
        tl = self.d / "timeline.json"
        tl.write_text(json.dumps({"fps": 24, "w": 160, "h": 90, "duration": 1.0}))
        r = self.rows(self.clip24, timeline=tl)
        self.assertTrue(r["video"][0], r["video"][1])
        self.assertTrue(r["frames"][0], r["frames"][1])
        res = check.check_mp4(self.clip24, timeline={"fps": 24, "w": 160, "h": 90})
        self.assertTrue(dict((n, ok) for n, ok, _ in res)["video"])
        self.assertFalse(self.rows(self.clip24, timeline=tl, fps=30)["video"][0])
        import contextlib, io
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as cm:
            check.main([str(self.clip24), "--timeline", str(tl)])
        self.assertIn("[PASS] video", out.getvalue())
        self.assertIn("24.00fps 160x90", out.getvalue())
        self.assertIn(cm.exception.code, (0, 1))   # sine loudness may fail the ±2 LU window
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as cm:
            check.main([str(self.clip_mono), "--audio-rate", "44100", "--audio-channels", "1"])
        self.assertIn("[PASS] audio", out.getvalue())
        self.assertIn("44100Hz 1ch", out.getvalue())
        self.assertIn(cm.exception.code, (0, 1))

    def test_probe_returns_facts_and_frames(self):
        p = check.probe(self.clip24)
        self.assertEqual(p["fps"], 24.0)
        self.assertEqual((p["width"], p["height"]), (160, 90))
        self.assertEqual(p["frames"], 24)
        self.assertEqual(p["video_codec"], "h264")
        self.assertEqual(p["audio_codec"], "aac")
        self.assertEqual(p["sample_rate"], 48000)
        self.assertEqual(p["channels"], 2)
        self.assertAlmostEqual(p["duration"], 1.0, places=2)
        self.assertIsNone(check.probe(self.d / "missing.mp4"))
