"""filmkit.estimate: the pre-spend table, the cap refusal before any paid call, --shot pilots. Offline, no key."""
import io, json, os, pathlib, sys, tempfile, types, unittest
from contextlib import redirect_stdout
from unittest import mock
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tests"))
from filmkit import env, estimate, make, stale
from filmkit.gen import route
from test_make import film, FakeGen

class Estimate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        e = mock.patch.dict(os.environ, {"HOME": self.tmp.name}); e.start(); self.addCleanup(e.stop); os.environ.pop("GEN_API_KEY", None)

    def plan(self, brief=None, **kw):
        d = film(self.tmp.name, brief) if brief else film(self.tmp.name); return d, make.load_plan(d)

    def test_brief3_table_needs_no_key_and_is_under_default_caps(self):
        b3 = (ROOT / "tests/fixtures/coldstart_brief3.md").read_text()
        with mock.patch.object(make, "Gen", side_effect=AssertionError("Gen built")), mock.patch("filmkit.gen.gen.ApiMart", side_effect=AssertionError("ApiMart built")):
            d, p = self.plan(b3); t = estimate.table(d, p)
        self.assertGreater(t["images"], 10)
        if p["caps"]["video"] < 0.45:
            # Before default caps.video is raised to $1.80, 3 x $0.1488 Hailuo clips exceed old $0.42 cap.
            self.assertTrue(t["over"], t)
            p["caps"]["total"], p["caps"]["video"] = 2.0, 1.80
            t = estimate.table(d, p)
        self.assertFalse(t["over"], t)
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
                "clips": 2, "clip_usd": 0.7488, "spent": 0.0, "spent_video": 0.0, "expected": 0.7488,
                "caps": {"total": 2.0, "video": 1.8}}
        mixed = {**base, "clip_plans": [("s1", "MiniMax-Hailuo-2.3-Fast", 6, 0.1488), ("s2", "veo3.1-fast", 8, 0.6)]}
        txt = estimate.render(mixed)
        self.assertIn("s1 6s MiniMax-Hailuo-2.3-Fast", txt)
        self.assertIn("s2 8s veo3.1-fast", txt)
        same_model = {**base, "clip_plans": [("s1", "modelA", 5, 0.10), ("s2", "modelA", 8, 0.16)]}
        txt2 = estimate.render(same_model)
        self.assertIn("s1 5s modelA", txt2)
        self.assertIn("s2 8s modelA", txt2)

    def test_per_model_image_pricing_and_char_gait_stale_model(self):
        b = ("title: Walk\nseconds: 8\ncharacter: a small girl\n"
             "- Wide: a valley\n- The girl walks along the bridge\n")
        d, p = self.plan(b)
        p["keys"] = {"model": "gpt-image-2.6-flare"}
        t = estimate.table(d, p, k=2)
        self.assertAlmostEqual(t["image_price"], 0.0265)
        self.assertAlmostEqual(t["image_usd"], t["images"] * 0.0265)
        judged = [j for j in estimate.pending(d, p)["images"] if not estimate.is_char_tag(j[0]) and not j[0].startswith("gait_")]
        self.assertAlmostEqual(t["pick_usd"], len(judged) * 0.0265)
        self.assertAlmostEqual(t["pick_retry_usd"], 2 * len(judged) * 0.0265)

        # Per-shot override on s2 prices s2 jobs at wan2.7-image-pro ($0.0544) while others stay at gpt-image-2 ($0.0085)
        p["keys"] = {"models": {"s2": "wan2.7-image-pro"}}
        pend_imgs = estimate.pending(d, p)["images"]
        t2 = estimate.table(d, p, k=2)
        exp_img = sum(0.0544 if j[0].startswith("s2_") else 0.0085 for j in pend_imgs)
        exp_keyed = sum((0.0544 if j[0].startswith("s2_") else 0.0085) for j in pend_imgs if j[3])
        self.assertAlmostEqual(t2["image_usd"], exp_img)
        self.assertAlmostEqual(t2["keyed_retry_usd"], exp_keyed)

        # Char and gait stale keys in pending(..., redo=True) include keys.model
        art = d / "art"; art.mkdir(exist_ok=True)
        (art / "char.png").write_bytes(b"char")
        (art / "gait_walk_sheet.png").write_bytes(b"gait")
        ck = stale.input_key(make.SPRITE + f"{p['character']}, full body, side view", [], "1:1", "gpt-image-2")
        gk = stale.input_key(make.gait_prompt("walk", p), [art / "char.png"], "16:9", "gpt-image-2")
        stale.stamp(art / "char.png", ck, "gpt-image-2")
        stale.stamp(art / "gait_walk_sheet.png", gk, "gpt-image-2")
        p["keys"] = {"model": "gpt-image-2"}
        tags_same = [j[0] for j in estimate.pending(d, p, redo=True)["images"]]
        self.assertNotIn("char", tags_same); self.assertNotIn("gait_walk_sheet", tags_same)
        p["keys"] = {"model": "gpt-image-2.6-flare"}
        tags_diff = [j[0] for j in estimate.pending(d, p, redo=True)["images"]]
        self.assertIn("char", tags_diff); self.assertIn("gait_walk_sheet", tags_diff)

    def test_multi_cast_char_ref_and_needs_chars(self):
        b = ("title: Duo\nseconds: 8\ncharacter: girl = a girl in yellow scarf\ncharacter: boy = a boy in red cap\n"
             "- Close: The girl and the boy wave. (who: girl, boy) (act: they wave together)\n")
        d, p = self.plan(b)
        self.assertEqual(estimate.needs_chars(p, {"s1"}), ["char", "char_boy"])
        art = d / "art"; art.mkdir(exist_ok=True)
        (art / "char.png").write_bytes(b"g"); (art / "char_boy.png").write_bytes(b"b")
        refs = estimate.char_ref(d, p, "s1_cast")
        self.assertEqual([r.name for r in refs], ["char.png", "char_boy.png"])

    def test_external_shot_refs_hashed_and_disclosed(self):
        d, p = self.plan()
        ext = d / "ext_ref.png"; ext.write_bytes(b"v1")
        p["shots"][0]["refs"] = ["ext_ref.png"]
        self.assertEqual([r.resolve() for r in estimate.char_ref(d, p, "s1_plate")], [ext.resolve()])
        self.assertEqual(estimate.char_ref(d, p, "s1_fg"), [])   # external refs do not leak into keyed fg
        job = next(j for j in estimate.key_jobs(p, {"s1"}) if j[0] == "s1_plate")
        k1 = estimate.input_key(d, p, job)
        ext.write_bytes(b"v2")
        k2 = estimate.input_key(d, p, job)
        self.assertNotEqual(k1, k2)
        t = estimate.table(d, p)
        self.assertEqual(t["external_refs"], [("s1", "ext_ref.png")])
        rendered = estimate.render(t)
        self.assertIn("External art: s1=ext_ref.png", rendered)
        self.assertEqual(estimate.external_art_lines(d, p), ["", "## External art", "- s1: ext_ref.png"])

    def test_table_uses_pinned_clip_model(self):
        b = "title: Pin\nseconds: 8\ncaps: total 4, video 3\n- Wide: a hill (clip: clouds move)\n"
        d, p = self.plan(b)
        p["clips"] = {"model": "seedance-2.5"}
        p["shots"][0]["clip"]["seconds"] = 8
        t = estimate.table(d, p, clips_only=True)
        self.assertEqual(t["clip_plans"], [("s1", "seedance-2.5", 8, 1.737)])
        p["shots"][0]["clip"]["model"] = "veo3.1-fast"
        t2 = estimate.table(d, p, clips_only=True)
        self.assertEqual(t2["clip_plans"], [("s1", "veo3.1-fast", 8, 0.6)])

    def test_empty_or_unreadable_inflight_clip_marker_is_not_a_paid_resume(self):
        b = "title: Clip\nseconds: 8\ncaps: total 4, video 3\n- Wide: a hill (clip: clouds move)\n"
        d, p = self.plan(b); art = d / "art"; art.mkdir(exist_ok=True)
        mark = art / "s1_clip.mp4.inflight"
        for raw in (b"", b" \n", b"\xff\xfe"):
            mark.write_bytes(raw)
            t = estimate.table(d, p, clips_only=True)
            self.assertEqual(t["clips"], 1, raw)
            self.assertEqual(t["clip_plans"][0][0], "s1")
            self.assertGreater(t["clip_usd"], 0)
        mark.write_text("task123")
        t = estimate.table(d, p, clips_only=True)
        self.assertEqual((t["clips"], t["clip_usd"], t["clip_plans"]), (0, 0.0, []))

    def test_manifest_cycles_must_be_an_object_and_incomplete_cycles_still_need_a_sheet(self):
        b = ("title: Walk\nseconds: 8\ncharacter: a small girl\n"
             "- Wide: a valley\n- The girl walks along the bridge\n")
        d, p = self.plan(b); art = d / "art"; art.mkdir(exist_ok=True)
        tags = lambda redo=False: [j[0] for j in estimate.pending(d, p, redo=redo)["images"] if j[0].startswith("gait_")]
        for cyc in (None, [], ["gait_walk"], "x"):
            (d / "manifest.json").write_text(json.dumps({"cycles": cyc}))
            with self.subTest(cyc=cyc), self.assertRaisesRegex(RuntimeError, "cycles"):
                estimate.pending(d, p)
        self.assertIn("gait_walk_sheet", [j[0] for j in estimate.gait_jobs(p, {"cycles": None})])
        for cyc in ({"gait_walk": {}}, {"gait_walk": {"frames": []}}, {"gait_walk": {"frames": ["art/missing.png"]}}, {"gait_walk": "bad"}):
            (d / "manifest.json").write_text(json.dumps({"cycles": cyc}))
            self.assertIn("gait_walk_sheet", tags(), cyc)
        (art / "gait_walk_0.png").write_bytes(b"frame")
        (d / "manifest.json").write_text(json.dumps({"cycles": {"gait_walk": {"frames": ["art/gait_walk_0.png"]}}}))
        self.assertNotIn("gait_walk_sheet", tags())
        (art / "char.png").write_bytes(b"char"); (art / "gait_walk_sheet.png").write_bytes(b"sheet")
        stale.stamp(art / "gait_walk_sheet.png", "old-key", "old-model")
        self.assertIn("gait_walk_sheet", tags(redo=True))

    def test_estimate_prices_the_provider_default_image_model(self):
        d, p = self.plan()
        with mock.patch.dict(os.environ, {"GEN_PROVIDER": "gemini"}):
            self.assertEqual(route.image_price(None), 0.04)
            t = estimate.table(d, p)
        self.assertAlmostEqual(t["image_price"], 0.04)
        self.assertAlmostEqual(t["image_usd"], t["images"] * 0.04)
        mod = types.ModuleType("fk_est_default")
        mod.Prov = type("Prov", (), {"default_image": "gpt-image-2.6-flare"})
        with mock.patch.dict(sys.modules, {"fk_est_default": mod}), mock.patch.dict(os.environ, {"GEN_PROVIDER": "fk_est_default:Prov"}):
            self.assertEqual(route.image_price(None), 0.0265)

    def test_shot_id_with_underscore_is_not_split_at_the_first_underscore(self):
        d, p = self.plan()
        p["shots"][0]["id"] = "shot_1"
        ext = d / "ext_ref.png"; ext.write_bytes(b"v")
        p["shots"][0]["refs"] = ["ext_ref.png"]
        self.assertEqual([r.resolve() for r in estimate.char_ref(d, p, "shot_1_plate")], [ext.resolve()])
        seen = []
        estimate.table(d, p, k=lambda sid: seen.append(sid) or 1)
        self.assertIn("shot_1", seen)
        self.assertNotIn("shot", seen)

    def test_redo_compares_a_non_default_character_sheet(self):
        b = ("title: Boy\nseconds: 8\ncharacter: girl = a girl in yellow scarf\n"
             "character: boy = a boy in red cap\n- Wide: a valley\n- Close: The boy waves.\n")
        d, p = self.plan(b); art = d / "art"; art.mkdir(exist_ok=True)
        (art / "char_boy.png").write_bytes(b"b1"); (art / "s2_subj.png").write_bytes(b"subj")
        job = next(j for j in estimate.key_jobs(p, {"s2"}) if j[0] == "s2_subj")
        stale.stamp(art / "s2_subj.png", estimate.input_key(d, p, job))
        self.assertNotIn("s2_subj", [j[0] for j in estimate.pending(d, p, redo=True)["images"]])
        (art / "char_boy.png").write_bytes(b"b2")
        self.assertIn("s2_subj", [j[0] for j in estimate.pending(d, p, redo=True)["images"]])

    def test_redo_checks_a_subject_without_a_character(self):
        b = "title: Heron\nseconds: 8\n- Wide: a valley\n- Close: a bird on the lake\n"
        d, p = self.plan(b); p.pop("character", None); p.pop("characters", None)
        p["shots"][1]["subject"] = {"prompt": "a heron, full body, pose: standing", "h": .4, "y": .9, "motion": "breathe"}
        p["shots"][1].pop("char", None); art = d / "art"; art.mkdir(exist_ok=True)
        (art / "s2_subj.png").write_bytes(b"subj"); stale.stamp(art / "s2_subj.png", "old-key")
        self.assertEqual(estimate.char_ref(d, p, "s2_subj"), [])
        self.assertIn("s2_subj", [j[0] for j in estimate.pending(d, p, redo=True)["images"]])

    def test_redo_gait_sheet_without_char_sheet_skips_instead_of_crashing(self):
        b = ("title: Walk\nseconds: 8\ncharacter: a small girl\n"
             "- Wide: a valley\n- The girl walks along the bridge\n")
        d, p = self.plan(b); art = d / "art"; art.mkdir(exist_ok=True)
        (art / "gait_walk_sheet.png").write_bytes(b"sheet")
        self.assertEqual([j[0] for j in estimate.pending(d, p, redo=True)["images"] if j[0].startswith("gait_")], [])

    def test_unknown_image_model_fails_closed_instead_of_being_priced_as_the_default(self):
        with self.assertRaises(LookupError):
            route.image_price("not-a-real-image-model")
        d, p = self.plan(); p["keys"] = {"model": "not-a-real-image-model"}
        with self.assertRaises(LookupError):
            estimate.table(d, p)

if __name__ == "__main__": unittest.main()


class ReviewFixes(unittest.TestCase):
    def test_missing_shot_ref_dropped(self):
        import tempfile, pathlib
        d = pathlib.Path(tempfile.mkdtemp()); (d / "a.png").write_bytes(b"x")
        r = estimate.shot_refs(d, {"id": "s1", "refs": ["a.png", "nope.png"]})
        self.assertEqual([x.name for x in r], ["a.png"])

    def test_legacy_key_without_model_is_fresh(self):
        import tempfile, pathlib
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        d = pathlib.Path(t.name); png = d / "c.png"; png.write_bytes(b"x")
        dm = stale._default_model(); old = stale.input_key("p", [], "1:1"); new = stale.input_key("p", [], "1:1", dm)
        stale.stamp(png, old)
        self.assertEqual(stale.state(png, new), "stale")
        self.assertEqual(stale.state(png, new, legacy=old, model=dm), "fresh")    # naming the default model changes nothing
        other = stale.input_key("p", [], "1:1", "other-model")
        self.assertEqual(stale.state(png, other, legacy=old, model="other-model"), "stale")   # a real model swap is noticed
        stale.stamp(png, old, "other")
        self.assertEqual(stale.state(png, new, legacy=old, model=dm), "stale")
