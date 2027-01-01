"""Offline tests for filmkit.loop: mocked generator/reader/gate/ffmpeg, no paid calls, no network."""
import argparse, io, json, os, pathlib, subprocess, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from filmkit import __main__ as filmkit_main, estimate, loop, make, stale
from filmkit.gen import pick

BRIEF = (
    "title: Loop Test\nseconds: 8\ncharacter: a small red fox in a blue scarf\nsound: wind\n"
    "- Wide: a misty valley at dusk, a stone bridge\n"
    "- Medium: the fox stops beside a dark tunnel\n"
)

BRIEF_CLIP = (
    "title: Clip Loop Test\nseconds: 8\ncharacter: a small girl in a yellow coat\nsound: wind\n"
    "- Wide: a sunny hill, a tall pine\n"
    "- Close: she waves (act: she waves her hand and smiles)\n"
)
class FakeGen:
    calls = []; models = {}
    def __init__(self, **kw):
        self.out = pathlib.Path(kw["out"])
        self.log = self.out.parent / "cost.log"
    def image(self, tag, prompt, refs=(), size="16:9", **kw):
        FakeGen.calls.append(tag); FakeGen.models[tag] = kw.get("model")
        dest = self.out / f"{tag}.png"
        if dest.exists():
            return dest
        if tag.endswith("_raw") or tag == "char" or "_raw_" in tag:
            im = Image.new("RGB", (200, 200), (255, 0, 255))
            im.paste((200, 60, 30), (60, 40, 140, 190))
        else:
            im = Image.new("RGB", (320, 180), (90, 140, 200))
        im.save(dest)
        with open(self.log, "a") as fh:
            fh.write(f"{tag}\tgpt-image-2\t0.01\tdone\n")
        return dest
    def video(self, tag, prompt, image=None, **kw):
        FakeGen.calls.append(tag)
        dest = self.out / f"{tag}.mp4"
        dest.write_bytes(b"mp4")
        with open(self.log, "a") as fh:
            fh.write(f"{tag}\tveo3.1-fast\t0.14\tdone\n")
        return dest
def _make_film(tmp, brief=BRIEF):
    b = pathlib.Path(tmp) / "brief.md"
    b.write_text(brief)
    d = pathlib.Path(tmp) / "film"
    with redirect_stdout(io.StringIO()):
        filmkit_main.new(str(d), brief=str(b))
    return d
def _ok_judge(image, questions):
    return [("readable" not in q and "people or animals" not in q) for q in questions]
def run(d, **kw):
    with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "stub"}), redirect_stdout(io.StringIO()):
        return loop.run_loop(d, **kw)
