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
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.source = pathlib.Path(tmp.name) / "threes.mp4"
        write(cls.source, threes())
        cls.frames = read(cls.source)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = pathlib.Path(tmp.name)

    def test_threes_to_ones(self):
        seam.main([str(self.source), str(self.d / "b.mp4"), "--between", "9", "12", "--between", "12", "15"])
        frames = read(self.d / "b.mp4")
        a = np.abs(np.diff(self.frames, axis=0)).mean(axis=(1, 2, 3))
        b = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2, 3))
        self.assertEqual(len(frames), 24)
        self.assertLess(b[9:15].max(), .75 * a[9:15].max())    # the step is spread over the in-betweens
        self.assertGreater(b[9:15].min(), .1)                   # no held frames left in the stretch
        np.testing.assert_allclose(frames[:9], self.frames[:9], atol=3)   # frames outside untouched

    def test_hard_box_keeps_keys(self):
        seam.main([str(self.source), str(self.d / "b.mp4"), "--between", "9", "12", "--hard", "0,0,192,108", "--feather", "2"])
        a, b = self.frames, read(self.d / "b.mp4")
        self.assertLess(np.abs(b[10] - a[9])[10:-10, 10:-10].mean(), 2)    # first half = frame A
        self.assertLess(np.abs(b[11] - a[12])[10:-10, 10:-10].mean(), 2)   # second half = frame B

    def test_hard_small_box_keeps_keys(self):
        """a tiny --hard box still replaces its interior instead of blurring to nothing"""
        fr = []
        for i in range(8):
            f = np.full((108, 192, 3), 30, np.uint8); f[40:44, 60:64] = 0 if i <= 2 else 255; fr.append(f)
        write(self.d / "a.mp4", fr)
        seam.main([str(self.d / "a.mp4"), str(self.d / "b.mp4"), "--between", "2", "5", "--hard", "60,40,4,4"])
        b = read(self.d / "b.mp4")
        self.assertLess(b[3, 41:43, 61:63].mean(), 15)      # first half = frame A
        self.assertGreater(b[4, 41:43, 61:63].mean(), 220)  # second half = frame B

    def test_hold_follows_drift(self):
        """a white patch present on frame 5 and gone after stays on screen, moving with a 1 px/frame pan of the set"""
        fr = []
        for i in range(12):
            f = np.full((108, 192, 3), 40, np.uint8); s = max(0, i - 5); f[:, 150 + s:156 + s] = 200      # set: a post that drifts
            if i <= 5: f[30:60, 60 + s:90 + s] = 240                                                     # the detail that dissolves
            fr.append(f)
        write(self.d / "a.mp4", fr)
        seam.main([str(self.d / "a.mp4"), str(self.d / "b.mp4"), "--hold", "5", "--poly", "58,28;92,28;92,62;58,62",
                   "--track", "120,0,72,108"])
        b = read(self.d / "b.mp4")
        self.assertGreater(b[9, 35:55, 68:86].mean(), 220)    # patch held, shifted 4 px with the set
        self.assertLess(b[9, 35:55, 60:62].mean(), 60)       # left of the shifted patch is background again

    def test_hold_from_later_frame_keeps_warm(self):
        """a smear on frames 3-8 is painted with clean frame 10, but a warm hand inside the polygon stays"""
        fr = []
        for i in range(12):
            f = np.zeros((108, 192, 3), np.uint8); f[..., 2] = 160; f[..., 1] = 90                   # cool lake
            if 3 <= i <= 8: f[40:50, 40:120] = 235                                                  # white smear
            if i <= 6: f[60:80, 50:70] = (240, 200, 160)                                            # warm hand, leaves at 7
            fr.append(f)
        write(self.d / "a.mp4", fr)
        seam.main([str(self.d / "a.mp4"), str(self.d / "b.mp4"), "--hold", "2", "--src", "10", "--until", "10",
                   "--poly", "20,30;150,30;150,90;20,90", "--keep-warm", "40"])
        b = read(self.d / "b.mp4")
        self.assertLess(b[5, 42:48, 60:100].mean(), 140)          # smear gone
        self.assertGreater(b[5, 64:76, 54:66, 0].mean(), 220)     # hand kept

    def test_keep_warm_outline_is_nine_px(self):
        """the warm mask keeps a 9 px outline around the hand (current-frame outline stays, not only 4 px)"""
        fr = []
        for i in range(5):
            f = np.zeros((108, 192, 3), np.uint8); f[..., 2] = 160; f[..., 1] = 90                   # cool set
            if i >= 1:
                f[40:50, 60:70] = (240, 200, 160)                                                    # warm bar
                f[40:50, 52:58] = (120, 120, 120)                                                    # grey outline near it
            fr.append(f)
        write(self.d / "a.mp4", fr)
        seam.main([str(self.d / "a.mp4"), str(self.d / "b.mp4"), "--hold", "0", "--until", "5",
                   "--poly", "0,0;192,0;192,108;0,108", "--keep-warm", "40"])
        b = read(self.d / "b.mp4")
        self.assertGreater(b[1, 45, 54, 0], 80)      # 5 px left of the bar stays current (inside the 9 px outline)

    def test_hold_later_src_follows_drift(self):
        """--src from a later frame keeps the polygon on frame A's drift, not the source frame's"""
        fr = []
        for i in range(11):
            f = np.full((108, 192, 3), 40, np.uint8); f[:, 150 + i:156 + i] = 200      # set drifts 1 px/frame
            if i in (0, 10): f[30:60, 40 + i:70 + i] = 240                              # detail clean at A and S only
            fr.append(f)
        write(self.d / "a.mp4", fr)
        seam.main([str(self.d / "a.mp4"), str(self.d / "b.mp4"), "--hold", "0", "--src", "10", "--until", "10",
                   "--poly", "38,28;72,28;72,62;38,62", "--track", "120,0,72,108"])
        b = read(self.d / "b.mp4")
        self.assertGreater(b[5, 40:50, 46:72].mean(), 220)   # whole patch held, shifted with the set
        self.assertLess(b[5, 40:50, 38:41].mean(), 60)       # left of the shifted patch is background again

    def test_hold_rejects_bad_frame_indices(self):
        """negative or out-of-range --hold/--src and --until 0 must be refused, not index from the end or mean 'end'"""
        for extra in (["--hold", "-1"], ["--hold", "1", "--src", "-1"], ["--hold", "1", "--until", "0"],
                      ["--hold", "1", "--until", str(len(self.frames) + 1)]):
            with self.subTest(extra=extra):
                out = self.d / "b.mp4"
                with self.assertRaises(SystemExit):
                    seam.main([str(self.source), str(out), "--poly", "0,0;192,0;192,108;0,108", *extra])
                self.assertFalse(out.exists())

if __name__ == "__main__":
    unittest.main()
