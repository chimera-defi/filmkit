"""filmkit blocking lint: staging rules on hand-built plans. Offline."""
import io, pathlib, sys, tempfile, unittest
from contextlib import redirect_stdout
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import make
from filmkit.blocking import lint

def shot(i, **kw):
    s = {"id": i, "seconds": 3, "beat": "a quiet hill", "plate": "rolling green hill with a winding dirt road",
         "camera": {"move": "drift", "amount": 1.0}, "fx": [], "props": [], "subject": None}
    s.update(kw); return s
def train(motion="drift-right", y=.8): return {"name": "toy", "prompt": "a toy train enters the tunnel", "motion": motion, "y": y}

class Blocking(unittest.TestCase):
    def test_occlusion(self):
        e, _ = lint({"shots": [shot("s9", props=[train()])]})
        self.assertEqual(len(e), 1); self.assertIn("s9:", e[0]); self.assertIn("nothing is drawn in front", e[0])
        self.assertEqual(lint({"shots": [shot("s9", props=[train()], fg={"prompt": "tunnel mouth", "side": "left"})]})[0], [])
        self.assertEqual(lint({"shots": [shot("s9", props=[train()], lint_ok="clipped in code")]})[0], [])
        for t in ("a toy train, no tunnel", "a toy train rolls, without a tunnel"):
            self.assertEqual(lint({"shots": [shot("s9", props=[{**train(), "prompt": t}])]})[0], [], t)

    def test_matching_beat_does_not_clear_prop_occlusion(self):
        s = shot("s9", beat="walks behind a tree", fg={"prompt": "tree", "side": "left"}, props=[train()])
        errors, _ = lint({"shots": [s]})
        self.assertEqual(len(errors), 1)
        self.assertIn("prop toy enters a tunnel", errors[0])
        s["fg"]["prompt"] = "tree and tunnel mouth"
        self.assertEqual(lint({"shots": [s]})[0], [])

    def test_occlusion_nuances(self):
        still = lint({"shots": [shot("s9", props=[train("still")])]})
        self.assertEqual(still[0], []); self.assertTrue(any("nothing is drawn in front" in w for w in still[1]))   # nothing moves: warn only
        far = {**train(), "prompt": "a train drives slowly along the valley, a tunnel far behind the hills"}
        self.assertEqual([e for e in lint({"shots": [shot("s9", props=[far])]})[0]], [])    # verb and occluder not adjacent
        e, _ = lint({"shots": [shot("s9", props=[train()], fg={"prompt": "mossy stone hill edge", "side": "left"})]})
        self.assertEqual(len(e), 1); self.assertIn("fg prompt does not name", e[0])

    def test_arch_plural_is_an_occluder(self):
        moving = {"name": "train", "prompt": "a toy train rolls along", "motion": "drift-right", "y": .8}
        s = shot("s9", beat="the train passes under the stone arches", props=[moving])
        self.assertEqual(len(lint({"shots": [s]})[0]), 1)
        s = shot("s9", beat="the fox runs into the arch", fg={"prompt": "stone arches", "side": "left"},
                 subject={"prompt": "a fox", "motion": "run"})
        self.assertEqual(lint({"shots": [s]})[0], [])

    def test_nulls_do_not_crash(self):
        s = shot("s9", beat=None, camera={"move": "push", "amount": None}, props=[{"name": "cart", "prompt": "a wooden cart", "motion": None, "y": None}])
        lint({"shots": [s, {**s, "id": "s8"}]})

    def test_support(self):
        cart = lambda y: {"name": "cart", "prompt": "a wooden cart", "motion": "still", "y": y}
        self.assertEqual(len([w for w in lint({"shots": [shot("a", props=[cart(.2)])]})[1] if "floats" in w]), 1)
        self.assertEqual([w for w in lint({"shots": [shot("a", props=[cart(.8)])]})[1] if "floats" in w], [])
        self.assertEqual(len([w for w in lint({"shots": [shot("a", props=[{**cart(.8), "motion": "bob"}])]})[1] if "floats" in w]), 1)
    def test_support_rejects_non_numeric_y_without_crashing(self):
        for y in ("low", [], {}, True, float("nan"), float("inf")):
            cart = {"name": "cart", "prompt": "a wooden cart", "motion": "still", "y": y}
            self.assertEqual(len([w for w in lint({"shots": [shot("a", props=[cart])]})[1] if "floats" in w]), 1, y)

    def test_direction_and_focal(self):
        pan = lambda i, m, plate="rolling green hill with a winding dirt road": shot(i, plate=plate, camera={"move": m, "amount": 1})
        d = lambda sh: [w for w in lint({"shots": sh})[1] if "opposite" in w]
        self.assertEqual(len(d([pan("a", "pan-left"), pan("b", "pan-right")])), 1)
        self.assertEqual(d([pan("a", "pan-left"), pan("b", "pan-right", "stone harbour quay with moored fishing nets")]), [])
        self.assertEqual(d([pan("a", "pan-left"), {**pan("b", "pan-right"), "cutaway": True}]), [])
        sub = lambda i, dr: shot(i, subject={"prompt": "a fox", "motion": "walk", "dir": dr, "pace": .9})
        self.assertEqual(len(d([sub("a", -1), sub("b", 1)])), 1)
        f = lambda i, m, a: shot(i, subject={"prompt": "a fox", "motion": "still"}, camera={"move": m, "amount": a})
        self.assertEqual(len([w for w in lint({"shots": [f("a", "push", 1), f("b", "pull", 3)]})[1] if "lens" in w]), 1)
        self.assertEqual([w for w in lint({"shots": [f("a", "push", 1), f("b", "pull", 1.5)]})[1] if "lens" in w], [])

    def test_dead_shot(self):
        dead = shot("d", camera={"move": "drift", "amount": 0}, subject={"prompt": "a fox", "motion": "still"})
        self.assertEqual(len([w for w in lint({"shots": [dead]})[1] if "dead shot" in w]), 1)
        self.assertEqual([w for w in lint({"shots": [{**dead, "fx": ["mist"]}]})[1] if "dead shot" in w], [])

    def test_shipped_brief_clean(self):
        p = make.parse_brief((ROOT / "examples/brief.md").read_text())
        self.assertEqual(lint(p)[0], [])

    def test_s_plan_prints_error(self):
        p = make.parse_brief((ROOT / "examples/brief.md").read_text())
        p["shots"][0]["id"] = "s1"; p["shots"][0]["props"] = [train()]; p["shots"][0]["fg"] = None
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            ok, msg = make.s_plan(pathlib.Path(d), p, None)
        self.assertFalse(ok); self.assertIn("s1:", msg); self.assertIn("nothing is drawn in front", msg)

if __name__ == "__main__": unittest.main()

class InteriorLightTail(unittest.TestCase):
    def test_dusk_in_a_real_setting_still_counts_as_one_scene(self):
        P = make.parse_brief("character: a small girl in a raincoat\n- Wide: a valley at dusk\n- The girl walks left along the bridge\n- Wide: she runs across the field\n"
                             "- Close: she lifts the lantern (act: lifts the lantern, hair moves)\n")
        self.assertTrue(any("180-degree rule" in w for w in lint(P)[1]))
    def test_two_interiors_are_two_scenes(self):
        from filmkit.blocking import same_scene
        sh = make.parse_brief("title: T\nseconds: 10\ncharacter: a keeper\n- Wide: a rocky island at dusk.\n- Medium: The keeper climbs stairs inside the lighthouse.\n"
                              "- Medium: Inside the mill the keeper finds a ladder.\n")["shots"]
        self.assertIn("dusk light through the windows", sh[1]["plate"]); self.assertFalse(same_scene(sh[1], sh[2]))
