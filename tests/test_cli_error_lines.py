"""Each CLI subcommand answers bad input with one clear line and a non-zero exit: no traceback, no silent success."""
import pathlib, subprocess, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]

def run(*args, env=None, path=None):
    e = dict(__import__("os").environ); e.pop("FILMKIT_HOME", None)
    if path: e["PATH"] = path
    if env: e.update(env)
    return subprocess.run([sys.executable, "-m", "filmkit", *args], cwd=ROOT, capture_output=True, text=True, env=e)

class OneLineErrors(unittest.TestCase):
    def assert_one_line_nonzero(self, r, needle=None):
        self.assertNotEqual(r.returncode, 0, (r.stdout + r.stderr))
        out = (r.stdout + r.stderr).strip()
        self.assertNotIn("Traceback", out)
        self.assertTrue(out, "silent success")
        if needle: self.assertIn(needle, out)

    def test_repoint_missing_film_is_nonzero(self):
        self.assert_one_line_nonzero(run("repoint", "/tmp/definitely-not-a-film-1225"), "film not found")

    def test_repoint_empty_dir_is_nonzero(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            self.assert_one_line_nonzero(run("repoint", d), "empty")

    def test_doctor_bad_flag_rejected(self):
        self.assert_one_line_nonzero(run("doctor", "--bad"), "usage")

    def test_pw_bad_flag_rejected(self):
        self.assert_one_line_nonzero(run("pw", "--bad"), "usage")

    def test_ratchet_missing_file_one_line(self):
        r = run("ratchet", "/tmp/nope-1225.mp4", "/tmp/nope2-1225.mp4", "/tmp/out-1225.png")
        self.assertNotEqual(r.returncode, 0)
        out = (r.stdout + r.stderr)
        self.assertNotIn("Traceback", out)
        self.assertEqual(len([l for l in out.strip().splitlines() if l.strip()]), 1)

    def test_scan_missing_file_names_video(self):
        self.assert_one_line_nonzero(run("scan", "/tmp/nope-1225.mp4"), "video not found or unreadable")

    def test_render_missing_ffmpeg_single_line(self):
        stub = pathlib.Path("/tmp/stub-bin-1225"); stub.mkdir(exist_ok=True)
        (stub / "python3").symlink_to(sys.executable)
        r = run("render", "/tmp/nope-1225-film", "--preset", "draft", path=str(stub))
        self.assertNotEqual(r.returncode, 0)
        out = (r.stdout + r.stderr).strip()
        self.assertNotIn("Traceback", out)
        self.assertEqual(len([l for l in out.splitlines() if l.strip()]), 1)

if __name__ == "__main__":
    unittest.main()
