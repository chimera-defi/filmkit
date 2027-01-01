"""best-of-k keyframes: scripted judge, FakeGen-style generator, no paid calls."""
import json, os, pathlib, sys, tempfile, unittest
from unittest import mock
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit.gen import pick
from filmkit.gen.gen import CapRefused
from tests.test_make import FakeGen, film
from filmkit import make

class Gen(FakeGen):
    """FakeGen with distinct bytes per tag, skip-if-exists like the real Gen, and an optional cap in images."""
    calls, cap = [], None
    def image(self, tag, prompt, refs=(), size="16:9", **kw):
        dest = self.out / f"{tag}.png"
        if dest.exists(): return dest
        if Gen.cap is not None and len(Gen.calls) >= Gen.cap: raise CapRefused(f"{tag}: spend cap reached; not submitted")
        Gen.calls.append(tag); im = Image.new("RGB", (200, 200), (255, 0, 255)) if "_raw" in tag else Image.new("RGB", (64, 36), (len(Gen.calls) * 20, 0, 0))
        if "_raw" in tag: im.paste((200, 60, 30), (60, 40, 140, 190))
        im.save(dest); return dest

def scripted(rows):
    """Judge answering from a list of per-call rows (a row is the answers for one candidate, in call order)."""
    it = iter(rows); return lambda image, qs: next(it)

