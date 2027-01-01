"""`filmkit scan`: flags a local flash and a still stretch, passes moving clips and hard cuts, skips the end card, exit codes."""
import math, os, pathlib, subprocess, sys, tempfile, unittest
from unittest import mock
from filmkit import __main__ as cli
from filmkit.review import scan

def clip(path, src, vf="null", d=8, fps=30):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", src.format(d=d, fps=fps), "-vf", vf,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr

MOVE = "testsrc2=s=160x240:r={fps}:d={d}"

class ScanTests(unittest.TestCase):
    def test_all(self):
        with tempfile.TemporaryDirectory() as d:
            t = pathlib.Path(d)
            clip(t / "move.mp4", MOVE)
            clip(t / "low.mp4", MOVE, fps=12)
            clip(t / "flash.mp4", MOVE, "drawbox=x=0:y=0:w=60:h=80:color=white:t=fill:enable='between(t,2,2.1)'")
            clip(t / "still.mp4", "color=c=gray:s=160x240:r=30:d={d}", d=8)
            clip(t / "endcard.mp4", "color=c=gray:s=160x240:r=30:d={d}", d=3)  # whole clip within the tail
            self.assertEqual(scan.scan(t / "move.mp4")["flash_candidates_s"], [])
            self.assertEqual(scan.scan(t / "low.mp4")["fps"], 12.0)
            self.assertTrue(scan.scan(t / "flash.mp4")["flash_candidates_s"])
            self.assertTrue(scan.scan(t / "still.mp4")["still_from_s"])
            self.assertEqual(scan.scan(t / "endcard.mp4")["still_from_s"], [])
            self.assertEqual(cli.main(["scan", str(t / "move.mp4")]), 0)
            self.assertEqual(cli.main(["scan", str(t / "still.mp4")]), 1)
            self.assertEqual(cli.main(["scan", str(t / "missing.mp4")]), 2)

    def test_low_fps_still_and_first_motion(self):
        with tempfile.TemporaryDirectory() as d:
            t = pathlib.Path(d)
            clip(t / "slow.mp4", "color=c=gray:s=160x240:r={fps}:d={d}", vf="fps=1/4", d=20, fps=4)
            r = scan.scan(t / "slow.mp4")
            self.assertEqual(r["fps"], 0.25)
            self.assertGreaterEqual(r["first_s_motion"], 0.0)   # a sub-1 fps clip must not report nan
            self.assertTrue(r["still_from_s"])                  # one frame lasts seconds, so the freeze still counts

    def test_flash_near_end_is_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            t = pathlib.Path(d)
            clip(t / "tailflash.mp4", "color=c=gray:s=160x240:r={fps}:d={d}",
                 "drawbox=x=0:y=0:w=60:h=80:color=white:t=fill:enable='between(t,0.85,0.93)'", d=1)
            flash = scan.scan(t / "tailflash.mp4")["flash_candidates_s"]
            self.assertTrue(any(abs(x - 0.87) <= 0.04 for x in flash), flash)

    def test_short_clip_is_scanned(self):
        with tempfile.TemporaryDirectory() as d:
            t = pathlib.Path(d)
            clip(t / "short.mp4", "color=c=gray:s=160x240:r={fps}:d={d}", d=0.1)
            r = scan.scan(t / "short.mp4")
            self.assertEqual(r["fps"], 30.0)
            self.assertGreater(r["seconds"], 0)
            self.assertFalse(math.isnan(r["first_s_motion"]))

    def test_stdin_keys_do_not_stop_ffmpeg(self):
        with tempfile.TemporaryDirectory() as d:
            t = pathlib.Path(d)
            clip(t / "move.mp4", MOVE)
            root = pathlib.Path(__file__).resolve().parents[1]
            r = subprocess.run([sys.executable, "-m", "filmkit", "scan", str(t / "move.mp4")], input="q\n",
                               cwd=root, env={**os.environ, "PYTHONPATH": str(root)}, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("seconds: 8.0", r.stdout)

    def test_still_threshold_rounds_up_at_fractional_fps(self):
        with tempfile.TemporaryDirectory() as d:
            t = pathlib.Path(d)
            clip(t / "short.mp4", MOVE, "drawbox=x=0:y=0:w=iw:h=ih:color=gray:t=fill:enable='between(n,60,134)'", fps="30000/1001")
            clip(t / "long.mp4", MOVE, "drawbox=x=0:y=0:w=iw:h=ih:color=gray:t=fill:enable='between(n,60,135)'", fps="30000/1001")
            self.assertEqual(scan.scan(t / "short.mp4")["still_from_s"], [])
            self.assertTrue(scan.scan(t / "long.mp4")["still_from_s"])

    def test_non_regular_video_is_rejected_before_ffprobe(self):
        with tempfile.TemporaryDirectory() as d:
            t = pathlib.Path(d)
            fifo = t / "fifo.mp4"; os.mkfifo(fifo)
            with mock.patch.object(scan.subprocess, "run", side_effect=AssertionError("must not call ffprobe")):
                for bad in (fifo, t):
                    with self.subTest(bad=bad):
                        with self.assertRaisesRegex(ValueError, "regular file"):
                            scan.scan(bad)

    def test_bad_still_seconds_are_a_clean_error(self):
        import contextlib, io
        from filmkit import __main__ as cli
        for bad in ("nan", "0", "-1"):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(cli.main(["scan", "missing.mp4", "--still", bad]), 2)
            self.assertIn("still seconds", err.getvalue())

if __name__ == "__main__":
    unittest.main()
