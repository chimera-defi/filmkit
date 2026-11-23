"""python -m filmkit new: the film dir is complete, validates, and (with Playwright) renders, sounds and strips."""
import os, pathlib, subprocess, sys, tempfile, unittest
from PIL import Image, ImageStat
ROOT = pathlib.Path(__file__).resolve().parents[1]

def _no_pw():
    r = subprocess.run(["node", "-e", "require(process.env.PW||'playwright')"], capture_output=True)
    return None if r.returncode == 0 else "playwright not resolvable (set PW)"

class Scaffold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); cls.d = pathlib.Path(cls.tmp.name) / "myfilm"
        subprocess.run([sys.executable, "-m", "filmkit", "new", str(cls.d), "--seconds", "2"], cwd=ROOT, check=True,
                       capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_files_and_timeline(self):
        for f in ("timeline.json", "manifest.json", "shots/open.js", "art/README.txt", "render.sh", "audio/make.sh",
                  "audio/events.json", "review/strip.sh"):
            self.assertTrue((self.d / f).is_file(), f)
        for f in ("render.sh", "audio/make.sh", "review/strip.sh"):
            self.assertTrue(os.access(self.d / f, os.X_OK), f)
            self.assertNotIn("__KIT__", (self.d / f).read_text())
        self.assertIn("2.0", (self.d / "shots/open.js").read_text())
        r = subprocess.run([sys.executable, "-m", "filmkit.timeline", str(self.d / "timeline.json")], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_refuses_option_as_name(self):  # `new --help` used to create a directory called --help
        r = subprocess.run([sys.executable, "-m", "filmkit", "new", "--help"], cwd=self.tmp.name, capture_output=True,
                           env={**os.environ, "PYTHONPATH": str(ROOT)})
        self.assertNotEqual(r.returncode, 0); self.assertFalse((pathlib.Path(self.tmp.name) / "--help").exists())

    def test_refuses_non_empty_dir(self):
        r = subprocess.run([sys.executable, "-m", "filmkit", "new", str(self.d)], cwd=ROOT, capture_output=True)
        self.assertNotEqual(r.returncode, 0)

    @unittest.skipIf(_no_pw(), "playwright not resolvable (set PW)")
    def test_render_sound_strip(self):
        run = lambda *c: subprocess.run(["bash", *c], check=True, capture_output=True)
        run(str(self.d / "render.sh")); run(str(self.d / "audio/make.sh")); run(str(self.d / "review/strip.sh"))
        n = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                     "stream=nb_read_frames,width,height", "-of", "csv=p=0", self.d / "out/film.mp4"])
        self.assertEqual(n.decode().strip(), "1280,720,60")
        self.assertGreater((self.d / "out/track.wav").stat().st_size, 100000)
        st = ImageStat.Stat(Image.open(self.d / "review/strip.jpg").convert("L"))
        self.assertGreater(st.mean[0], 40); self.assertGreater(st.stddev[0], 10)
        # paths given to the film's scripts are relative to the caller, not to the film dir
        rel = os.path.relpath(self.d / "out/film.mp4", self.d.parent)
        subprocess.run(["bash", str(self.d / "review/strip.sh"), rel, rel], check=True, capture_output=True,
                       cwd=self.d.parent)
        self.assertTrue((self.d / "review/compare.jpg").exists())

if __name__ == "__main__":
    unittest.main()
