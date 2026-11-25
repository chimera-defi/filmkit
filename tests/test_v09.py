"""v0.9: per-shot cast, beat-aware plates, clip length that fits the model, procedural verb motion. Offline."""
import io, json, os, pathlib, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tests"))
from filmkit import estimate, lint, make
from filmkit.gen import pick, route
from test_make import film, FakeGen

BRIEF = """title: Paper bird
seconds: 40 s
style: watercolour
character: girl = a girl with a dark bob, white blouse, yellow scarf
character: boy = a boy in a red cap
palette: violet and orange at dusk
- Wide: A red train runs into a dark tunnel in a green hillside.
- The girl rides her red bicycle along the lakeside path.
- Close: The girl holds up a train ticket that folds into a white paper bird.
- Close: A stamp presses the ticket on the window sill.
- Close: At dusk the boy at the train window smiles. (clip: the bird lands on his palm)
- Close: The girl and the boy wave. (who: boy, girl)
- Close: The boy looks up at the bridge. (scale: small)
"""

class Cast(unittest.TestCase):
    def setUp(self): self.p = make.parse_brief(BRIEF); self.sh = self.p["shots"]

    def test_characters_and_cast_from_beats_and_who(self):
        self.assertEqual(list(self.p["characters"]), ["girl", "boy"]); self.assertIn("red cap", self.p["characters"]["boy"])
        self.assertEqual([s["cast"] for s in self.sh], [[], ["girl"], ["girl"], [], ["boy"], ["boy", "girl"], ["boy"]])
        self.assertIsNone(self.sh[3]["subject"]); self.assertIsNone(self.sh[0]["subject"])    # no one named: no figure on the stamp desk
        self.assertEqual((self.sh[6]["subject"]["char"], self.sh[6]["subject"]["prompt"].split(",")[0]), ("boy", "a boy in a red cap"))
        self.assertEqual(self.sh[5]["subject"]["char"], "boy"); self.assertTrue(self.sh[4]["clip"]["cast"] and self.sh[4]["subject"] is None); self.assertEqual([x["name"] for x in self.sh[5]["props"]], ["girl"])
        self.assertEqual(self.sh[6]["scale"], .6); self.assertEqual(make.check_plan(self.p), [])

    def test_single_character_brief_is_unchanged(self):
        p = make.parse_brief("character: a small fox\n- a meadow\n- it looks at hills\n")
        self.assertNotIn("characters", p); self.assertTrue(all(s["subject"] and "cast" not in s for s in p["shots"]))

    def test_sprite_art_is_per_character(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}), mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp, BRIEF); FakeGen.calls.clear()
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            ref = {c[0]: c[2] for c in FakeGen.calls}
            self.assertTrue((d / "art/char.png").is_file() and (d / "art/char_boy.png").is_file())
            self.assertTrue(ref["s7_subj_raw"][0].endswith("char_boy.png")); self.assertTrue(ref["s2_subj_raw"][0].endswith("char.png"))
            self.assertTrue(ref["s6_girl_raw"][0].endswith("char.png"))      # a cast member beyond the first is a prop drawn from its own sheet
            self.assertEqual(json.loads((d / "manifest.json").read_text())["images"]["s6_girl"]["fy"], 1)   # standing on its foot line, not centred on it

    def test_lint_warns_on_uncast_name_and_desk_scale(self):
        p = json.loads(json.dumps(self.p)); p["shots"][1]["cast"] = []; p["shots"][1]["subject"] = None
        w = lint.lint(p)[1]; self.assertTrue(any("beat names girl" in x for x in w), w)
        p["shots"][3]["subject"] = {"prompt": "x", "h": .62, "y": .9, "x": .5, "motion": "breathe"}
        self.assertTrue(any("sill" in x and "scale" in x for x in lint.lint(p)[1])); p["shots"][3]["scale"] = .3
        self.assertFalse(any("sill" in x for x in lint.lint(p)[1]))

    def test_non_default_character_cannot_walk(self):
        p = json.loads(json.dumps(self.p)); p["shots"][6]["subject"].update(motion="walk", pace=.9)
        self.assertTrue(any("first (default) character" in e for e in make.check_plan(p)))

class Plates(unittest.TestCase):
    def setUp(self): self.sh = make.parse_brief(BRIEF)["shots"]

    def test_must_show_and_lighting_in_the_prompt(self):
        fp = lambda i: estimate.frame_prompt(self.sh[i])
        self.assertIn("dark tunnel", self.sh[0]["must_show"]); self.assertIn("Must show: red train, dark tunnel, green hillside", fp(0))
        self.assertIn("Lighting, overriding any other light named in this prompt: dusk", fp(4)); self.assertEqual(self.sh[4]["light"], "dusk"); self.assertNotIn("Lighting", fp(0))
        self.assertNotIn("and light", self.sh[4]["plate"].split("same place")[1][:12])      # the first shot's noon light is not copied onto dusk
        self.assertEqual(self.sh[0]["light"], "day")                                         # "at dusk" in the palette line is not every shot's light
        self.assertEqual(make.must_show("a lantern at the lake", held="a girl holding a lantern"), ["lake"])
        self.assertEqual(make.must_show("holds a train ticket"), [])

    def test_pick_checklist_asks_for_the_scenery_as_hard_questions(self):
        q = pick.questions_for("s1_plate", self.sh[0]); hard = [x[0] for x in q if x[2]]
        self.assertIn("does the image clearly show dark tunnel", hard)
        self.assertEqual([x[1] for x in q if "dark tunnel" in x[0]], [True])
        self.assertFalse(any("clearly show" in x[0] for x in pick.questions_for("s1_subj", self.sh[0])))
        hard_fail, _ = pick.score([True, False, True, True, False, True, True], pick.questions_for("s1_plate", self.sh[0]))
        self.assertTrue(hard_fail)                                                             # a plate without the tunnel loses

    def test_the_prompts_s_keys_sends_carry_scenery_and_light(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}), mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp, BRIEF.replace("style: watercolour", "style: summer noon light")); FakeGen.calls.clear()
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            sent = {c[0]: c[1] for c in FakeGen.calls}
            self.assertIn("Must show: red train, dark tunnel", sent["s1_plate"]); self.assertIn("overriding any other light named in this prompt: dusk", sent["s5_cast"])
            self.assertIn("Must show: train, window", sent["s5_cast"]); self.assertLess(sent["s5_cast"].index("overriding"), sent["s5_cast"].index("summer noon light"))
            self.assertIn("char_boy.png", [c for c in FakeGen.calls if c[0] == "s5_cast"][0][2][0])    # the clip keyframe is drawn from the boy's sheet

