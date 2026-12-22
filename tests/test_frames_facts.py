"""End-to-end tests for `filmkit frames` and `filmkit facts` CLI commands."""
import pathlib, shutil, subprocess, tempfile, unittest
from PIL import Image
from filmkit import __main__ as cli

@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe missing")
class FramesFactsCliTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.d = pathlib.Path(tmp.name)
        self.clip = self.d / "clip.mp4"
        r = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x240:d=2:r=10",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(self.clip)],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_frames_contact_sheet(self):
        out = self.d / "sheet.jpg"
        self.assertEqual(cli.main(["frames", str(self.clip), "0", "0.5", "1", "1.5", "--w", "160", "--cols", "2", "-o", str(out)]), 0)
        self.assertTrue(out.is_file())
        with Image.open(out) as im:
            self.assertEqual(im.width, 2 * 160 + 2)
            self.assertEqual(im.height, 2 * (240 * 160 // 320 + 2) - 2)

    def test_facts_line(self):
        r = subprocess.run(["python3", "-m", "filmkit", "facts", str(self.clip)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.strip().splitlines()
        self.assertEqual(len(lines), 1, r.stdout)
        for token in ("2.00s", "320x240", "10.000 fps", "20 frames", "MB", "no audio"):
            self.assertIn(token, lines[0])

if __name__ == "__main__":
    unittest.main()
