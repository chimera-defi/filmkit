import argparse, copy, json, pathlib, tempfile, unittest
from filmkit import estimate, lint, make, tier
from tests.test_make import KITE, FakeGen, film
from unittest import mock

def kite():
    p = make.parse_brief(KITE); tier.assign(p); return p

GOLDEN = ["still", "simple", "hero", "simple", "hero", "hero", "still"]

class Tier(unittest.TestCase):
    def test_a_golden(self):
        self.assertEqual([s["tier"] for s in kite()["shots"]], GOLDEN)

    def test_a_hook_and_payoff_cue(self):
        p = make.parse_brief(KITE)
        p["shots"][0]["beat"] += " (act: the kite bursts open)"; p["shots"][3]["beat"] += " (act: he enters)"
        tier.assign(p); self.assertEqual([s["tier"] for s in p["shots"]][:4], ["hero", "simple", "hero", "simple"])  # mid-film cue is not a payoff

    def test_b_still_floor(self):
        p = kite(); w = int(p["size"].split("x")[0]); n = 0
        for s in p["shots"]:
            if s["tier"] != "still": continue
            n += 1; self.assertGreaterEqual(tier.speed(s["camera"], w, s["seconds"]), .04 - 1e-9); self.assertTrue(s["fx"])
        p = make.parse_brief(KITE); p["shots"][0]["camera"] = {"move": "pan-right", "amount": 0.1}; tier.assign(p)
        self.assertGreaterEqual(tier.speed(p["shots"][0]["camera"], w, p["shots"][0]["seconds"]), .04 - 1e-9)

    def test_c_explicit_wins(self):
        p = make.parse_brief(KITE); s = p["shots"][0]; s["camera"] = {"move": "pull", "amount": 2}; s["fx"] = []; s["tier"] = "still"
        tier.assign(p); self.assertEqual((s["camera"], s["fx"], s["k"]), ({"move": "pull", "amount": 2}, [], 1))
        p = make.parse_brief(KITE); p["shots"][0]["tier"] = "hero"; tier.assign(p); self.assertEqual((p["shots"][0]["tier"], p["shots"][0]["k"]), ("hero", 2))

    def test_d_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = film(tmp, KITE); p = make.load_plan(f); tier.assign(p); tier.persist(f, p)
            a = (f / "plan.json").read_bytes(); p2 = make.load_plan(f); self.assertFalse(tier.assign(p2)); tier.persist(f, p2)
            self.assertEqual(a, (f / "plan.json").read_bytes()); self.assertEqual(p, p2)
            self.assertIn("_doc", json.loads(a))

    def test_e_escalate(self):
        p = make.parse_brief(KITE); tier.assign(p); p["shots"][2]["tier"] = "still"; p["shots"][2]["clip"] = None   # a still s3
        self.assertEqual(tier.escalate(p, "s3"), "simple"); self.assertIn("still -> simple", p["shots"][2]["tier_why"])
        self.assertEqual(tier.escalate(p, "s3"), "hero"); before = copy.deepcopy(p)
        self.assertEqual(tier.escalate(p, "s3"), "hero"); self.assertEqual(p, before); self.assertEqual(p["shots"][2]["k"], 2)

    def test_f_clip_on_still(self):
        p = kite(); s = p["shots"][0]; s["clip"] = {"prompt": "x", "seconds": 4}; s["tier"] = "still"
        e, w = lint.lint(p); self.assertEqual(e, []); self.assertEqual([x for x in w if "still-tier" in x], ["s1: paid clip on a still-tier shot; set tier hero or drop it"])
        self.assertEqual(len(w), 1)

    def test_g_cost_matches_estimate(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = film(tmp, KITE); p = make.load_plan(f); tier.assign(p); t = estimate.table(f, p)
            self.assertAlmostEqual(tier.cost_table(p)["total"], t["image_usd"] + t["clip_usd"], delta=1e-9)

    def test_h_plan_stage(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch("builtins.print") as pr:
            f = film(tmp, KITE); p = make.load_plan(f); ok, msg = make.s_plan(f, p, argparse.Namespace(shots=None))
            self.assertTrue(ok, msg); rows = (f / "tier_curve.tsv").read_text().splitlines()
            self.assertEqual([r.split("\t")[1] for r in rows], GOLDEN)
            self.assertTrue(any("[plan] tiers: 3 hero, 2 simple, 2 still, est $" in str(c) for c in pr.call_args_list))
            ok, _ = make.s_plan(f, make.load_plan(f), argparse.Namespace(shots=None)); self.assertEqual(len((f / "tier_curve.tsv").read_text().splitlines()), 7)

if __name__ == "__main__": unittest.main()
