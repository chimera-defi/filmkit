"""The file connector sample's helpers (no network, no mcp install needed)."""
import base64, hashlib, os, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "examples" / "mcp_inbox"))
import server as s

PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 100
b64 = lambda b: base64.b64encode(b).decode()


class TestInbox(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.d = pathlib.Path(self._t.name); self.addCleanup(self._t.cleanup)
        self.inbox, self.outbox = self.d / "in", self.d / "out"; self.outbox.mkdir()

    def test_sanitize_and_traversal(self):
        r = s.save(self.inbox, "../../etc/pa ss?.png", PNG)
        self.assertEqual(r["saved"], "pa_ss_.png"); self.assertEqual([p.name for p in self.inbox.iterdir()], ["pa_ss_.png"])
        self.assertEqual(s.save(self.inbox, "..\\..\\.hidden", PNG)["saved"], "hidden.png")

    def test_cap_and_magic(self):
        with self.assertRaises(ValueError): s.save(self.inbox, "a.png", PNG, hashlib.sha256(b"other").hexdigest())
        self.assertEqual(s.save(self.inbox, "a.png", PNG, hashlib.sha256(PNG).hexdigest())["saved"], "a.png")
        with self.assertRaises(ValueError): s.save(self.inbox, "a.png", b"GIF89a" + b"x" * 50)
        self.assertEqual(s.save(self.inbox, "w", b"RIFF\0\0\0\0WEBPVP8 ")["saved"], "w.webp")

    def test_no_overwrite(self):
        a = s.save(self.inbox, "a.png", PNG)["saved"]; b = s.save(self.inbox, "a.png", PNG + b"y")["saved"]
        self.assertEqual((a, b), ("a.png", "a-1.png")); self.assertEqual((self.inbox / "a.png").read_bytes(), PNG)
        self.assertFalse([p for p in self.inbox.iterdir() if p.name.endswith(".tmp")])

    def test_chunked_read_round_trip(self):
        data = bytes(range(256)) * 500                       # 128000 bytes: three chunks
        (self.outbox / "ref.jpg").write_bytes(data); got, off = b"", 0
        while True:
            r = s.read(self.outbox, "ref.jpg", off); got += base64.b64decode(r["data"]); off = r["next_offset"]
            self.assertEqual(r["size"], len(data))
            if r["complete"]: break
        self.assertEqual(got, data); self.assertEqual(r["sha256"], hashlib.sha256(data).hexdigest())
        self.assertFalse((self.outbox / ".sha-cache").exists())
        self.assertEqual(s.listing(self.outbox), [{"name": "ref.jpg", "size": len(data)}])

    def test_read_confined_to_outbox(self):
        (self.d / "secret.txt").write_text("x"); (self.outbox / "ok.jpg").write_bytes(b"1")
        for n in ("../secret.txt", "/etc/passwd", ".sha-cache", "missing.jpg", str(self.d / "secret.txt")):
            with self.assertRaises(ValueError): s.read(self.outbox, n)
        with self.assertRaises(ValueError): s.read(self.outbox, "ok.jpg", 5)

    def test_hidden_and_symlinks_refused(self):
        (self.outbox / ".hid.jpg").write_bytes(b"1"); (self.d / "t.jpg").write_bytes(b"2"); (self.outbox / "ok.jpg").write_bytes(b"3")
        os.symlink(self.d / "t.jpg", self.outbox / "link.jpg")
        for n in (".hid.jpg", "link.jpg"):
            with self.assertRaises(ValueError): s.read(self.outbox, n)
        self.assertEqual([f["name"] for f in s.listing(self.outbox)], ["ok.jpg"])

    def test_temp_file_removed_on_failure(self):
        real, s.os.link = s.os.link, lambda *a: (_ for _ in ()).throw(OSError("boom"))
        try:
            with self.assertRaises(OSError): s.save(self.inbox, "a.png", PNG)
        finally: s.os.link = real
        self.assertEqual(list(self.inbox.iterdir()), [])


class TestFetch(unittest.TestCase):
    def test_refuses_unsafe_urls(self):
        for url in ("http://files.oaiusercontent.com/a", "https://files.oaiusercontent.com:8443/a",
                    "https://u:p@files.oaiusercontent.com/a", "https://evil.test/a", "https://oaiusercontent.com.evil.test/a",
                    "file:///etc/passwd"):
            with self.assertRaises(ValueError, msg=url): s.fetch(url, s.FILE_HOSTS, 10**6)

    def test_cap(self):
        class R:
            def __enter__(self): return self
            def __exit__(self, *a): pass
            def read(self, n): return b"x" * n
        real = s.urllib.request.build_opener
        s.urllib.request.build_opener = lambda *a: type("O", (), {"open": lambda self, *a, **k: R()})()
        try:
            with self.assertRaises(ValueError): s.fetch("https://files.oaiusercontent.com/a", s.FILE_HOSTS, 50)
        finally: s.urllib.request.build_opener = real


if __name__ == "__main__":
    unittest.main()
