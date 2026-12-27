"""Canvas text layout audit (render.js --audit): flags text wider than its card or off frame, using real font metrics."""
import json, pathlib, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
RENDER = ROOT / "filmkit" / "canvas" / "render.js"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))


def _skip():
    if not shutil.which("node"):
        return "node missing"
    from pwskip import no_pw
    return no_pw()


SKIP = _skip()

GOOD_AND_BAD = """
FK.shot({id: 'a', assets: [], draw(g) {
  g.fillStyle = '#fff'; g.fillRect(0, 0, FK.W, FK.H);
  g.fillStyle = '#123'; g.fillRect(100, 100, 200, 80);
  g.fillStyle = '#fff'; g.font = '40px monospace'; g.textBaseline = 'alphabetic';
  g.fillText('inside', 110, 150);
  g.fillText('this line is far too wide for its card', 110, 150);
  g.fillText('offscreen', FK.W - 30, 500);
  g.fillStyle = '#123'; g.fillRect(500, 100, 200, 80);
  g.fillStyle = '#fff';
  g.fillText('narrowed to fit', 510, 150, 180);
}});
"""

CLEAN = """
FK.shot({id: 'a', assets: [], draw(g) {
  g.fillStyle = '#fff'; g.fillRect(0, 0, FK.W, FK.H);
  g.fillStyle = '#123'; g.fillRect(100, 100, 400, 100);
  g.fillStyle = '#fff'; g.font = '40px monospace';
  g.fillText('short line', 120, 160);
}});
"""


def project(root, name, source):
    d = root / name
    (d / "shots").mkdir(parents=True)
    (d / "timeline.json").write_text(json.dumps({
        "fps": 30, "w": 1280, "h": 720, "duration": 2,
        "shots": [{"id": "a", "start": 0, "end": 2, "draw": "shots/a.js"}],
    }))
    (d / "shots" / "a.js").write_text(source)
    return d


def audit(d):
    return subprocess.run(["node", str(RENDER), "--project", str(d), "--audit", "--times", "0.5"],
                          capture_output=True, text=True, timeout=120)


@unittest.skipIf(SKIP, SKIP or "")
class TextFitAudit(unittest.TestCase):
    def test_flags_wide_and_offscreen_text_but_not_text_that_fits(self):
        with tempfile.TemporaryDirectory() as td:
            r = audit(project(pathlib.Path(td), "bad", GOOD_AND_BAD))
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn('"this line is far too wide for its card" wider than its box', r.stdout)
            self.assertIn('"offscreen" off frame', r.stdout)
            self.assertNotIn('"inside"', r.stdout)
            self.assertNotIn('"narrowed to fit"', r.stdout)

    def test_clean_card_passes(self):
        with tempfile.TemporaryDirectory() as td:
            r = audit(project(pathlib.Path(td), "clean", CLEAN))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(r.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