class TestLoop(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        for m in (mock.patch.object(make, "Gen", FakeGen), mock.patch.object(pick, "command_judge", return_value=_ok_judge)):
            m.start(); self.addCleanup(m.stop)
        FakeGen.calls.clear()
    def film(self, brief=BRIEF): return _make_film(tempfile.mkdtemp(dir=self.tmp.name), brief)
    def test_dispatch_dry_and_plan_stage(self):
        d, buf = self.film(), io.StringIO()
        with redirect_stdout(buf): self.assertEqual(filmkit_main.main(["loop", str(d), "--dry"]), 0)
        self.assertIn("[dry] pending:", buf.getvalue()); self.assertIn("[plan] would run", buf.getvalue())
        self.assertEqual(run(d, stage="plan"), 0)
        self.assertEqual((d / "loop.log").read_text().splitlines()[-1].split("\t"), ["plan", "0.0000", "1", "pass"])
        p = json.loads((d / "plan.json").read_text()); p["caps"]["total"] = 0.001; (d / "plan.json").write_text(json.dumps(p))
        self.assertEqual(run(d, stage="plan"), 1)
        self.assertTrue((d / "loop.log").read_text().splitlines()[-1].split("\t")[3].startswith("fail:"))
        with redirect_stdout(io.StringIO()): self.assertEqual(filmkit_main.main(["loop", str(d), "--dry"]), 1)
        p["caps"]["total"] = 1.0; p["shots"][0]["camera"]["move"] = "spin"; (d / "plan.json").write_text(json.dumps(p))
        with redirect_stdout(io.StringIO()): self.assertEqual(filmkit_main.main(["loop", str(d), "--dry"]), 1)
    def test_brief_possessive_and_caps(self):
        b = "title: T\nseconds: 8\ncaps: total 4, video 3\ncharacter: a small girl in a red coat\n- the girl's hand reaches for the gate by the river\n- a quiet hill at dusk\n"
        p = make.parse_brief(b); self.assertEqual(p["caps"], {"total": 4.0, "video": 3.0, "renders": 2})
        self.assertIn("gate by the river", p["shots"][0]["plate"]); self.assertEqual(make.parse_brief(BRIEF)["caps"]["video"], 1.8)
        with self.assertRaises(ValueError): make.parse_brief("title: T\ncaps: lots\n- a hill")
        pc = make.parse_brief(BRIEF_CLIP); pc["caps"]["video"] = 0.01
        self.assertRegex(" ".join(make.check_plan(pc)), r"clips cost \$0\.\d\d, more than caps\.video \$0\.01")
    def test_null_keys_plan_uses_default_k(self):
        d = self.film()
        p = json.loads((d / "plan.json").read_text()); p["keys"] = None; (d / "plan.json").write_text(json.dumps(p))
        self.assertEqual(run(d, stage="plan"), 0)
        self.assertEqual(json.loads((d / "plan.json").read_text()).get("keys"), None)   # default k stays in memory, not written
        self.assertEqual((d / "loop.log").read_text().splitlines()[-1].split("\t"), ["plan", "0.0000", "1", "pass"])
        plan = json.loads((d / "plan.json").read_text())
        self.assertEqual(loop._redo_tags(d, plan, "s2", ["no tunnel"]), ["s2_plate"])
        written = json.loads((d / "plan.json").read_text())
        self.assertIn("s2_plate", written["keys"]["models"]); self.assertNotIn("k", written["keys"])
    def test_default_judge_and_k(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with loop._with_judge(): self.assertEqual(os.environ["FILMKIT_JUDGE"], loop.DEFAULT_JUDGE)
            self.assertNotIn("FILMKIT_JUDGE", os.environ)
        self.assertEqual(pick.shot_k(loop._default_k({"shots": [{"id": "s1"}]}), "s1"), 2)
        self.assertEqual(loop._default_k({"keys": {"k": 3}})["keys"]["k"], 3)
    def test_checklist_parse_and_reader(self):
        cl = loop.shot_checklist(make.parse_brief(BRIEF))
        self.assertIn("stone bridge", "\n".join(cl["s1"])); self.assertIn("occluder/fg:", "\n".join(cl["s2"]))
        raw = 'noise {"x": 1}\n```json\n{"findings": {"s1": {"pass": true}, "s2": {"pass": false, "issues": ["no tunnel"]}}}\n```'
        r = loop.parse_findings(raw, ["s1", "s2", "s3"])
        self.assertEqual((r["s1"]["pass"], r["s2"]["pass"], r["s2"]["issues"], r["s3"]["pass"]), (True, False, ["no tunnel"], False))
        self.assertFalse(loop.parse_findings('{"s1": ["too bright"]}', ["s1"])["s1"]["pass"])
        with self.assertRaises(RuntimeError): loop.parse_findings("nope", ["s1"])
        with mock.patch.dict(os.environ, {"FILMKIT_READER": "FOO=bar claude"}), self.assertRaises(RuntimeError): loop.command_reader()
        with mock.patch.dict(os.environ, {"FILMKIT_READER": "r"}), mock.patch.object(loop.subprocess, "run", return_value=mock.Mock(returncode=5, stdout="SECRET")):
            with self.assertRaises(RuntimeError) as c: loop.command_reader()("keys", [], {}, "p")
            self.assertIn("code 5", str(c.exception)); self.assertNotIn("SECRET", str(c.exception))
    def test_missing_or_malformed_verdict_fails(self):
        # a reply that names no shot, or answers in a shape we cannot read, must not pass the shot
        for raw in ('{"findings": {}}', '{"findings": {"s1": "ok"}}', '{"findings": {"s1": {"pass": "yes"}}}', '{"findings": {"s1": {"issues": 3}}}',
                    '{"findings": {"s1": {}}}', '{"findings": {"s1": {"pass": 1}}}', '{"findings": {"s1": {"issues": ["x"]}}}'):
            r = loop.parse_findings(raw, ["s1"])["s1"]
            self.assertEqual((r["pass"], r["fixable"]), (False, False), raw)
        self.assertTrue(loop.parse_findings('{"findings": {"s1": {"pass": true}}}', ["s1"])["s1"]["pass"])
        self.assertFalse(loop.parse_findings('{"findings": {"s1": {"pass": false, "fixable": "no"}}}', ["s1"])["s1"]["fixable"])   # fails closed: no redo
        with self.assertRaises(RuntimeError): loop.read_review("render", [], {"s1": []}, reader=lambda *a: '{"findings": {}}')
    def test_numeric_shot_ids_match_reader_json_keys(self):
        self.assertEqual(loop.parse_findings('{"findings": {"7": {"pass": true, "issues": []}}}', [7]), {7: {"pass": True, "issues": [], "fixable": True}})
        self.assertEqual(loop.parse_findings('{"7": ["too dark"]}', [7]), {7: {"pass": False, "issues": ["too dark"], "fixable": True}})
    def test_unreadable_reply_after_redo_fails(self):
        d, n = self.film(), []
        def reader(stage, imgs, cl, prompt):
            n.append(1)
            return {"findings": {"s1": {"pass": True}, "s2": {"pass": False, "issues": ["no tunnel"]}}} if len(n) == 1 else {"findings": {}}
        self.assertEqual(run(d, stage="keys", reader=reader), 1)
        self.assertIn("persisted after 1 redo round", (d / "KIT_FAULTS.md").read_text())
    def test_render_without_strip_fails(self):
        d = self.film(); ok = (True, "ok"); calls = []
        with mock.patch.multiple(make, s_sheet=mock.DEFAULT, s_render=mock.DEFAULT, s_audio=mock.DEFAULT, s_review=mock.DEFAULT, s_report=mock.DEFAULT) as m:
            for v in m.values(): v.return_value = ok
            good = lambda *a: calls.append(1) or {"findings": {"s1": {"pass": True}, "s2": {"pass": True}}}
            self.assertEqual(run(d, stage="render", reader=good), 1)
        self.assertEqual(calls, []); self.assertIn("review/strip.jpg missing", (d / "loop.log").read_text())
        (d / "review").mkdir(exist_ok=True); Image.new("RGB", (64, 36)).save(d / "review/strip.jpg")
        with mock.patch.multiple(make, s_sheet=mock.DEFAULT, s_render=mock.DEFAULT, s_audio=mock.DEFAULT, s_review=mock.DEFAULT, s_report=mock.DEFAULT) as m:
            for v in m.values(): v.return_value = ok
            self.assertEqual(run(d, stage="render", reader=good), 1)
        self.assertEqual(calls, []); self.assertIn("review/checks.json missing", (d / "loop.log").read_text())
    def test_claude_reader_gets_image_dirs(self):
        img = str(pathlib.Path(self.tmp.name) / "art" / "s1_plate.png")
        with mock.patch.dict(os.environ, {"FILMKIT_READER": ""}), mock.patch.object(loop.subprocess, "run", return_value=mock.Mock(returncode=0, stdout="{}")) as r:
            loop.command_reader()("keys", [img], {"s1": []}, "P")
        cmd = r.call_args.args[0]
        self.assertEqual(cmd[:2], ["claude", "-p"]); self.assertEqual(cmd[-2:], ["--add-dir", str(pathlib.Path(img).parent)])
    def test_keys_redo_once_reads_full_res_art(self):
        d, reads = self.film(), []
        def reader(stage, imgs, cl, prompt):
            reads.append(imgs)
            if len(reads) == 1: return {"findings": {"s1": {"pass": True}, "s2": {"pass": False, "issues": ["no tunnel"], "fixable": True}}}
            return {"findings": {"s1": {"pass": True}, "s2": {"pass": True}}}
        self.assertEqual(run(d, stage="keys", reader=reader), 0)
        self.assertEqual(len(reads), 2)
        self.assertTrue(all(p.endswith(".png") and ("/art/s" in p or "/review/reader/s" in p) for p in reads[0]) and any(p.endswith("s2_fg.png") for p in reads[0]))
        self.assertEqual(len([t for t in FakeGen.calls if t.startswith("s1_")]), 6)  # s1 runs k=2 on pass 1 (2 plate + 2 mid + 2 fg) and is never redone
        self.assertTrue(list((d / "art/rejected").glob("s2_plate_*.png")) and not list((d / "art/rejected").glob("s1_plate_*.png")))
        self.assertFalse((d / "KIT_FAULTS.md").exists())
        self.assertEqual((d / "loop.log").read_text().splitlines()[-1].split("\t")[2:], ["2", "pass"])
    def test_keys_redo_rotates_model_and_feeds_finding(self):
        d, reads = self.film(), []
        def reader(stage, imgs, cl, prompt):
            reads.append(1)
            if len(reads) == 1: return {"findings": {"s1": {"pass": True}, "s2": {"pass": False, "issues": ["a bicycle is baked into the plate", "s2_subj: the scarf is green", "the fox's colour is right (pass)"], "fixable": True}}}
            return {"findings": {"s1": {"pass": True}, "s2": {"pass": True}}}
        self.assertEqual(run(d, stage="keys", reader=reader), 0)
        plan = json.loads((d / "plan.json").read_text())
        self.assertEqual(list(plan["keys"]["models"]), ["s2_plate"]); new = plan["keys"]["models"]["s2_plate"]; self.assertNotEqual(new, "gpt-image-2")
        self.assertNotIn(new, [v for t, v in FakeGen.models.items() if t.startswith("s2_subj")])   # a keyed cut-out keeps its model
        self.assertEqual(plan["shots"][1]["subject"]["avoid"], ["s2_subj: the scarf is green"])     # the cut-out's fault reaches its own prompt
        self.assertIn("Do not: s2_subj: the scarf is green", estimate.key_jobs(plan, {"s2"})[1][1])
        self.assertEqual({v for t, v in FakeGen.models.items() if t.startswith("s2_plate") and v}, {new})   # the redo asked the other model
        self.assertNotIn(new, [v for t, v in FakeGen.models.items() if t.startswith("s1_")])   # s1 stayed on the route default
        self.assertEqual(plan["shots"][1]["avoid"], ["a bicycle is baked into the plate"])
        self.assertIn("Do not: a bicycle is baked into the plate", estimate.frame_prompt(plan["shots"][1]))
        self.assertEqual((d / "art/s2_plate.png.key").read_text().split("\n")[1], new)       # model recorded in the sidecar
        self.assertIn(f"model\ts2_plate\tgpt-image-2 -> {new}", (d / "loop.log").read_text())
        self.assertEqual((d / "loop.log").read_text().splitlines()[-1].split("\t")[2:], ["2", "pass"])
        # model joins the stale key: the same art under another model is stale
        self.assertNotEqual(stale.input_key("p", [], "16:9"), stale.input_key("p", [], "16:9", new))
    def test_redo_remakes_only_faulted_tags(self):
        d = self.film(); self.assertEqual(run(d, stage="keys", reader=lambda *a: {"findings": {"s1": {"pass": True}, "s2": {"pass": True}}}), 0)
        plan = json.loads((d / "plan.json").read_text()); FakeGen.calls.clear()
        self.assertEqual(loop._redo_tags(d, plan, "s2", ["s2_subj: tail missing", "plate is fine (pass)"]), ["s2_subj"])
        loop._clear_tag_art(d, "s2_subj"); make.s_keys(d, plan, argparse.Namespace(shots={"s2"}, redo=False, pick=None))
        self.assertFalse([c for c in FakeGen.calls if c.startswith("s2_plate")])   # the plate the reader passed is not paid for again
        self.assertTrue([c for c in FakeGen.calls if c.startswith("s2_subj")])
        self.assertFalse(json.loads((d / "plan.json").read_text()).get("keys", {}).get("models"))   # no model change for a cut-out
    def test_symlinked_art_is_never_given_to_reader(self):
        d = self.film(); outside = pathlib.Path(self.tmp.name) / "outside.png"
        Image.new("RGB", (8, 8), (255, 0, 0)).save(outside)
        (d / "art").mkdir(exist_ok=True); (d / "art/s1_plate.png").symlink_to(outside)
        with mock.patch.dict(os.environ, {"FILMKIT_READER": "claude"}), \
             mock.patch.object(loop.subprocess, "run", return_value=mock.Mock(returncode=0, stdout='{"findings": {"s1": {"pass": true}, "s2": {"pass": true}}}')) as r:
            self.assertEqual(run(d, stage="keys"), 1)
        self.assertFalse(r.called)
        self.assertIn("refusing symlinked image", (d / "loop.log").read_text())
    def test_issue_routing_and_pass_notes(self):
        plan = {"shots": [{"id": "s1", "plate": "p", "props": [{"name": "lamp", "prompt": "a"}, {"name": "lamp_shade", "prompt": "b"}]}]}
        self.assertEqual(loop._tag_issues(plan, "s1", ["s1_lamp_shade flickers", "ok (pass)", "sky too dark"]), {"s1_lamp_shade": ["s1_lamp_shade flickers"], "s1_plate": ["sky too dark"]})
        f = loop.parse_findings('{"findings": {"s1": {"pass": false, "issues": ["s1_fg is right (pass)"], "fixable": true}}}', ["s1"])["s1"]
        self.assertEqual((f["pass"], f["fixable"]), (False, False))   # fails closed, and no redo: nothing names a fault
        f = loop.parse_findings('{"findings": {"s1": {"pass": false, "issues": ["s1_fg is right (pass)", "no moon"]}}}', ["s1"])["s1"]
        self.assertEqual((f["issues"], f["fixable"]), (["no moon"], True))
        self.assertEqual(estimate.image_model({"keys": {"models": {"shot_1": "m"}}}, "shot_1_plate"), "m")   # old plans: per-shot model, ids with "_"
        p = make.parse_brief(BRIEF); p["shots"][0]["props"] = [{"name": "fg", "prompt": "x"}]
        self.assertTrue(any("cannot be named subj" in e for e in make.check_plan(p)))
        p = make.parse_brief(BRIEF); p["characters"] = {"subj": "a girl", "boy": "a boy"}
        self.assertTrue(any("cannot be named subj" in e for e in make.check_plan(p)))
        for ok in ("hero close", "shöt", 7):                          # legal ids stay legal; only separators and a leading dot are refused
            p = make.parse_brief(BRIEF); p["shots"][0]["id"] = ok; p["characters"] = {"my girl": "a girl"}
            self.assertFalse(any("shot id" in e or "character id" in e for e in make.check_plan(p)), ok)
        for bad in ("a/b", "..", ".x", "a\\b"):
            p = make.parse_brief(BRIEF); p["shots"][0]["id"] = bad
            self.assertTrue(any("shot id" in e for e in make.check_plan(p)), bad)
    def test_next_image_skips_unrated_and_wraps(self):
        from filmkit.gen import route
        self.assertEqual(route.next_image("gpt-image-2"), "wan2.7-image-pro")
        self.assertEqual(route.next_image("wan2.7-image-pro"), "gpt-image-2.6-flare")
        self.assertEqual(route.next_image("gemini-3.1-flash-image"), "gpt-image-2.6-flare")   # unrated old model: first rated one
        for m in ("gpt-image-2", "wan2.7-image-pro", "flux-2-max"): self.assertTrue(route.next_image(m).startswith(("gpt", "flux-3", "flux-2-flex", "seedream", "wan")))
    def test_keys_persisting_fault_stops_loop_and_unfixable_skips_redo(self):
        d, reads = self.film(), []
        js = (d / "shots/s2.js").read_text()
        def bad(stage, imgs, cl, prompt): reads.append(stage); return {"findings": {"s2": {"pass": False, "issues": ["still no tunnel"], "fixable": True}}}
        self.assertEqual(run(d, reader=bad), 1)
        self.assertEqual(reads, ["keys", "keys"]); self.assertEqual((d / "shots/s2.js").read_text(), js)
        self.assertIn("[keys] s2: still no tunnel (persisted after 1 redo round)", (d / "KIT_FAULTS.md").read_text())
        self.assertEqual([x.split("\t")[0] for x in (d / "loop.log").read_text().splitlines() if not x.startswith("model\t")], ["plan", "keys"])
        d2, reads = self.film(), []
        def unfix(stage, imgs, cl, prompt): reads.append(1); return {"findings": {"s1": {"pass": False, "issues": ["needs 3D"], "fixable": False}}}
        self.assertEqual(run(d2, stage="keys", reader=unfix), 1)
        self.assertEqual(len(reads), 1)
    def test_clips_skip_and_targeted_redo(self):
        self.assertEqual(run(self.film(), stage="clips"), 0)
        d, reads = self.film(BRIEF_CLIP), []
        (d / "art").mkdir(exist_ok=True); Image.new("RGB", (320, 180)).save(d / "art/s2_cast.png")
        inflight = d / "art/s2_clip.mp4.inflight"; inflight.write_text("task9")
        def reader(stage, imgs, cl, prompt):
            reads.append(1); self.assertTrue((d / "review/clips.jpg").is_file())
            return {"findings": {"s2": {"pass": len(reads) > 1, "issues": ["frozen hand"], "fixable": True}}}
        with mock.patch.object(make.pops, "probe", return_value=(640, 360, 24.0)), mock.patch.object(loop.same, "probe", return_value=(640, 360, 4.0)), \
             mock.patch.object(loop.same, "frame", return_value=__import__("numpy").zeros((180, 320, 3), dtype="uint8")):
            self.assertEqual(run(d, stage="clips", reader=reader), 0)
        self.assertEqual(FakeGen.calls, ["s2_clip", "s2_clip"]); self.assertTrue(inflight.exists())
        self.assertTrue(list((d / "art/rejected").glob("s2_clip_*.mp4")))
    def test_symlinked_clip_is_never_given_to_reader(self):
        d, reads = self.film(BRIEF_CLIP), []
        outside = pathlib.Path(self.tmp.name) / "outside.mp4"; outside.write_bytes(b"mp4")
        (d / "art").mkdir(exist_ok=True); (d / "art/s2_clip.mp4").symlink_to(outside)
        def reader(stage, imgs, cl, prompt): reads.append(imgs); return {"findings": {"s2": {"pass": True}}}
        with mock.patch.object(make.pops, "probe", return_value=(640, 360, 4.0)), \
             mock.patch.object(loop.same, "probe", return_value=(640, 360, 4.0)), \
             mock.patch.object(loop.same, "frame", return_value=__import__("numpy").zeros((180, 320, 3), dtype="uint8")):
            self.assertEqual(run(d, stage="clips", reader=reader), 1)
        self.assertEqual(reads, [])
        self.assertIn("refusing symlinked clip", (d / "loop.log").read_text())
    def test_render_finding_goes_to_faults_without_rebuying_keys(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(make, "Gen", FakeGen):
            d = _make_film(tmp)
            (d / "review").mkdir(exist_ok=True)
            Image.new("RGB", (64, 36)).save(d / "review/strip.jpg")
            (d / "review/checks.json").write_text(json.dumps([["frames", True, "240 of 240"]]))
            renders, ok = [], (True, "ok")
            pipe = [mock.patch.object(make, n, return_value=ok) for n in ("s_sheet", "s_audio", "s_review", "s_report")]
            pipe.append(mock.patch.object(make, "s_render", side_effect=lambda *a: renders.append(1) or ok))
            for m in pipe: m.start()
            self.addCleanup(mock.patch.stopall)
            good = lambda *a: {"findings": {"s1": {"pass": True, "issues": []}, "s2": {"pass": True, "issues": []}}}
            bad = lambda *a: {"findings": {"s1": {"pass": False, "issues": ["bad framing"], "fixable": True}}}
            FakeGen.calls.clear()
            with redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="render", reader=good), 0)
                self.assertEqual(loop.run_loop(d, stage="render", reader=bad), 1)
            self.assertEqual((len(renders), FakeGen.calls), (2, []))
            self.assertIn("[render] s1: bad framing (render finding)", (d / "KIT_FAULTS.md").read_text())
    def test_stage_error_is_logged_and_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = _make_film(tmp)
            with mock.patch.object(make, "s_plan", side_effect=ValueError("boom\nbad")), redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="plan"), 1)
            self.assertEqual((d / "loop.log").read_text().splitlines()[-1].split("\t")[3], "fail: ValueError: boom bad")
    def _gate(self, judge, reviewers="opus,sonnet,haiku"):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        d = _make_film(tmp.name)
        (d / "out").mkdir(exist_ok=True)
        (d / "out/final.mp4").write_bytes(b"cand")
        ref = pathlib.Path(tmp.name) / "ref.mp4"
        ref.write_bytes(b"ref")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(loop.run_loop(d, stage="gate", ref=None), 1)  # missing --ref
        def fake_blind(argv):
            out = pathlib.Path(argv[argv.index("--out") + 1])
            spec = json.loads(pathlib.Path(argv[0]).read_text())
            self.specs = spec
            key = {}
            for rv in argv[argv.index("--reviewers") + 1].split(","):
                (out / rv).mkdir(parents=True, exist_ok=True)
                key[rv] = {"A": "candidate", "B": "ref", "C": "twin"}
                (out / rv / "A_film.jpg").write_bytes(b"a")
                (out / rv / "README.txt").write_text("Reviewer.\n")
            (out / "KEY.json").write_text(json.dumps(key))
        with mock.patch.object(loop, "_make_twin", side_effect=lambda r, t: pathlib.Path(t).write_bytes(b"t")), \
             mock.patch.object(loop.same, "probe", return_value=(640, 360, 8.0)), \
             mock.patch.object(loop.blind, "main", side_effect=fake_blind), \
             mock.patch.dict(os.environ, {"FILMKIT_GATE_REVIEWERS": reviewers}), redirect_stdout(io.StringIO()):
            rc = loop.run_loop(d, stage="gate", ref=str(ref), gate_judge=judge)
        return rc, json.loads((d / "review/gate/result.json").read_text()), d

    @staticmethod
    def _sheet(*rows):
        return "SCORES (criterion: A B C):\n" + "\n".join(f"{c}: {r}" for c, r in zip(loop.GATE_CRIT, rows)) + "\nVERDICT: A"
    def test_gate_panel_needs_every_judge(self):
        win, lose = self._sheet("8 6 6", "8 6 7", "8 6 6", "7 7 7"), self._sheet("5 6 6", "5 6 6", "5 6 6", "5 6 6")
        seen = []
        def judge(rv, rvd, prompt):
            seen.append(prompt)
            return lose if rv == "haiku" else win
        rc, res, d = self._gate(judge)
        self.assertEqual((rc, res["PANEL"], res["passed"], res["total"]), (1, "FAIL", 2, 3))
        self.assertNotIn(".mp4", seen[0])
        self.assertIn("30 fps image tiles", seen[0])
        rc, res, _ = self._gate(lambda *a: win)
        self.assertEqual((rc, res["PANEL"], res["passed"]), (0, "PASS", 3))
        self.assertFalse(res["judges"]["opus"]["noisy"])
        # abstention fails; ref/twin noise is reported but does not gate
        noisy = self._sheet("9 1 8", "9 6 6", "9 6 6", "9 6 6")
        rc, res, _ = self._gate(lambda rv, *a: "abstained" if rv == "haiku" else noisy)
        self.assertFalse(res["judges"]["haiku"]["judge_pass"])
        self.assertTrue(res["judges"]["opus"]["judge_pass"] and res["judges"]["opus"]["noisy"])
    def test_gate_spec_and_readme_identical_across_cuts(self):
        with tempfile.TemporaryDirectory() as tmp:
            d, tmp = _make_film(tmp), pathlib.Path(tmp)
            (d / "timeline.json").write_text(json.dumps({"shots": [{"id": "s1", "start": 0, "end": 1}, {"id": "s2", "start": 1, "end": 2}]}))
            vids = {k: tmp / f"{k}.mp4" for k in ("candidate", "ref", "twin")}
            for v in vids.values():
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=64x36:r=10:d=2", str(v)], check=True)
            spec = loop._gate_spec(d, vids, {k: 2.0 for k in vids})
            c = spec["cuts"]
            for k in c: self.assertEqual((c[k]["cuts"], sorted(c[k]["beats"])), ([1], ["m_mid", "s1", "s2"]))
            self.assertEqual((c["candidate"]["beats"]["m_mid"], c["twin"]["beats"]["m_mid"]), ([0.5, 1.5], [0.75, 1.75]))
            self.assertEqual(spec["tiles"]["m_mid"], {"fps": 30, "cols": 10, "w": 192})
            (tmp / "spec.json").write_text(json.dumps(spec))
            loop.blind.main([str(tmp / "spec.json"), "--out", str(tmp / "g"), "--reviewers", "opus", "--seed", "3"])
            key = json.loads((tmp / "g/KEY.json").read_text())["opus"]
            lines = (tmp / "g/opus/README.txt").read_text().splitlines()
            for lb in key: self.assertTrue(any(f"{lb}_cuts.jpg" in x for x in lines), lb)
            self.assertEqual(len([x for x in lines if "_cuts.jpg" in x]), 3)
    def test_gate_fails_when_blind_pack_fails_instead_of_using_stale_key(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        d = _make_film(tmp.name)
        (d / "out").mkdir(exist_ok=True)
        (d / "out/final.mp4").write_bytes(b"cand")
        ref = pathlib.Path(tmp.name) / "ref.mp4"; ref.write_bytes(b"ref")
        gdir = d / "review/gate"; gdir.mkdir(parents=True)
        (gdir / "KEY.json").write_text(json.dumps({"opus": {"A": "candidate", "B": "ref", "C": "twin"}}))
        called = []
        def judge(*a):
            called.append(1)
            return self._sheet("8 6 6", "8 6 6", "8 6 6", "8 6 6")
        with mock.patch.object(loop, "_make_twin", side_effect=lambda r, t: pathlib.Path(t).write_bytes(b"t")), \
             mock.patch.object(loop.same, "probe", return_value=(640, 360, 8.0)), \
             mock.patch.object(loop.blind, "main", return_value=2), \
             mock.patch.dict(os.environ, {"FILMKIT_GATE_REVIEWERS": "opus"}), redirect_stdout(io.StringIO()):
            rc = loop.run_loop(d, stage="gate", ref=str(ref), gate_judge=judge)
        self.assertEqual(rc, 1)
        self.assertEqual(called, [])
        self.assertIn("blind pack build failed", (d / "loop.log").read_text().splitlines()[-1])
    def test_gate_judge_errors(self):
        for exc in (subprocess.TimeoutExpired("claude", 600), None):
            res = mock.Mock(returncode=2, stdout="") if exc is None else None
            with mock.patch.object(loop.subprocess, "run", side_effect=exc, return_value=res):
                with self.assertRaises(RuntimeError):
                    loop._default_gate_judge("opus", pathlib.Path("."), "p")

    def test_tier_does_not_defeat_loop_default_k(self):
        from filmkit import tier
        p = make.parse_brief(BRIEF_CLIP)
        tier.assign(p)
        self.assertEqual(p["shots"][0]["tier"], "still")
        self.assertNotIn("k", p["shots"][0])
        self.assertEqual((p["shots"][1]["tier"], p["shots"][1]["k"]), ("hero", 2))
        loop._default_k(p)
        with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "stub"}):
            self.assertEqual(pick.shot_k(p, "s1"), 2)
            self.assertEqual(pick.shot_k(p, "s2"), 2)
            p["shots"][0]["k"] = 1
            self.assertEqual(pick.shot_k(p, "s1"), 1)

    def test_keys_reader_sees_cutouts_on_grey_and_only_planned_layers(self):
        from PIL import Image
        d, reads = self.film(), []
        def reader(stage, imgs, cl, prompt):
            reads.append(imgs); return {"findings": {"s1": {"pass": True}, "s2": {"pass": True}}}
        self.assertEqual(run(d, stage="keys", reader=reader), 0)
        Image.new("RGBA", (4, 4), (255, 0, 255, 0)).save(d / "art" / "s1_subj.png")   # an old sprite the plan has no subject for
        reads.clear(); self.assertEqual(run(d, stage="keys", reader=reader), 0)
        self.assertFalse(any(p.endswith("s1_subj.png") for p in reads[0]))
        fg = next(p for p in reads[0] if p.endswith("s2_fg.png"))
        im = Image.open(fg); self.assertEqual(im.mode, "RGB"); self.assertNotIn("/art/", fg)
        self.assertFalse(any(px == (255, 0, 255) for px in im.getdata()))

    def test_keys_reader_prompt_defines_asset_types(self):
        p = make.parse_brief(BRIEF_CLIP)
        cl = loop.shot_checklist(p)
        self.assertIn("*_cast.png", "\n".join(cl["s2"]))
        self.assertIn("NOT a transparent cutout", "\n".join(cl["s2"]))
        prompt = loop.reader_prompt("keys", ["/tmp/art/s1_plate.png", "/tmp/art/s2_cast.png"], cl)
        self.assertIn("*_plate.png", prompt)
        self.assertIn("*_cast.png", prompt)
        self.assertIn("*_subj.png / *_mid.png / *_fg.png", prompt)
        self.assertIn("Do not flag *_cast.png", prompt)

    def test_agy_reader_and_gate_reviewers(self):
        # FILMKIT_READER with agy Gemini and agy Claude 5.5
        for env_val, want_model in (
            ("agy --model gemini-4-argon-medium", "gemini-4-argon-medium"),
            ("agy -p --model gemini-4-neon-medium --effort medium", "gemini-4-neon-medium"),
            ("agy --model claude-sonnet-5-5", "claude-sonnet-5-5"),
        ):
            with mock.patch.dict(os.environ, {"FILMKIT_READER": env_val}), \
                 mock.patch.object(loop.subprocess, "run", return_value=mock.Mock(returncode=0, stdout='{"findings": {}}')) as r:
                out = loop.command_reader()("keys", [str(pathlib.Path(self.tmp.name) / "s1_plate.png")], {"s1": []}, "REVIEW PROMPT")
            self.assertEqual(out, '{"findings": {}}')
            cmd = r.call_args.args[0]
            self.assertEqual(cmd[:3], ["agy", "-p", "REVIEW PROMPT"])
            self.assertIn(want_model, cmd)
            self.assertIn("--add-dir", cmd)
            self.assertEqual(r.call_args.kwargs["stdin"], subprocess.DEVNULL)
            self.assertNotIn("input", r.call_args.kwargs)

        # _gate_judge_spec and _default_gate_judge across Claude CLI, agy Gemini, agy Claude 5.5
        self.assertEqual(loop._gate_judge_spec("opus"), ("claude", "opus", None))
        self.assertEqual(loop._gate_judge_spec("claude:sonnet"), ("claude", "sonnet", None))
        self.assertEqual(loop._gate_judge_spec("gemini-4-neon-medium"), ("agy", "gemini-4-neon-medium", "medium"))
        self.assertEqual(loop._gate_judge_spec("gemini-pro-orchestrator-neon"), ("agy", "gemini-pro-orchestrator-neon", None))
        self.assertEqual(loop._gate_judge_spec("agy:gemini-4-hydrogen-medium@low"), ("agy", "gemini-4-hydrogen-medium", "low"))
        self.assertEqual(loop._gate_judge_spec("agy:claude-opus-5-5-medium"), ("agy", "claude-opus-5-5-medium", None))
        self.assertEqual(loop._gate_judge_spec("agy:claude-sonnet-5-5"), ("agy", "claude-sonnet-5-5", None))
        with mock.patch.dict(os.environ, {"FILMKIT_GATE_CLI": "agy"}):
            self.assertEqual(loop._gate_judge_spec("claude-opus-5-5-medium"), ("agy", "claude-opus-5-5-medium", None))
        with self.assertRaises(RuntimeError):
            loop._gate_judge_spec("bogus:model")

        rvd = pathlib.Path(self.tmp.name)
        with mock.patch.object(loop.subprocess, "run", return_value=mock.Mock(returncode=0, stdout="OK")) as r:
            loop._default_gate_judge("agy:gemini-4-neon-medium", rvd, "SCORE")
            cmd = r.call_args.args[0]
            self.assertEqual(cmd, ["agy", "-p", "SCORE", "--model", "gemini-4-neon-medium", "--effort", "medium", "--add-dir", str(rvd)])
            self.assertEqual(r.call_args.kwargs["cwd"], str(rvd))
            self.assertEqual(r.call_args.kwargs["stdin"], subprocess.DEVNULL)
        with mock.patch.object(loop.subprocess, "run", return_value=mock.Mock(returncode=0, stdout="OK")) as r:
            loop._default_gate_judge("agy:claude-opus-5-5-medium", rvd, "SCORE")
            cmd = r.call_args.args[0]
            self.assertEqual(cmd, ["agy", "-p", "SCORE", "--model", "claude-opus-5-5-medium", "--add-dir", str(rvd)])
            self.assertNotIn("--effort", cmd)

        # Mixed agy Gemini + agy Claude 5.5 multi-judge gate panel
        win = self._sheet("8 6 6", "8 6 7", "8 6 6", "7 7 7")
        rc, res, _ = self._gate(lambda *a: win, reviewers="agy:gemini-4-neon-medium,agy:claude-opus-5-5-medium,agy:claude-sonnet-5-5")
        self.assertEqual((rc, res["PANEL"], res["passed"], res["total"]), (0, "PASS", 3, 3))