Q = pick.questions_for("s1_plate")          # 4 questions, first two hard: want yes, want no
OK, BAD = [True, False, True, True], [False, False, True, True]

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.out = pathlib.Path(self.d.name); Gen.calls, Gen.cap = [], None
        self.gen = Gen(out=self.out)
    def tearDown(self): self.d.cleanup()
    def go(self, judge, k=3): return pick.best_of(self.gen, "s1_plate", "p", k, Q, judge=judge)

    def test_a_winner_is_lowest_index_passing(self):
        w = self.go(scripted([BAD, OK, OK]))
        self.assertEqual(w.read_bytes(), (self.out / "s1_plate_c2.png").read_bytes())
        j = json.loads((self.out / "s1_plate.pick.json").read_text())
        self.assertEqual((j["winner"], len(j["answers"]), j["unresolved"]), ("s1_plate_c2", 3, False))

    def test_b_no_judge_or_k1_is_one_call(self):
        with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": ""}): self.assertEqual(pick.effective_k(3), 1); self.go(None)
        self.assertEqual(Gen.calls, ["s1_plate"]); self.assertFalse((self.out / "s1_plate.pick.json").exists())
        Gen.calls.clear(); self.go(scripted([OK]), k=1); self.assertEqual(len(Gen.calls), 0)   # already exists
        self.assertEqual(pick.effective_k(9, scripted([])), 3)

    def test_c_all_hard_fail_one_regen_round(self):
        bad2 = [True, True, True, True]                       # c2 fails the hard "no text" question but scores more soft passes
        w = self.go(scripted([BAD, [False, False, False, False], bad2, BAD, BAD, BAD]))
        self.assertEqual(len(Gen.calls), 6)
        j = json.loads((self.out / "s1_plate.pick.json").read_text())
        self.assertTrue(j["unresolved"]); self.assertEqual(j["winner"], "s1_plate_c1")   # most soft passes, lowest index
        self.assertEqual([t for t, _ in pick.unresolved(self.out)], ["s1_plate"])
        self.assertTrue(pick.contact_sheet(self.out, self.out / "review" / "picks.jpg").exists())

    def test_d_cap_stops_without_exception(self):
        Gen.cap = 2; self.go(scripted([BAD, OK, OK]))
        self.assertEqual(len(Gen.calls), 2)
        j = json.loads((self.out / "s1_plate.pick.json").read_text()); self.assertIn("spend cap", j["reason"])

    def test_e_command_judge(self):
        for body, ok in (("import sys,json; d=json.load(sys.stdin); print(json.dumps({'answers':[True]*len(d['questions'])}))", True),
                         ("import sys; sys.exit(3)", False), ("import time; time.sleep(5)", False)):
            bin = self.out / "bin"; bin.mkdir(exist_ok=True); s = bin / "stubjudge"; s.write_text(f"#!{sys.executable}\n{body}\n"); s.chmod(0o755)
            env = {"FILMKIT_JUDGE": "stubjudge", "PATH": f"{bin}{os.pathsep}{os.environ['PATH']}"}
            with mock.patch.dict(os.environ, env):
                j = pick.command_judge(timeout=1)
                if ok: self.assertEqual(j("x.png", ["a", "b"]), [True, True])
                else: self.assertRaises(RuntimeError, j, "x.png", ["a"])
        with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": ""}): self.assertIsNone(pick.command_judge())

    def test_f_rerun_is_free(self):
        self.go(scripted([BAD, OK, OK])); n = len(Gen.calls); self.go(scripted([]))     # judge never asked either
        self.assertEqual(len(Gen.calls), n)
        (self.out / "s1_plate.pick.json").unlink(); self.go(scripted([BAD, OK, OK])); self.assertEqual(len(Gen.calls), n)  # candidates kept

    def test_questions(self):
        sh = {"check": ["does the train sit in front of the tunnel mouth"]}
        self.assertEqual(len(pick.questions_for("s2_subj")), 3); self.assertEqual(len(pick.questions_for("s2_kite")), 2)
        self.assertEqual(pick.questions_for("s1_plate", sh)[-1][0], sh["check"][0])

    def test_g_stale_candidates_archived(self):
        self.go(scripted([OK, OK, OK])); n = len(Gen.calls)
        self.assertEqual(pick.best_of(self.gen, "s1_plate", "other prompt", 3, Q, judge=scripted([OK, OK, OK])).name, "s1_plate.png")
        self.assertEqual(len(Gen.calls), n + 3)                                        # not served from the old candidates
        self.assertTrue(list((self.out / "rejected").glob("s1_plate_c1_*.png")))
        (self.out / "s1_plate.png").unlink(); m = len(Gen.calls); pick.best_of(self.gen, "s1_plate", "other prompt", 3, Q, judge=scripted([OK, OK, OK]))
        self.assertEqual(len(Gen.calls), m + 3)                                        # winner missing: judged again

    def test_h_fg_checklist_and_check_string(self):
        self.assertNotIn("one object only", [q[0] for q in pick.questions_for("s1_fg")])
        self.assertEqual(pick.questions_for("s1_plate", {"check": "is it dusk"})[-1][0], "is it dusk")

    def test_i_judge_errors_do_not_echo_output(self):
        bin = self.out / "bin"; bin.mkdir(); s = bin / "leaky"; s.write_text(f"#!{sys.executable}\nimport sys; sys.stderr.write('SECRET-TOKEN'); sys.exit(2)\n"); s.chmod(0o755)
        with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": str(s)}):
            with self.assertRaises(RuntimeError) as r: pick.command_judge()("x.png", ["a"])
        self.assertNotIn("SECRET", str(r.exception)); self.assertIn("2", str(r.exception))
        with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": "KEY=abc judge"}): self.assertRaises(RuntimeError, pick.command_judge)

    def test_j_contact_sheet_skips_missing(self):
        self.go(scripted([OK, OK, OK])); (self.out / "s1_plate_c2.png").unlink()
        self.assertTrue(pick.contact_sheet(self.out, self.out / "review" / "picks.jpg").exists())

    def test_p_contact_sheet_skips_unreadable_candidate(self):
        self.go(scripted([OK, OK]), k=2)
        (self.out / "s1_plate_c2.png").write_bytes(b"\x89PNG\r\n\x1a\nbroken")
        im = Image.open(pick.contact_sheet(self.out, self.out / "review" / "picks.jpg")).convert("RGB")
        self.assertEqual(im.getpixel((360, 67)), (110, 110, 110))

    def test_m_contact_sheet_ignores_candidates_outside_art(self):
        Image.new("RGB", (8, 8), (255, 0, 0)).save(self.out / "secret.png")
        art = self.out / "art"; art.mkdir()
        (art / "x.pick.json").write_text(json.dumps({"candidates": ["../secret"], "winner": "../secret", "unresolved": False}))
        im = Image.open(pick.contact_sheet(art, self.out / "review/picks.jpg")).convert("RGB")
        self.assertEqual(im.getpixel((120, 67)), (110, 110, 110))

    def test_q_best_of_rejects_bad_tag_before_touching_outside(self):
        with self.assertRaises(ValueError): pick.best_of(self.gen, "../escaped", "p", 2, Q, judge=scripted([OK, OK]))
        self.assertFalse((self.out / "escaped.png").exists())
        self.assertFalse((self.out / "escaped.pick.json").exists())

    def test_k_non_cap_error_propagates(self):
        class Boom(Gen):
            def image(self, *a, **k): raise RuntimeError("provider error mentioning cap in passing")
        with self.assertRaisesRegex(RuntimeError, "no candidate could be generated"): pick.best_of(Boom(out=self.out), "s1_plate", "p", 3, Q, judge=scripted([OK]))

    def test_l_one_failed_candidate_is_skipped(self):   # a provider "failed" task on c2 stopped a paid run's keys stage (2026-11-29)
        class Flaky(Gen):
            def image(self, tag, *a, **k):
                if tag.endswith("_c2"): raise RuntimeError(f"{tag}: gpt-image-2 failed")
                return super().image(tag, *a, **k)
        w = pick.best_of(Flaky(out=self.out), "s1_plate", "p", 2, Q, judge=scripted([OK]))
        j = json.loads((self.out / "s1_plate.pick.json").read_text())
        self.assertEqual((j["candidates"], j["skipped"], j["winner"]), (["s1_plate_c1"], ["s1_plate_c2"], "s1_plate_c1")); self.assertTrue(w.exists())

    def test_m_changed_refs_and_model_are_new_inputs(self):
        ref = self.out / "ref.png"; ref.write_bytes(b"one")
        pick.best_of(self.gen, "s1_plate", "p", 2, Q, judge=scripted([OK, OK]), refs=[ref])
        n = len(Gen.calls)
        pick.best_of(self.gen, "s1_plate", "p", 2, Q, judge=scripted([OK, OK]), refs=[ref])
        self.assertEqual(len(Gen.calls), n)                                     # same inputs stay free
        ref.write_bytes(b"two")
        pick.best_of(self.gen, "s1_plate", "p", 2, Q, judge=scripted([OK, OK]), refs=[ref])
        self.assertEqual(len(Gen.calls), n + 2)                                 # changed reference bytes regenerate
        n = len(Gen.calls)
        pick.best_of(self.gen, "s1_plate", "p", 2, Q, judge=scripted([OK, OK]), refs=[ref], model="m1")
        self.assertEqual(len(Gen.calls), n + 2)                                 # changed model regenerates
        n = len(Gen.calls)
        pick.best_of(self.gen, "s1_plate", "p", 2, Q, judge=scripted([OK, OK]), refs=[ref], model="m1")
        self.assertEqual(len(Gen.calls), n)

    def test_n_malformed_pick_json_is_stale_and_skipped_by_report_helpers(self):
        self.go(scripted([OK, OK, OK]))
        pj = self.out / "s1_plate.pick.json"; pj.write_text("{oops")
        n = len(Gen.calls)
        self.go(scripted([OK, OK, OK]))
        self.assertEqual(len(Gen.calls), n + 3)                                 # corrupt record is stale, not a crash
        (self.out / "broken.pick.json").write_text("{oops")
        self.assertEqual(pick.unresolved(self.out), [])
        self.assertTrue(pick.contact_sheet(self.out, self.out / "review" / "picks.jpg").exists())

    def test_o_contact_sheet_bounds_untrusted_candidate_columns(self):
        art = self.out / "art"; art.mkdir()
        (art / "empty.pick.json").write_text(json.dumps({"candidates": [], "winner": None, "unresolved": False}))
        self.assertIsNone(pick.contact_sheet(art, self.out / "review/empty.jpg"))
        (art / "empty.pick.json").unlink()
        (art / "huge.pick.json").write_text(json.dumps({"candidates": [""] * 100000, "winner": None, "unresolved": False}))
        p = pick.contact_sheet(art, self.out / "review/huge.jpg")
        self.assertTrue(p.exists())
        self.assertLessEqual(Image.open(p).width, pick.MAX_TILES * 240)

class Make(unittest.TestCase):
    def test_keys_stage_judged(self):
        with tempfile.TemporaryDirectory() as t:
            f = film(t); Gen.calls, Gen.cap = [], None
            judge = pathlib.Path(t) / "j"; judge.write_text(f"#!{sys.executable}\nimport sys,json\nd=json.load(sys.stdin)\nprint(json.dumps({{'answers':[q.startswith(('is the','does','is camera','is there one','is it')) and 'readable' not in q for q in d['questions']]}}))\n"); judge.chmod(0o755)
            with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": str(judge)}), mock.patch.object(make, "Gen", Gen):
                o = mock.Mock(shots=None, redo=False, pick=2, only="keys"); ok, msg = make.s_keys(f, make.load_plan(f), o)
            self.assertTrue(ok, msg); self.assertTrue(list((f / "art").glob("s1_plate_c*.png")) and (f / "art/s1_plate.pick.json").exists())
            self.assertTrue((f / "review/picks.jpg").exists())
