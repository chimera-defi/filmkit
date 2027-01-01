import contextlib, io, tempfile, unittest
from unittest import mock
from filmkit.review import strip, continuity

class DurationProbe(unittest.TestCase):
    def test_strip_uses_probed_duration(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(strip, "probe", return_value=(64, 36, 4.0)), \
             mock.patch.object(strip.subprocess, "run") as run:
            strip._frames("v.mp4", 8, 64, d)
            self.assertIn("fps=2.000000,", run.call_args[0][0][7])

    def test_strip_same_stem_inputs_get_distinct_temp_files(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(strip, "probe", return_value=(64, 36, 4.0)), \
             mock.patch.object(strip.subprocess, "run") as run:
            strip.compare("a/cut.mp4", "b/cut.mp4", d + "/o.jpg", 4, 64)
            outs = [c[0][0][-1] for c in run.call_args_list[:2]]
            self.assertNotEqual(outs[0], outs[1])

    def test_strip_refuses_non_regular_media_before_probe(self):
        import os, pathlib
        with tempfile.TemporaryDirectory() as d, mock.patch.object(strip, "probe") as probe, \
             mock.patch.object(strip.subprocess, "run") as run:
            fifo = pathlib.Path(d) / "in.mp4"; os.mkfifo(fifo)
            with self.assertRaises(ValueError):
                strip._frames(str(fifo), 4, 64, d)
            probe.assert_not_called(); run.assert_not_called()

    def test_strip_rejects_bad_frame_count_or_width(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(strip, "probe", return_value=(64, 36, 4.0)), \
             mock.patch.object(strip.subprocess, "run") as run:
            for n, w in ((0, 64), (-1, 64), (8, 0), (8, -64), (1000, 1000)):
                with self.subTest(n=n, w=w), self.assertRaises(ValueError):
                    strip.compare("a.mp4", "b.mp4", d + "/o.jpg", n, w)
            self.assertEqual(run.call_count, 0)

    def test_continuity_every_uses_probed_duration(self):
        stats = dict.fromkeys(("luma", "sat", "a", "b", "black", "white"), 0.5)
        with mock.patch.object(continuity.same, "probe", return_value=(64, 36, 2.6)), \
             mock.patch.object(continuity, "seg_stats", return_value=stats) as ss, contextlib.redirect_stdout(io.StringIO()):
            continuity.main(["v.mp4", "--every", "1"])
        self.assertEqual([c.args[1:3] for c in ss.call_args_list], [(0, 1), (1, 2), (2, 2.6)])

class SameCliErrors(unittest.TestCase):
    def test_malformed_times_and_missing_input_are_clean_errors(self):
        from filmkit.review import same
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(same.main(["/no/a", "/no/b", "--map", "1:2:3"]), 2)
            self.assertEqual(same.main(["/no/a", "/no/b", "--times", "0"]), 2)
        self.assertNotIn("Traceback", err.getvalue())
        self.assertIn("same:", err.getvalue())

    def test_non_finite_tol_or_times_rejected_on_stills(self):
        import pathlib
        from PIL import Image
        from filmkit.review import same
        with tempfile.TemporaryDirectory() as d:
            a = pathlib.Path(d) / "a.png"; Image.new("RGB", (8, 8), (0, 0, 0)).save(a)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(same.main([str(a), str(a), "--times", "0", "--tol", "nan"]), 2)
                self.assertEqual(same.main([str(a), str(a), "--times", "nan"]), 2)
            self.assertNotIn("Traceback", err.getvalue())
            self.assertIn("same:", err.getvalue())


    def test_still_errors_are_clean_for_decompression_bomb_and_zero_width(self):
        import contextlib, io, pathlib
        from PIL import Image
        from filmkit.review import same
        with tempfile.TemporaryDirectory() as d:
            a = pathlib.Path(d) / "a.png"; Image.new("RGB", (64, 64), (0, 0, 0)).save(a)
            err = io.StringIO()
            with mock.patch.object(Image, "MAX_IMAGE_PIXELS", 100), contextlib.redirect_stderr(err):
                self.assertEqual(same.main([str(a), str(a), "--times", "0"]), 2)
            with contextlib.redirect_stderr(err):
                self.assertEqual(same.main([str(a), str(a), "--times", "0", "--w", "0"]), 2)
            self.assertNotIn("Traceback", err.getvalue())
            self.assertIn("same:", err.getvalue())


class SameProbe(unittest.TestCase):
    def test_probe_prefers_video_stream_duration_over_container(self):
        from filmkit.review import same
        payload = {"streams": [{"width": 64, "height": 36, "duration": "1.0"}], "format": {"duration": "4.0"}}
        with mock.patch.object(same.subprocess, "check_output", return_value=__import__("json").dumps(payload).encode()):
            self.assertEqual(same.probe("v.mp4"), (64, 36, 1.0))
        payload = {"streams": [{"width": 64, "height": 36, "duration": "N/A"}], "format": {"duration": "4.0"}}
        with mock.patch.object(same.subprocess, "check_output", return_value=__import__("json").dumps(payload).encode()):
            self.assertEqual(same.probe("v.mp4"), (64, 36, 4.0))

    def test_probe_falls_back_to_stream_duration_and_reports_bad_data(self):
        from filmkit.review import same
        payload = {"streams": [{"width": 64, "height": 36, "duration": "4.0"}], "format": {"duration": "N/A"}}
        with mock.patch.object(same.subprocess, "check_output", return_value=__import__("json").dumps(payload).encode()):
            self.assertEqual(same.probe("v.mp4"), (64, 36, 4.0))
        payload = {"streams": [{"width": 64, "height": 36, "duration": "N/A"}], "format": {"duration": "N/A"}}
        with mock.patch.object(same.subprocess, "check_output", return_value=__import__("json").dumps(payload).encode()):
            with self.assertRaises(ValueError): same.probe("v.mp4")
        for bad in ([], {"streams": ["bad"]}):
            with mock.patch.object(same.subprocess, "check_output", return_value=__import__("json").dumps(bad).encode()):
                with self.assertRaises(ValueError): same.probe("v.mp4")
        for bad in (
            {"streams": [{"width": 64, "height": 36, "duration": "nan"}], "format": {}},
            {"streams": [{"width": 64, "height": 36, "duration": "inf"}], "format": {}},
            {"streams": [{"width": 0, "height": 36, "duration": "4.0"}], "format": {}},
        ):
            with self.subTest(bad=bad), \
                 mock.patch.object(same.subprocess, "check_output", return_value=__import__("json").dumps(bad).encode()):
                with self.assertRaises(ValueError): same.probe("v.mp4")
