"""End-to-end tests for `filmkit sheet` and `filmkit ratchet` CLI commands."""
import pathlib, subprocess, sys, tempfile, unittest
from PIL import Image
from filmkit import __main__ as cli

class SheetsCliTests(unittest.TestCase):
    def _make_clip(self, path, color):
        r = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={color}:s=320x240:d=4:r=10",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_sheet_and_ratchet_cli(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = pathlib.Path(d)
            v1, v2 = tmp / "old.mp4", tmp / "new.mp4"
            self._make_clip(v1, "red")
            self._make_clip(v2, "blue")
            out_dir = tmp / "sheets"
            self.assertEqual(cli.main(["sheet", str(v1), "--out", str(out_dir), "--w", "160"]), 0)
            self.assertTrue((out_dir / "first3.png").is_file())
            self.assertTrue((out_dir / "all.png").is_file())
            rat = tmp / "ratchet.png"
            self.assertEqual(cli.main(["ratchet", str(v1), str(v2), str(rat), "--old", "0,1,2", "--new", "0,1,2", "--w", "120"]), 0)
            im = Image.open(rat)
            self.assertEqual(im.width, 246)
            # Legacy bin/ratchet_sheet.py wrapper still works
            rat2 = tmp / "ratchet2.png"
            r = subprocess.run([sys.executable, "bin/ratchet_sheet.py", str(v1), str(v2), str(rat2), "--old", "0,1", "--new", "0,1", "--w", "100"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(rat2.is_file())

if __name__ == "__main__":
    unittest.main()
