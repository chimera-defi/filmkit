"""Offline tests for filmkit.loop: mocked generator/reader/gate/ffmpeg, no paid calls, no network."""
import io, json, os, pathlib, subprocess, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from filmkit import __main__ as filmkit_main, loop, make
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
    calls = []

    def __init__(self, **kw):
        self.out = pathlib.Path(kw["out"])
        self.log = self.out.parent / "cost.log"

    def image(self, tag, prompt, refs=(), size="16:9", **kw):
        FakeGen.calls.append(tag)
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


class TestLoop(unittest.TestCase):
    def test_dispatch_and_dry(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = _make_film(tmp)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = filmkit_main.main(["loop", str(d), "--dry"])
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn("[dry] pending:", out)
            self.assertIn("caps.total", out)
            self.assertIn("[plan] would run", out)

            p = json.loads((d / "plan.json").read_text())
            p["shots"][0]["camera"]["move"] = "spin"
            (d / "plan.json").write_text(json.dumps(p))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(filmkit_main.main(["loop", str(d), "--dry"]), 1)

            p = json.loads((d / "plan.json").read_text())
            p["shots"][0]["camera"]["move"] = "push"
            p["caps"]["total"] = 0.001
            (d / "plan.json").write_text(json.dumps(p))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(filmkit_main.main(["loop", str(d), "--dry"]), 1)

    def test_plan_stage_pass_error_and_overcap(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = _make_film(tmp)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="plan"), 0)
            rows = [ln.split("\t") for ln in (d / "loop.log").read_text().splitlines()]
            self.assertEqual(rows[-1], ["plan", "0.0000", "1", "pass"])

            p = json.loads((d / "plan.json").read_text())
            p["caps"]["total"] = 0.001
            (d / "plan.json").write_text(json.dumps(p))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="plan"), 1)
            last = (d / "loop.log").read_text().splitlines()[-1].split("\t")
            self.assertEqual(last[0], "plan")
            self.assertTrue(last[3].startswith("fail:"))

            p["caps"]["total"] = 1.0
            p["shots"][0]["camera"]["move"] = "invalid"
            (d / "plan.json").write_text(json.dumps(p))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="plan"), 1)

    def test_default_judge_and_pick_k(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with loop._with_judge():
                self.assertEqual(os.environ["FILMKIT_JUDGE"], loop.DEFAULT_JUDGE)
                self.assertEqual(pick.shot_k({"shots": [{"id": "s1"}]}, "s1", loop._pick_k({})), 2)
            self.assertNotIn("FILMKIT_JUDGE", os.environ)

        with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "custom-judge"}):
            with loop._with_judge():
                self.assertEqual(os.environ["FILMKIT_JUDGE"], "custom-judge")
            self.assertEqual(os.environ["FILMKIT_JUDGE"], "custom-judge")

        self.assertEqual(loop._pick_k({"keys": {"k": 3}}), 3)

    def test_shot_checklist(self):
        p = make.parse_brief(BRIEF)
        cl = loop.shot_checklist(p)
        self.assertEqual(list(cl), ["s1", "s2"])
        s1 = "\n".join(cl["s1"])
        s2 = "\n".join(cl["s2"])
        self.assertIn("must_show:", s1)
        self.assertIn("stone bridge", s1)
        self.assertIn("time of day: dusk", s1)
        self.assertIn("subject:", s2)
        self.assertIn("dark tunnel", s2)
        self.assertIn("occluder/fg:", s2)

    def test_parse_findings_and_command_reader(self):
        raw = 'noise {"x": 1}\n```json\n{"findings": {"s1": {"pass": true, "issues": []}, "s2": {"pass": false, "issues": ["missing tunnel"], "fixable": true}, "extra": {"pass": false}}}\n```\n'
        parsed = loop.parse_findings(raw, ["s1", "s2", "s3"])
        self.assertEqual(set(parsed), {"s1", "s2", "s3"})
        self.assertTrue(parsed["s1"]["pass"])
        self.assertFalse(parsed["s2"]["pass"])
        self.assertEqual(parsed["s2"]["issues"], ["missing tunnel"])
        self.assertTrue(parsed["s2"]["fixable"])
        self.assertTrue(parsed["s3"]["pass"])

        shorthand = loop.parse_findings('{"s1": ["too bright"]}', ["s1", "s2"])
        self.assertFalse(shorthand["s1"]["pass"])
        self.assertTrue(shorthand["s2"]["pass"])

        with self.assertRaises(RuntimeError):
            loop.parse_findings("not json at all", ["s1"])

        with mock.patch.dict(os.environ, {"FILMKIT_READER": "FOO=bar claude"}):
            with self.assertRaises(RuntimeError):
                loop.command_reader()

        fail_res = mock.Mock(returncode=5, stdout="SECRET", stderr="SECRET")
        with mock.patch.dict(os.environ, {"FILMKIT_READER": "fake-reader"}), \
             mock.patch.object(loop.subprocess, "run", return_value=fail_res):
            r = loop.command_reader()
            with self.assertRaises(RuntimeError) as ctx:
                r("keys", [], {}, "prompt")
            self.assertIn("code 5", str(ctx.exception))
            self.assertNotIn("SECRET", str(ctx.exception))

    def test_keys_targeted_redo_once_and_pass(self):
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(make, "Gen", FakeGen), \
             mock.patch.object(pick, "command_judge", return_value=_ok_judge):
            d = _make_film(tmp)
            FakeGen.calls.clear()
            reads = []

            def reader(stage, imgs, cl, prompt):
                reads.append((stage, imgs))
                if len(reads) == 1:
                    return {"findings": {"s1": {"pass": True, "issues": []},
                                         "s2": {"pass": False, "issues": ["missing dark tunnel"], "fixable": True}}}
                return {"findings": {"s1": {"pass": True, "issues": []}, "s2": {"pass": True, "issues": []}}}

            with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "stub"}), redirect_stdout(io.StringIO()):
                rc = loop.run_loop(d, stage="keys", reader=reader)
            self.assertEqual(rc, 0)
            self.assertEqual(len(reads), 2)
            # Pass 1 makes s1 and s2; Pass 2 redoes ONLY s2 (not s1).
            redo_calls = [t for t in FakeGen.calls if t.startswith("s1_")]
            self.assertEqual(len(redo_calls), 6)  # 2 candidates each for plate, subj_raw, fg
            self.assertGreater(len([t for t in FakeGen.calls if t.startswith("s2_")]), 6)
            self.assertTrue(list((d / "art/rejected").glob("s2_plate_*.png")))
            self.assertFalse(list((d / "art/rejected").glob("s1_plate_*.png")))
            self.assertFalse((d / "KIT_FAULTS.md").exists())
            row = (d / "loop.log").read_text().splitlines()[-1].split("\t")
            self.assertEqual((row[0], row[2], row[3]), ("keys", "2", "pass"))
            self.assertGreater(float(row[1]), 0.0)

    def test_keys_max_one_redo_writes_faults_and_stops_full_loop(self):
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(make, "Gen", FakeGen), \
             mock.patch.object(pick, "command_judge", return_value=_ok_judge):
            d = _make_film(tmp)
            FakeGen.calls.clear()
            s2_js_before = (d / "shots/s2.js").read_text()
            reads = []

            def always_fail_s2(stage, imgs, cl, prompt):
                reads.append(stage)
                return {"findings": {"s1": {"pass": True, "issues": []},
                                     "s2": {"pass": False, "issues": ["still no tunnel"], "fixable": True}}}

            with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "stub"}), redirect_stdout(io.StringIO()):
                rc = loop.run_loop(d, reader=always_fail_s2)
            self.assertEqual(rc, 1)
            self.assertEqual(reads, ["keys", "keys"])  # at most 1 redo round; stops before clips/render
            self.assertEqual((d / "shots/s2.js").read_text(), s2_js_before)  # never hand-patched
            faults = (d / "KIT_FAULTS.md").read_text()
            self.assertIn("[keys] s2: still no tunnel (persisted after 1 redo round)", faults)
            stages_logged = [ln.split("\t")[0] for ln in (d / "loop.log").read_text().splitlines()]
            self.assertEqual(stages_logged, ["plan", "keys"])

    def test_unfixable_fault_skips_redo(self):
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(make, "Gen", FakeGen), \
             mock.patch.object(pick, "command_judge", return_value=_ok_judge):
            d = _make_film(tmp)
            reads = []

            def unfix(stage, imgs, cl, prompt):
                reads.append(stage)
                return {"findings": {"s1": {"pass": False, "issues": ["needs 3D"], "fixable": False},
                                     "s2": {"pass": True, "issues": []}}}

            with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "stub"}), redirect_stdout(io.StringIO()):
                rc = loop.run_loop(d, stage="keys", reader=unfix)
            self.assertEqual(rc, 1)
            self.assertEqual(len(reads), 1)
            self.assertIn("[keys] s1: needs 3D (unfixable by kit)", (d / "KIT_FAULTS.md").read_text())
            self.assertEqual((d / "loop.log").read_text().splitlines()[-1].split("\t")[2], "1")

    def test_clips_skip_and_targeted_redo(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = _make_film(tmp)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="clips"), 0)
            self.assertEqual((d / "loop.log").read_text().splitlines()[-1].split("\t"), ["clips", "0.0000", "0", "skip"])

        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(make, "Gen", FakeGen), \
             mock.patch.object(make.pops, "probe", return_value=(640, 360, 24.0)), \
             mock.patch.object(loop.same, "probe", return_value=(640, 360, 4.0)), \
             mock.patch.object(loop.same, "frame", return_value=__import__("numpy").zeros((180, 320, 3), dtype="uint8")):
            d = _make_film(tmp, BRIEF_CLIP)
            FakeGen.calls.clear()
            (d / "art").mkdir(exist_ok=True)
            Image.new("RGB", (320, 180)).save(d / "art/s2_cast.png")
            inflight = d / "art/s2_clip.mp4.inflight"
            inflight.write_text("task9")
            reads = []

            def clip_reader(stage, imgs, cl, prompt):
                reads.append((stage, imgs))
                self.assertTrue((d / "review/clips.jpg").is_file())
                if len(reads) == 1:
                    return {"findings": {"s2": {"pass": False, "issues": ["frozen hand"], "fixable": True}}}
                return {"findings": {"s2": {"pass": True, "issues": []}}}

            with redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="clips", reader=clip_reader), 0)
            self.assertEqual(FakeGen.calls, ["s2_clip", "s2_clip"])
            self.assertTrue(inflight.exists())  # never deletes .inflight markers
            self.assertTrue(list((d / "art/rejected").glob("s2_clip_*.mp4")))
            self.assertEqual((d / "loop.log").read_text().splitlines()[-1].split("\t")[2], "2")

    def test_render_stage_and_render_cap(self):
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(make, "Gen", FakeGen), \
             mock.patch.object(pick, "command_judge", return_value=_ok_judge):
            d = _make_film(tmp)
            p = make.load_plan(d)
            (d / "art").mkdir(exist_ok=True)
            (d / "review").mkdir(exist_ok=True)
            Image.new("RGB", (64, 36)).save(d / "review/strip.jpg")
            (d / "review/checks.json").write_text(json.dumps([["frames", True, "240 of 240"]]))
            render_calls = []

            def fake_render(f, plan, o):
                self.assertFalse(o.force_render)
                render_calls.append(1)
                if len(render_calls) > plan["caps"]["renders"]:
                    return False, "2 renders used, caps.renders 2"
                return True, "ok"

            reads = []

            def render_reader(stage, imgs, cl, prompt):
                reads.append(prompt)
                if len(reads) == 1:
                    return {"findings": {"s1": {"pass": False, "issues": ["bad framing"], "fixable": True},
                                         "s2": {"pass": True, "issues": []}}}
                return {"findings": {"s1": {"pass": True, "issues": []}, "s2": {"pass": True, "issues": []}}}

            with mock.patch.object(make, "s_sheet", return_value=(True, "ok")), \
                 mock.patch.object(make, "s_render", side_effect=fake_render), \
                 mock.patch.object(make, "s_audio", return_value=(True, "ok")), \
                 mock.patch.object(make, "s_review", return_value=(True, "ok")), \
                 mock.patch.object(make, "s_report", return_value=(True, "ok")), \
                 mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "stub"}), \
                 redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="render", reader=render_reader), 0)
            self.assertEqual(len(render_calls), 2)

            # Third render exceeds cap -> KIT_FAULTS.md, returns 1
            def fail_again(stage, imgs, cl, prompt):
                return {"findings": {"s1": {"pass": False, "issues": ["still off"], "fixable": True}}}

            with mock.patch.object(make, "s_sheet", return_value=(True, "ok")), \
                 mock.patch.object(make, "s_render", side_effect=fake_render), \
                 mock.patch.object(make, "s_audio", return_value=(True, "ok")), \
                 mock.patch.object(make, "s_review", return_value=(True, "ok")), \
                 mock.patch.object(make, "s_report", return_value=(True, "ok")), \
                 mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "stub"}), \
                 redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="render", reader=fail_again), 1)
            self.assertIn("redo failed:", (d / "KIT_FAULTS.md").read_text())

    def test_gate_pass_twin_control_and_abstention(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = _make_film(tmp)
            (d / "out").mkdir(exist_ok=True)
            (d / "out/final.mp4").write_bytes(b"cand")
            ref = pathlib.Path(tmp) / "ref.mp4"
            ref.write_bytes(b"ref")

            # Missing --ref fails --stage gate, but skips on full loop (covered cleanly)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(loop.run_loop(d, stage="gate", ref=None), 1)

            def fake_twin(r, t):
                pathlib.Path(t).write_bytes(b"twin")

            def fake_clip(v, t0, dur, out):
                pathlib.Path(out).write_bytes(b"clip")

            def fake_blind(argv):
                out_dir = pathlib.Path(argv[argv.index("--out") + 1])
                revs = argv[argv.index("--reviewers") + 1].split(",")
                key = {}
                for rv in revs:
                    rvd = out_dir / rv
                    rvd.mkdir(parents=True, exist_ok=True)
                    key[rv] = {"A": "candidate", "B": "ref", "C": "twin"}
                    (rvd / "A_film.jpg").write_bytes(b"a")
                    (rvd / "B_film.jpg").write_bytes(b"b")
                    (rvd / "C_film.jpg").write_bytes(b"c")
                    (rvd / "README.txt").write_text(f"Reviewer {rv}.\n")
                (out_dir / "KEY.json").write_text(json.dumps(key))
                return 0

            seen = []

            def judge_pass(rv, rvd, prompt):
                seen.append((rv, (d / "review/gate/rule.txt").is_file(), (rvd / "A_clip.mp4").is_file()))
                self.assertIn("A_clip.mp4", prompt)
                if rv == "haiku":
                    return "abstained"  # abstention fails haiku; opus + sonnet pass -> 2/3 PASS
                return (
                    "SCORES (criterion: A B C):\n"
                    "depth: 8 6 6\n"
                    "motion: 8 6 7\n"
                    "continuity: 8 6 6\n"
                    "polish: 7 7 7\n"
                    "REASONS: A leads 3 of 4.\n"
                    "VERDICT: A"
                )

            with mock.patch.object(loop, "_make_twin", side_effect=fake_twin), \
                 mock.patch.object(loop, "_extract_clip", side_effect=fake_clip), \
                 mock.patch.object(loop.same, "probe", return_value=(640, 360, 8.0)), \
                 mock.patch.object(loop.blind, "main", side_effect=fake_blind), \
                 mock.patch.dict(os.environ, {"FILMKIT_GATE_REVIEWERS": "opus,sonnet,haiku"}), \
                 redirect_stdout(io.StringIO()):
                rc = loop.run_loop(d, stage="gate", ref=str(ref), gate_judge=judge_pass)
            self.assertEqual(rc, 0)
            self.assertTrue(all(rule_ok and clip_ok for _, rule_ok, clip_ok in seen))
            res = json.loads((d / "review/gate/result.json").read_text())
            self.assertEqual((res["PANEL"], res["passed"], res["total"]), ("PASS", 2, 3))
            self.assertFalse(res["judges"]["haiku"]["judge_pass"])

            # Control gap > 1 must fail the judge and cause FAIL panel
            def judge_bad_control(rv, rvd, prompt):
                return (
                    "SCORES (criterion: A B C):\n"
                    "depth: 9 4 7\n"
                    "motion: 9 6 6\n"
                    "continuity: 9 6 6\n"
                    "polish: 9 6 6\n"
                    "REASONS: wide ref/twin gap.\n"
                    "VERDICT: A"
                )

            with mock.patch.object(loop, "_make_twin", side_effect=fake_twin), \
                 mock.patch.object(loop, "_extract_clip", side_effect=fake_clip), \
                 mock.patch.object(loop.same, "probe", return_value=(640, 360, 8.0)), \
                 mock.patch.object(loop.blind, "main", side_effect=fake_blind), \
                 mock.patch.dict(os.environ, {"FILMKIT_GATE_REVIEWERS": "opus,sonnet,haiku"}), \
                 redirect_stdout(io.StringIO()):
                rc = loop.run_loop(d, stage="gate", ref=str(ref), gate_judge=judge_bad_control)
            self.assertEqual(rc, 1)
            res2 = json.loads((d / "review/gate/result.json").read_text())
            self.assertEqual((res2["PANEL"], res2["passed"]), ("FAIL", 0))


if __name__ == "__main__":
    unittest.main()
