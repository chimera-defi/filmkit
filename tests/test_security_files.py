"""File-handling security: importart must not read or write outside its art dirs through symlinks."""
import json, pathlib, tempfile, unittest
from filmkit import importart

class SymlinkEscapes(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.d = pathlib.Path(self.t.name); self.src = self.d / "src"; self.src.mkdir()
        (self.src / "img").mkdir()
        (self.d / "secret.txt").write_text("SECRET")
        (self.src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png", "w": 1, "h": 1, "ax": 0, "ay": 0}}}))

    def test_source_symlink_outside_refused(self):
        (self.src / "img/a.png").symlink_to(self.d / "secret.txt")
        film = self.d / "film"
        rc = importart.import_art(self.src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 1)
        self.assertFalse((film / "art/img/a.png").exists())
        self.assertFalse((film / "manifest.json").exists() and "a" in json.loads((film / "manifest.json").read_text()).get("images", {}))

    def test_destination_symlink_outside_refused(self):
        (self.src / "img/a.png").write_bytes(b"PNG")
        film = self.d / "film"; (film / "art").mkdir(parents=True)
        outside = self.d / "outside"; outside.mkdir()
        (film / "art/img").symlink_to(outside)
        rc = importart.import_art(self.src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 1)
        self.assertFalse((outside / "a.png").exists())
