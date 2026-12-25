"""python -m filmkit new: the film dir is complete, validates, and (with Playwright) renders, sounds and strips."""
import json, os, pathlib, subprocess, sys, tempfile, unittest
from PIL import Image, ImageStat
ROOT = pathlib.Path(__file__).resolve().parents[1]

from pwskip import no_pw as _no_pw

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
            t = (self.d / f).read_text()
            self.assertNotIn("__KIT__", t); self.assertIn("FILMKIT_HOME", t); self.assertNotIn(str(ROOT), t)
        self.assertIn("2.0", (self.d / "shots/open.js").read_text())
        r = subprocess.run([sys.executable, "-m", "filmkit.timeline", str(self.d / "timeline.json")], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_no_kit_path_anywhere(self):  # a film dir is portable: no absolute path of this checkout in any file
        for f in self.d.rglob("*"):
            if f.is_file(): self.assertNotIn(str(ROOT), f.read_text(), f)

    def test_repoint_is_a_noop_and_pw_doctor_run(self):
        before = (self.d / "render.sh").read_text()
        r = subprocess.run([sys.executable, "-m", "filmkit", "repoint", str(self.d)], cwd=ROOT, capture_output=True,
                           text=True)
        self.assertEqual(r.returncode, 0); self.assertIn("nothing to do", r.stdout)
        self.assertEqual((self.d / "render.sh").read_text(), before)
        r = subprocess.run([sys.executable, "-m", "filmkit", "doctor"], cwd=ROOT, capture_output=True, text=True)
        self.assertIn("playwright", r.stdout); self.assertNotIn("sk-", r.stdout)

    def test_scripts_find_the_kit_from_elsewhere(self):  # no FILMKIT_HOME, cwd elsewhere: one-line error
        env = {k: v for k, v in os.environ.items() if k not in ("FILMKIT_HOME", "PYTHONPATH")}
        for script in ("audio/make.sh", "render.sh", "review/strip.sh"):
            r = subprocess.run(["bash", str(self.d / script)], cwd="/", capture_output=True, text=True, env=env)
            self.assertNotEqual(r.returncode, 0, script); self.assertIn("FILMKIT_HOME", r.stdout + r.stderr, script)

    def test_refuses_option_as_name(self):  # `new --help` used to create a directory called --help
        r = subprocess.run([sys.executable, "-m", "filmkit", "new", "--help"], cwd=self.tmp.name, capture_output=True,
                           env={**os.environ, "PYTHONPATH": str(ROOT)})
        self.assertIn("usage", (r.stdout + r.stderr).decode().lower())
        self.assertFalse((pathlib.Path(self.tmp.name) / "--help").exists())

    def test_refuses_non_empty_dir(self):
        r = subprocess.run([sys.executable, "-m", "filmkit", "new", str(self.d)], cwd=ROOT, capture_output=True)
        self.assertNotEqual(r.returncode, 0)

    def test_invalid_brief_can_be_fixed_in_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            film = pathlib.Path(tmp) / "film"
            brief = pathlib.Path(tmp) / "brief.md"
            brief.write_text("seconds: 2\ncharacter: a small fox in grass\n- The fox creeps.\n")
            r = subprocess.run([sys.executable, "-m", "filmkit", "new", str(film), "--brief", str(brief)],
                               cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("--only plan", r.stdout + r.stderr)
            plan_file = film / "plan.json"
            plan = json.loads(plan_file.read_text())
            plan["shots"][0]["subject"]["prompt"] = "a small fox"
            plan_file.write_text(json.dumps(plan))
            r = subprocess.run([sys.executable, "-m", "filmkit", "make", str(film), "--only", "plan"],
                               cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue((film / "shots/s1.js").is_file())

    @unittest.skipIf(_no_pw(), "playwright not resolvable (set PW)")
    def test_render_sound_strip(self):
        run = lambda *c: subprocess.run(["bash", *c], check=True, capture_output=True)
        run(str(self.d / "render.sh")); run(str(self.d / "audio/make.sh")); run(str(self.d / "review/strip.sh"))
        n = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                                     "stream=nb_read_frames,width,height", "-of", "csv=p=0", self.d / "out/film.mp4"])
        self.assertEqual(n.decode().strip().rstrip(","), "1280,720,60")
        self.assertGreater((self.d / "out/track.wav").stat().st_size, 100000)
        st = ImageStat.Stat(Image.open(self.d / "review/strip.jpg").convert("L"))
        self.assertGreater(st.mean[0], 40); self.assertGreater(st.stddev[0], 10)
        # paths given to the film's scripts are relative to the caller, not to the film dir
        rel = os.path.relpath(self.d / "out/film.mp4", self.d.parent)
        subprocess.run(["bash", str(self.d / "review/strip.sh"), rel, rel], check=True, capture_output=True,
                       cwd=self.d.parent, env={**os.environ, "FILMKIT_HOME": str(ROOT)})
        self.assertTrue((self.d / "review/compare.jpg").exists())

if __name__ == "__main__":
    unittest.main()
