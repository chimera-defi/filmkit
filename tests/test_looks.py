"""Looks are a config choice: `look: <name>` in a brief sets the scene style, the cut-out and gait prompts, the grade and the fx."""
import pathlib, subprocess, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from filmkit import make, styles

BRIEF = "title: T\nseconds: 8\n{look}character: a fox in a blue scarf\n- Wide: a valley, a bridge\n- Medium: the fox walks to the tunnel\n"

class TestLooks(unittest.TestCase):
    def test_default_look_prompts_unchanged(self):
        # old films must keep their stale-art keys: the default prompts are byte-identical to the pre-looks strings
        self.assertEqual(make.SPRITE, "one cut-out sprite on a plain flat solid magenta #ff00ff background, nothing else in the image: no scenery, "
                         "no ground, no base or platform under the feet, no shadow, no frame. Hand-painted anime watercolour look. Subject: ")
        p = make.parse_brief(BRIEF.format(look=""))
        self.assertNotIn("look", p); self.assertEqual(p["style"], make.STYLE); self.assertEqual(make.sprite(p), make.SPRITE)
        self.assertTrue(make.gait_prompt("walk", p).startswith("Hand-painted anime watercolour look. A character animation walk-cycle sheet"))
        self.assertEqual(p["shots"][0]["fx"][:2], ["mist", "motes"])

    def test_named_look_reaches_every_prompt_and_the_grade(self):
        lk = styles.look("papercut"); p = make.parse_brief(BRIEF.format(look="look: Papercut\n"))
        self.assertEqual((p["look"], p["style"]), ("papercut", lk["style"]))
        self.assertIn(lk["sprite"], make.sprite(p)); self.assertNotIn("anime", make.sprite(p) + make.gait_prompt("walk", p))
        self.assertEqual(p["shots"][0]["fx"], lk["fx"]); self.assertEqual(make.look_of(p)["grade"], lk["grade"])
        self.assertEqual(make.parse_brief(BRIEF.format(look="look: papercut\nstyle: my own words\n"))["style"], "my own words")

    def test_estimate_keys_follow_the_look(self):
        # estimate.input_key is the stale key make uses: a keyed cut-out under another look is new art, under the default it is unchanged
        import tempfile; from filmkit import estimate
        f = pathlib.Path(tempfile.mkdtemp()); d, pc = (make.parse_brief(BRIEF.format(look=x)) for x in ("", "look: papercut\n"))
        job = next(j for j in estimate.key_jobs(d) if j[3])
        self.assertNotEqual(estimate.input_key(f, d, job), estimate.input_key(f, pc, job))
        from filmkit import stale; self.assertEqual(estimate.input_key(f, d, job), stale.input_key(make.SPRITE + job[1], estimate.char_ref(f, d, job[0]), job[2], None))

    def test_unknown_look_is_style_text(self):
        p = make.parse_brief(BRIEF.format(look="look: charcoal sketch on grey paper\n"))
        self.assertNotIn("look", p); self.assertEqual(p["style"], "charcoal sketch on grey paper"); self.assertEqual(make.sprite(p), make.SPRITE)

    def test_non_string_or_blank_look_is_safe(self):
        self.assertIsNone(styles.look(123)); self.assertIsNone(styles.look(["papercut"]))
        self.assertEqual(styles.look("   "), styles.look()); self.assertEqual(styles.look(None), styles.look())
        self.assertEqual(make.look_of({"look": 123}), styles.look())

    def test_every_look_is_complete_and_its_grade_runs(self):
        for name, lk in styles.LOOKS.items():
            self.assertEqual(set(lk) >= {"style", "sprite", "grade", "fx"}, True, name)
            self.assertTrue(set(lk["fx"]) <= set(make.FXS), name)
            self.assertFalse(set(lk["grade"]) & set(";[]'"), f"{name}: the grade is spliced into finish.sh's filter graph: one chain, no ; [ ] or quotes")
            r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=64x36:d=0.1", "-vf", lk["grade"], "-f", "null", "-"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{name}: {r.stderr[-200:]}")

if __name__ == "__main__": unittest.main()
