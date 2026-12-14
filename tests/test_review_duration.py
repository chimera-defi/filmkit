import contextlib, io, tempfile, unittest
from unittest import mock
from filmkit.review import strip, continuity

class DurationProbe(unittest.TestCase):
    def test_strip_uses_probed_duration(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(strip, "probe", return_value=(64, 36, 4.0)), \
             mock.patch.object(strip.subprocess, "run") as run:
            strip._frames("v.mp4", 8, 64, d)
            self.assertIn("fps=2.000000,", run.call_args[0][0][7])

    def test_continuity_every_uses_probed_duration(self):
        stats = dict.fromkeys(("luma", "sat", "a", "b", "black", "white"), 0.5)
        with mock.patch.object(continuity.same, "probe", return_value=(64, 36, 2.6)), \
             mock.patch.object(continuity, "seg_stats", return_value=stats) as ss, contextlib.redirect_stdout(io.StringIO()):
            continuity.main(["v.mp4", "--every", "1"])
        self.assertEqual([c.args[1:3] for c in ss.call_args_list], [(0, 1), (1, 2), (2, 2.6)])
