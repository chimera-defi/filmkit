"""examples/port_helpers renders (3.6 s, 108 frames): flight, clipfx, water, rigid, wheel each draw something. Skips without Playwright."""
import unittest, subprocess, tempfile, pathlib, shutil, sys
from PIL import Image, ImageChops, ImageStat
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from test_canvas import SKIP, REPO, CANVAS

@unittest.skipIf(SKIP, SKIP or "")
class PortHelpers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = pathlib.Path(tempfile.mkdtemp()); cls.proj = cls.tmp / "ph"
        shutil.copytree(REPO / "examples" / "port_helpers", cls.proj, ignore=shutil.ignore_patterns("assets", ".fk_cache"))
        subprocess.run([sys.executable, str(cls.proj / "make_assets.py")], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def still(self, t):
        out = self.tmp / f"s{t}.png"
        r = subprocess.run(["node", str(CANVAS / "render.js"), "--project", str(self.proj), "--still", str(out), "--t", str(t)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("[page]", r.stderr)  # no page errors
        return Image.open(out).convert("RGB")

    def moved(self, a, b, box):  # mean abs difference of a region between two frames
        return ImageStat.Stat(ImageChops.difference(a.crop(box), b.crop(box)).convert("L")).mean[0]

    def test_renders_108_frames(self):
        mp4 = self.tmp / "ph.mp4"
        r = subprocess.run([str(CANVAS / "render.sh"), str(self.proj), str(mp4), "3"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        n = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.strip().rstrip(",")
        self.assertEqual(int(n), 108)

    def test_every_helper_draws(self):
        S = {}; still = lambda t: S[t] if t in S else S.setdefault(t, self.still(t))   # one render per time (the stills are deterministic, asserted below)
        for t in (0.6, 1.6, 2.4):
            st = ImageStat.Stat(still(t).convert("L")); self.assertGreater(st.stddev[0], 20, f"uniform at {t}")
        a, b = still(0.1), still(0.45)
        self.assertGreater(self.moved(a, b, (380, 360, 860, 420)), 0.5, "breathe: the animal's back did not move")
        im = still(0.4)  # ball at source frame 9 -> clip px (112, 120) -> screen (224, 240); the red ring (r 34) passes (258, 240)
        self.assertTrue(any(r > 200 and g < 110 and bl < 90 for r, g, bl in (im.getpixel((x, 240)) for x in range(254, 263))),
                        "clipfx.track: no red ring at the tracked ball")
        a, b = still(1.6), still(2.4)
        for name, box in {"rigid train": (680, 280, 880, 420), "surf (ring, crown, wake, floater)": (780, 420, 1280, 700),
                          "wheel: cycle + spokes": (100, 540, 520, 720), "warp reed": (1150, 360, 1260, 710),
                          "flight: bird": (0, 20, 960, 200), "dust and scraps": (0, 440, 520, 720)}.items():
            self.assertGreater(self.moved(a, b, box), 0.3, name + " did not change between 1.6 s and 2.4 s")
        self.assertEqual(self.still(2.4).tobytes(), b.tobytes())  # deterministic

if __name__ == "__main__":
    unittest.main()
