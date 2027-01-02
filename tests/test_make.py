"""filmkit make: brief -> plan, plan stage, keys (mocked Gen), caps, in-flight marker, pops --tiles. No paid calls."""
import argparse, io, json, os, pathlib, re, subprocess, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
import numpy as np
from PIL import Image, ImageStat
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import __main__ as cli, env, make
from filmkit.gen import gen as genmod
from filmkit.review import pops

BRIEF = ("title: Test film\nseconds: 22 s\ncharacter: a small red fox\nsound: river\n"
         "- A fox wakes in a meadow.\n- It trots along the river.\n- It stops at the water.\n"
         "- It looks at the hills.\n")

KITE = """title: The Paper Kite
seconds: 26
character: a small boy in a blue shirt and a long red scarf
- Wide: a hilltop meadow above the sea, long grass, a lone pine tree
- Wide: the boy runs up the meadow path towards the pine tree, holding a paper kite
- Close: the boy looks up into the wind (act: the wind lifts his hair, he squints up and smiles)
- Medium: the boy walks along the cliff top letting out the kite string
- Wide: the paper kite climbs high over the sea, gulls drifting past (clip: the kite dips and climbs)
- Close: the boy laughs as the wind tugs at the kite (act: he laughs and leans back)
- Wide: the boy alone on the hilltop at sunset, the kite a small speck above the sea
"""

class FakeGen:
    """Stands in for Gen: writes a coloured png instead of calling the API."""
    calls = []
    def __init__(self, **kw): self.out = pathlib.Path(kw["out"])
    def image(self, tag, prompt, refs=(), size="16:9", **kw):
        FakeGen.calls.append((tag, prompt, [str(r) for r in refs]))
        dest = self.out / f"{tag}.png"
        if tag.endswith("_raw") or tag == "char":
            im = Image.new("RGB", (200, 200), (255, 0, 255)); im.paste((200, 60, 30), (60, 40, 140, 190))
        else: im = Image.new("RGB", (640, 360), (90, 140, 200))
        im.save(dest); return dest
    def video(self, *a, **k): raise AssertionError("a paid video call was made")

def film(tmp, brief=BRIEF):
    b = pathlib.Path(tmp) / "brief.md"; b.write_text(brief); d = pathlib.Path(tmp) / "f"
    with redirect_stdout(io.StringIO()):
        result = cli.main(["new", str(d), "--brief", str(b)])
    assert result == 0
    return d

