"""Stale-art keys (filmkit/stale.py), offline: fake Gen counts calls; no paid call is possible."""
import io, json, os, pathlib, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from filmkit import make, stale
from filmkit.gen import gen as genmod
from test_make import FakeGen, film

def keys(d, **kw):
    o = type("O", (), kw)(); buf = io.StringIO()
    with redirect_stdout(buf): r = make.s_keys(d, make.load_plan(d), o)
    return r

class Stale(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup); FakeGen.calls.clear()
        p = mock.patch.object(make, "Gen", FakeGen); p.start(); self.addCleanup(p.stop); self.d = film(self.t.name)

    def test_legacy_adopted_then_idempotent(self):
        keys(self.d); n = len(FakeGen.calls)
        for k in (self.d / "art").glob("*.key"): k.unlink()             # legacy art: pngs without sidecars
        keys(self.d); self.assertEqual(len(FakeGen.calls), n)
        self.assertTrue((self.d / "art/s1_plate.png.key").exists())
        keys(self.d); self.assertEqual(len(FakeGen.calls), n)

    def test_edit_fails_then_redo_archives(self):
        keys(self.d); n = len(FakeGen.calls); old = (self.d / "art/s1_plate.png").read_bytes()
        pj = json.loads((self.d / "plan.json").read_text()); pj["shots"][0]["plate"] += " at night"
        (self.d / "plan.json").write_text(json.dumps(pj))
        ok, msg = keys(self.d); self.assertFalse(ok); self.assertIn("s1_plate", msg)
        self.assertEqual(len(FakeGen.calls), n); self.assertEqual((self.d / "art/s1_plate.png").read_bytes(), old)
        self.assertTrue(keys(self.d, redo=True)[0]); self.assertEqual(len(FakeGen.calls), n + 1)
        self.assertTrue((self.d / "art/rejected/s1_plate_1.png").exists())
        self.assertEqual(len((self.d / "art/rejected/rejected.log").read_text().splitlines()), 1)
        self.assertIn("s1_plate", (self.d / "art/rejected/rejected.log").read_text())

    def test_new_char_marks_subjects_stale(self):
        keys(self.d); n = len(FakeGen.calls); c = self.d / "art/char.png"; c.write_bytes(c.read_bytes() + b"x")
        ok, msg = keys(self.d); self.assertFalse(ok); self.assertIn("s1_subj", msg); self.assertEqual(len(FakeGen.calls), n)

    def test_state_normalizes_model_like_input_key(self):
        a = pathlib.Path(self.t.name) / "n.png"; a.write_bytes(b"x")
        dm = stale._default_model(); old = stale.input_key("p", [], "1:1"); new = stale.input_key("p", [], "1:1", dm)
        stale.stamp(a, old)
        self.assertEqual(stale.state(a, new, legacy=old, model=f"  {dm}  "), "fresh")

    def test_state_legacy_uses_provider_default_image_model(self):
        a = pathlib.Path(self.t.name) / "n.png"; a.write_bytes(b"x")
        legacy = stale.input_key("p", [], "1:1")
        stale.stamp(a, legacy)
        with mock.patch.dict(os.environ, {"GEN_PROVIDER": "gemini"}):
            gem = stale.input_key("p", [], "1:1", "gemini-3.1-flash-image")
            gpt = stale.input_key("p", [], "1:1", "gpt-image-2")
            self.assertEqual(stale.state(a, gem, legacy=legacy, model="gemini-3.1-flash-image"), "fresh")
            self.assertEqual(stale.state(a, gpt, legacy=legacy, model="gpt-image-2"), "stale")

    def test_sidecar_reads_refuse_symlinks_and_bad_bytes(self):
        a = pathlib.Path(self.t.name) / "n.png"; a.write_bytes(b"x")
        k = stale.input_key("p", [], "1:1")
        outside = pathlib.Path(self.t.name) / "outside.key"; outside.write_text(k + "\nother-model")
        stale.side(a).symlink_to(outside)
        self.assertEqual(stale.state(a, k), "stale")
        self.assertIsNone(stale.model_of(a))
        stale.side(a).unlink(); stale.side(a).write_bytes(b"\xff\xfe")
        self.assertEqual(stale.state(a, k), "stale")

    def test_archive_numbering(self):
        a = pathlib.Path(self.t.name) / "a.png"
        for i in (1, 2):
            a.write_bytes(b"x"); stale.stamp(a, "k"); stale.archive(a, "r")
            self.assertTrue((a.parent / "rejected" / f"a_{i}.png").exists()); self.assertTrue((a.parent / "rejected" / f"a_{i}.png.key").exists())

    def test_redaction(self):
        class R: status_code = 400; text = "bad key sk-secret-123"
        with mock.patch.dict(os.environ, {"GEN_API_KEY": "sk-secret-123"}), mock.patch.object(genmod.requests, "post", return_value=R()):
            with self.assertRaises(genmod.Refused) as e: genmod.ApiMart()._post("/x", {})
        self.assertNotIn("sk-secret-123", str(e.exception)); self.assertIn("[REDACTED]", str(e.exception))

if __name__ == "__main__": unittest.main()
