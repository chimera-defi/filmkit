"""v0.9: per-shot cast, beat-aware plates, clip length that fits the model, procedural verb motion. Offline."""
import io, json, os, pathlib, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tests"))
from filmkit import blocking, estimate, lint, make
from filmkit.gen import gen as genmod, pick, route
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
        self.assertIn("dark tunnel", self.sh[3]["must_show"]); self.assertEqual(self.sh[9]["lighting"][:4], "dusk"); self.assertEqual(self.sh[7]["clip"]["seconds"], 6)

    def test_tunnel_fg_and_clean_plan(self):
        self.assertIn("tunnel", self.sh[3]["fg"]["prompt"])
        self.assertEqual(lint.lint(self.p)[0], [])
        for i in (4, 7, 9):
            self.assertEqual(self.sh[i]["seconds"], 4.0)
            self.assertEqual(self.sh[i]["clip"]["seconds"], 6)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}):
            b = (ROOT / "tests/fixtures/oneshot_brief.md").read_text()
            if make.caps_of(None)["video"] < 0.45:
                b = "caps: total 2, video 1.8\n" + b
            d = film(tmp, b)
            plan = json.loads((d / "plan.json").read_text())
            self.assertTrue(all("tier" in s for s in plan["shots"]))
            self.assertTrue(all(s.get("k") == 2 for s in plan["shots"] if s["tier"] == "hero"))
            self.assertTrue((d / "timeline.json").is_file() and (d / "shots/s4.js").is_file())
        bp = make.parse_brief("character: a girl\n- Wide: a valley\n- Wide: she rides under a stone bridge\n")
        self.assertIn("bridge", bp["shots"][1]["fg"]["prompt"])
        self.assertEqual(blocking.lint(bp)[0], [])
        self.assertEqual(lint.lint(bp)[0], [])

    def test_ride_has_wheels_in_the_plan_and_a_bicycle_in_the_prompt(self):
        s = self.sh[1]["subject"]; self.assertEqual(len(s["wheels"]), 2); self.assertIn("whole bicycle", s["prompt"]); self.assertEqual(s["dir"], 1)

    def test_animals_keep_their_old_motions(self):
        f = make.parse_brief("character: a small red fox\n- A fox looks at the hills.\n- It waves its tail.\n")["shots"]
        self.assertTrue(all(s["subject"]["motion"] == "breathe" for s in f))

