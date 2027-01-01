"""atomic_replace (filmkit/safeio.py): the destination changes only when the block succeeds."""
import os, pathlib, stat, subprocess, sys, tempfile, time, unittest
from unittest import mock
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from filmkit.safeio import append_text, atomic_replace, render_lock

_APPEND_WORKER = """
import sys, time
sys.path.insert(0, sys.argv[1])
from filmkit.safeio import append_text
dest, start, n = sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
while time.time() < start:
    time.sleep(0.005)
for i in range(200):
    append_text(dest, f"{n}-{i}\\n")
"""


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

    def test_long_destination_name_still_replaces(self):
        dest = self.dir / ("a" * 240 + ".png")
        with atomic_replace(dest) as tmp:
            self.assertLessEqual(len(tmp.name.encode()), 255)
            tmp.write_text("x")
        self.assertEqual(dest.read_text(), "x")
        append_text(dest, "y")
        self.assertEqual(dest.read_text(), "xy")

    def test_missing_directory_raises(self):
        with self.assertRaises(FileNotFoundError):
            with atomic_replace(self.dir / "nope" / "x.txt"):
                pass

    def test_new_file_mode_follows_umask(self):
        old = os.umask(0o022)
        try:
            dest = self.dir / "new.txt"
            with atomic_replace(dest) as tmp:
                tmp.write_text("x")
            self.assertEqual(stat.S_IMODE(dest.stat().st_mode), 0o644)
        finally:
            os.umask(old)

    def test_existing_file_mode_is_preserved(self):
        old = os.umask(0o022)
        try:
            dest = self.dir / "old.txt"; dest.write_text("a"); dest.chmod(0o640)
            with atomic_replace(dest) as tmp:
                tmp.write_text("b")
            self.assertEqual(stat.S_IMODE(dest.stat().st_mode), 0o640)
        finally:
            os.umask(old)

    def test_concurrent_appends_keep_every_row(self):
        dest = self.dir / "cost.log"
        root = str(pathlib.Path(__file__).resolve().parents[1])
        start = time.time() + 0.3
        procs = [subprocess.Popen([sys.executable, "-c", _APPEND_WORKER, root, str(dest), str(start), str(n)])
                 for n in range(4)]
        self.assertEqual([p.wait(timeout=60) for p in procs], [0, 0, 0, 0])
        rows = dest.read_text().splitlines()
        self.assertEqual(len(rows), 800)
        self.assertEqual(len(set(rows)), 800)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["cost.log"])


    def test_append_to_fifo_replaces_it_without_blocking(self):
        dest = self.dir / "log"
        os.mkfifo(dest)
        root = str(pathlib.Path(__file__).resolve().parents[1])
        code = ("import sys; sys.path.insert(0, sys.argv[1]); "
                "from filmkit.safeio import append_text; append_text(sys.argv[2], 'x\\n')")
        r = subprocess.run([sys.executable, "-c", code, root, str(dest)], timeout=10)
        self.assertEqual(r.returncode, 0)
        self.assertTrue(stat.S_ISREG(dest.lstat().st_mode))
        self.assertEqual(dest.read_text(), "x\n")


class LockHardening(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(); self.dir = pathlib.Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.patch = mock.patch("tempfile.gettempdir", return_value=str(self.dir))
        self.patch.start(); self.addCleanup(self.patch.stop)
        env = mock.patch.dict(os.environ); env.start(); self.addCleanup(env.stop)  # restores what is popped below
        for k in ("FK_RENDER_LOCK", "FK_RENDER_LOCK_HELD"):
            os.environ.pop(k, None)

    def test_append_refuses_world_writable_lock_dir(self):
        dest = self.dir / "cost.log"; dest.write_text("a")
        root = self.dir / f"filmkit-locks-{os.getuid()}"; root.mkdir(); root.chmod(0o777)
        with self.assertRaises(PermissionError):
            append_text(dest, "b\n")
        self.assertEqual(dest.read_text(), "a")

    def test_append_refuses_symlinked_lock_dir(self):
        dest = self.dir / "cost.log"; dest.write_text("a")
        elsewhere = self.dir / "elsewhere"; elsewhere.mkdir()
        root = self.dir / f"filmkit-locks-{os.getuid()}"; root.symlink_to(elsewhere)
        with self.assertRaises(OSError):
            append_text(dest, "b\n")
        self.assertEqual(dest.read_text(), "a"); self.assertEqual(sorted(p.name for p in elsewhere.iterdir()), [])

    def test_append_refuses_symlinked_lock_file(self):
        dest = self.dir / "cost.log"; dest.write_text("a")
        victim = self.dir / "victim.lock"; victim.write_text("KEEP")
        from filmkit import safeio
        lock = safeio._lock_file(dest); lock.unlink(missing_ok=True); lock.symlink_to(victim)
        with self.assertRaises(OSError):
            append_text(dest, "b\n")
        self.assertEqual(victim.read_text(), "KEEP"); self.assertEqual(dest.read_text(), "a")

    def test_render_lock_refuses_symlinked_lock_file(self):
        victim = self.dir / "victim.lock"; victim.write_text("KEEP")
        lock = self.dir / f"filmkit-render-{os.getuid()}.lock"; lock.symlink_to(victim)
        with self.assertRaises(OSError):
            with render_lock():
                pass
        self.assertEqual(victim.read_text(), "KEEP")

    def test_render_lock_refuses_hardlinked_lock_file(self):
        victim = self.dir / "victim.lock"; victim.write_text("KEEP"); victim.chmod(0o644)
        lock = self.dir / f"filmkit-render-{os.getuid()}.lock"
        os.link(victim, lock)
        with self.assertRaises(OSError):
            with render_lock():
                pass
        self.assertEqual(victim.read_text(), "KEEP")
        self.assertEqual(stat.S_IMODE(victim.stat().st_mode), 0o644)

    def test_render_lock_tightens_group_and_other_bits(self):
        lock = self.dir / f"filmkit-render-{os.getuid()}.lock"; lock.write_text(""); lock.chmod(0o666)
        with render_lock():
            pass
        self.assertEqual(stat.S_IMODE(lock.stat().st_mode), 0o600)

if __name__ == "__main__":
    unittest.main()