class Plan(unittest.TestCase):
    def test_contracted_pronoun_keeps_setting(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp, "seconds: 4\ncharacter: a girl\n- She'll wait by the river.\n")
            shot = make.load_plan(d)["shots"][0]
            self.assertTrue(shot["subject"])
            self.assertTrue(shot["plate"].endswith("by the river"), shot["plate"])

    def test_mid_set_takes_the_setting_named_first(self):   # cold run 5: "meadow above the sea" got river boulders
        self.assertEqual(make.mid_set("clifftop meadow above the sea"), make.MID_BY[2][1])
        self.assertEqual(make.mid_set("harbour by the old town"), make.MID_BY[0][1])
        self.assertEqual(make.mid_set("a room", "a quiet village"), make.MID_BY[1][1])
        self.assertEqual(make.mid_set("somewhere"), make.MID)
        self.assertEqual(make.mid_set("lighthouse on the sea cliff"), make.MID_BY[0][1])   # whole words: not "house"
        self.assertEqual(make.mid_set("a broad street of trees"), make.MID_BY[1][1])      # "street", not "tree"

    def test_brief_to_plan(self):
        p = make.parse_brief(BRIEF)
        self.assertEqual([s["id"] for s in p["shots"]], ["s1", "s2", "s3", "s4"])
        self.assertEqual([s["seconds"] for s in p["shots"]], [5.5] * 4); self.assertEqual(p["size"], "1920x1080")
        self.assertEqual((p["fps"], p["sound"]["bed"], p["caps"]["renders"]), (30, "river", 2))
        self.assertEqual([s["camera"]["move"] for s in p["shots"]], ["pan-right", "drift", "pan-left", "pan-left"])
        self.assertEqual([s["in"] for s in p["shots"]], ["fade", "cut", "cut", "cut"])
        self.assertEqual([bool(s["fg"]) for s in p["shots"]], [True] * 4)   # no close or act shot in BRIEF
        self.assertTrue(all(s["subject"] and "small red fox" in s["subject"]["prompt"] for s in p["shots"]))
        self.assertNotIn("subject", [k for s in make.parse_brief("title: x\n- a\n")["shots"] for k in s if s[k]])
        c = make.parse_brief("character: a girl\n- Wide: a valley at dusk\n- Close: she waves (clip: a heron lands)\n")["shots"]
        self.assertNotIn("Wide", c[0]["plate"]); self.assertIn("wide view", c[0]["plate"]); self.assertIsNone(c[0]["clip"])
        self.assertNotIn("heron", c[1]["subject"]["prompt"]); self.assertEqual(c[1]["clip"]["prompt"], "a heron lands")
        self.assertGreater(c[1]["subject"]["h"], c[0]["subject"]["h"]); self.assertEqual(c[0]["light"], "dusk")
        L = make.parse_brief("character: a small girl in a raincoat holding a lantern\n- Wide: a valley at dusk, a stone bridge\n"
                             "- The girl walks onto the bridge, petals drifting\n- Close: she lifts the lantern (clip: a heron lands)\n")["shots"]
        for x in L: self.assertIn("a valley at dusk", x["plate"]); self.assertNotRegex(x["plate"].split(":", 1)[1], r"\b(girl|she|lantern)\b")
        self.assertIn("a heron lands", L[2]["plate"]); self.assertIn("no base or platform", make.SPRITE)   # the clip animates the plate
        q = make.parse_brief("seconds: 10\nA fox runs. It stops. It sleeps.")      # no bullets: sentences become beats
        self.assertEqual([s["seconds"] for s in q["shots"]], [3.3, 3.3, 3.4])

    def test_timed_beats_palette_avoid(self):
        p = make.parse_brief("seconds: 99\npalette: blue night, one warm light\navoid: 3D shading\n"
                             "- Wide: (0:00-0:07) clouds before dawn, a tower on a cliff\n- Close: 0:07\u20130:14 a fox in a hall (clip: the fox blinks)")
        self.assertEqual((p["seconds"], [s["seconds"] for s in p["shots"]]), (14.0, [7.0, 7.0]))   # all beats timed: they set the length
        self.assertNotIn("0:0", p["shots"][0]["beat"]); self.assertEqual(p["shots"][1]["clip"]["prompt"], "the fox blinks")
        self.assertTrue(p["style"].endswith("; palette: blue night, one warm light; avoid: 3D shading")); self.assertEqual(make.check_plan(p), [])
        p = make.parse_brief("seconds: 20\n- (0:00-0:05) a hill\n- a river\n- a bridge")            # untimed beats share the rest
        self.assertEqual([s["seconds"] for s in p["shots"]], [5.0, 7.5, 7.5]); self.assertEqual(make.check_plan(p), [])
        for q in ("seconds: 12.75\n- a\n- b", "seconds: 8.25\n- a"):   # quarter seconds: the last shot keeps the remainder, so the plan still adds up
            p = make.parse_brief(q); self.assertEqual(make.check_plan(p), []); self.assertAlmostEqual(sum(s["seconds"] for s in p["shots"]), p["seconds"], places=6)
        for sec, n in ((5, 11), (5.05, 11), (1, 9), (3, 7), (20, 3)):   # many beats in a short film: no 0 s (or sliver) last shot, and the plan still adds up
            p = make.parse_brief(f"seconds: {sec}\n" + "\n".join(f"- beat {i}" for i in range(n))); secs = [s["seconds"] for s in p["shots"]]
            self.assertEqual(len(secs), n); self.assertGreaterEqual(min(secs), max(secs) / 2, secs); self.assertEqual(make.check_plan(p), [])
            self.assertAlmostEqual(sum(secs), sec, places=6)
        self.assertEqual([s["seconds"] for s in make.parse_brief("seconds: 20\n- a\n- b\n- c")["shots"]], [6.7, 6.7, 6.6])   # an ordinary split is unchanged
        with self.assertRaises(ValueError): make.parse_brief("seconds: 0.05\n" + "\n".join(f"- b{i}" for i in range(11)))   # under 0.01 s a shot: refused, not a 0 s plan
        p = make.parse_brief("seconds: 2\n- a\n- b"); p["shots"][1]["seconds"] = 0.0; p["shots"][0]["seconds"] = 2.0
        self.assertIn("s2: seconds must be > 0", make.check_plan(p))
        self.assertIsNotNone(make.parse_brief("- a fox (clip: the fox walks 0:01-0:02)")["shots"][0]["clip"])   # a range in a clip is the clip's
        self.assertEqual(make.parse_brief("seconds: 6\n- the score reads 1:30 - 2:45\n- b")["seconds"], 6.0)  # prose clock times are not ranges
        p = make.parse_brief("seconds: 10\n- a\n- b\n- c\n- (0:00-0:03) d"); self.assertEqual(p["shots"][3]["seconds"], 3.0)
        self.assertAlmostEqual(sum(s["seconds"] for s in p["shots"]), 10.0, places=2)
        for bad in ("seconds: 5\n- (0:00-0:05) a\n- b", "- (0:05-0:02) a", "- Wide: (0:00-0:05)"):
            with self.assertRaises(ValueError): make.parse_brief(bad)

    def test_huge_timed_range_is_a_brief_error_not_a_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = pathlib.Path(tmp) / "brief.md"; b.write_text("seconds: 5\n- (0:00-" + "9" * 400 + ":00) a hill\n")
            d = pathlib.Path(tmp) / "f"
            with self.assertRaises(SystemExit) as cm: cli.new(str(d), brief=str(b))
            self.assertIn("brief: a beat's time range is too large", str(cm.exception))
            self.assertFalse(d.exists())

    def test_control_and_line_separator_ids_are_rejected_before_writing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp); before = sorted(p.name for p in (d / "shots").iterdir())
            for bad in ("s1\nforged\trow", "s1\u2028forged"):
                with self.subTest(bad=bad):
                    raw = json.loads((d / "plan.json").read_text()); raw["shots"][0]["id"] = bad
                    (d / "plan.json").write_text(json.dumps(raw)); (d / "tier_curve.tsv").unlink(missing_ok=True)
                    with redirect_stdout(io.StringIO()) as out:
                        rc = cli.main(["make", str(d), "--only", "plan"])
                    self.assertEqual(rc, 1, out.getvalue())
                    self.assertEqual(sorted(p.name for p in (d / "shots").iterdir()), before)
                    self.assertFalse((d / "tier_curve.tsv").exists())
                    self.assertIn("shot id", out.getvalue())
            p = make.parse_brief("character: a girl\n- a hill\n"); p["characters"] = {"bad\nid": "a girl"}
            self.assertTrue(any("character id" in e for e in make.check_plan(p)))

    def test_gaits_and_cast_clips(self):
        P = make.parse_brief("character: a small girl in a raincoat\n- Wide: a valley at dusk\n- The girl walks left along the bridge\n"
                             "- Wide: she runs across the field\n- Close: she lifts the lantern (act: lifts the lantern, hair moves)\n")
        w, r, a = P["shots"][1], P["shots"][2], P["shots"][3]
        self.assertEqual((w["subject"]["motion"], w["subject"]["dir"], w["subject"]["pace"]), ("walk", -1, .9))
        self.assertEqual((w["camera"]["move"], r["subject"]["motion"], r["camera"]["move"], r["subject"]["x"]), ("track", "run", "drift", .3))
        self.assertIsNone(a["subject"]); self.assertTrue(a["clip"]["cast"]); self.assertIn("small girl", a["plate"])
        self.assertNotIn("cast", P["shots"][0]["clip"] or {}); self.assertEqual(P["caps"]["video"], 1.8)
        self.assertEqual(make.check_plan(P), []); w["subject"]["pace"] = 0; self.assertIn("pace", make.check_plan(P)[0])

    def test_gait_sheet_keys_and_grid(self):
        def sheet(path, bad=False):    # 4x2 magenta sheet, one dark ellipse per cell (one crossing the cell edge when bad)
            from PIL import ImageDraw
            im = Image.new("RGB", (800, 400), (255, 0, 255)); d = ImageDraw.Draw(im)
            for i in range(8): x, y = i % 4 * 200 + 100, i // 4 * 200 + 100; d.ellipse([x - 40 - (100 if bad and i == 1 else 0), y - 60, x + 40, y + 70], fill=(60, 40, 40))
            im.save(path)
        class G(FakeGen):
            def image(self, tag, prompt, refs=(), size="16:9", **kw):
                FakeGen.calls.append((tag, prompt, [str(r) for r in refs]))
                if "sheet" in tag: sheet(self.out / f"{tag}.png"); return self.out / f"{tag}.png"
                return super().image(tag, prompt, refs, size)
        from filmkit.cut import cells
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", G):
            sheet(tmp + "/b.png", True); self.assertTrue(any("touches" in x for x in cells.grid_ok(tmp + "/b.png")))
            sheet(tmp + "/g.png"); self.assertEqual(cells.grid_ok(tmp + "/g.png"), [])
            d = film(tmp, "title: T\nseconds: 8\ncharacter: a girl\n- Wide: a valley\n- The girl walks along the bridge\n"); FakeGen.calls.clear()
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            c = json.loads((d / "manifest.json").read_text())["cycles"]["gait_walk"]
            self.assertEqual(len(c["frames"]), 8); self.assertEqual(c["n"], 8); self.assertGreater(c["stride"], 0)
            self.assertTrue(all((d / x).is_file() and not x.startswith("/") for x in c["frames"]))
            self.assertNotIn("s2_subj_raw", [x[0] for x in FakeGen.calls]); self.assertIn("gait_walk_sheet", [x[0] for x in FakeGen.calls])

    def test_only_keys_reads_plan_edits_before_paying(self):   # cold run 5: a plan error showed only after keys had paid
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp); P = json.loads((d / "plan.json").read_text()); P["shots"][0]["in"] = "wipe"
            (d / "plan.json").write_text(json.dumps(P)); FakeGen.calls.clear(); out = io.StringIO()
            with redirect_stdout(out): rc = make.main([str(d), "--only", "keys"])
            self.assertEqual(rc, 1); self.assertIn("[plan] FAIL", out.getvalue()); self.assertEqual(FakeGen.calls, [])

    def test_null_plate_is_reported_as_a_plan_error(self):
        P = make.parse_brief("title: T\nseconds: 4\n- Wide: a valley at dusk\n")
        P["shots"][0]["plate"] = None
        self.assertTrue(any("plate must be a string" in e for e in make.check_plan(P)), make.check_plan(P))
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp, "title: T\nseconds: 4\n- Wide: a valley at dusk\n")
            p = json.loads((d / "plan.json").read_text()); p["shots"][0]["plate"] = None
            (d / "plan.json").write_text(json.dumps(p)); out = io.StringIO()
            with redirect_stdout(out): rc = make.main([str(d), "--only", "plan"])
            self.assertEqual(rc, 1); self.assertIn("plate must be a string", out.getvalue()); self.assertNotIn("TypeError", out.getvalue())

    def test_non_string_motion_is_a_plan_error_not_a_traceback(self):
        P = make.parse_brief("title: T\nseconds: 4\n- Wide: a valley at dusk\n")
        P["shots"][0]["props"] = [{"name": "bird", "prompt": "a bird", "motion": ["still"]}]
        self.assertTrue(any("not in" in e for e in make.check_plan(P)), make.check_plan(P))
        P = make.parse_brief("title: T\nseconds: 4\ncharacter: a girl\n- Wide: the girl stands on a hill\n")
        P["shots"][0]["subject"]["motion"] = {"x": 1}
        self.assertTrue(any("not in" in e for e in make.check_plan(P)), make.check_plan(P))
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp, "title: T\nseconds: 4\n- Wide: a valley at dusk\n")
            p = json.loads((d / "plan.json").read_text()); p["shots"][0]["props"] = [{"name": "bird", "prompt": "a bird", "motion": ["still"]}]
            (d / "plan.json").write_text(json.dumps(p)); out = io.StringIO()
            with redirect_stdout(out): rc = make.main([str(d), "--dry"])
            self.assertEqual(rc, 1); self.assertNotIn("Traceback", out.getvalue())
    def test_gait_detection_and_plan_checks(self):
        def sh(beat):
            return make.parse_brief(f"character: a small girl\n- Wide: a valley\n- {beat}\n")["shots"][1]["subject"]
        for beat, d in [("She walks left along the bridge", -1), ("She runs to the left", -1), ("She walks leftward", -1), ("She walks past the left bank", 1), ("She walks along the bridge", 1)]:
            self.assertEqual(sh(beat)["dir"], d, beat)
        self.assertEqual(sh("She climbs the steps")["motion"], "breathe"); self.assertNotIn("dir", sh("She climbs the steps"))
        self.assertEqual(sh("She runs to the left")["motion"], "run")
        P = make.parse_brief("character: a small girl\n- Wide: a valley\n- She walks along the bridge\n- Close: she lifts the lantern (act: lifts it)\n")
        self.assertEqual(make.check_plan(P), [])
        P["shots"][0]["props"] = [{"name": "bird", "motion": "walk", "pace": 1}]; self.assertIn("subject only", make.check_plan(P)[0]); P["shots"][0]["props"] = []
        del P["character"]; e = " ".join(make.check_plan(P)); self.assertIn("needs plan `character`", e)
        self.assertEqual(sum("needs plan" in x for x in make.check_plan(P)), 2)
        P2 = make.parse_brief("character: a small girl\n- Wide: a valley\n- Close: she lifts the lantern (act: lifts it)\n")
        self.assertNotIn("lifts the lantern", P2["shots"][1]["plate"].split(";")[0])      # where = the action: the plate uses the base place
        self.assertTrue(P2["shots"][1]["plate"].startswith("close view: a valley"))

    def test_gait_prompt_ground_line_and_sheet_failures(self):
        from PIL import ImageDraw
        def sheet(path, line=False, bad=False):
            im = Image.new("RGB", (800, 400), (255, 0, 255)); d = ImageDraw.Draw(im)
            for i in range(8):
                x, y = i % 4 * 200 + 100, i // 4 * 200 + 100; d.ellipse([x - 40 - (100 if bad and i == 1 else 0), y - 60, x + 40, y + 70], fill=(60, 40, 40))
                if line: d.rectangle([x - 90, y + 70, x + 90, y + 72], fill=(245, 245, 245))   # ground line below the feet
            im.save(path)
        from filmkit.cut import cells
        with tempfile.TemporaryDirectory() as tmp:
            sheet(tmp + "/l.png", line=True); self.assertEqual(cells.grid_ok(tmp + "/l.png"), [])      # the line is erased before the edge test
        mode = {"first": "line", "both": "bad"}
        class G(FakeGen):
            def image(self, tag, prompt, refs=(), size="16:9", **kw):
                FakeGen.calls.append((tag, prompt, [str(r) for r in refs]))
                if "sheet" in tag:
                    sheet(self.out / f"{tag}.png", bad=mode["cur"] == "both" or (mode["cur"] == "retry" and not tag.endswith("2"))); return self.out / f"{tag}.png"
                return super().image(tag, prompt, refs, size)
        B = "title: T\nseconds: 8\ncharacter: a small girl\n- Wide: a valley\n- The girl walks along the bridge\n- Close: she lifts the lantern (act: lifts it)\n"
        for cur in ("retry", "both"):
            mode["cur"] = cur
            with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", G):
                d = film(tmp, B); FakeGen.calls.clear()
                with redirect_stdout(io.StringIO()): rc = make.main([str(d), "--only", "keys"])
                pr = [c[1] for c in FakeGen.calls if c[0] == "gait_walk_sheet"][0]
                self.assertTrue(pr.startswith("Hand-painted anime watercolour look")); self.assertNotIn("background art", pr)
                self.assertIn("the same small girl", pr); self.assertIn("no ground line drawn", pr); self.assertNotIn("same ground line", pr)
                tags = [c[0] for c in FakeGen.calls]; m = json.loads((d / "manifest.json").read_text())
                if cur == "retry":
                    self.assertEqual(rc, 0); self.assertIn("gait_walk_sheet2", tags); self.assertIn("gait_walk", m["cycles"]); self.assertEqual(len(m["cycles"]["gait_walk"]["frames"]), 8)
                else:
                    self.assertNotEqual(rc, 0); self.assertNotIn("gait_walk", m["cycles"]); self.assertIn("s1_plate", m["images"]); self.assertIn("s3_cast", m["images"])
                    self.assertTrue((d / "art/s1_plate.png").is_file()); self.assertTrue((d / "art/char.png").is_file())
                    ok, msg = make.s_keys(d, make.load_plan(d), None); self.assertFalse(ok)
                    self.assertIn("gait_walk_sheet.png", msg); self.assertIn("gait_walk_sheet2.png", msg)

    def test_cast_plate_tag_refs_clip_suffix_and_free_rerun(self):
        B = "title: T\nseconds: 8\ncharacter: a small girl\n- Wide: a valley\n- Close: she lifts the lantern (act: lifts it)\n"
        vids = []
        class G(FakeGen):
            def video(self, tag, prompt, image=None, **k): vids.append((tag, prompt, str(image))); (self.out / f"{tag}.mp4").write_bytes(b"x")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", G), mock.patch.object(make.pops, "probe", return_value=(0, 0, 24.0)):
            d = film(tmp, B); FakeGen.calls.clear()
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            c = [x for x in FakeGen.calls if x[0] == "s2_cast"][0]; self.assertTrue(c[2][0].endswith("char.png"))
            self.assertNotIn("s2_plate", [x[0] for x in FakeGen.calls]); self.assertTrue((d / "art/s2_cast.png").is_file())
            n = len(FakeGen.calls)
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            self.assertEqual(len(FakeGen.calls), n)                                  # a re-run of keys makes no paid call
            ok, msg = make.s_clips(d, make.load_plan(d), None); self.assertTrue(ok, msg)
            self.assertEqual(vids[0][0], "s2_clip"); self.assertTrue(vids[0][2].endswith("s2_cast.png")); self.assertTrue(vids[0][1].endswith(make.CAST))

    def test_keys_manifest_cleanup_uses_the_whole_shot_id_with_underscore(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen), redirect_stdout(io.StringIO()):
            d = film(tmp)
            plan = json.loads((d / "plan.json").read_text()); plan["shots"][0]["id"] = "shot_1"
            (d / "plan.json").write_text(json.dumps(plan))
            m = json.loads((d / "manifest.json").read_text()); m["images"]["shot_1_cast"] = {"file": "art/shot_1_cast.png"}
            (d / "manifest.json").write_text(json.dumps(m))
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            m = json.loads((d / "manifest.json").read_text())
            self.assertNotIn("shot_1_cast", m["images"])
            self.assertIn("shot_1_plate", m["images"])

    def test_plan_stage_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp); self.assertFalse((d / "shots/open.js").exists()); self.assertTrue((d / "brief.md").exists())
            for f in ("plan.json", "timeline.json", "manifest.json", "shots/s1.js", "shots/s4.js"):
                self.assertTrue((d / f).is_file(), f)
            self.assertEqual(json.loads((d / "manifest.json").read_text())["helpers"], ["particles", "look", "auto", "verbs"])
            self.assertIn("_doc", json.loads((d / "plan.json").read_text()))
            (d / "shots/s2.js").write_text("// hand code\n")
            plan = json.loads((d / "plan.json").read_text()); plan["shots"][0]["camera"]["move"] = "pull"
            (d / "plan.json").write_text(json.dumps(plan)); m = json.loads((d / "manifest.json").read_text())
            m["extra"] = {"keep": 1}; (d / "manifest.json").write_text(json.dumps(m))
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--until", "plan"]), 0)
            self.assertEqual((d / "shots/s2.js").read_text(), "// hand code\n")
            self.assertIn('"pull"', (d / "shots/s1.js").read_text())     # untouched shot file follows plan.json
            self.assertEqual(json.loads((d / "manifest.json").read_text())["extra"], {"keep": 1})
            for f in d.rglob("*"):
                if f.is_file(): self.assertNotIn(str(ROOT), f.read_text(errors="ignore"), f)
            plan["shots"][1]["camera"]["move"] = "spin"; (d / "plan.json").write_text(json.dumps(plan))
            buf = io.StringIO()
            with redirect_stdout(buf): self.assertEqual(make.main([str(d), "--until", "plan"]), 1)
            self.assertIn("camera.move", buf.getvalue())

    def test_keys_with_mocked_gen(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp); FakeGen.calls.clear()
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            m = json.loads((d / "manifest.json").read_text())["images"]
            self.assertEqual(len(m), 4 + 4 + 4 + 4); self.assertEqual(m["s1_subj"]["fy"], 1)   # plates, subjects, mid, fg
            self.assertTrue((d / "review/keys.jpg").is_file()); self.assertTrue((d / "art/s1_subj.png").is_file())
            with Image.open(d / "art/s1_subj.png") as im: self.assertEqual(im.mode, "RGBA")
            subj = [c for c in FakeGen.calls if c[0] == "s1_subj_raw"][0]
            self.assertIn("magenta", subj[1]); self.assertTrue(subj[2][0].endswith("char.png"))
            n = len(FakeGen.calls)
            with redirect_stdout(io.StringIO()): make.main([str(d), "--only", "keys"])
            self.assertEqual(len(FakeGen.calls), n)                                   # idempotent: nothing re-generated
            (d / "art/s1_subj.png").unlink()                              # delete a bad png: redone from scratch
            with redirect_stdout(io.StringIO()): make.main([str(d), "--only", "keys"])
            self.assertEqual([c[0] for c in FakeGen.calls[n:]], ["s1_subj_raw"])
            pl = json.loads((d / "plan.json").read_text()); pl["shots"][0]["subject"] = None; (d / "plan.json").write_text(json.dumps(pl))
            mf = json.loads((d / "manifest.json").read_text()); mf["images"]["s1_sky"] = {"file": "art/sky.png"}; (d / "manifest.json").write_text(json.dumps(mf))
            with redirect_stdout(io.StringIO()): make.main([str(d), "--only", "keys"])   # a re-plan dropped s1's sprite
            im = json.loads((d / "manifest.json").read_text())["images"]
            self.assertNotIn("s1_subj", im); self.assertIn("s1_sky", im); self.assertIn("s2_subj", im)   # hand entries and other shots stay

    def test_render_refused_past_cap_and_rerun_is_up_to_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp); (d / "out").mkdir(exist_ok=True); (d / "out/renders.log").write_text("a\nb\n")
            ns = argparse.Namespace(force_render=False)
            ok, msg = make.s_render(d, make.load_plan(d), ns); self.assertFalse(ok); self.assertIn("renders used", msg)
            (d / "out/film.mp4").write_bytes(b"x")                # a re-run of plan must not make the film look stale
            with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), "--until", "plan"]), 0)
            ok, msg = make.s_render(d, make.load_plan(d), ns); self.assertTrue(ok); self.assertIn("skipped", msg)

    def test_clip_refused_past_video_cap(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp); p = make.load_plan(d); p["caps"]["video"] = 0.40; p["shots"][0]["clip"] = {"prompt": "it moves", "seconds": 4}
            (d / "art").mkdir(exist_ok=True); Image.new("RGB", (64, 36)).save(d / "art/s1_plate.png")
            (d / "cost.log").write_text("x\tveo3.1-fast\t0.30\tdone\ny\tgpt-image-2\t0.05\tdone\n")  # .30 + .14 > .40
            ok, msg = make.s_clips(d, p, None); self.assertFalse(ok); self.assertIn("refused", msg)
            self.assertEqual(make.spend(d), (0.05, 0.30))

    @unittest.skipIf(env.playwright() is None, "playwright not resolvable (set PW)")
    def test_sheet_from_placeholders_and_art(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen):
            d = film(tmp, "title: T\nseconds: 4\ncharacter: a fox\n- one\n- two\n")
            def sheet(*args):
                with redirect_stdout(io.StringIO()): self.assertEqual(make.main([str(d), *args]), 0)
                with Image.open(d / "review/sheet.jpg") as im: return ImageStat.Stat(im.convert("L"))
            st = sheet("--only", "sheet")                                  # no art at all: placeholders
            self.assertFalse((d / "art/s1_plate.png").exists()); self.assertGreater(st.mean[0], 30)
            self.assertGreater(st.stddev[0], 8)
            plan = json.loads((d / "plan.json").read_text())               # a prop: an extra keyed sprite that rises
            plan["shots"][0]["props"] = [{"name": "lamp", "prompt": "a paper lamp", "x": .3, "y": .5, "h": .1, "motion": "rise"}]
            (d / "plan.json").write_text(json.dumps(plan))
            st = sheet("--from", "plan", "--until", "sheet")               # with art
            self.assertEqual(json.loads((d / "manifest.json").read_text())["images"]["s1_lamp"]["fy"], .5)
            self.assertIn('"name": "lamp"', (d / "shots/s1.js").read_text())
            self.assertIn("s1_plate", (d / "manifest.json").read_text()); self.assertGreater(st.mean[0], 30)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:r=24:d=2",
                            "-pix_fmt", "yuv420p", str(d / "art/s1_clip.mp4")], check=True)       # the clip branch of auto.js
            m = json.loads((d / "manifest.json").read_text()); m["clips"]["s1_clip"] = {"file": "art/s1_clip.mp4", "fps": 24}
            (d / "manifest.json").write_text(json.dumps(m)); self.assertGreater(sheet("--only", "sheet").stddev[0], 8)

