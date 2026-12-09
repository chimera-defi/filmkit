"""`filmkit scan` flags a luma flash and a still stretch, and passes a moving clip."""
import pathlib, subprocess, tempfile, unittest
from filmkit.review import scan

def clip(path, vf, d=6):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc2=s=160x240:r=30:d={d}", "-vf", vf,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr

class ScanTests(unittest.TestCase):
    def test_flash_still_and_moving(self):
        with tempfile.TemporaryDirectory() as d:
            t = pathlib.Path(d)
            clip(t / "move.mp4", "null"); clip(t / "flash.mp4", "eq=brightness=0.9:enable='between(t,2,2.04)'")
            clip(t / "still.mp4", "trim=end_frame=1,loop=loop=-1:size=1,setpts=N/30/TB,trim=duration=6")
            self.assertEqual(scan.scan(t / "move.mp4")["flash_at_s"], [])
            self.assertTrue(scan.scan(t / "flash.mp4")["flash_at_s"])
            self.assertTrue(scan.scan(t / "still.mp4")["still_from_s"])

if __name__ == "__main__":
    unittest.main()