class TestChecklistFaults(unittest.TestCase):
    PLAN = {"characters": {"mira": "a girl", "tom": "a fisherman"}, "shots": [
        {"id": "s1", "beat": "Mira and Tom", "cast": ["mira", "tom"], "subject": {"prompt": "a girl, full body"}, "props": [{"name": "tom", "prompt": "a fisherman, full body"}]},
        {"id": "s2", "beat": "Tom lights the lamp", "cast": ["tom"], "clip": {"prompt": "he strikes a match and the lamp flares", "cast": True}}]}
    def test_prop_in_checklist_and_legend(self):
        cl = loop.shot_checklist(self.PLAN); self.assertIn("prop tom: a fisherman, full body (*_tom.png cutout on grey)", cl["s1"])
        self.assertIn("prop cutouts", loop.reader_prompt("keys", [], cl))
    def test_prop_file_goes_to_the_reader(self):
        with tempfile.TemporaryDirectory() as d:
            film = pathlib.Path(d); (film / "art").mkdir(); seen = []
            for n in ("s1_plate", "s1_subj", "s1_tom", "s2_cast"): Image.new("RGB", (8, 8)).save(film / "art" / f"{n}.png")
            with mock.patch.object(make, "s_keys", return_value=(True, "")), mock.patch.object(loop, "_review_and_redo", side_effect=lambda f, p, st, ids, imgs, *a: (seen.extend(map(str, imgs())), (True, 1, "ok"))[1]):
                loop._stage_keys(film, json.loads(json.dumps(self.PLAN)), None)
            self.assertTrue(any(x.endswith("s1_tom.png") for x in seen), seen)
    def test_act_clip_is_not_judged_on_the_start_frame(self):
        cl = loop.shot_checklist(self.PLAN)["s2"]; line = next(x for x in cl if x.startswith("clip"))
        self.assertIn("AFTER this keyframe", line); self.assertIn("never fail the keyframe", line)
        self.assertIn("not yet showing its clip's action", loop.reader_prompt("keys", [], {"s2": cl}))