class Gen(unittest.TestCase):
    class Prov:
        sync = True                                       # _wait skips its poll-interval sleep
        def submit_image(self, *a): return "t"
        submit_video = submit_image
        def poll(self, t): return "done", "http://x/y", 0.01

    def test_inflight_marker(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g:
            g.return_value.content = b"png"; gn = genmod.Gen(provider=self.Prov(), out=tmp)
            mark = pathlib.Path(tmp) / "k.png.inflight"; mark.write_text("")
            with self.assertRaisesRegex(RuntimeError, "already in flight"): gn.image("k", "p")
            self.assertFalse((pathlib.Path(tmp) / "k.png").exists())                  # nothing was submitted or paid
            mark.unlink(); self.assertTrue(gn.image("k", "p").exists()); self.assertFalse(mark.exists())

    def test_resume_from_task_id(self):
        calls = []
        class P(self.Prov):
            def submit_image(self, *a): calls.append("submit"); return "task9"
            def poll(self, t): calls.append(t); return "done", "http://x/y", 0.01
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g, mock.patch.object(genmod.time, "sleep"):
            g.return_value.content = b"png"; gn = genmod.Gen(provider=P(), out=tmp); d = pathlib.Path(tmp)
            (d / "k.png.inflight").write_text("task7")                 # a killed run left its task id
            self.assertTrue(gn.image("k", "p").exists()); self.assertEqual(calls, ["task7"])   # polled, not resubmitted
            self.assertEqual(len(gn.log.read_text().splitlines()), 1); self.assertFalse((d / "k.png.inflight").exists())
            gn.image("k", "p"); self.assertEqual(len(gn.log.read_text().splitlines()), 1)   # one cost row, never two

    def test_marker_gets_task_id_at_submit(self):
        seen = []
        class P(self.Prov):
            def submit_image(self, *a): return "task5"
            def poll(self, t): seen.append((pathlib.Path(tmp) / "k.png.inflight").read_text()); return "done", "http://x/y", 0.01
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g, mock.patch.object(genmod.time, "sleep"):
            g.return_value.content = b"png"; genmod.Gen(provider=P(), out=tmp).image("k", "p"); self.assertEqual(seen, ["task5"])

    def test_timeout_keeps_marker_and_resume_past_cap_no_double_record(self):
        class P(self.Prov):
            def poll(self, t): return "pending", None, None
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g, mock.patch.object(genmod.time, "sleep"):
            g.return_value.content = b"png"; d = pathlib.Path(tmp); mk = d / "k.png.inflight"
            clk = iter(range(0, 10**6, 100))
            with mock.patch.object(genmod.time, "time", side_effect=lambda: next(clk)), self.assertRaisesRegex(RuntimeError, "timeout"):
                genmod.Gen(provider=P(), out=tmp).image("k", "p")
            self.assertEqual(mk.read_text(), "t")                                      # live task: marker kept
            gn = genmod.Gen(provider=self.Prov(), out=tmp, cap=0.01)                   # resume is paid already: past the cap
            (d / "cost.log").write_text("a\tm\t5\tdone\n"); self.assertTrue(gn.image("k", "p").exists()); self.assertFalse(mk.exists())
            mk.write_text("t2 recorded"); (d / "k.png").unlink()                        # died after _record, before download
            n = len(gn.log.read_text().splitlines()); gn.image("k", "p"); self.assertEqual(len(gn.log.read_text().splitlines()), n)

    def _gn(self, prov, tmp, **kw): return genmod.Gen(provider=prov, out=tmp, **kw)

    def test_submit_timeout_keeps_marker_refusal_frees_it(self):   # M2 row 1
        for exc, kept in ((genmod.requests.ReadTimeout("slow"), True), (KeyboardInterrupt(), True),
                          (genmod.Refused("HTTP 400"), False), (genmod.requests.ConnectTimeout("x"), False)):
            class P(self.Prov):
                def submit_image(self, *a): raise exc
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(BaseException): self._gn(P(), tmp).image("k", "p")
                self.assertEqual((pathlib.Path(tmp) / "k.png.inflight").exists(), kept)

    def test_resume_skips_video_cap_when_task_id_marker(self):   # M2 row 2
        with tempfile.TemporaryDirectory() as tmp:
            f = pathlib.Path(tmp); (f / "art").mkdir(); (f / "art/s1_plate.png").write_bytes(b"x")
            (f / "manifest.json").write_text('{"clips": {}}'); (f / "cost.log").write_text("a\tveo3\t9\tdone\n")
            (f / "art/s1_clip.mp4.inflight").write_text("task3")
            seen = []
            class G:
                def __init__(self, **k): pass
                def video(self, tag, *a, **k): seen.append(tag); (f / "art/s1_clip.mp4").write_bytes(b"v"); return f
            p = {"caps": {"total": 1, "video": 0.01}, "shots": [{"id": "s1", "clip": {"prompt": "x"}}]}
            with mock.patch.object(make, "Gen", G), mock.patch.object(make, "video_cost", return_value=9.0), \
                 mock.patch.object(make.pops, "probe", return_value=(0, 0, 24.0)):
                ok, msg = make.s_clips(f, p, None)
            self.assertTrue(ok, msg); self.assertEqual(seen, ["s1_clip"])

    def test_missing_task_is_failed_and_marker_cleared(self):   # M2 row 3
        r = mock.Mock(status_code=404)
        with mock.patch.object(genmod.requests, "get", return_value=r), mock.patch.object(genmod, "load_key", return_value="k"):
            self.assertEqual(genmod.ApiMart().poll("gone")[0], "failed")
            r.status_code = 200; r.json.return_value = {"data": None}; self.assertEqual(genmod.ApiMart().poll("gone")[0], "failed")
        class P(self.Prov):
            def poll(self, t): return "failed", None, None
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.time, "sleep"):
            (pathlib.Path(tmp) / "k.png.inflight").write_text("old")
            with self.assertRaisesRegex(RuntimeError, "failed"): self._gn(P(), tmp).image("k", "p")
            self.assertFalse((pathlib.Path(tmp) / "k.png.inflight").exists())

    def test_transient_poll_http_errors_retry_instead_of_failing_paid_task(self):
        r429 = mock.Mock(status_code=429); r429.json.return_value = {"error": "rate limited"}
        r503 = mock.Mock(status_code=503); r503.json.return_value = {"error": "backend"}
        bad = mock.Mock(status_code=200); bad.json.side_effect = ValueError("not json")
        done = mock.Mock(status_code=200); done.json.return_value = {
            "data": {"status": "completed", "result": {"images": [{"url": "data:image/png;base64,cG5n"}]}, "cost": 0.01}}
        post = mock.Mock(status_code=200); post.json.return_value = {"data": [{"task_id": "t1"}]}
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(genmod, "load_key", return_value="k"), \
             mock.patch.object(genmod.requests, "post", return_value=post), \
             mock.patch.object(genmod.requests, "get", side_effect=[r429, r503, bad, done]), \
             mock.patch.object(genmod.time, "sleep"):
            dest = genmod.Gen(out=tmp).image("k", "p")
            self.assertEqual(dest.read_bytes(), b"png")
            self.assertFalse((pathlib.Path(tmp) / "k.png.inflight").exists())

    def test_cost_row_before_recorded_and_no_dup_on_resume(self):   # M2 row 4
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g, mock.patch.object(genmod.time, "sleep"):
            g.return_value.content = b"png"; d = pathlib.Path(tmp); gn = self._gn(self.Prov(), tmp)
            order = []
            real = gn._mark; gn._mark = lambda m, t: (order.append(("mark", t, gn.log.exists())), real(m, t))
            gn.image("k", "p"); self.assertIn(("mark", "t recorded", True), order)          # row already on disk when "recorded" is set
            self.assertIn("t", gn.log.read_text().split("\t")[3].split())                    # task id in the note
            (d / "k.png").unlink(); (d / "k.png.inflight").write_text("t")                  # killed between row and marker
            gn.image("k", "p"); self.assertEqual(len(gn.log.read_text().splitlines()), 1)

    def test_second_poller_refused_and_tmp_unique(self):   # M2 row 5
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp); (d / "k.png.inflight").write_text("t"); (d / "k.png.inflight.poll").write_text(str(os.getpid()))
            with self.assertRaisesRegex(RuntimeError, "already being polled"): self._gn(self.Prov(), tmp).image("k", "p")
            self.assertEqual((d / "k.png.inflight").read_text(), "t")                         # the live run's marker untouched
            (d / "k.png.inflight.poll").write_text("999999999")                              # dead owner: taken over
            with mock.patch.object(genmod.requests, "get") as g, mock.patch.object(genmod.time, "sleep"):
                g.return_value.content = b"png"; self.assertTrue(self._gn(self.Prov(), tmp).image("k", "p").exists())
            m = d / "z.inflight"; genmod.Gen._mark(m, "a"); self.assertEqual(list(d.glob("z.inflight.tmp*")), [])

    def test_parallel_cap_reserved(self):   # M2 row 9: a call in flight holds its estimate against the cap
        inner = []
        class P(self.Prov):
            def submit_image(s, *a):
                if not inner:                                   # a second call arrives while the first is submitting
                    inner.append(1)
                    with self.assertRaisesRegex(RuntimeError, "spend cap"): gn.image("b", "p", est=0.1)
                return "t"
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g, mock.patch.object(genmod.time, "sleep"):
            g.return_value.content = b"png"; gn = self._gn(P(), tmp, cap=0.15); gn.image("a", "p", est=0.1)
        self.assertEqual(inner, [1])

    def test_download_http_error_not_cached(self):   # M2 row 7
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(genmod.requests, "get") as g, mock.patch.object(genmod.time, "sleep"):
            g.return_value.raise_for_status.side_effect = genmod.requests.HTTPError("403")
            with self.assertRaises(genmod.requests.HTTPError): self._gn(self.Prov(), tmp).image("k", "p")
            self.assertFalse((pathlib.Path(tmp) / "k.png").exists())

    def test_clothing_noun_not_verb_and_ly_nouns(self):   # M2 rows 6, 8
        c = "the girl in the blue dress"
        self.assertEqual(make.pose_of("the girl in the blue dress waves by the river", c).split()[0], "waves")
        self.assertEqual(make.pose_of("the girl in the blue dress waves by the river", c), "waves")
        self.assertIn("lily", make.pose_of("the girl holds a lily", "the girl"))
        self.assertEqual(make.pose_of("the boy sadly", "the boy"), "standing")

    def test_plate_pose_edges(self):
        c = "the boy in the red coat"
        self.assertEqual(make.pose_of("the boy in the red coat waves to the crowd by the gate", c).split()[0], "waves")
        s = make.setting_of("the boy in the red coat waves to the crowd by the gate", c); self.assertIn("by the gate", s); self.assertNotIn("red coat", s)
        self.assertIn("wet grass", make.setting_of("the fox sniffs the wet grass near the stone wall", "the fox"))
        self.assertEqual(make.pose_of("the boy sadly", c), "standing")

    def test_kite_brief_no_orphaned_verbs(self):
        sh = make.parse_brief(KITE)["shots"]
        for x in sh:
            self.assertNotRegex(x["plate"], r"\bthe (runs|walks|looks|laughs|alone)\b"); self.assertNotIn("holding a paper kite", x["plate"].split(";")[0])
        self.assertIn("up the meadow path towards the pine tree", sh[1]["plate"])
        self.assertEqual(sh[1]["subject"]["prompt"].split("pose: ")[1], "runs"); self.assertEqual(sh[6]["subject"]["prompt"].split("pose: ")[1], "standing")

    def _review(self, shots, tl_in, fl, light, jl=0.9, fps=6):
        tl = {"shots": [{"id": i, "start": k * 2.0, "end": k * 2.0 + 2, "in": {"type": t}} for k, (i, t) in enumerate(tl_in)]}
        st = lambda *a: {"luma": 0.3, "sat": 0.3, "a": 0, "b": 0, "black": 0, "white": 0}
        jump = iter([{**st(), "luma": 0.9}] * 9); segs = [st(), {**st(), "luma": jl}, st(), st()]
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "run") as r, mock.patch.object(make, "probe", return_value="12"), \
             mock.patch.object(make, "nframes", return_value=12), mock.patch.object(make.timeline, "load", return_value=tl), \
             mock.patch.object(make.pops, "analyse", return_value={"flags": fl}), mock.patch.object(make.continuity, "seg_stats", side_effect=segs[:len(tl_in)]), \
             mock.patch.object(make, "spend", return_value=(0, 0)), mock.patch.object(make, "W"):
            r.return_value.returncode = 0; r.return_value.stderr = ""
            p = {"fps": fps, "seconds": 2.0, "caps": {"total": 1, "video": 1}, "shots": shots}
            f = pathlib.Path(tmp); (f / "out").mkdir(); (f / "out/film.mp4").write_text("")
            out = make.s_review(f, p, argparse.Namespace(ref=None))[1]
        return out
    def test_review_clip_moves_from_its_second_frame(self):   # cold run 5: frames 2-3 after a cut into a clip were flagged
        sh = lambda i, **k: {"id": i, "light": "day", "subject": {"motion": "breathe"}, **k}
        cuts = [("s1", "cut"), ("s2", "cut")]
        for t in (2.033, 2.067):   # the 1st and 2nd steps after the cut
            self.assertIn("pops PASS", self._review([sh("s1"), sh("s2", clip={"prompt": "x"})], cuts, [{"shot": "s2", "t": t}], "day", jl=0.3, fps=30))
        walk = {"id": "s2", "light": "day", "subject": {"motion": "walk"}}
        self.assertIn("pops FAIL", self._review([sh("s1"), walk], cuts, [{"shot": "s2", "t": 2.067}], "day", jl=0.3, fps=30))

    def test_review_gait_pops_and_planned_light(self):
        sh = lambda i, lt, m: {"id": i, "light": lt, "subject": {"motion": m}}
        out = self._review([sh("s1", "day", "walk"), sh("s2", "day", "breathe")], [("s1", "cut"), ("s2", "cut")], [{"shot": "s1", "t": 1.0}], "day")
        self.assertIn("pops PASS", out); self.assertIn("continuity FAIL", out)
        out = self._review([sh("s1", "day", "breathe"), sh("s2", "dusk", "breathe")], [("s1", "cut"), ("s2", "cut")], [{"shot": "s2", "t": 1.0}], "")
        self.assertIn("pops FAIL", out); self.assertIn("continuity FAIL", out)           # +0.6 luma: past 2x the limit
        dd = [sh("s1", "day", "breathe"), sh("s2", "dusk", "breathe")]; cuts = [("s1", "cut"), ("s2", "cut")]
        self.assertIn("continuity PASS", self._review(dd, cuts, [], "", jl=0.15))         # day->dusk, darker, bounded
        self.assertIn("continuity FAIL", self._review(dd, cuts, [], "", jl=0.45))         # brighter: against the plan
        out = self._review([sh("s1", "day", "walk"), sh("s2", "day", "breathe")], [("s1", "cut"), ("s2", "cut")], [{"shot": "s1", "t": 0.1}], "day")
        self.assertIn("pops FAIL", out)                                                    # a pop at the cut-in is not gait

    def test_planned_day_dusk_continuity_allows_palette_checks_luma_direction(self):
        sh = lambda i, lt: {"id": i, "light": lt, "subject": {"motion": "breathe"}}
        tl = {"shots": [{"id": "s1", "start": 0.0, "end": 2.0, "in": {"type": "cut"}},
                        {"id": "s2", "start": 2.0, "end": 4.0, "in": {"type": "cut"}}]}
        def run_rev(shots, segs):
            with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "run") as r, mock.patch.object(make, "probe", return_value="12"), \
                 mock.patch.object(make, "nframes", return_value=12), mock.patch.object(make.timeline, "load", return_value=tl), \
                 mock.patch.object(make.pops, "analyse", return_value={"flags": []}), mock.patch.object(make.continuity, "seg_stats", side_effect=segs), \
                 mock.patch.object(make, "spend", return_value=(0, 0)), mock.patch.object(make, "W"):
                r.return_value.returncode = 0; r.return_value.stderr = ""
                p = {"fps": 6, "seconds": 2.0, "caps": {"total": 2, "video": 1.8}, "shots": shots}
                f = pathlib.Path(tmp); (f / "out").mkdir(); (f / "out/film.mp4").write_text("")
                return make.s_review(f, p, argparse.Namespace(ref=None))[1]
        base = {"luma": 0.55, "sat": 0.30, "a": 0.0, "b": 0.0, "black": 0.10, "white": 0.90}
        dusk_ok = {"luma": 0.33, "sat": 0.55, "a": 31.45, "b": 10.0, "black": 0.05, "white": 0.59}   # a real film's deltas
        self.assertIn("continuity PASS", run_rev([sh("s1", "day"), sh("s2", "dusk")], [base, dusk_ok]))
        self.assertIn("continuity PASS", run_rev([sh("s1", "dusk"), sh("s2", "day")], [dusk_ok, base]))
        self.assertIn("continuity FAIL", run_rev([sh("s1", "dusk"), sh("s2", "day")], [base, dusk_ok]))  # darker on dusk->day
        self.assertIn("continuity FAIL", run_rev([sh("s1", "day"), sh("s2", "day")], [base, dusk_ok]))   # unplanned same-light jump

    def test_brief_parser_hyphen_objects_and_conflicting_time(self):
        # 1) Hyphen boundary guard: PLACE must not split "close-up" on "up"
        p_cu = make.pose_of("Close-up of the girl smiling", "the girl").lower()
        self.assertNotRegex(p_cu, r"close-(?!up)")
        self.assertIn("close-up", p_cu)
        # 2) Direct objects preserved after holds/flicks/pedals across "in her hand"
        p_tkt = make.pose_of("At noon the girl holds up in her hand a small rectangular paper train ticket", "a girl")
        self.assertIn("holds", p_tkt); self.assertIn("ticket", p_tkt); self.assertNotIn("At noon", p_tkt)
        p_brd = make.pose_of("The girl holds in her hand a tiny white paper bird by the lake", "a girl")
        self.assertIn("bird", p_brd); self.assertNotIn("lake", p_brd)
        # 3) Ridden/held objects and conflicting time-of-day stripped from empty plates
        self.assertNotIn("at noon", make.setting_of("a calm lake at noon", "a girl", lt="lighting: dusk: low violet and orange light"))
        self.assertIn("at dusk", make.setting_of("a river valley at dusk", "a girl", lt="lighting: evening: low amber light"))
        b = (
            "title: Paper Bird\nseconds: 20\n"
            "character: girl = a girl in a white blouse and yellow scarf\n"
            "character: boy = a boy in a red cap\n"
            "- Wide: A red steam train crosses a tall stone viaduct over a calm lake at noon.\n"
            "- Medium: The girl pedals her red-brown bicycle along the lakeside path at noon, the whole bicycle with both wheels in frame.\n"
            "- Close: At noon the girl holds up in her hand a small rectangular paper train ticket; it folds into a tiny white origami paper bird.\n"
            "- Close: At noon a close-up of the girl on her bicycle, her thumb flicks a shiny brass bicycle bell and she laughs, the bell large and sharp in the foreground.\n"
            "- Close: At dusk the boy in the red cap at the train window smiles as the small blue origami paper bird lands on his open palm, violet and orange sky. (clip: the blue paper bird lands on his palm and he smiles)\n"
        )
        sh = make.parse_brief(b)["shots"]
        self.assertNotIn("bicycle", sh[1]["plate"].split(";")[0])
        self.assertIn("along the lakeside path", sh[1]["plate"])
        self.assertIn("bicycle", sh[1]["subject"]["prompt"])
        self.assertNotIn("ticket", sh[2]["plate"]); self.assertNotIn("bird", sh[2]["plate"])
        self.assertIn("ticket", sh[2]["subject"]["prompt"])
        self.assertNotIn("close-", sh[3]["subject"]["prompt"])
        self.assertIn("bell", sh[3]["subject"]["prompt"]); self.assertEqual(sh[3]["subject"]["motion"], "ride")
        self.assertNotIn("bell", sh[3]["plate"]); self.assertNotIn("flicks", sh[3]["plate"])
        self.assertNotIn("at noon", sh[4]["plate"].lower()); self.assertIn("violet and orange sky", sh[4]["plate"])
        self.assertIn("smiles", sh[4]["plate"])

    def test_char_and_gait_sheets_honor_keys_model(self):
        from PIL import ImageDraw
        def sheet(path):
            im = Image.new("RGB", (800, 400), (255, 0, 255)); d = ImageDraw.Draw(im)
            for i in range(8):
                x, y = i % 4 * 200 + 100, i // 4 * 200 + 100
                d.ellipse([x - 40, y - 60, x + 40, y + 70], fill=(60, 40, 40))
            im.save(path)
        seen = {}
        class G(FakeGen):
            def image(self, tag, prompt, refs=(), size="16:9", **kw):
                seen[tag] = kw.get("model")
                if "sheet" in tag:
                    sheet(self.out / f"{tag}.png"); return self.out / f"{tag}.png"
                return super().image(tag, prompt, refs, size, **kw)
        B = "title: T\nseconds: 8\ncharacter: a girl\n- Wide: a valley\n- The girl walks along the bridge\n"
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", G):
            d = film(tmp, B)
            raw = json.loads((d / "plan.json").read_text())
            raw["keys"] = {"model": "wan2.7-image-pro"}
            (d / "plan.json").write_text(json.dumps(raw))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(make.main([str(d), "--only", "keys"]), 0)
            self.assertEqual(seen["char"], "wan2.7-image-pro")
            self.assertEqual(seen["gait_walk_sheet"], "wan2.7-image-pro")
            self.assertEqual((d / "art/char.png.key").read_text().splitlines()[1], "wan2.7-image-pro")
            self.assertEqual((d / "art/gait_walk_sheet.png.key").read_text().splitlines()[1], "wan2.7-image-pro")
            # Changing keys.model marks char.png stale without --redo
            raw["keys"]["model"] = "gpt-image-2.6-flare"
            (d / "plan.json").write_text(json.dumps(raw))
            ok, msg = make.s_keys(d, make.load_plan(d), argparse.Namespace(shots=None, redo=False, pick=None))
            self.assertFalse(ok); self.assertIn("char", msg)

    def test_route_pick_and_external_refs_hooks(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = film(tmp); p = make.load_plan(d)
            with mock.patch.object(make.estimate, "external_refs", return_value=[("s1", "chatgpt_art/s1.png")], create=True):
                ok, _ = make.s_report(d, p, argparse.Namespace(ref=None))
            self.assertTrue(ok)
            rep = (d / "REPORT.md").read_text()
            self.assertIn("## External art", rep); self.assertIn("- s1: chatgpt_art/s1.png", rep)
        seen = {}
        def fake_clip_plan(s, plan=None): seen["clip_plan"] = plan; return ({"model": "veo3.1-fast"}, 8, 0.6)
        def fake_q(tag, shot=None, plan=None): seen["q"] = plan; return []
        with mock.patch.object(make.route, "clip_plan", fake_clip_plan), mock.patch.object(make.pick, "questions_for", fake_q):
            make._clip_plan({"id": "s1"}, {"clips": {"model": "seedance-2.5"}})
            make._pick_questions("s1_plate", {"id": "s1"}, {"characters": {"girl": "g"}})
        self.assertEqual(seen["clip_plan"], {"clips": {"model": "seedance-2.5"}})
        self.assertEqual(seen["q"], {"characters": {"girl": "g"}})

    def test_cap_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            gn = genmod.Gen(provider=self.Prov(), out=tmp, cap_video=0.2)
            (pathlib.Path(tmp) / "cost.log").write_text("a\tveo3.1-fast\t0.14\tdone\nb\tgpt-image-2\t5\tdone\n")
            with self.assertRaisesRegex(RuntimeError, "video cap"):
                gn.video("v", "p", image="x.png", model="veo3.1-fast")

    def test_cap_float_sum_not_refused(self):                    # run 4: 3 x 0.14 = 0.42000000000000004 > 0.42
        with tempfile.TemporaryDirectory() as tmp:
            gn = genmod.Gen(provider=self.Prov(), out=tmp, cap_video=0.42)
            (pathlib.Path(tmp) / "cost.log").write_text("a\tveo3.1-fast\t0.14\tdone\nb\tveo3.1-fast\t0.14\tdone\n")
            try: gn.video("v", "p", image="x.png", model="veo3.1-fast", est=0.14)
            except Exception as e: self.assertNotIn("cap", str(e))

class Tiles(unittest.TestCase):
    def test_small_tile_one_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp); fr = np.full((64, 270, 480), 100, np.uint8)
            fr[30, 100:112, 200:212] = 255                                             # a 12 px tile, one frame
            fr[45, -6:, -24:] = 255  # bottom edge of a frame whose height is not divisible by eight
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "480x270",
                            "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p",
                            str(tmp / "v.mp4")], input=fr.tobytes(), check=True)
            (tmp / "t.json").write_text(json.dumps({"shots": [{"id": "a", "start": 0, "end": 64 / 30}]}))
            whole = pops.analyse(str(tmp / "v.mp4"), str(tmp / "t.json"))["flags"]
            tiled = pops.analyse(str(tmp / "v.mp4"), str(tmp / "t.json"), tiles=8)["flags"]
            self.assertEqual(whole, []); self.assertTrue(any(abs(f["frame"] - 30) <= 1 for f in tiled), tiled)
            self.assertIn(45, [f["frame"] for f in tiled])

