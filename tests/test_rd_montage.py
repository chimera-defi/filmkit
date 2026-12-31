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
