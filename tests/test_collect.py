import contextlib, io, os, pathlib, stat, subprocess, sys, tempfile, time, unittest
from unittest import mock
from PIL import Image
from filmkit.gen import chatgpt, collect

class Collect(unittest.TestCase):
    def run_collect(self, img, opaque=False):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "in.png"); img.save(src)
            c = subprocess.run([sys.executable, chatgpt.COLLECT, "--src", src, "--name", "s.png", "--out", os.path.join(d, "out")],
                               capture_output=True, text=True)
            self.assertEqual(c.returncode, 0, c.stderr)
            self.assertTrue(os.path.exists(os.path.join(d, "out", "s.png")))
            return chatgpt.collect_label(c.stdout, opaque=opaque)

    def test_default_collector_is_in_the_kit(self):
        self.assertTrue(os.path.exists(chatgpt.COLLECT) or os.environ.get("CHATGPT_COLLECT"))

    def test_inbox_discovery_is_case_insensitive(self):
        from filmkit.gen import collect
        with tempfile.TemporaryDirectory() as d:
            for n in ("a.PNG", "b.JPG", "c.webp", "notes.txt"):
                open(os.path.join(d, n), "wb").write(b"x")
            found = sorted(os.path.basename(f) for f in collect.inbox_pngs(d))
            self.assertEqual(found, ["a.PNG", "b.JPG", "c.webp"])

    def test_cutout_passes_and_plate_reads_opaque(self):
        cut = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); cut.paste((200, 50, 50, 255), (8, 8, 24, 24))
        self.assertEqual(self.run_collect(cut), ("(64, 64)", "PASS"))
        plate = Image.new("RGBA", (64, 64), (90, 120, 160, 255))
        self.assertEqual(self.run_collect(plate)[1], "HAZE")
        self.assertIn("OPAQUE", self.run_collect(plate, opaque=True)[1])