class Env(unittest.TestCase):
    def test_relative_pw_in_film_subprocess(self):
        with tempfile.TemporaryDirectory(dir=".") as tmp:
            pw = pathlib.Path(tmp) / "playwright"
            film = pathlib.Path(tmp) / "film"
            film.mkdir()
            pw.mkdir()
            (pw / "package.json").write_text("{}")
            (pw / "index.js").write_text("module.exports = 42")
            with mock.patch.dict(os.environ, {"PW": os.path.relpath(pw)}):
                r = make.run(["node", "-p", "require(process.env.PW)"], film)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.strip(), "42")

    def test_doctor_reports_blank_or_empty_key_as_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = pathlib.Path(tmp); (h / "secrets").mkdir()
            key = h / "secrets" / "apimart_api_key"; key.write_text("  \n"); os.chmod(key, 0o600)
            with mock.patch.dict(os.environ, {"HOME": str(h), "GEN_API_KEY": "   "}), \
                 mock.patch.object(env, "playwright", return_value=None), \
                 mock.patch.object(env, "inter_font", return_value=(True, "x")):
                detail = dict((n, (ok, det)) for n, ok, det in env.doctor())["api key"]
                self.assertEqual(detail, (False, "missing"))

    def test_playwright_ignores_corrupt_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp); cache = tmp / "pw"; cache.write_bytes(b"\xff\xfe")
            pw = tmp / "node_modules" / "playwright"; pw.mkdir(parents=True); (pw / "package.json").write_text("{}")
            with mock.patch.object(env, "CACHE", cache), mock.patch.object(env, "_sh", return_value=str(pw / "index.js")), \
                 mock.patch.dict(os.environ, {}, clear=True):
                self.assertEqual(env.playwright(), pw)
            self.assertEqual(cache.read_text(), str(pw))

    def test_playwright_found_without_pw(self):
        if env.playwright() is None: self.skipTest("no playwright on this machine")
        r = subprocess.run([sys.executable, "-c", "from filmkit import env; print(env.playwright())"], cwd=ROOT,
                           capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "PW"})
        self.assertNotEqual(r.stdout.strip(), "None", r.stderr)


