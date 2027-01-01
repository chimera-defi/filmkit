import argparse, copy, io, json, pathlib, tempfile, unittest
from contextlib import redirect_stdout
from filmkit import estimate, lint, make, tier
from tests.test_make import KITE, film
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
        p = kite(); w = int(p["size"].split("x")[0])
        p["shots"][0]["camera"] = None; p["shots"][0]["tier"] = "still"; tier.assign(p)       # a missing camera gets the floor
        s = p["shots"][0]; self.assertGreaterEqual(tier.speed(s["camera"], w, s["seconds"]), .04 - 1e-9); self.assertTrue(s["fx"])
        q = make.parse_brief(KITE); q["shots"][0]["camera"] = {"move": "pan-right"}; q["shots"][0]["tier"] = "still"; tier.assign(q)
        self.assertGreaterEqual(tier.speed(q["shots"][0]["camera"], w, q["shots"][0]["seconds"]), .04 - 1e-9)   # a missing amount too
        q = make.parse_brief(KITE); q["shots"][0]["camera"] = {"move": "pan-right", "amount": 0.1}; q["shots"][0]["tier"] = "still"; tier.assign(q)
        self.assertEqual(q["shots"][0]["camera"], {"move": "pan-right", "amount": 0.1})        # an explicit amount is never raised

    def test_i_nulls_and_unknown(self):
        p = make.parse_brief(KITE); p["shots"][0]["beat"] = None; p["shots"][0]["camera"] = {"move": "push", "amount": None}
        p["shots"][1]["props"] = [{"name": "a", "prompt": "x", "motion": None, "y": None}]; tier.assign(p); tier.cost_table(p)
        with self.assertRaises(SystemExit) as r: tier.escalate(p, "nope")
        self.assertIn("unknown shot id nope", str(r.exception))

    def test_j_listing_writes_nothing_and_bad_plan_not_persisted(self):
        from filmkit import __main__ as cli
        with tempfile.TemporaryDirectory() as tmp, mock.patch("builtins.print"):
            f = film(tmp, KITE); a = (f / "plan.json").read_bytes(); cli.main(["tier", str(f)]); self.assertEqual(a, (f / "plan.json").read_bytes())
            cli.main(["tier", str(f), "--escalate", "s1"]); self.assertNotEqual(a, (f / "plan.json").read_bytes())
            raw = json.loads(a); raw["shots"][0]["in"] = "bogus"; (f / "plan.json").write_text(json.dumps(raw)); b = (f / "plan.json").read_bytes()
            ok, _ = make.s_plan(f, make.load_plan(f), argparse.Namespace(shots=None)); self.assertFalse(ok); self.assertEqual(b, (f / "plan.json").read_bytes())

    def test_c_explicit_wins(self):
        p = make.parse_brief(KITE); s = p["shots"][0]; s["camera"] = {"move": "pull", "amount": 2}; s["fx"] = []; s["tier"] = "still"
        tier.assign(p); self.assertEqual((s["camera"], s["fx"], "k" in s), ({"move": "pull", "amount": 2}, [], False))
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

    def test_g_pinned_image_model_is_estimated(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = film(tmp, KITE); p = make.load_plan(f); p["keys"] = {"models": {"s1_plate": "flux-2-max"}}
            tier.assign(p); t = estimate.table(f, p)
            self.assertAlmostEqual(tier.cost_table(p)["total"], t["image_usd"] + t["clip_usd"], delta=1e-9)

    def test_h_plan_stage(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch("builtins.print") as pr:
            f = film(tmp, KITE); p = make.load_plan(f); ok, msg = make.s_plan(f, p, argparse.Namespace(shots=None))
            self.assertTrue(ok, msg); rows = (f / "tier_curve.tsv").read_text().splitlines()
            self.assertEqual([r.split("\t")[1] for r in rows], GOLDEN)
            self.assertTrue(any("[plan] tiers: 3 hero, 2 simple, 2 still, est $" in str(c) for c in pr.call_args_list))
            ok, _ = make.s_plan(f, make.load_plan(f), argparse.Namespace(shots=None)); self.assertEqual(len((f / "tier_curve.tsv").read_text().splitlines()), 7)

    def test_l_log_curve_rejects_injected_rows(self):
        from filmkit import __main__ as cli
        with tempfile.TemporaryDirectory() as tmp, mock.patch("builtins.print"):
            f = film(tmp, KITE); (f / "tier_curve.tsv").unlink(missing_ok=True)
            raw = json.loads((f / "plan.json").read_text()); raw["shots"][0]["id"] = "s1\nforged\trow"
            (f / "plan.json").write_text(json.dumps(raw))
            self.assertEqual(cli.main(["make", str(f), "--only", "report"]), 1)
            self.assertFalse((f / "tier_curve.tsv").exists())

    def test_l_persist_replaces_symlink_without_reading_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp); victim = d / "victim.txt"; victim.write_text("KEEP")
            (d / "plan.json").symlink_to(victim)
            p = {"shots": [{"id": "s1", "tier": "still", "camera": {"move": "push"}}]}
            tier.persist(d, p)
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse((d / "plan.json").is_symlink())
            self.assertEqual(json.loads((d / "plan.json").read_text())["shots"][0]["tier"], "still")

    def test_k_lint_error_still_writes_tiers(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = pathlib.Path(tmp) / "f"; f.mkdir()
            raw = make.parse_brief(KITE)
            raw["shots"][0]["subject"] = {"prompt": "a boy by the river", "h": 0.4, "y": 0.9, "x": 0.5, "motion": "breathe"}
            (f / "plan.json").write_text(json.dumps(raw))
            buf = io.StringIO()
            with redirect_stdout(buf):
                ok, msg = make.s_plan(f, make.load_plan(f), argparse.Namespace(shots=None))
            self.assertFalse(ok); self.assertIn("names a setting", msg)
            self.assertNotIn("tiers not written", buf.getvalue())
            saved = json.loads((f / "plan.json").read_text())
            self.assertTrue(all("tier" in s for s in saved["shots"]))
            self.assertTrue(all((s.get("k") == 2) if s["tier"] == "hero" else ("k" not in s) for s in saved["shots"]))
            self.assertEqual([s["tier"] for s in saved["shots"]], GOLDEN)

            raw2 = make.parse_brief("seconds: 8\n- Wide: a red train runs into a dark tunnel\n- Wide: a hill\n")
            raw2["shots"][0]["fg"] = {"prompt": "leafy foreground branches framing the left edge", "side": "left"}
            (f / "plan.json").write_text(json.dumps(raw2))
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                ok2, msg2 = make.s_plan(f, make.load_plan(f), argparse.Namespace(shots=None))
            self.assertFalse(ok2); self.assertIn("fg prompt does not name it", msg2)
            self.assertNotIn("tiers not written", buf2.getvalue())
            self.assertEqual([s["tier"] for s in json.loads((f / "plan.json").read_text())["shots"]], ["still", "still"])

if __name__ == "__main__": unittest.main()


class SnapEmptyClip(unittest.TestCase):
    def test_empty_clip_dict_stays_no_clip(self):
        from filmkit import make
        p = {"shots": [{"id": "s1", "seconds": 4, "clip": {}}]}
        self.assertFalse(make.snap_clips(p))
        self.assertEqual(p["shots"][0]["clip"], {})


def test_lint_review_probes():
    """Destruction must name the object, a return clears it, and permanence checks the same character's next shot."""
    from filmkit import lint
    mk = lambda bs: {"shots": [{"id": f"s{i}", "beat": b, "subject": {"char": c}} for i, (c, b) in enumerate(bs)]}
    assert lint.payoff(mk([("girl", "girl holds a lantern by the door."), ("girl", "a twig breaks."), ("girl", "girl holds the lantern.")])) == []
    assert lint.payoff(mk([("girl", "girl holds a lantern."), ("girl", "the lantern flies away."), ("girl", "the lantern returns."),
                           ("girl", "girl holds the lantern.")])) == []
    assert lint.payoff(mk([("girl", "girl holds a lantern."), ("girl", "the lantern flies away."), ("girl", "girl holds the lantern.")]))
    assert lint.permanence(mk([("girl", "girl holds a lantern."), ("fox", "fox runs."), ("girl", "girl walks home.")]))
    held = {"shots": [{"id": "s1", "beat": "girl holds a lantern.", "subject": {"char": "girl"}},
                      {"id": "s2", "beat": "girl walks home.", "subject": {"char": "girl", "prompt": "a girl holding a lantern"}}]}
    assert lint.payoff(held) == []