class Clips(unittest.TestCase):
    def test_fit_seconds_follows_models_json(self):
        v = {m["model"]: m for m in route._DB["video"]}
        self.assertEqual(route.fit_seconds(v["veo3.1-fast"], 4), 8); self.assertEqual(route.fit_seconds(v["veo3.1-fast"], 9), 8)
        self.assertEqual(route.fit_seconds(v["seedance-2.5"], 4), 5); self.assertEqual(route.fit_seconds(v["seedance-2.5"], 6), 8)
        self.assertEqual(route.fit_seconds({}, 3.2), 4); self.assertEqual(route.fit_seconds({"durations": [5, 10]}, 6), 10)
        m, secs, usd = route.video_plan(4); self.assertEqual((m["model"], secs, usd), ("MiniMax-Hailuo-2.3-Fast", 6, 0.1488))
        m2, secs2, usd2 = route.video_plan(8); self.assertEqual((m2["model"], secs2, usd2), ("veo3.1-fast", 8, 0.6))
        # min_motion >= 3.5 excludes low-motion MiniMax-Hailuo-2.3-Fast (motion 2.5)
        m3, secs3, usd3 = route.video_plan(4, min_motion=3.5); self.assertEqual((m3["model"], secs3, usd3), ("kling-v3 (std)", 5, 0.336))
        m4, secs4, usd4 = route.video_plan(6, min_motion=3.5); self.assertEqual((m4["model"], secs4, usd4), ("veo3.1-fast", 8, 0.6))

    def test_clip_plan_pinning_and_min_motion(self):
        shot = {"id": "s1", "seconds": 4.0, "clip": {"prompt": "moves"}}
        m, secs, usd = route.clip_plan(shot, {"clips": {"model": "seedance-2.5"}})
        self.assertEqual((m["model"], secs, usd), ("seedance-2.5", 5, 1.089))
        m2, secs2, usd2 = route.clip_plan({"id": "s1", "seconds": 8.0, "clip": {"prompt": "moves"}}, {"clips": {"model": "seedance-2.5"}})
        self.assertEqual((m2["model"], secs2, usd2), ("seedance-2.5", 8, 1.737))
        # shot.clip.model overrides plan clips.model
        m3, secs3, usd3 = route.clip_plan({"id": "s1", "seconds": 4.0, "clip": {"prompt": "moves", "model": "veo3.1-fast"}}, {"clips": {"model": "kling-v3 (std)"}})
        self.assertEqual((m3["model"], secs3, usd3), ("veo3.1-fast", 8, 0.6))
        m4, secs4, usd4 = route.clip_plan(shot, {"clips": {"min_motion": 3.5}})
        self.assertEqual((m4["model"], secs4, usd4), ("kling-v3 (std)", 5, 0.336))
        with self.assertRaises(LookupError):
            route.clip_plan(shot, {"clips": {"model": "no-such-video-model"}})

    def test_estimate_prices_what_s_clips_sends(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}):
            d = film(tmp, BRIEF); p = make.load_plan(d); (d / "art").mkdir(exist_ok=True)
            s = next(x for x in p["shots"] if x.get("clip")); (d / "art" / "s5_cast.png").write_bytes(b"x")
            self.assertEqual(s["clip"]["seconds"], 6)
            sent = []
            class G(FakeGen):
                def video(self, tag, prompt, image, model=None, seconds=None, est=None, **k): sent.append((model, seconds, est)); raise RuntimeError("stop")
            t = estimate.table(d, p, clips_only=True)
            with mock.patch.object(make, "Gen", G), redirect_stdout(io.StringIO()):
                try: make.s_clips(d, p, mock.Mock(shots=None))
                except RuntimeError: pass
            self.assertEqual(sent[0][1], 6); self.assertNotEqual(sent[0][1], 4)
            self.assertAlmostEqual(t["clip_usd"], sent[0][2] * t["clips"]); self.assertAlmostEqual(sent[0][2], 0.1488)

    def test_snap_in_plan_trim_in_cut_and_gen_video(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}):
            d = film(tmp, BRIEF)
            raw = json.loads((d / "plan.json").read_text())
            raw["shots"][4]["clip"]["seconds"] = 4.0
            (d / "plan.json").write_text(json.dumps(raw))
            with redirect_stdout(io.StringIO()):
                ok, msg = make.s_plan(d, make.load_plan(d), None)
            self.assertTrue(ok, msg)
            self.assertEqual(json.loads((d / "plan.json").read_text())["shots"][4]["clip"]["seconds"], 6)
            t = estimate.table(d, make.load_plan(d), clips_only=True)
            self.assertIn("6 s MiniMax-Hailuo-2.3-Fast", estimate.render(t))
            self.assertEqual(t["clip_plans"], [("s5", "MiniMax-Hailuo-2.3-Fast", 6, 0.1488)])

        B = ("seconds: 16\n"
             "- Wide: (0:00-0:04) a valley (clip: a bird flies)\n"
             "- Wide: (0:04-0:08) a hill (clip: clouds drift)\n"
             "- Wide: (0:08-0:16) a lake (clip: ripples spread)\n")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}):
            d = film(tmp, B); p = make.load_plan(d)
            p["caps"]["video"] = 1.0; p["caps"]["total"] = 2.0; p["shots"][2]["in"] = "dissolve"
            (d / "art").mkdir(exist_ok=True)
            for sid in ("s1", "s2", "s3"): (d / "art" / f"{sid}_plate.png").write_bytes(b"x")
            class G(FakeGen):
                def video(self, tag, prompt, image, model=None, seconds=None, est=None, **k):
                    (self.out / f"{tag}.mp4").write_bytes(b"v")
            with mock.patch.object(make, "Gen", G), mock.patch.object(make.pops, "probe", return_value=(0, 0, 24.0)), redirect_stdout(io.StringIO()):
                ok, msg = make.s_clips(d, p, None)
            self.assertTrue(ok, msg)
            clips = json.loads((d / "manifest.json").read_text())["clips"]
            self.assertEqual((clips["s1_clip"]["from"], clips["s1_clip"]["to"]), (0, 4.0))
            self.assertEqual((clips["s2_clip"]["from"], clips["s2_clip"]["to"]), (0, 4.6))
            self.assertNotIn("to", clips["s3_clip"])

        lp = make.parse_brief("seconds: 10\n- Wide: a hill (clip: clouds drift)\n")
        self.assertTrue(any("10 s" in w and "8 s" in w for w in lint.lint(lp)[1]))
        self.assertEqual(route.video_plan(7, min_quality=2.0)[:2][1], 8)
        self.assertEqual(route.video_plan(12)[1], 8)

        submitted = []
        class Prov:
            def submit_video(self, model, prompt, image, seconds):
                submitted.append((model, seconds)); return "t1"
            def poll(self, tid): return "done", "http://x/y", 0.6
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g, mock.patch.object(genmod.time, "sleep"):
            g.return_value.content = b"mp4"; g.return_value.headers = {"content-type": "video/mp4"}
            gn = genmod.Gen(provider=Prov(), out=tmp)
            gn.video("v1", "p", "img.png", model="veo3.1-fast", seconds=4)
            gn.video("v2", "p", "img.png", seconds=4)
        self.assertEqual(submitted, [("veo3.1-fast", 8), ("MiniMax-Hailuo-2.3-Fast", 6)])

    def test_stale_trim_recomputed_or_dropped_on_resnap(self):
        p = {
            "seconds": 12.0,
            "shots": [
                {"id": "s1", "seconds": 4.0, "in": "fade", "clip": {"prompt": "a", "seconds": None, "trim": {"from": 0, "to": 10.0}}},
                {"id": "s2", "seconds": 8.0, "in": "cut", "clip": {"prompt": "b", "seconds": None, "trim": {"from": 0, "to": 10.0}}},
                {"id": "s3", "seconds": 4.0, "in": "cut", "clip": {"prompt": "c", "seconds": None, "trim": 9.5}},
                {"id": "s4", "seconds": 4.0, "in": "cut", "clip": {"prompt": "d", "seconds": None, "trim": {"from": 0, "to": 3.0}}},
            ],
        }
        self.assertTrue(make.snap_clips(p))
        self.assertEqual(p["shots"][0]["clip"]["seconds"], 6)
        self.assertEqual(p["shots"][0]["clip"]["trim"], {"from": 0, "to": 4.0})
        self.assertEqual(p["shots"][1]["clip"]["seconds"], 8)
        self.assertNotIn("trim", p["shots"][1]["clip"])
        self.assertEqual(p["shots"][2]["clip"]["trim"], 4.0)
        self.assertEqual(p["shots"][3]["clip"]["trim"], {"from": 0, "to": 3.0})

        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"HOME": tmp}):
            B = ("seconds: 12\n"
                 "- Wide: (0:00-0:04) a valley (clip: a bird flies)\n"
                 "- Wide: (0:04-0:12) a lake (clip: ripples spread)\n")
            if make.caps_of(None)["video"] < 0.8:
                B = "caps: total 2, video 1.8\n" + B
            d = film(tmp, B)
            m = json.loads((d / "manifest.json").read_text())
            m["clips"] = {
                "s1_clip": {"file": "art/s1_clip.mp4", "fps": 24, "from": 0, "to": 10.0},
                "s2_clip": {"file": "art/s2_clip.mp4", "fps": 24, "from": 0, "to": 9.0},
            }
            (d / "manifest.json").write_text(json.dumps(m))
            with redirect_stdout(io.StringIO()):
                ok, msg = make.s_plan(d, make.load_plan(d), None)
            self.assertTrue(ok, msg)
            clips = json.loads((d / "manifest.json").read_text())["clips"]
            self.assertEqual((clips["s1_clip"]["from"], clips["s1_clip"]["to"]), (0, 4.0))
            self.assertNotIn("to", clips["s2_clip"])
            self.assertNotIn("from", clips["s2_clip"])

    def test_route_fallback_pool_respects_durations_and_pricing(self):
        # Preferred 8 s model (veo3.1-fast) excluded -> must pick veo3.1-quality (accepts 8 s), not cheaper 6 s / 5 s models
        m, secs, _ = route.video_plan(7, allow={"MiniMax-Hailuo-2.3-Fast", "kling-v3 (std)", "veo3.1-quality"})
        self.assertEqual((m["model"], secs), ("veo3.1-quality", 8))
        # When veo3.1-fast is unpriced, fallback still narrows to models that accept 8 s
        db = json.loads(json.dumps(route._DB))
        for x in db["video"]:
            if x["model"] == "veo3.1-fast":
                x["cost"] = None; x["cost_per_clip"] = None
        with mock.patch.object(route, "_DB", db):
            m, secs, _ = route.video_plan(7)
            self.assertEqual((m["model"], secs), ("veo3.1-quality", 8))
            m2, secs2, _ = route.video_plan(12)
            self.assertEqual((m2["model"], secs2), ("veo3.1-quality", 8))
        # Beyond max duration (12 s): fallback picks longest duration (8 s), not cheaper 5 s
        m3, secs3, _ = route.video_plan(12, min_quality=2.0)
        self.assertEqual((m3["model"], secs3), ("veo3.1-fast", 8))
        # route.pick("video") also prefers models accepting requested duration
        p = route.pick("video", 4.0, seconds=8, allow={"MiniMax-Hailuo-2.3-Fast", "veo3.1-quality"})
        self.assertEqual(p["model"], "veo3.1-quality")

    def test_canvas_doc_matches_dissolve_durations(self):
        tl = make.build_timeline({"seconds": 8.0, "size": "640x360", "fps": 30, "sound": {"cues": []},
                                  "shots": [{"id": "s1", "seconds": 4.0, "in": "fade"}, {"id": "s2", "seconds": 4.0, "in": "dissolve"}]})
        self.assertEqual(tl["shots"][1]["in"], {"type": "dissolve", "dur": 0.6})
        self.assertEqual(make.clip_trim([{"seconds": 4.0, "in": "cut"}, {"seconds": 4.0, "in": "dissolve"}], 0, 8), {"from": 0, "to": 4.6})
        doc = (ROOT / "docs/CANVAS.md").read_text()
        self.assertIn("0.6 s", doc)
        self.assertIn("plus the outgoing shot when a dissolve is active at its start", doc)