def test_named_character_id_in_beat_keeps_its_pose_and_motion():
    # "Mira walks ..." with `character: mira = a girl ...`: the id names the figure, so the sprite walks instead of standing
    for b in ("character: mira = a girl in a green coat\ncharacter: tom = an old fisherman\n",
              "character: mira = a girl in a green coat\n"):
        sh = make.parse_brief("title: T\nseconds: 8\n" + b + "- Wide: a harbour town at noon.\n- Medium: Mira walks along the quay.\n")["shots"]
        assert sh[1]["subject"]["motion"] == "walk", sh[1]
        assert "pose: walks" in sh[1]["subject"]["prompt"], sh[1]
        assert "Mira" not in sh[1]["plate"] and "walks" not in sh[1]["plate"], sh[1]["plate"]


def test_plate_keeps_setting_words_the_character_description_shares():
    # "an old lighthouse keeper with a white beard": only "keeper" (and "beard") name the figure, so the plate keeps the lighthouse
    b = ("character: keeper = an old lighthouse keeper with a short white beard, a navy knit cap\n"
         "- Wide: A small red and white lighthouse on a rocky island at dusk.\n"
         "- Medium: The keeper climbs the stairs inside the lighthouse. (who: keeper)\n")
    s1 = make.parse_brief(b)["shots"][0]["plate"]
    assert "white lighthouse on a rocky island" in s1, s1


