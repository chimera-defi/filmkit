"""filmkit lint: plan rules before paid calls. Offline."""
import io, pathlib, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import make
from filmkit.lint import asserted, lint

def plan(path): return make.parse_brief((ROOT / path).read_text())
def with_subject(prompt, **kw):
    p = plan("examples/brief.md"); s = p["shots"][0]
    s["subject"] = {"prompt": prompt, "h": .4, "y": .9, "x": .5, "motion": "breathe"}; s.update(kw); return p

class Lint(unittest.TestCase):
    def test_generated_plans_clean(self):
        for b in ("examples/brief.md", "tests/fixtures/coldstart_brief.md", "tests/fixtures/coldstart_brief3.md"):
            self.assertEqual(lint(plan(b))[0], [], b)
        self.assertNotIn("ground", asserted("a fox, no ground, no shadow"))

    def test_setting_in_keyed_prompt(self):
        e = lint(with_subject("a fox standing on the river bank"))[0]
        self.assertEqual(len(e), 1); self.assertIn("s1:", e[0])
        self.assertEqual(lint(with_subject("a fox, no ground, no shadow"))[0], [])

    def test_override(self):
        p = with_subject("a fox standing on the river bank", lint_ok="reflection needs water")
        self.assertEqual(lint(p), ([], []))

    def test_clip_length_uses_plan_model_pin(self):
        p = {"size": "1920x1080", "characters": {}, "clips": {"model": "kling-v4-flash"}, "shots": [
            {"id": "s1", "seconds": 6.0, "beat": "a hill at dusk", "camera": {"move": "push"}, "clip": {"prompt": "wind"}}]}
        self.assertIn("s1: shot is 6 s but kling-v4-flash clip is 5 s", " ".join(lint(p)[1]))

    def test_camera_speed(self):
        p = plan("examples/brief.md"); p["size"] = "1920x1080"
        p["shots"][0]["seconds"] = 1.5; p["shots"][0]["camera"] = {"move": "pan-right", "amount": 1}
        self.assertEqual(len(lint(p)[1]), 1)
        self.assertEqual(lint(plan("tests/fixtures/coldstart_brief3.md"))[1], [])

    def test_framing_hold(self):
        p = plan("examples/brief.md"); s3, s4 = p["shots"][2], p["shots"][3]
        s3["camera"] = {"move": "pan-left", "amount": 1.0}; s4["camera"] = {"move": "pan-left", "amount": 1.0}
        s4["seconds"] = 7.0
        self.assertIn("the same camera framing held 12.5 s", " ".join(lint(p)[1]))
        s4["seconds"] = 5.5
        self.assertEqual(lint(p)[1], [])
        p["shots"][0]["seconds"] = 13.0
        self.assertIn("the same camera framing held 13 s", " ".join(lint(p)[1]))

    def test_negated_character_is_not_missing(self):
        p = {"size": "1920x1080", "characters": {"fox": "a fox", "girl": "a girl"}, "shots": [
            {"id": "s1", "beat": "no fox, the girl waves by the gate", "cast": ["girl"], "camera": {"move": "push"}, "seconds": 4}]}
        self.assertEqual([w for w in lint(p)[1] if "cast is" in w], [])
        p["shots"][0]["beat"] = "no child, just the wind"
        p["shots"][0]["cast"] = []
        self.assertEqual([w for w in lint(p)[1] if "names a person" in w], [])
        p["shots"][0]["beat"] = "the child waves by the gate"
        self.assertEqual(len([w for w in lint(p)[1] if "names a person" in w]), 1)
        p["shots"][0]["cast"] = ["girl"]
        for beat in ("no hat and the fox runs", "the girl is not afraid and the fox runs",
                     "she has no idea the fox waits there", "the girl did not see the fox"):
            p["shots"][0]["beat"] = beat
            warns = [w for w in lint(p)[1] if "cast is" in w]
            self.assertEqual(len(warns), 1, beat); self.assertIn("fox", warns[0])

    def test_s_plan_refuses(self):
        p = with_subject("a fox standing on the river bank")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(make, "Gen") as g, redirect_stdout(io.StringIO()):
            ok, msg = make.s_plan(pathlib.Path(d), p, None)
        self.assertFalse(ok); self.assertIn("names a setting", msg); g.assert_not_called()

def story(*beats, props=None, **kw):
    """A minimal plan whose shots carry only beats (and optional per-shot props)."""
    sh = [{"id": f"s{i + 1}", "beat": b, "props": (props or {}).get(i, [])} for i, b in enumerate(beats)]
    sh[0].update(kw); return {"characters": {"girl": {}}, "shots": sh}
def pay(p): return [w for w in lint(p)[1] if "plants" in w or "unchanged" in w]
KITE = {0: [{"name": "kite", "prompt": "a red kite"}]}

