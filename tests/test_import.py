"""python -m filmkit import, new --size/--fps, repoint, Gen default cost.log (no network, no API)."""
import json, pathlib, subprocess, sys, tempfile, unittest
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
run = lambda *a: subprocess.run([sys.executable, "-m", "filmkit", *map(str, a)], cwd=ROOT,
                                capture_output=True, text=True)

def fake_src(d, bad=None):
    for f in ("img/a.png", "img/b.png", "cyc/c_0.png", "cyc/c_1.png"):
        (d / f).parent.mkdir(parents=True, exist_ok=True); Image.new("RGBA", (40, 20), "red").save(d / f)
    man = {"images": {"a": {"file": "img/a.png", "w": 40, "h": 20, "ax": 10, "ay": 20, "note": "n", "wheels": [1],
                            "blur": {"8": "img/a_b8.jpg", "24": "img/a_b24.jpg"}},
                      "b": {"file": "img/b.png", "w": 40, "h": 20, "fx": 0.5, "fy": 1}},
           "cycles": {"c": {"fps": 9, "w": 40, "h": 20, "ax": 20, "ay": 10, "stride": 3,
                            "frames": ["cyc/c_0.png", "cyc/c_1.png"]}},
           "groups": {"g": {"members": ["a", "b"], "note": "pair"}}}
    if bad: man["images"]["bad"] = {"file": bad, "w": 1, "h": 1, "ax": 0, "ay": 0}
    (d / "manifest.json").write_text(json.dumps(man))
    return d / "manifest.json"