def test_shot_without_a_time_word_keeps_the_light_before_it():
    # its plate says "same place and light as" the dusk shot, so the reader's checklist must not say day
    b = ("- Wide: A lighthouse on a rocky island at dusk.\n- Medium: Waves break on the rocks.\n"
         "- Wide: At noon gulls circle the lighthouse.\n- Medium: A boat drifts past.\n")
    assert [s["light"] for s in make.parse_brief(b)["shots"]] == ["dusk", "dusk", "day", "day"]


def test_its_does_not_put_a_person_in_the_shot():
    # "a boat with its own lamp": "its" is the boat, so a shot about the boat has no keeper sprite
    b = ("character: keeper = an old lighthouse keeper in a yellow raincoat\n"
         "- Wide: The keeper stands by the lighthouse at dusk.\n- Medium: At night a small boat with its own lamp rocks on the waves.\n"
         "- Wide: Waves break around it.\n")
    sh = make.parse_brief(b)["shots"]
    assert sh[0]["subject"] and not sh[1]["subject"] and not sh[2]["subject"], sh
    assert "small boat with its own lamp" in sh[1]["plate"], sh[1]["plate"]
    pg = make.parse_brief("character: a king penguin\n- Wide: The penguin stands on the ice.\n- Medium: It waves its flipper.\n")["shots"]
    assert all(x["subject"] for x in pg), pg   # an animal named by a role word keeps "It"
    fox = make.setting_of("The fox waves its tail by the river.", "a small red fox")
    assert "its tail" not in fox, fox

