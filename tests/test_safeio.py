"""atomic_replace (filmkit/safeio.py): the destination changes only when the block succeeds."""
import os, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from filmkit.safeio import atomic_replace

class AtomicReplace(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(); self.dir = pathlib.Path(self._tmp.name)
    def tearDown(self):
        self._tmp.cleanup()

    def test_replaces_destination_and_leaves_no_temp(self):
        dest = self.dir / "plan.json"; dest.write_text("old")
        with atomic_replace(dest) as tmp:
            self.assertEqual(tmp.parent, self.dir)  # same directory, so os.replace is one rename
            self.assertTrue(tmp.name.startswith(".plan.json.tmp.") and tmp.suffix == ".json")
            self.assertNotEqual(tmp, dest)
            tmp.write_text("new")
            self.assertEqual(dest.read_text(), "old")  # untouched until the block ends
        self.assertEqual(dest.read_text(), "new")
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["plan.json"])

    def test_creates_missing_destination_and_accepts_str(self):
        dest = self.dir / "out.txt"
        with atomic_replace(str(dest)) as tmp:
            tmp.write_text("hello")
        self.assertEqual(dest.read_text(), "hello")

    def test_symlink_at_destination_is_replaced_not_followed(self):
        target = self.dir / "elsewhere.txt"; target.write_text("keep")
        dest = self.dir / "cut.txt"; dest.symlink_to(target)
        with atomic_replace(dest) as tmp:
            tmp.write_text("fresh")
        self.assertFalse(dest.is_symlink())
        self.assertEqual(dest.read_text(), "fresh")
        self.assertEqual(target.read_text(), "keep")

    def test_error_in_block_keeps_destination_and_removes_temp(self):
        dest = self.dir / "plan.json"; dest.write_text("old")
        with self.assertRaises(RuntimeError):
            with atomic_replace(dest) as tmp:
                tmp.write_text("half written")
                raise RuntimeError("render failed")
        self.assertEqual(dest.read_text(), "old")
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["plan.json"])

    def test_missing_directory_raises(self):
        with self.assertRaises(FileNotFoundError):
            with atomic_replace(self.dir / "nope" / "x.txt"):
                pass

if __name__ == "__main__":
    unittest.main()
