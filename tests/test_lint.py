"""filmkit lint: plan rules before paid calls. Offline."""
import copy, io, pathlib, sys, tempfile, unittest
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

    def test_camera_speed(self):
        p = plan("examples/brief.md"); p["size"] = "1920x1080"
        p["shots"][0]["seconds"] = 1.5; p["shots"][0]["camera"] = {"move": "pan-right", "amount": 1}
        self.assertEqual(len(lint(p)[1]), 1)
        self.assertEqual(lint(plan("tests/fixtures/coldstart_brief3.md"))[1], [])

    def test_s_plan_refuses(self):
        p = with_subject("a fox standing on the river bank")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(make, "Gen") as g, redirect_stdout(io.StringIO()):
            ok, msg = make.s_plan(pathlib.Path(d), p, None)
        self.assertFalse(ok); self.assertIn("names a setting", msg); g.assert_not_called()

if __name__ == "__main__": unittest.main()