PAPER = ("title: Paper\nseconds: 20\ncharacter: keeper = an old lighthouse keeper with a short white beard, a navy knit cap and a yellow raincoat\n"
         "- Wide: A small red and white lighthouse on a rocky island at dusk, layered paper waves around it.\n"
         "- Medium: The keeper climbs the spiral stairs inside the lighthouse holding a lantern. (who: keeper)\n"
         "- Wide: At night the lighthouse beam sweeps across the dark paper sea. (who: none)\n")
TWO = ("title: Two\nseconds: 20\ncharacter: mira = a girl in a green coat\ncharacter: tom = an old fisherman with a grey beard\ncharacter: pip = a small brown dog\n")

class OpenFaults(unittest.TestCase):
    """The 2026-11-29 papercut look faults (CHANGELOG v0.9.3), offline."""
    def test_interior_beat_plate_is_the_interior(self):
        sh = make.parse_brief(PAPER)["shots"]; p = sh[1]["plate"]
        self.assertIn("stairs", p); self.assertIn("inside of the lighthouse", p); self.assertNotIn("same place", p); self.assertNotIn("rocky island", p)
        self.assertIn("rocky island", sh[0]["plate"]); self.assertIn("same place", sh[2]["plate"])
    def test_outdoor_plates_unchanged_vs_main(self):
        want = json.loads((ROOT / "tests/fixtures/plates_main_408907e.json").read_text())   # plate+light of KITE and BRIEF on main 408907e
        got = [[s["plate"], s["light"]] for b in (KITE, BRIEF) for s in make.parse_brief(b)["shots"]]
        self.assertEqual(got, want)
    def test_dawn_light_not_day_and_inherited(self):
        sh = make.parse_brief("title: D\nseconds: 12\ncharacter: a fox\n- Wide: At dawn a misty meadow.\n- Medium: The fox trots along the fence.\n- Wide: At noon the meadow shines.\n")["shots"]
        self.assertEqual([s["light"] for s in sh], ["dawn", "dawn", "day"]); self.assertIn("dawn", sh[0]["plate"])
    def test_outdoor_inside_phrases_unchanged_vs_main(self):
        want = json.loads((ROOT / "tests/fixtures/plates_outdoor_phrases_408907e.json").read_text())   # plates of 12 outdoor beats on main 408907e
        for beat, plates in want.items():
            with self.subTest(beat=beat):
                got = [s["plate"] for s in make.parse_brief("title: T\nseconds: 10\ncharacter: a girl in a red coat\n- Wide: a harbour town at noon.\n- Medium: " + beat + "\n")["shots"]]
                self.assertEqual(got, plates)
    def test_interior_plate_shapes_and_real_prompt(self):
        from filmkit import estimate
        for beat, ok in (("The keeper climbs stairs inside the lighthouse.", "the inside of the lighthouse, stairs"), ("Inside the lighthouse the keeper climbs the stairs.", "the inside of the lighthouse, the stairs"),
                         ("Inside the mill she finds a ladder.", "the inside of the mill, a ladder")):
            with self.subTest(beat=beat):
                p = make.parse_brief(PAPER.split("- Medium")[0] + "- Medium: " + beat + " (who: keeper)\n")["shots"][1]["plate"]
                self.assertIn(ok, p); self.assertNotRegex(p, r"(?i)keeper|\bshe\b|rocky island")
        P = make.parse_brief(PAPER); s2 = P["shots"][1]; jobs = {t: pr for t, pr, *_ in estimate.key_jobs(P, {"s2"})}
        self.assertEqual(list(jobs), ["s2_plate", "s2_subj"]); self.assertIsNone(s2["fg"]); self.assertNotIn("must_show", s2)   # no outdoor foreground, no "lighthouse" scenery
        self.assertIn("dusk light through the windows", jobs["s2_plate"]); self.assertNotIn("establishing", jobs["s2_plate"])
    def test_interior_first_beat_is_not_the_anchor(self):
        sh = make.parse_brief("title: T\nseconds: 10\ncharacter: a girl in a red coat\n- Medium: The girl sits inside the cottage by the fire.\n- Wide: a green hill above the sea.\n")["shots"]
        self.assertNotIn("inside", sh[1]["plate"]); self.assertIn("inside", sh[0]["plate"])
    def test_dawn_word_not_a_character_id_and_beat_beats_style(self):
        sh = make.parse_brief("title: T\nseconds: 10\nstyle: night colours\ncharacter: dawn = a girl in a red coat\ncharacter: tom = a man\n- Wide: a hill.\n- Medium: Dawn walks along the path. (who: dawn)\n")["shots"]
        self.assertEqual(sh[1]["light"], "dusk")      # the style line says night; "Dawn" is a name, not a time
        self.assertNotIn("lighting", sh[1]); self.assertIn("same place and light as: a hill", sh[1]["plate"])   # nor a lighting override
        sh = make.parse_brief("title: T\nseconds: 10\ncharacter: dawn = a girl in a red coat\ncharacter: tom = a man\n- Wide: a hill at noon.\n- Medium: Dawn walks along the path at noon. (who: dawn)\n")["shots"]
        self.assertEqual(sh[1]["light"], "day"); self.assertNotIn("lighting", sh[1])
        self.assertIn("along the path at noon; same place and light as: a hill at noon", sh[1]["plate"])
        sh = make.parse_brief("title: T\nseconds: 10\nstyle: night colours\n- Wide: A hill at sunrise.\n")["shots"]; self.assertEqual(sh[0]["light"], "dawn")
    def test_no_character_id_in_any_empty_plate(self):
        beats = ["Mira walks along the quay past the boats.", "Mira's lantern swings on the quay as Tom waves from the boat.", "mira and tom and pip sit on the pier.",
                 "the harbour wall where Tom mends nets near Pip.", "Pip barks at the gulls over the harbour. (who: pip)", "Mira and Tom row out across the bay. (who: mira)",
                 "Tom, Mira and Pip stand at the Mira Point lighthouse.", "at Tom's Landing the boats rest. (who: mira, tom)", "the fisherman and the dog by the lighthouse.",
                 "She smiles at the water by the old pier.", "Mira and Tom.", "Tom and Pip row out across the bay.", "Mira, Tom and Pip."]
        FWS = set("the a an and or of in on at by to with into across from as out his her their its near past over under along through beside while where who that then".split())
        for pre in ("", "- Wide: a quiet harbour town at dawn.\n- Medium: Mira walks past the boats.\n"):
            for b in beats:
                for s in make.parse_brief(TWO + pre + "- Medium: " + b + "\n")["shots"]:
                    if not s["plate"].startswith("empty background"): continue
                    t = s["plate"].split("added later): ", 1)[1]
                    with self.subTest(beat=b, pre=bool(pre), shot=s["id"]):
                        self.assertIsNone(re.search(r"(?i)\b(?:mira|tom|pip|girl|fisherman|dog)\b", t), t)
                        self.assertNotIn(re.findall(r"[A-Za-z]+", t)[-1].lower(), FWS, t)      # no orphaned determiner or conjunction at the end
                        self.assertTrue(any(len(w) >= 3 and w.lower() not in FWS for w in re.findall(r"[A-Za-z]+", t)), t)
    def test_scrub_leaves_no_verb_fragment(self):
        ch = {"mira": "a woman in a coat", "tom": "an old man"}
        for t, want in (("the harbour wall where Mira mends nets", "the harbour wall"), ("Tom and Mira stand at Point lighthouse", "at Point lighthouse"),
                        ("at the window Mira sees", "at the window"), ("Mira runs", ""), ("close view: Mira wave", ""), ("Tom stands by the lighthouse", "by the lighthouse"), ("a bay", "a bay")):   # "" = a bare word left: the caller falls back to the base place
            with self.subTest(t=t): self.assertEqual(make.scrub(t, ch), want)
        self.assertEqual(make.scrub("Mira and Tom", ch), ""); self.assertEqual(make.scrub("the old Tom's landing stage", ch), "the old landing stage")
        sh = make.parse_brief("title: T\nseconds: 10\ncharacter: mira = a woman in a coat\ncharacter: tom = an old man\n- Wide: a harbour town at noon.\n- Medium: Mira runs. (who: mira)\n")["shots"]
        self.assertIn("a harbour town at noon", sh[1]["plate"]); self.assertNotRegex(sh[1]["plate"], r"(?i)\bruns\b|mira")
        two = make.parse_brief("title: T\nseconds: 10\ncharacter: mira = a woman in a coat\ncharacter: tom = an old man\n- Wide: a bay.\n- Medium: Tom stands by the lighthouse.\n")["shots"]
        self.assertTrue(two[0]["plate"].endswith(": a bay"), two[0]["plate"]); self.assertIn(": by the lighthouse", two[1]["plate"])   # a one-noun place in a several-character brief is kept
    def test_act_keyframe_and_head_nouns_survive_scrub(self):
        two = "title: T\nseconds: 10\ncharacter: girl = a girl about ten years old\ncharacter: boy = a small boy made of tin\n- Wide: a bay.\n- Close: The girl and the boy wave on the pier of the bay. (act: they wave)\n"
        pl = make.parse_brief(two)["shots"][1]["plate"]; self.assertIn("the pier of the bay", pl); self.assertNotIn("The and", pl)   # act keyframe: nothing scrubbed
        self.assertEqual(make.scrub("a pier of the bay made of tin", {"girl": "a girl about ten years old", "boy": "a small boy made of tin"}), "a pier of the bay made of tin")

    def test_depth_mid_overlap_lateral_and_close_look(self):
        from filmkit import estimate
        b = ("title: T\nseconds: 15\ncharacter: a small red fox\n"
             "- Medium: The fox stands by the river bank.\n"
             "- Close: The fox blinks in the sun.\n"
             "- Medium: The fox rests inside the cottage.\n")
        p = make.parse_brief(b); s1, s2, s3 = p["shots"]
        self.assertTrue(s1["mid"] and s1["mid"]["side"] != s1["fg"]["side"])
        self.assertIn("isolated on a plain background, no characters", s1["mid"]["prompt"])
        self.assertEqual(s1["fg"]["overlap"], 0.12)
        self.assertIn(s1["camera"]["move"], ("pan-left", "pan-right", "drift"))
        self.assertIn(("s1_mid", "16:9", True), [(t, sz, k) for t, _, sz, k in estimate.key_jobs(p, {"s1"})])
        self.assertIsNone(s2["fg"]); self.assertIsNone(s2["mid"]); self.assertEqual(s2["subject"]["motion"], "look")
        self.assertIsNone(s3["mid"]); self.assertIsNone(s3["fg"])
        self.assertEqual(make.check_plan(p), [])
        s1["props"] = [{"name": "mid", "prompt": "a stone", "x": .5, "y": .9, "h": .2, "motion": "still"}]
        self.assertTrue(any("mid" in e for e in make.check_plan(p)))


if __name__ == "__main__":
    unittest.main()
