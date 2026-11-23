"""filmkit.cut.seam: a move held on threes becomes a move on ones; frame count is kept; --hard keeps a box un-blended."""
import pathlib, subprocess, tempfile, unittest
import numpy as np
from filmkit.cut import seam

def write(path, frames, fps=24):
    h, w = frames[0].shape[:2]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                    "-c:v", "libx264", "-crf", "5", "-pix_fmt", "yuv444p", str(path)], input=np.stack(frames).tobytes(), check=True)

def read(path, w=192, h=108):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(float)

def threes(n=24, w=192, h=108):
    """a square that jumps 9 px every third frame (held on threes) from frame 6 to 15, else still"""
    out = []
    for i in range(n):
        f = np.full((h, w, 3), 50, np.uint8); x = 40 + 9 * (min(max(i, 6), 15) // 3 - 2); f[40:70, x:x + 24] = 230; out.append(f)
    return out

class Seam(unittest.TestCase):
    def setUp(self): self.d = pathlib.Path(tempfile.mkdtemp())

    def diffs(self, p): a = read(p); return np.abs(np.diff(a, axis=0)).mean(axis=(1, 2, 3))

    def test_threes_to_ones(self):
        write(self.d / "a.mp4", threes())
        seam.main([str(self.d / "a.mp4"), str(self.d / "b.mp4"), "--between", "9", "12", "--between", "12", "15"])
        a, b = self.diffs(self.d / "a.mp4"), self.diffs(self.d / "b.mp4")
        self.assertEqual(len(read(self.d / "b.mp4")), 24)
        self.assertLess(b[9:15].max(), .75 * a[9:15].max())    # the step is spread over the in-betweens
        self.assertGreater(b[9:15].min(), .1)                   # no held frames left in the stretch
        np.testing.assert_allclose(read(self.d / "b.mp4")[:9], read(self.d / "a.mp4")[:9], atol=3)   # frames outside untouched

    def test_hard_box_keeps_keys(self):
        write(self.d / "a.mp4", threes())
        seam.main([str(self.d / "a.mp4"), str(self.d / "b.mp4"), "--between", "9", "12", "--hard", "0,0,192,108", "--feather", "2"])
        a, b = read(self.d / "a.mp4"), read(self.d / "b.mp4")
        self.assertLess(np.abs(b[10] - a[9])[10:-10, 10:-10].mean(), 2)    # first half = frame A
        self.assertLess(np.abs(b[11] - a[12])[10:-10, 10:-10].mean(), 2)   # second half = frame B

if __name__ == "__main__":
    unittest.main()
