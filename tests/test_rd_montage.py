import pathlib, subprocess, sys, tempfile, unittest
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "filmkit/image/rd/montage.py"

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

if __name__ == "__main__": unittest.main()
