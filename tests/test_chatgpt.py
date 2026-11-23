"""Arg/parse part of filmkit.gen.chatgpt (no browser, no claude call)."""
import unittest
from filmkit.gen import chatgpt as C

class Parse(unittest.TestCase):
    def test_header_and_requests(self):
        h, r = C.parse("# c\nStyle: gouache.\nwolf_a: a white wolf [attach /x/a.png /x/b.jpg]\nbird: a paper bird\n")
        self.assertEqual(h, "Style: gouache.")
        self.assertEqual([q["name"] for q in r], ["wolf_a", "bird"])
        self.assertEqual(r[0]["attach"], ["/x/a.png", "/x/b.jpg"]); self.assertEqual(r[0]["prompt"], "a white wolf")
        self.assertEqual(r[1]["attach"], [])
    def test_errors(self):
        for t in ["only header\n", "H\nno colon here\n", "H\na: x\na: y\n"]:
            with self.assertRaises(ValueError): C.parse(t)
        for t in ["H\na: x [attach /p.png] and y\n", "H\na: x [attach]\n"]:
            with self.assertRaises(ValueError): C.parse(t)
    def test_brief_keeps_rules(self):
        b = C.brief("H.", [dict(name="n1", prompt="p", attach=[])], chat="https://chatgpt.com/c/x")
        for s in ["STOP composer", "Never select, clear", "SENT <name>", "H. p " + C.DELIVER, "https://chatgpt.com/c/x", C.SEL["image"], C.REDELIVER]:
            self.assertIn(s, b)
    def test_assign(self):
        got = C.assign([("a", 100), ("b", 200)], [("f1", 150), ("f2", 160), ("f3", 250), ("old", 50)])
        self.assertEqual(got, {"a": "f2", "b": "f3"})
    def test_dry_cli(self):
        import io, contextlib, tempfile, os
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f: f.write("H\nx: y\n")
        o = io.StringIO()
        with contextlib.redirect_stdout(o): C.main([f.name, "--out", "/tmp/none", "--dry"])
        os.unlink(f.name); self.assertIn("name=x", o.getvalue())

if __name__ == "__main__": unittest.main()
