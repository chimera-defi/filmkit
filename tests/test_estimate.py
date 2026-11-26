"""filmkit.estimate: the pre-spend table, the cap refusal before any paid call, --shot pilots. Offline, no key."""
import io, json, os, pathlib, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tests"))
from filmkit import env, estimate, make
from test_make import film, FakeGen

class Estimate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        e = mock.patch.dict(os.environ, {"HOME": self.tmp.name}); e.start(); self.addCleanup(e.stop); os.environ.pop("GEN_API_KEY", None)

    def plan(self, brief=None, **kw):
        d = film(self.tmp.name, brief) if brief else film(self.tmp.name); return d, make.load_plan(d)

    def test_brief3_table_needs_no_key_and_is_under_default_caps(self):
        b3 = (ROOT / "docs/coldstart/brief3.md").read_text()
        with mock.patch.object(make, "Gen", side_effect=AssertionError("Gen built")), mock.patch("filmkit.gen.gen.ApiMart", side_effect=AssertionError("ApiMart built")):
            d, p = self.plan(b3); t = estimate.table(d, p)
        self.assertGreater(t["images"], 10); self.assertFalse(t["over"], t)
        self.assertAlmostEqual(t["image_usd"], t["images"] * 0.0085); self.assertTrue(estimate.render(t).startswith("pending:"))

    def test_s_keys_refuses_before_any_call(self):
        d, p = self.plan(); p["caps"]["total"] = 0.01; FakeGen.calls.clear()
        with mock.patch.object(make, "Gen", FakeGen), redirect_stdout(io.StringIO()):
            ok, msg = make.s_keys(d, p, mock.Mock(redo=False, shots=None))
        self.assertFalse(ok); self.assertIn("expected", msg); self.assertEqual(FakeGen.calls, [])

    def test_shot_filter_and_existing_pngs(self):
        d, p = self.plan(); tags = lambda sh: [j[0] for j in estimate.pending(d, p, sh)["images"]]
        self.assertTrue(all(t.startswith("s1_") or t == "char" for t in tags({"s1"}))); self.assertIn("s2_plate", tags(None))
        (d / "art").mkdir(exist_ok=True); (d / "art/s1_plate.png").write_bytes(b"x")
        self.assertNotIn("s1_plate", tags({"s1"}))

    def test_dry_prints_estimate_and_makes_no_calls(self):
        d, _ = self.plan(); buf = io.StringIO()
        with mock.patch.object(env, "doctor", return_value=[(n, True, "") for n in ("PIL", "requests", "numpy", "node", "playwright", "ffmpeg", "ffprobe")]), \
             mock.patch.object(make, "Gen", side_effect=AssertionError("Gen built")), redirect_stdout(buf):
            self.assertEqual(make.main([str(d), "--dry", "--until", "clips", "--shot", "s1,s2"]), 0)
        self.assertTrue(any(l.startswith("pending:") for l in buf.getvalue().splitlines()), buf.getvalue())

    def test_render_shows_model_for_mixed_clip_lengths(self):
        base = {"images": 0, "image_price": 0.0085, "image_usd": 0.0, "keyed_retry_usd": 0.0,
                "k": 1, "pick_usd": 0.0, "pick_retry_usd": 0.0,
                "clips": 2, "clip_usd": 0.2888, "spent": 0.0, "spent_video": 0.0, "expected": 0.2888,
                "caps": {"total": 1.0, "video": 0.42}}
        mixed = {**base, "clip_plans": [("s1", "MiniMax-Hailuo-2.3-Fast", 6, 0.1488), ("s2", "veo3.1-fast", 8, 0.14)]}
        txt = estimate.render(mixed)
        self.assertIn("s1 6s MiniMax-Hailuo-2.3-Fast", txt)
        self.assertIn("s2 8s veo3.1-fast", txt)
        same_model = {**base, "clip_plans": [("s1", "modelA", 5, 0.10), ("s2", "modelA", 8, 0.16)]}
        txt2 = estimate.render(same_model)
        self.assertIn("s1 5s modelA", txt2)
        self.assertIn("s2 8s modelA", txt2)

if __name__ == "__main__": unittest.main()
