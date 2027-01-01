import pathlib, subprocess, sys, tempfile, unittest
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "filmkit/image/rd/montage.py"
BAKE = ROOT / "filmkit/image/rd/bake.py"

class TestRdMontage(unittest.TestCase):
    def test_refuses_non_regular_frames_and_bad_indices(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); victim = d / "victim.txt"; victim.write_text("KEEP")
            (d / "b_000.png").symlink_to(victim)
            out = d / "out.png"
            for args in ((str(d), "0", str(out)), (str(d), "-1", str(out)), (str(d), "", str(out))):
                with self.subTest(args=args):
                    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0)
            self.assertFalse(out.exists())
            self.assertEqual(victim.read_text(), "KEEP")

    def test_bake_post_rejects_bad_inputs_and_keeps_running(self):
        import runpy, threading, urllib.request, urllib.error
        from unittest import mock
        seen = []
        cases = [("/frame/-1", b"X", {}), ("/frame/100000", b"X", {}), ("/bogus", b"boom", {}),
                 ("/frame/0", b"PNG", {"Origin": "http://evil.example"}), ("/frame/0", b"PNG", {}), ("/done", b"1", {})]
        class FakeChrome:
            def __init__(self, args, **kw):
                base = args[-1].split("/?")[0]
                def client():
                    for path, body, hdrs in cases:
                        req = urllib.request.Request(base + path, data=body, headers=hdrs, method="POST")
                        try: urllib.request.urlopen(req, timeout=5).read(); seen.append((path, "ok"))
                        except urllib.error.HTTPError as e: seen.append((path, e.code))
                self.t = threading.Thread(target=client, daemon=True); self.t.start()
            def terminate(self): pass
            def wait(self): self.t.join(5); return 0
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(sys, "argv", [str(BAKE), d, "f=0.039&k=0.0585&spf=1&nf=1&seeds=[]"]), \
                 mock.patch("subprocess.Popen", FakeChrome):
                runpy.run_path(str(BAKE))
            self.assertEqual(sorted(p.name for p in pathlib.Path(d).glob("b_*.png")), ["b_000.png"])
            self.assertEqual((pathlib.Path(d) / "b_000.png").read_bytes(), b"PNG")
        self.assertEqual(seen, [("/frame/-1", 400), ("/frame/100000", 400), ("/bogus", 404),
                                ("/frame/0", 403), ("/frame/0", "ok"), ("/done", "ok")])

    @unittest.skipUnless(pathlib.Path("/usr/bin/google-chrome").exists(), "google-chrome missing")
    def test_rebake_removes_stale_frames(self):
        q = "f=0.039&k=0.0585&spf=1&nf={}&seeds=[]"
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(BAKE), d, q.format(2)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(sorted(p.name for p in pathlib.Path(d).glob("b_*.png")), ["b_000.png", "b_001.png"])
            r = subprocess.run([sys.executable, str(BAKE), d, q.format(1)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(sorted(p.name for p in pathlib.Path(d).glob("b_*.png")), ["b_000.png"])
            self.assertIn("frames 1", r.stdout)

if __name__ == "__main__": unittest.main()
