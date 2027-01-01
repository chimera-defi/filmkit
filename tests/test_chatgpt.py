"""Arg/parse part of filmkit.gen.chatgpt (no browser, no claude call)."""
import pathlib, unittest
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
        for t in ["H\na: x [attach /p.png] and y\n", "H\na: x [attach]\n", "H\na: x [attach  ]\n"]:
            with self.assertRaises(ValueError): C.parse(t)
    def test_dot_and_parent_names_are_rejected(self):
        for bad in (".", ".."):
            with self.assertRaises(ValueError): C.parse(f"H\n{bad}: x\n")
    def test_brief_keeps_rules(self):
        b = C.brief("H.", [dict(name="n1", prompt="p", attach=[])], chat="https://chatgpt.com/c/x")
        for s in ["STOP composer", "Never select, clear", "SENT <name>", "CHAT <the page URL>", "close every tab you opened", "restore a saved draft", "H. p " + C.DELIVER, "https://chatgpt.com/c/x", C.SEL["image"], C.REDELIVER]:
            self.assertIn(s, b)
    def test_brief_picks_browser(self):
        b = C.brief("H.", [dict(name="n1", prompt="p", attach=[])])
        for s in ["list_connected_browsers", "STOP at the first", "select_browser it again", "print only 'STOP page: not signed in", "BROWSER <id>", "NEW tab"]: self.assertIn(s, b)
        self.assertLess(b.index("list_connected_browsers"), b.index("Open https://chatgpt.com/ in a new tab (new chat)"))   # pick before the chat
        old, C.BROWSER = C.BROWSER, "abc-123"
        try:
            b2 = C.brief("H.", [dict(name="n1", prompt="p", attach=[])])
            self.assertIn("select_browser abc-123, then", b2); self.assertIn("STOP browser: <the exact error text>", b2)
        finally: C.BROWSER = old
    def test_assign(self):
        got = C.assign([("a", 100), ("b", 200)], [("f1", 150), ("f2", 160), ("f3", 250), ("old", 50)])
        self.assertEqual(got, {"a": "f2", "b": "f3"})
    def test_collect_label_opaque_handling(self):
        out = "s3.png src=/in/a.png size=(1536, 1024) mode=RGB clear=0.000 half=0.000 HAZE\n"
        self.assertEqual(C.collect_label(out, opaque=False), ("(1536, 1024)", "HAZE"))
        self.assertEqual(C.collect_label(out, opaque=True), ("(1536, 1024)", "OPAQUE (alpha n/a)"))
        out_pass = "sheet.png src=/in/b.png size=(1536, 1024) mode=RGBA clear=0.510 half=0.012 PASS\n"
        self.assertEqual(C.collect_label(out_pass, opaque=False), ("(1536, 1024)", "PASS"))
        self.assertIsNone(C.collect_label("error: no inbox PNG"))
    def test_dry_cli(self):
        import io, contextlib, tempfile, os
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f: f.write("H\nx: y\n")
        o = io.StringIO()
        with contextlib.redirect_stdout(o): C.main([f.name, "--out", "/tmp/none", "--opaque", "--dry"])
        os.unlink(f.name); self.assertIn("name=x", o.getvalue())
    def test_outbox_export(self):
        import tempfile, json, hashlib, os
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "ref.png"); Image.effect_noise((1672, 941), 80).convert("RGB").save(src)
            box = os.path.join(d, "outbox"); os.mkdir(box)
            name, n, size = C.export(src, box, "c1_plate_0")
            self.assertRegex(name, r"^fk_c1_plate_0_[0-9a-f]{8}\.jpg$"); self.assertLessEqual(n, C.CHUNK * C.CHUNKS)
            self.assertAlmostEqual(size[0] / size[1], 1672 / 941, places=2)
            data = pathlib.Path(box, name).read_bytes()
            side = json.loads(pathlib.Path(box, ".sha-cache", name + ".json").read_text())
            self.assertEqual(side["sha256"], hashlib.sha256(data).hexdigest()); self.assertEqual(side["size"], len(data))
            self.assertEqual(side["mtime_ns"], os.stat(os.path.join(box, name)).st_mtime_ns)
            r = C.stage([dict(name="c1_plate", prompt="edit it", attach=[src]), dict(name="b", prompt="p", attach=[])], box)
            self.assertEqual(r[0]["attach"], []); self.assertNotIn("fetch", r[1])
            b = C.brief("H.", r)
            self.assertIn("file_export_read", b); self.assertIn(name, b); self.assertIn("attach=none", b)
            self.assertIn("STOP composer", b); self.assertIn("are for ChatGPT", b)
    def test_export_rejects_unsafe_tag(self):
        import tempfile, os
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src.png"; Image.new("RGB", (32, 32), (1, 2, 3)).save(src)
            out = d / "out"; (out / "fk_x").mkdir(parents=True)
            for bad in ("x/../../escaped", "../escaped", "a\\b", "a\nb"):
                with self.subTest(bad=bad):
                    with self.assertRaises(ValueError): C.export(src, out, bad)
            self.assertEqual([p.name for p in d.iterdir() if p.name not in ("src.png", "out")], [])
    def test_outbox_edges(self):
        import tempfile, os
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            rgba = os.path.join(d, "a.png"); Image.new("RGBA", (40, 20), (0, 0, 0, 0)).save(rgba)
            box = os.path.join(d, "new", "outbox")                 # created on demand
            name, n, size = C.export(rgba, box, "s_0")
            self.assertEqual(size, (40, 20))                       # tiny: not upscaled
            with Image.open(os.path.join(box, name)) as out_im:
                self.assertEqual(out_im.getpixel((5, 5))[0] > 240, True)   # alpha -> white, not black
            other = os.path.join(d, "b.png"); Image.new("RGB", (40, 20), "red").save(other)
            self.assertNotEqual(C.export(other, box, "s_0")[0], name)   # same request name, new content: new file
            big = os.path.join(d, "n.png"); Image.effect_noise((800, 450), 120).convert("RGB").save(big)
            with self.assertRaises(ValueError): C.export(big, box, "x", limit=500)
            r = C.stage([dict(name="q", prompt="p", attach=[big])], os.path.join(d, "dry"), write=False)
            self.assertIn("file_export_read", r[0]["fetch"]); self.assertFalse(os.path.exists(os.path.join(d, "dry")))

    def test_missing_inbox_dir_is_refused_before_launching_worker(self):
        import io, contextlib, tempfile, os
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            req = pathlib.Path(d) / "req.txt"; req.write_text("H\nclip: a clip\n")
            old = C.INBOX; C.INBOX = os.path.join(d, "missing-inbox")
            try:
                with mock.patch.object(C.subprocess, "run", side_effect=AssertionError("worker must not launch")):
                    with self.assertRaises(SystemExit) as cm:
                        C.main([str(req), "--out", os.path.join(d, "out")])
                self.assertIn("CHATGPT_INBOX is not a directory", str(cm.exception))
            finally:
                C.INBOX = old

    def test_hidden_inbox_files_are_ignored(self):
        import os, subprocess, tempfile, time
        from unittest import mock
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); inbox = d / "inbox"; inbox.mkdir(); out = d / "out"
            real = inbox / "real.png"; Image.new("RGBA", (16, 16), (0, 0, 0, 0)).save(real)
            hidden = inbox / ".hidden.png"; Image.new("RGBA", (8, 8), (255, 0, 0, 255)).save(hidden)
            now = int(time.time()); os.utime(real, (now - 2, now - 2)); os.utime(hidden, (now - 1, now - 1))
            log = f"SENT cat {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(now - 3))}\n"
            req = d / "req.txt"; req.write_text("H\ncat: x\n")
            real_run = subprocess.run
            def run(cmd, **kw):
                return mock.Mock(stdout=log) if cmd[0] == "claude" else real_run(cmd, **kw)
            old = C.INBOX; C.INBOX = str(inbox)
            try:
                with mock.patch.object(C.subprocess, "run", side_effect=run):
                    C.main([str(req), "--out", str(out)])
            finally:
                C.INBOX = old
            with Image.open(out / "cat.png") as im: self.assertEqual(im.size, (16, 16))

if __name__ == "__main__": unittest.main()
