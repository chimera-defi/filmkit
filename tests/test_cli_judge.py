"""cli_judge with a fake claude/agy on PATH: no network."""
import json, os, pathlib, subprocess, sys, tempfile, unittest
from unittest import mock
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit.judges import cli_judge
from filmkit.gen import pick

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory(); self.p = pathlib.Path(self.d.name)
        Image.new("RGB", (8, 8)).save(self.p / "a.png"); (self.p / "bin").mkdir()
    def tearDown(self): self.d.cleanup()
    def fake(self, name, body):
        s = self.p / "bin" / name; s.write_text(f"#!{sys.executable}\nimport sys\n{body}\n"); s.chmod(0o755)
    def run_j(self, cli, qs=("a", "b")):
        env = dict(os.environ, FILMKIT_JUDGE_CLI=cli, PATH=f"{self.p / 'bin'}{os.pathsep}{os.environ['PATH']}")
        return subprocess.run([sys.executable, "-m", "filmkit.judges.cli_judge"], input=json.dumps({"image": str(self.p / "a.png"), "questions": list(qs)}),
                              capture_output=True, text=True, cwd=ROOT, env=env)
    def test_parse(self):
        self.assertEqual(cli_judge.parse('ok {"answers": ["Yes", "no."]} bye', 2), [True, False])
        self.assertEqual(cli_judge.parse('{"answers": [true, false]}', 2), [True, False])
        for bad in ('{"answers": ["yes"]}', '{"answers": ["maybe", "no"]}', "no json", '{"x": 1}', '{"answers": ["yes", "no"]} {"answers": ["yes"]}'): self.assertIsNone(cli_judge.parse(bad, 2))
    def test_both_clis_and_pick_contract(self):
        self.fake("claude", 'print("sure\\n{\\"answers\\": [\\"yes\\", \\"no\\"]}")')
        self.fake("agy", 'assert "--effort" in sys.argv; print(\'{"answers": ["no", "no"]}\')')
        r = self.run_j("claude"); self.assertEqual((r.returncode, json.loads(r.stdout)), (0, {"answers": [True, False]}))
        r = self.run_j("agy"); self.assertEqual(json.loads(r.stdout), {"answers": [False, False]})
        env = {"FILMKIT_JUDGE": f"{sys.executable} -m filmkit.judges.cli_judge", "FILMKIT_JUDGE_CLI": "claude",
               "PATH": f"{self.p / 'bin'}{os.pathsep}{os.environ['PATH']}", "PYTHONPATH": str(ROOT)}
        with mock.patch.dict(os.environ, env): self.assertEqual(pick.command_judge(timeout=20)(self.p / "a.png", ["a", "b"]), [True, False])
    def test_nested_json_reply(self):
        self.fake("claude", 'print(\'{"answers": ["yes", "no"], "details": {"why": "x"}}\')')
        r = self.run_j("claude"); self.assertEqual((r.returncode, json.loads(r.stdout)), (0, {"answers": [True, False]}))
        self.assertEqual(cli_judge.parse('{"answers": ["yes", "no"], "extra": {"answers": ["no", "yes"]}}', 2), [True, False])
    def test_rejects_malformed_input_schema(self):
        self.fake("claude", 'print(\'{"answers": ["yes", "yes", "yes"]}\')')
        env = dict(os.environ, FILMKIT_JUDGE_CLI="claude", PATH=f"{self.p / 'bin'}{os.pathsep}{os.environ['PATH']}")
        for payload in ({"image": str(self.p / "a.png"), "questions": "abc"},
                        {"image": ["x"], "questions": ["a"]},
                        {"image": str(self.p / "a.png"), "questions": [1]},
                        ["not", "an", "object"]):
            with self.subTest(payload=payload):
                r = subprocess.run([sys.executable, "-m", "filmkit.judges.cli_judge"], input=json.dumps(payload),
                                   capture_output=True, text=True, cwd=ROOT, env=env)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("bad input JSON", r.stderr)
    def test_failures_report_code_only(self):
        self.fake("claude", 'sys.stderr.write("SECRET-KEY"); print("SECRET-KEY"); sys.exit(7)')
        r = self.run_j("claude"); self.assertNotEqual(r.returncode, 0)
        self.assertIn("code 7", r.stderr); self.assertNotIn("SECRET", r.stderr + r.stdout)
        self.fake("agy", 'print("I cannot tell")'); self.assertNotEqual(self.run_j("agy").returncode, 0)
        self.assertNotEqual(self.run_j("nope").returncode, 0)

if __name__ == "__main__": unittest.main()


class TestWindow(unittest.TestCase):
    def test_window_clamps(self):
        import os
        from filmkit.judges import cli_judge
        for v, want in (("60", 28.0), ("abc", 25.0), ("nan", 25.0), ("0", 1.0), ("10", 10.0)):
            os.environ["FILMKIT_JUDGE_TIMEOUT"] = v
            self.assertEqual(cli_judge.window(), want)
        os.environ.pop("FILMKIT_JUDGE_TIMEOUT")
