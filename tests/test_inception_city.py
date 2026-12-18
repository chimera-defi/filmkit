"""examples/inception_city: 10 s 1280x720 manifest + optional still through the inception helper."""
import json, pathlib, subprocess, sys, tempfile, unittest
from PIL import Image, ImageStat

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))


class InceptionCityExample(unittest.TestCase):
    def test_timeline_and_helper(self):
        d = ROOT / "examples" / "inception_city"
        tl = json.loads((d / "timeline.json").read_text())
        self.assertEqual((tl["w"], tl["h"], tl["fps"], tl["duration"]), (1280, 720, 30, 10))
        man = json.loads((d / "manifest.json").read_text())
        self.assertIn("inception", man["helpers"])
        self.assertFalse(man.get("images") or man.get("cycles") or man.get("clips"))
        self.assertTrue((ROOT / "filmkit" / "helpers" / "inception.js").is_file())
        self.assertIn("msavastano/Inception-City", (ROOT / "NOTICE.md").read_text())

    def test_still_renders_with_the_helper(self):
        from pwskip import no_pw
        why = no_pw()
        if why:
            self.skipTest(why)
        with tempfile.TemporaryDirectory() as t:
            out = pathlib.Path(t) / "s.jpg"
            r = subprocess.run(["node", str(ROOT / "filmkit/canvas/render.js"), "--project",
                                str(ROOT / "examples/inception_city"), "--still", str(out), "--t", "2.5"],
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("[page]", r.stderr)
            with Image.open(out) as im:
                self.assertEqual(im.size, (1280, 720))
                st = ImageStat.Stat(im.convert("L"))
                self.assertGreater(st.mean[0], 25)
                self.assertGreater(st.stddev[0], 12)


if __name__ == "__main__":
    unittest.main()