class CollectCli(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = pathlib.Path(self.t.name)
        self.inbox = self.d / "inbox"; self.inbox.mkdir()

    def tearDown(self):
        self.t.cleanup()

    def run_main(self, argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(collect, "INBOX", str(self.inbox)):
            collect.main(argv)
        return out.getvalue()

    def test_verdict_inbox_nested_and_list(self):
        from PIL import Image
        cut = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); cut.paste((200, 50, 50, 255), (8, 8, 24, 24))
        a = self.inbox / "a.png"; cut.save(a)
        nested = self.inbox / "sub" / "deeper"; nested.mkdir(parents=True)
        b = nested / "b.PNG"; cut.save(b)
        old = self.inbox / "old.png"; cut.save(old)
        for f, ts in ((a, 100), (b, 200), (old, 50)): os.utime(f, (ts, ts))
        self.assertEqual(collect.verdict(a)[2], "PASS")
        self.assertEqual([os.path.basename(x) for x in collect.inbox_pngs(self.inbox, 150)], ["b.PNG"])
        self.assertEqual([os.path.basename(x) for x in collect.inbox_pngs(self.inbox)], ["old.png", "a.png", "b.PNG"])
        listed = self.run_main(["--list", "--since", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(150))])
        self.assertIn("b.PNG", listed); self.assertNotIn("old.png", listed)

    def test_newest_pick_preview_and_conversion(self):
        from PIL import Image
        cut = Image.new("RGBA", (120, 80), (0, 0, 0, 0)); cut.paste((200, 50, 50, 255), (20, 20, 100, 60))
        src = self.inbox / "shot.png"; cut.save(src); os.utime(src, (100, 100))
        out = self.d / "art"; prev = self.d / "p.jpg"
        text = self.run_main(["--name", "picked.png", "--out", str(out), "--preview", str(prev), "--bg", "10,20,30"])
        self.assertTrue((out / "picked.png").is_file())
        self.assertIn("size=(120, 80)", text); self.assertIn("PASS", text)
        with Image.open(prev) as im:
            self.assertEqual(im.mode, "RGB"); self.assertEqual(im.size, (120, 80))
            px = im.getpixel((2, 2)); self.assertTrue(all(abs(v - want) < 25 for v, want in zip(px, (10, 20, 30))), px)
        jpg = self.d / "flat.jpg"; Image.new("CMYK", (40, 30), (0, 0, 0, 0)).save(jpg)
        text = self.run_main(["--src", str(jpg), "--name", "flat.png", "--out", str(out)])
        with Image.open(out / "flat.png") as im: self.assertEqual((im.format, im.mode), ("PNG", "RGB"))
        self.assertIn("size=(40, 30)", text)
        same_dir = self.run_main(["--src", str(out / "picked.png"), "--name", "picked.png", "--out", str(out)])
        self.assertIn("PASS", same_dir)

    def test_output_and_preview_honour_umask(self):
        jpg = self.d / "flat.jpg"; Image.new("RGB", (40, 30), (10, 20, 30)).save(jpg)
        out, prev = self.d / "art", self.d / "p.jpg"
        old = os.umask(0o022)
        try:
            self.run_main(["--src", str(jpg), "--name", "flat.png", "--out", str(out), "--preview", str(prev)])
        finally:
            os.umask(old)
        for p in (out / "flat.png", prev):
            self.assertEqual(stat.S_IMODE(os.stat(p).st_mode), 0o644, p)

    def test_corrupt_png_does_not_replace_destination(self):
        bad = self.inbox / "bad.png"; bad.write_bytes(b"\x89PNG\r\n\x1a\nnot a png")
        out = self.d / "art"; out.mkdir(); dst = out / "x.png"; dst.write_bytes(b"KEEP")
        with self.assertRaises(SystemExit) as cm:
            self.run_main(["--src", str(bad), "--name", "x.png", "--out", str(out)])
        self.assertIn("cannot read", str(cm.exception))
        self.assertEqual(dst.read_bytes(), b"KEEP")
        with self.assertRaises(SystemExit):
            self.run_main(["--src", str(bad), "--name", "new.png", "--out", str(out)])
        self.assertFalse((out / "new.png").exists())

    def test_errors(self):
        with mock.patch.object(collect, "INBOX", ""):
            with self.assertRaises(SystemExit) as cm: collect.main(["--name", "x.png", "--out", str(self.d)])
            self.assertIn("CHATGPT_INBOX", str(cm.exception))
        with self.assertRaises(SystemExit) as cm: collect.main(["--src", str(self.inbox / "none.png")])
        self.assertIn("--name is required", str(cm.exception))
        with mock.patch.object(collect, "INBOX", str(self.inbox)):
            with self.assertRaises(SystemExit) as cm: collect.main(["--name", "x.png", "--out", str(self.d)])
            self.assertIn("no inbox PNG", str(cm.exception))
        with self.assertRaises(SystemExit) as cm: collect.main(["--list", "--since", "bad"])
        self.assertIn("--since", str(cm.exception))
        with self.assertRaises(SystemExit) as cm: collect.main(["--src", str(self.inbox / "none.png"), "--name", "x.png", "--out", str(self.d)])
        self.assertIn("cannot read", str(cm.exception))


if __name__ == "__main__": unittest.main()


class InboxScan(unittest.TestCase):
    def test_hidden_skipped_symlinked_folder_followed_loops_safe(self):
        import tempfile, os, pathlib
        from filmkit.gen import collect as C
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as ext:
            d = pathlib.Path(d); ext = pathlib.Path(ext)
            (d / ".cache").mkdir(); (d / ".cache" / "a.png").write_bytes(b"x")
            (d / ".hid.png").write_bytes(b"x")
            (ext / "b.png").write_bytes(b"x"); os.symlink(ext, d / "link")
            (d / "deep" / "deeper").mkdir(parents=True); (d / "deep" / "deeper" / "c.png").write_bytes(b"x"); os.symlink(d, d / "deep" / "loop")
            (d / "top.PNG").write_bytes(b"x")
            os.symlink(d / "missing.png", d / "broken.png")
            got = sorted(pathlib.Path(f).name for f in C.inbox_pngs(str(d)))
            self.assertEqual(got, ["b.png", "c.png", "top.PNG"])
            (d / ".hidden").mkdir(); (d / ".hidden" / "h.png").write_bytes(b"x")
            self.assertEqual(sorted(pathlib.Path(f).name for f, _ in C.inbox_files(str(d), (".png",), skip_hidden=True)), ["c.png", "top.PNG"])
