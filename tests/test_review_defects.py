"""Review defects from anime-learnings: empty key, unreadable loudness, lint tolerance, estimate redo, --shot ids, s_clips caps. Offline."""
import copy, io, os, pathlib, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tests"))
from filmkit import estimate, make
from filmkit.cut import loud
from filmkit.gen import gen
from filmkit.lint import lint
from test_make import film, FakeGen

class Defects(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        e = mock.patch.dict(os.environ, {"HOME": self.tmp.name}); e.start(); self.addCleanup(e.stop); os.environ.pop("GEN_API_KEY", None)

    def test_blank_key_is_missing(self):
        with mock.patch.dict(os.environ, {"GEN_API_KEY": "   "}):
            with self.assertRaises(RuntimeError): gen.load_key("apimart")
        (pathlib.Path(self.tmp.name) / "secrets").mkdir(); (pathlib.Path(self.tmp.name) / "secrets/apimart_api_key").write_text("\n")
        with self.assertRaises(RuntimeError): gen.load_key("apimart")

    def test_loud_unreadable_raises(self):
        bad = pathlib.Path(self.tmp.name) / "nope.wav"; bad.write_bytes(b"not audio")
        with self.assertRaises(RuntimeError): loud.measure(bad)

    def test_lint_tolerates_missing_fields(self):
        p = make.parse_brief((ROOT / "examples/brief.md").read_text())
        for edit in (lambda p: p["shots"][0].update(seconds=0), lambda p: p["shots"][0].pop("seconds"),
                     lambda p: p.pop("size"), lambda p: p["shots"][0].pop("camera")):
            q = copy.deepcopy(p); edit(q); lint(q)

    def test_estimate_redo_without_char(self):
        d = film(self.tmp.name); p = make.load_plan(d); (d / "art").mkdir(exist_ok=True)
        for j in estimate.pending(d, p)["images"]: (d / "art" / f"{j[0]}.png").write_bytes(b"x")
        (d / "art/char.png").unlink(missing_ok=True)
        estimate.pending(d, p, redo=True)

    def test_unknown_shot_and_clips_cap(self):
        d = film(self.tmp.name)
        with self.assertRaises(SystemExit) as c, redirect_stdout(io.StringIO()): make.main([str(d), "--shot", "zz9", "--dry"])
        self.assertIn("zz9", str(c.exception)); self.assertIn("s1", str(c.exception))
        with mock.patch.object(make.env, "doctor", return_value=[("ffmpeg", False, "missing"), ("playwright", False, "missing")]), \
             redirect_stdout(io.StringIO()):
            self.assertEqual(make.main([str(d), "--dry"]), 0)
        p = make.load_plan(d); p["shots"][0]["clip"] = {"prompt": "it moves", "seconds": 4}; p["caps"]["total"] = 0.0001; FakeGen.calls.clear()
        with mock.patch.object(make, "Gen", FakeGen), redirect_stdout(io.StringIO()):
            ok, msg = make.s_clips(d, p, mock.Mock(shots=None, redo=False))
        self.assertFalse(ok); self.assertEqual(FakeGen.calls, [])

if __name__ == "__main__": unittest.main()
