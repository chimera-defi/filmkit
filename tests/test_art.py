"""import --shots / --keep, scaffold --size/--fps, Gen spend cap (all offline)."""
import json, pathlib, subprocess, sys, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import importart
from filmkit.gen.gen import Gen, Provider

class Fake(Provider):
    sync = True  # poll() returns the fixture result immediately
    calls = 0
    def submit_image(self, model, prompt, refs, size): Fake.calls += 1; return "t1"
    def poll(self, tid): return "failed", None, 0.5

class ArtScaffoldCap(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.d = pathlib.Path(self.tmp.name)
    def tearDown(self):
        self.tmp.cleanup()

    def test_import_by_shot_files_and_keep(self):
        old = self.d / "old"; (old / "img").mkdir(parents=True)
        for f in ("img/a.png", "img/c0.png", "img/c1.png", "img/unused.png"):
            (old / f).write_bytes(f.encode())
        (old / "manifest.json").write_text(json.dumps({"images": {
            "a": {"file": "img/a.png", "w": 200, "h": 100, "ax": 50, "ay": 100},
            "unused": {"file": "img/unused.png", "w": 1, "h": 1, "ax": 0, "ay": 0}},
            "cycles": {"c": {"frames": ["img/c0.png", "img/c1.png"], "fps": 9, "w": 10, "h": 20, "ax": 5, "ay": 20,
                             "wheels": [[1, 2, 3]], "faces": "right"}}}))
        shots = self.d / "shots"; shots.mkdir()
        (shots / "s.js").write_text("FK.shot({ id: 's', assets: ['a', \"c\"], draw() {} })")
        (self.d / "legacy.js").write_text("assets: ['hero close', \"sh.2\"]")
        film = self.d / "film"; film.mkdir(); (film / "manifest.json").write_text('{"helpers": ["look"]}')
        self.assertEqual(importart.shot_ids(shots / "s.js"), ["a", "c"])
        self.assertEqual(importart.shot_ids(self.d / "legacy.js"), ["hero close", "sh.2"])
        self.assertEqual(importart.import_art(old / "manifest.json", film, importart.shot_ids(shots)), 0)
        man = json.loads((film / "manifest.json").read_text()); a, c = man["images"]["a"], man["cycles"]["c"]
        self.assertEqual((a["fx"], a["fy"], a["file"]), (0.25, 1.0, "art/img/a.png"))
        self.assertNotIn("unused", man["images"]); self.assertEqual(man["helpers"], ["look"])
        self.assertEqual((c["fx"], c["fy"], c["wheels"], c["faces"]), (0.5, 1.0, [[1, 2, 3]], "right"))
        self.assertTrue((film / "art/img/c1.png").is_file()); self.assertFalse((film / "art/img/unused.png").exists())
        self.assertEqual(importart.import_art(old / "manifest.json", film, ["a", "c"], keep=True), 0)   # same content
        (old / "img/a.png").write_bytes(b"changed")
        self.assertEqual(importart.import_art(old / "manifest.json", film, ["a", "unused"], keep=True), 1)
        self.assertEqual((film / "art/img/a.png").read_bytes(), b"img/a.png")           # kept, and nothing half-written
        self.assertFalse((film / "art/img/unused.png").exists())

    def test_scaffold_size_and_fps(self):
        d = self.d / "f"
        subprocess.run([sys.executable, "-m", "filmkit", "new", str(d), "--seconds", "3", "--size", "1920x1080",
                        "--fps", "24"], cwd=ROOT, check=True, capture_output=True)
        tl = json.loads((d / "timeline.json").read_text())
        self.assertEqual((tl["w"], tl["h"], tl["fps"], tl["duration"]), (1920, 1080, 24, 3.0))

    def test_cap_refuses_before_submit(self):
        log = self.d / "cost.log"; log.write_text("old\tm\t2.45\tdone\n"); Fake.calls = 0
        g = Gen(provider=Fake(), out=self.d / "o", log=log, cap=2.5)
        with self.assertRaisesRegex(RuntimeError, "spend cap"):
            g.image("k", "p", model="m", est=0.1)
        self.assertEqual(Fake.calls, 0)
        with self.assertRaisesRegex(RuntimeError, "failed"):      # under the cap it is submitted (and here fails)
            g.image("k", "p", model="m", est=0.01)
        self.assertEqual(Fake.calls, 1); self.assertIn("k\tm\t0.5", log.read_text())

if __name__ == "__main__":
    unittest.main()