class Payoff(unittest.TestCase):
    def test_planted_and_paid_off(self):
        self.assertEqual(pay(story("a kite rises over the hill", "the girl smiles", "the kite snags in a tree", props=KITE)), [])

    def test_planted_and_dropped(self):
        w = pay(story("a kite rises over the hill", "the girl smiles", "she walks home", props=KITE))
        self.assertEqual(len(w), 1); self.assertIn('s1: plants "kite"', w[0])

    def test_held_object_dropped(self):
        self.assertEqual(len(pay(story("the girl carries a basket to the gate", "she walks on"))), 1)

    def test_flies_away_then_back_unchanged(self):
        w = pay(story("a bug flies away", "the girl waits", "the bug sits on the gate", props={0: [{"name": "bug", "prompt": "a bug"}]}))
        self.assertEqual(len(w), 1); self.assertIn('s3: "bug" is back unchanged', w[0])

    def test_flies_away_then_eaten(self):
        p = story("a bug flies away", "the girl waits", "a wolf eats the bug, eaten whole", props={0: [{"name": "bug", "prompt": "a bug"}]})
        self.assertEqual(pay(p), [])
        self.assertEqual(pay(story("a bug flies away", "the girl waits", "the bug returns to the gate", props={0: [{"name": "bug", "prompt": "a bug"}]})), [])

    def test_negated_is_not_a_plant(self):
        self.assertEqual(pay(story("the girl stands, no kite in the sky", "she walks home")), [])

    def test_characters_not_tracked(self):
        self.assertEqual(pay(story("the girl waves", "a hill", props={0: [{"name": "girl", "prompt": "a girl"}]})), [])

    def test_lint_ok_skips(self):
        self.assertEqual(pay(story("a kite rises", "she walks home", props=KITE, lint_ok="the kite is cut on purpose")), [])

    def test_lantern_example_clean(self):
        self.assertEqual(pay(plan("examples/lantern/brief.md")), [])

class Reaction(unittest.TestCase):
    def rx(self, *beats, **kw): return [w for w in lint(story(*beats, **kw))[1] if "reacts" in w]

    def test_event_without_reaction(self):
        w = self.rx("the lantern breaks on the stones", "the girl walks home", "night comes")
        self.assertEqual(len(w), 1); self.assertIn('s1: "the lantern breaks" and no one reacts in s1-s2', w[0])

    def test_reaction_same_or_next_shot(self):
        self.assertEqual(self.rx("the lantern breaks and the girl gasps", "she walks"), [])
        self.assertEqual(self.rx("the lantern breaks", "the girl cries", "she walks"), [])

    def test_reaction_too_late_and_no_characters(self):
        self.assertEqual(len(self.rx("the lantern breaks", "a hill", "the girl cries")), 1)
        p = story("the lantern breaks", "a hill"); p["characters"] = {}
        self.assertEqual([w for w in lint(p)[1] if "reacts" in w], [])

    def test_quiet_cases(self):
        self.assertEqual(self.rx("night falls over the valley", "she walks"), [])
        self.assertEqual(self.rx("no storm, the girl walks", "she walks"), [])
        self.assertEqual(self.rx("leaves fall around her", "she eats an apple", "she walks"), [])
        self.assertEqual(self.rx("the lantern breaks", "a hill", lint_ok="deliberate"), [])

class Permanence(unittest.TestCase):
    def pm(self, *beats): 
        p = story(*beats)
        for s in p["shots"]: s["subject"] = {"char": "girl", "prompt": "a girl"}
        return [w for w in lint(p)[1] if "does not name it" in w]

    def test_held_object_vanishes(self):
        w = self.pm("the girl holds a lantern by the gate", "the girl walks into the woods")
        self.assertEqual(len(w), 1); self.assertIn('s2: girl held "lantern" in s1', w[0])

    def test_named_or_put_down(self):
        self.assertEqual(self.pm("the girl holds a lantern by the gate", "she lifts the lantern high"), [])
        self.assertEqual(self.pm("the girl holds a lantern, then puts it down", "the girl walks on"), [])
        self.assertEqual(self.pm("the girl holds still, watching", "the girl walks on"), [])
        p = story("the girl holds a lantern by the gate", "the girl walks into the woods")
        for s in p["shots"]: s["subject"] = {"prompt": "a girl holding a paper lantern"}
        self.assertEqual([w for w in lint(p)[1] if "does not name it" in w], [])   # the cut-out prompt keeps it

    def test_other_character_next(self):
        p = story("the girl holds a lantern by the gate", "a fox runs")
        p["shots"][0]["subject"] = {"char": "girl", "prompt": "a girl"}; p["shots"][1]["subject"] = {"char": "fox", "prompt": "a fox"}
        self.assertEqual([w for w in lint(p)[1] if "does not name it" in w], [])

if __name__ == "__main__": unittest.main()