class OneShot(unittest.TestCase):
    """The brief that lost (tests/fixtures/oneshot_brief.md, one `character:` line), unmodified."""
    def setUp(self): self.p = make.parse_brief((ROOT / "tests/fixtures/oneshot_brief.md").read_text()); self.sh = self.p["shots"]

    def test_only_the_girl_beats_get_her(self):
        who = [s["id"] for s in self.sh if s["subject"]]; self.assertEqual(who, ["s2", "s3", "s9"])    # not the viaduct, tunnel, stamp desk, causeway, bridge or the boy
        self.assertEqual([s["id"] for s in self.sh if (s["clip"] or {}).get("cast")], ["s8"])          # the wolf ride is her cast clip
        self.assertEqual([self.sh[i]["subject"]["motion"] for i in (1, 2, 8)], ["ride", "hold", "ride"])

    def test_boy_clips_are_not_drawn_twice_and_scenery_is_kept(self):
        self.assertIsNone(self.sh[4]["subject"]); self.assertIn("paint its subject in place: the boy", self.sh[4]["plate"])
        c = make.parse_brief(BRIEF)["shots"][4]; self.assertTrue(c["clip"]["cast"]); self.assertIsNone(c["subject"]); self.assertIn("a boy in a red cap", c["plate"])
        self.assertIn("dark tunnel", self.sh[3]["must_show"]); self.assertEqual(self.sh[9]["lighting"][:4], "dusk"); self.assertEqual(self.sh[7]["clip"]["seconds"], self.sh[7]["seconds"])

    def test_ride_has_wheels_in_the_plan_and_a_bicycle_in_the_prompt(self):
        s = self.sh[1]["subject"]; self.assertEqual(len(s["wheels"]), 2); self.assertIn("whole bicycle", s["prompt"]); self.assertEqual(s["dir"], 1)

    def test_animals_keep_their_old_motions(self):
        f = make.parse_brief("character: a small red fox\n- A fox looks at the hills.\n- It waves its tail.\n")["shots"]
        self.assertTrue(all(s["subject"]["motion"] == "breathe" for s in f))

class Clips(unittest.TestCase):
    def test_fit_seconds_follows_models_json(self):
        v = {m["model"]: m for m in route._DB["video"]}
        self.assertEqual(route.fit_seconds(v["veo3.1-fast"], 4), 8); self.assertEqual(route.fit_seconds(v["veo3.1-fast"], 9), 8)
        self.assertEqual(route.fit_seconds({}, 3.2), 4); self.assertEqual(route.fit_seconds({"durations": [5, 10]}, 6), 10)
        m, secs, usd = route.video_plan(4); self.assertEqual((m["model"], secs, usd), ("veo3.1-fast", 8, 0.14))

    def test_estimate_prices_what_s_clips_sends(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}):
            d = film(tmp, BRIEF); p = make.load_plan(d); (d / "art").mkdir(exist_ok=True)
            s = next(x for x in p["shots"] if x.get("clip")); (d / "art" / "s5_cast.png").write_bytes(b"x")
            self.assertEqual(s["clip"]["seconds"], s["seconds"])
            sent = []
            class G(FakeGen):
                def video(self, tag, prompt, image, model=None, seconds=None, est=None, **k): sent.append((model, seconds, est)); raise RuntimeError("stop")
            t = estimate.table(d, p, clips_only=True)
            with mock.patch.object(make, "Gen", G), redirect_stdout(io.StringIO()):
                try: make.s_clips(d, p, mock.Mock(shots=None))
                except RuntimeError: pass
            self.assertEqual(sent[0][1], 8); self.assertNotEqual(sent[0][1], 4)
            self.assertAlmostEqual(t["clip_usd"], sent[0][2] * t["clips"]); self.assertAlmostEqual(sent[0][2], 0.14)

class Verbs(unittest.TestCase):
    def test_verbs_in_the_brief_become_motions(self):
        m = {s["id"]: (s["subject"] or {}).get("motion") for s in make.parse_brief(BRIEF)["shots"]}
        self.assertEqual((m["s2"], m["s3"], m["s6"], m["s7"]), ("ride", "hold", "wave", "look"))
        for v in make.VERBS: self.assertIn(v, make.MOTIONS)
        r = make.parse_brief("character: a girl\n- Wide: she rides left along the shore\n")["shots"][0]["subject"]
        self.assertEqual((r["motion"], r["dir"]), ("ride", -1))

if __name__ == "__main__": unittest.main()
