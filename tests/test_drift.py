import os, shutil, subprocess, tempfile, unittest
from unittest import mock
from filmkit.review import drift

class Drift(unittest.TestCase):
    def test_held_rule(self):
        self.assertEqual(drift.held([2] * 7), (14, True))
        self.assertEqual(drift.held([2, 2, 2, 2, 2, 1, 1]), (12, True))
        self.assertEqual(drift.held([2, 2, 2, 2, 2, 2, 0]), (12, False))
        self.assertEqual(drift.held([2, 2, 2, 2, 1, 1, 1]), (11, False))
        with self.assertRaises(ValueError): drift.held([2] * 6)

    def test_non_regular_inputs_rejected_before_ffprobe(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(drift.subprocess, "run", side_effect=AssertionError("must not run")):
            sheet, clip, out = (os.path.join(d, n) for n in ("s.png", "c.mp4", "o.jpg"))
            open(sheet, "w").close(); os.mkdir(clip)
            with self.assertRaises(SystemExit) as cm: drift.main([sheet, clip, out])
            self.assertEqual(cm.exception.code, 2)
            os.rmdir(clip); os.mkfifo(clip)
            with self.assertRaises(SystemExit) as cm: drift.main([sheet, clip, out])
            self.assertEqual(cm.exception.code, 2)
            self.assertFalse(os.path.exists(out))

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_sheet_is_2x2(self):
        with tempfile.TemporaryDirectory() as d:
            sheet, clip, out = (os.path.join(d, n) for n in ("s.png", "c.mp4", "o.jpg"))
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=320x480", "-frames:v", "1", sheet], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:d=8:r=10", "-pix_fmt", "yuv420p", clip], check=True)
            drift.main([sheet, clip, out])
            from PIL import Image
            self.assertEqual(Image.open(out).size, (1280, 720))

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_negative_time_clamps_to_start(self):
        with tempfile.TemporaryDirectory() as d:
            sheet, clip, out = (os.path.join(d, n) for n in ("s.png", "c.mp4", "o.jpg"))
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=320x480", "-frames:v", "1", sheet], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:d=6:r=10", "-pix_fmt", "yuv420p", clip], check=True)
            seen, orig = [], drift.sheet_cmd
            def cap(sheet, clip, out, times=(1, 4, 7), *a, **k):
                seen.extend(times); return orig(sheet, clip, out, times, *a, **k)
            with mock.patch.object(drift, "sheet_cmd", cap):
                drift.main([sheet, clip, out, "--times=-2,1,4"])
            self.assertEqual(seen, [0.0, 1.0, 4.0])

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_long_audio_and_low_fps_clip_still_writes(self):   # format lasts 10 s, video only 6 s at 1 fps
        with tempfile.TemporaryDirectory() as d:
            sheet, clip, out = (os.path.join(d, n) for n in ("s.png", "c.mp4", "o.jpg"))
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=320x480", "-frames:v", "1", sheet], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:d=6:r=1", "-f", "lavfi",
                            "-i", "sine=frequency=440:duration=10", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", clip], check=True)
            drift.main([sheet, clip, out])
            self.assertTrue(os.path.isfile(out))

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_short_clip_still_writes(self):   # a 6 s clip with the default 1,4,7: the 7 s frame clamps to the end
        with tempfile.TemporaryDirectory() as d:
            sheet, clip, out = (os.path.join(d, n) for n in ("s.png", "c.mp4", "o.jpg"))
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=320x480", "-frames:v", "1", sheet], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:d=6:r=10", "-pix_fmt", "yuv420p", clip], check=True)
            drift.main([sheet, clip, out])
            self.assertTrue(os.path.isfile(out))
            with self.assertRaises(SystemExit): drift.main([sheet, clip, out, "--times", "1,3"])

if __name__ == "__main__": unittest.main()