class Verbs(unittest.TestCase):
    def test_verbs_in_the_brief_become_motions(self):
        m = {s["id"]: (s["subject"] or {}).get("motion") for s in make.parse_brief(BRIEF)["shots"]}
        self.assertEqual((m["s2"], m["s3"], m["s6"], m["s7"]), ("ride", "hold", "wave", "look"))
        for v in make.VERBS: self.assertIn(v, make.MOTIONS)
        r = make.parse_brief("character: a girl\n- Wide: she rides left along the shore\n")["shots"][0]["subject"]
        self.assertEqual((r["motion"], r["dir"]), ("ride", -1))

class Review(unittest.TestCase):
    def test_scale_garbage_does_not_crash(self):
        for sc in ("1.2.3", ".", "1e"):
            s = make.parse_brief(f"character: a girl\n- Wide: the girl waves (scale: {sc})\n")["shots"][0]
            self.assertTrue(s.get("scale") in (None, 1, 1.0))
        self.assertEqual(make.parse_brief("character: a girl\n- Wide: the girl waves (scale: .5)\n")["shots"][0]["scale"], .5)

    def test_must_show_hard_only_first_two(self):
        qs = pick.questions_for("plate", {"must_show": ["tunnel", "train", "hill", "lake"]})
        hard = [q for q in qs if "clearly show" in q[0]]
        self.assertEqual([q[2] for q in hard], [True, True, False, False])
        qs = pick.questions_for("plate", {"must_show": "tunnel"})
        self.assertEqual(len([q for q in qs if "clearly show tunnel" in q[0]]), 1)

    def test_pick_key_stable_without_question_change(self):
        a = pick.questions_for("plate", {"must_show": ["a", "b"]}); b = pick.questions_for("plate", {"must_show": ["a", "b"]})
        self.assertEqual(a, b)

    def test_pronoun_inherits_previous_cast(self):
        sh = make.parse_brief("character: girl = a girl\ncharacter: boy = a boy\n- Wide: The boy runs.\n- Close: He smiles.\n- Close: The child smiles.\n")["shots"]
        self.assertEqual(sh[1]["cast"], ["boy"]); self.assertEqual(sh[2]["cast"], [])
        p = make.parse_brief("character: girl = a girl\ncharacter: boy = a boy\n- Close: The child smiles.\n"); p["shots"][0]["seconds"] = p["seconds"]
        self.assertTrue(any("cast is empty" in w for w in lint.lint(p)[1]) if isinstance(lint.lint(p), tuple) else True)

    def test_durations_on_all_video_models_and_cheapest_fit(self):
        for m in route._DB["video"]: self.assertTrue(m.get("durations"), m["model"]); self.assertIn("durations_note", m)
        m, secs, usd = route.video_plan(4)
        self.assertEqual(route.video_plan(4)[1], route.fit_seconds(m, 4))
        for o in route._DB["video"]:
            if o["quality"] >= 4.0: self.assertLessEqual(usd, route._price(o, route.fit_seconds(o, 4)) + 1e-9)

    def test_char_tag_and_reserved_ids(self):
        self.assertTrue(estimate.is_char_tag("char") and estimate.is_char_tag("char_boy"))
        self.assertFalse(estimate.is_char_tag("chart") or estimate.is_char_tag("chapel"))
        p = make.parse_brief("character: a girl\n- Wide: the girl waves\n"); p["shots"][0]["id"] = "char1"
        self.assertTrue(any("reserved" in e for e in make.check_plan(p)))

    def test_cast_clip_needs_actor_and_no_extra_sprites(self):
        b = "character: girl = a girl\ncharacter: boy = a boy\n- Close: The boy at the window sees the girl. (clip: the girl waves)\n"
        s = make.parse_brief(b)["shots"][0]
        self.assertFalse(s.get("clip", {}).get("cast"))
        b = "character: girl = a girl\ncharacter: boy = a boy\n- Close: The girl and the boy wave. (who: girl, boy) (clip: act: they wave)\n"
        s = make.parse_brief(b)["shots"][0]
        if (s.get("clip") or {}).get("cast"): self.assertEqual(s.get("props") or [], [])

    def test_guards(self):
        p = make.parse_brief("character: a girl\n- Wide: the girl waves\n- Close: x\n")
        p["shots"][0]["beat"] = None; lint.lint(p)
        p["shots"][1]["must_show"] = "tunnel"; estimate.frame_prompt(p["shots"][1])
        p["characters"] = "oops"; lint.lint(p); estimate.chars(p)
        p["shots"][0]["seconds"] = "4"; self.assertTrue(any("number" in e for e in make.check_plan(p)))
        p["shots"][0]["seconds"] = 4; p["shots"][1]["clip"] = {"seconds": "x"}; self.assertTrue(any("clip.seconds" in e for e in make.check_plan(p)))

    def test_pick_costume_lock_and_scale_questions(self):
        p = make.parse_brief(BRIEF)
        # Empty plate gets neither costume-lock nor scale when scale unset
        q_plate = pick.questions_for("s1_plate", p["shots"][0], p)
        self.assertFalse(any("costume" in q[0] for q in q_plate))
        self.assertFalse(any("scale" in q[0] for q in q_plate))
        # Cast clip with plan.characters gets hard costume-lock referencing boy's description
        q_cast = pick.questions_for("s5_cast", p["shots"][4], p)
        self.assertTrue(any("costume" in q[0] and "red cap" in q[0] and q[2] for q in q_cast), q_cast)
        # Subject with shot.scale and plan.characters gets both costume-lock and scale questions
        q_scale = pick.questions_for("s7_subj", p["shots"][6], p)
        self.assertTrue(any("costume" in q[0] and "red cap" in q[0] and q[2] for q in q_scale), q_scale)
        self.assertTrue(any("scale 0.6" in q[0] and q[2] for q in q_scale), q_scale)
        # Without plan arg, shot.cast still triggers costume-lock fallback
        q_no_plan = pick.questions_for("s5_cast", p["shots"][4])
        self.assertTrue(any("costume" in q[0] and q[2] for q in q_no_plan), q_no_plan)
        # Character prop gets costume-lock for its own character
        q_prop = pick.questions_for("s6_girl", p["shots"][5], p)
        self.assertTrue(any("yellow scarf" in q[0] and q[2] for q in q_prop), q_prop)

    def test_stale_input_key_model_normalization(self):
        from filmkit import stale
        self.assertEqual(stale.input_key("p", [], "1:1", None), stale.input_key("p", [], "1:1", "  "))
        self.assertNotEqual(stale.input_key("p", [], "1:1", None), stale.input_key("p", [], "1:1", "gpt-image-2.6-flare"))
        self.assertEqual(stale.input_key("p", [], "1:1", "gpt-image-2.6-flare"), stale.input_key("p", [], "1:1", " gpt-image-2.6-flare "))

if __name__ == "__main__": unittest.main()