class Import(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = pathlib.Path(self.t.name)
        (self.d / "src").mkdir(); self.film = self.d / "film"; self.src = fake_src(self.d / "src")
        self.mp = self.film / "manifest.json"
    def tearDown(self): self.t.cleanup()

    def test_convert_group_and_idempotent(self):
        r = run("import", self.src, self.film, "g", "c"); self.assertEqual(r.returncode, 0, r.stderr)
        m = json.loads(self.mp.read_text())
        a = m["images"]["a"]
        self.assertEqual((a["fx"], a["fy"], a["w"], a["h"], a["note"], a["wheels"]), (0.25, 1.0, 40, 20, "n", [1]))
        self.assertNotIn("ax", a); self.assertEqual(a["blur"], [8, 24]); self.assertEqual(a["file"], "art/img/a.png")
        self.assertIn("b", m["images"]); self.assertEqual(m["groups"]["g"]["members"], ["a", "b"])
        self.assertEqual(m["cycles"]["c"]["frames"], ["art/cyc/c_0.png", "art/cyc/c_1.png"])
        self.assertEqual((m["cycles"]["c"]["fx"], m["cycles"]["c"]["stride"]), (0.5, 3))
        self.assertTrue((self.film / "art/cyc/c_1.png").is_file())
        before = (self.mp.read_bytes(), self.mp.stat().st_mtime_ns)
        r = run("import", self.src, self.film, "g", "c"); self.assertEqual(r.returncode, 0)
        self.assertEqual((self.mp.read_bytes(), self.mp.stat().st_mtime_ns), before)
        self.assertIn("0 files copied", r.stdout)

    def test_all_and_missing(self):
        fake_src(self.d / "src", bad="img/gone.png")
        r = run("import", self.src, self.film, "--all")
        self.assertNotEqual(r.returncode, 0); self.assertIn("gone.png", r.stderr)
        self.assertIn("a", json.loads(self.mp.read_text())["images"])

    def test_clip_with_rename(self):
        (self.d / "src/takes").mkdir(); (self.d / "src/takes/t.mp4").write_bytes(b"not really a video")
        m = json.loads(self.src.read_text()); m["clips"] = {"clip_t": {"file": "takes/t.mp4", "fps": 24, "from": 0}}
        self.src.write_text(json.dumps(m))
        self.film.mkdir(); self.mp.write_text(json.dumps({"clips": {"t": {"file": "art/clips/old.mp4", "fps": 24}}}))
        r = run("import", self.src, self.film, "clip_t=t"); self.assertEqual(r.returncode, 0, r.stderr)
        c = json.loads(self.mp.read_text())["clips"]
        self.assertEqual(c, {"t": {"file": "art/takes/t.mp4", "fps": 24, "from": 0}})
        self.assertEqual((self.film / "art/takes/t.mp4").read_bytes(), b"not really a video")

    def test_all_imports_clips(self):
        (self.d / "src/takes").mkdir(); (self.d / "src/takes/t.mp4").write_bytes(b"clip")
        m = json.loads(self.src.read_text()); m["clips"] = {"clip_t": {"file": "takes/t.mp4", "fps": 24}}
        self.src.write_text(json.dumps(m))
        r = run("import", self.src, self.film, "--all"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("clip_t", json.loads(self.mp.read_text())["clips"])
        self.assertEqual((self.film / "art/takes/t.mp4").read_bytes(), b"clip")

    def test_group_imported_only_when_members_present_and_renamed(self):
        film = self.d / "film_a"
        self.assertEqual(run("import", self.src, film, "a").returncode, 0)
        m = json.loads((film / "manifest.json").read_text())
        self.assertEqual(sorted(m["images"]), ["a"]); self.assertNotIn("g", m.get("groups", {}))
        film = self.d / "film_g"
        r = run("import", self.src, film, "g=g2"); self.assertEqual(r.returncode, 0, r.stderr)
        m = json.loads((film / "manifest.json").read_text())
        self.assertEqual(m["groups"], {"g2": {"members": ["a", "b"], "note": "pair"}})
        self.assertNotIn("g", m["groups"])

    def test_path_escape_refused(self):
        for bad in ("../outside.png", "/etc/hostname"):
            fake_src(self.d / "src", bad=bad)
            r = run("import", self.src, self.film, "bad")
            self.assertNotEqual(r.returncode, 0); self.assertIn("escapes", r.stderr)
        self.assertFalse((self.d / "outside.png").exists() or (self.film / "outside.png").exists())

    def test_keep_refuses_changed_group_without_writing(self):
        self.assertEqual(run("import", self.src, self.film, "g").returncode, 0)
        m = json.loads(self.src.read_text())
        m["images"]["c"] = {"file": "img/c.png", "w": 1, "h": 1, "ax": 0, "ay": 0}
        m["groups"]["g"]["members"].append("c")
        (self.d / "src/img/c.png").write_bytes(b"c")
        self.src.write_text(json.dumps(m))
        r = run("import", self.src, self.film, "g", "--keep")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.film / "art/img/c.png").exists())
        man = json.loads(self.mp.read_text())
        self.assertEqual(man["groups"]["g"], {"members": ["a", "b"], "note": "pair"})
        self.assertNotIn("c", man["images"])

    def test_filmkit_manifest_source(self):
        s = self.d / "src" / "manifest.json"
        m = json.loads(s.read_text())
        m.pop("groups")
        s.write_text(json.dumps(m))
        self.assertEqual(run("import", s, self.film, "b").returncode, 0)
        b = json.loads(self.mp.read_text())["images"]["b"]; self.assertEqual((b["fx"], b["fy"]), (0.5, 1))


class NewRepointGen(unittest.TestCase):
    def test_size_fps_and_repoint_noop(self):
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t) / "f"
            self.assertEqual(run("new", f, "--size", "640x360", "--fps", "24").returncode, 0)
            tl = json.loads((f / "timeline.json").read_text())
            self.assertEqual((tl["w"], tl["h"], tl["fps"]), (640, 360, 24))
            before = {s: (f / s).read_text() for s in ("render.sh", "review/strip.sh", "audio/make.sh")}
            r = run("repoint", f, "--kit", "/k/new"); self.assertEqual(r.returncode, 0)
            for s, x in before.items(): self.assertEqual((f / s).read_text(), x); self.assertNotIn("/k/new", x)

    def test_gen_log_default(self):
        from filmkit.gen.gen import Gen
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            self.assertEqual(Gen(provider=object(), out=t / "film" / "art").log, t / "film" / "cost.log")
            self.assertEqual(Gen(provider=object(), out=t / "o").log, t / "o" / "cost.log")
            self.assertEqual(Gen(provider=object(), out=t / "o", log=t / "x.log").log, t / "x.log")

if __name__ == "__main__":
    unittest.main()
