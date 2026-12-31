"""Host-wide render lock: two processes queue behind one flock, and the opt-outs skip it."""
import os, pathlib, select, shutil, stat, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
HOLD = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
from filmkit.safeio import render_lock
with render_lock():
    print("held", flush=True)
    sys.stdin.read()   # hold until the test closes our stdin
"""


CLEAN_ENV = {k: v for k, v in os.environ.items() if k not in ("FK_RENDER_LOCK", "FK_RENDER_LOCK_HELD")}


TAKE_CODE = ("import sys\nsys.path.insert(0, __ROOT__)\n"
             "from filmkit.safeio import render_lock\nwith render_lock():\n    print('ok')\n").replace("__ROOT__", repr(str(ROOT)))


class RenderLock(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()   # its own lock file, so a real render on this host cannot interfere
        self.addCleanup(tmp.cleanup)
        self.env = dict(CLEAN_ENV, TMPDIR=tmp.name)
        self.holder = subprocess.Popen([sys.executable, "-c", HOLD], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       text=True, env=self.env)
        self.addCleanup(self.holder.stdout.close)
        self.addCleanup(self.holder.wait, 60)
        self.addCleanup(self.holder.stdin.close)
        self.assertEqual(self.holder.stdout.readline(), "held\n")

    def test_second_process_waits_for_the_lock(self):
        b = subprocess.Popen([sys.executable, "-c", TAKE_CODE], stdout=subprocess.PIPE, text=True, env=self.env)
        self.addCleanup(b.communicate)
        self.addCleanup(b.kill)
        self.assertTrue(select.select([b.stdout], [], [], 20)[0], "no 'waiting' line")
        self.assertIn("waiting for render lock", b.stdout.readline())
        with self.assertRaises(subprocess.TimeoutExpired):   # still waiting while the lock is held
            b.wait(timeout=0.3)
        self.holder.stdin.close()
        self.assertEqual(b.communicate(timeout=60)[0], "ok\n")

    def _takes_no_lock(self, **env):   # the holder keeps the lock throughout, so a waiter would time out
        r = subprocess.run([sys.executable, "-c", TAKE_CODE], capture_output=True, text=True,
                           env={**self.env, **env}, timeout=10)
        self.assertEqual((r.returncode, r.stdout), (0, "ok\n"), r.stderr)

    def test_lock_off_skips_the_wait(self):
        self._takes_no_lock(FK_RENDER_LOCK="off")

    def test_lock_held_skips_the_wait(self):
        self._takes_no_lock(FK_RENDER_LOCK_HELD="1")


@unittest.skipUnless(shutil.which("flock"), "flock(1) not available")
class ShellRenderLock(unittest.TestCase):
    """render.sh must not leak its lock fd into render children: an orphaned child can otherwise hold the
    host-wide lock forever after a crashed render and block every later render."""

    def test_render_children_do_not_inherit_the_lock(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = pathlib.Path(tmp.name)
        for d in ("canvas", "tmp", "proj"):
            (base / d).mkdir()
        shutil.copy(ROOT / "filmkit" / "canvas" / "render.sh", base / "canvas" / "render.sh")
        pidfile = base / "pids"
        stub = base / "stub.sh"
        stub.write_text('#!/usr/bin/env bash\nsleep 30 </dev/null >/dev/null 2>&1 &\n'
                        'echo $! >> "$PIDFILE"\nexit 0\n')
        stub.chmod(0o755)
        env = dict(CLEAN_ENV, PIDFILE=str(pidfile), TMPDIR=str(base / "tmp"), PW="/none", FK_JS=str(stub))
        r = subprocess.run(["bash", str(base / "canvas" / "render.sh"), str(base / "proj"),
                            str(base / "out.mp4"), "1"],
                           capture_output=True, text=True, env=env, timeout=120)
        pids = [int(x) for x in pidfile.read_text().split()] if pidfile.exists() else []

        def stop():
            for p in pids:
                try:
                    os.kill(p, 9)
                except OSError:
                    pass
        self.addCleanup(stop)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(pids, "the stub renderer never ran")
        lock = base / "tmp" / f"filmkit-render-{os.getuid()}.lock"
        probe = subprocess.run(["flock", "-n", str(lock), "true"], capture_output=True)
        self.assertEqual(probe.returncode, 0, "a render child still holds the render lock after render.sh exited")

    def test_lock_file_is_not_followed_and_is_private(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = pathlib.Path(tmp.name)
        for d in ("canvas", "tmp", "proj"):
            (base / d).mkdir()
        shutil.copy(ROOT / "filmkit" / "canvas" / "render.sh", base / "canvas" / "render.sh")
        stub = base / "stub.sh"; stub.write_text("#!/usr/bin/env bash\nexit 0\n"); stub.chmod(0o755)
        env = dict(CLEAN_ENV, TMPDIR=str(base / "tmp"), PW="/none", FK_JS=str(stub))
        lock = base / "tmp" / f"filmkit-render-{os.getuid()}.lock"
        victim = base / "victim"; victim.write_text("KEEP"); lock.symlink_to(victim)
        r = subprocess.run(["bash", str(base / "canvas" / "render.sh"), str(base / "proj"),
                            str(base / "out.mp4"), "1"], capture_output=True, text=True, env=env, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(victim.read_text(), "KEEP")
        lock.unlink(); lock.write_text(""); lock.chmod(0o666)
        r = subprocess.run(["bash", str(base / "canvas" / "render.sh"), str(base / "proj"),
                            str(base / "out.mp4"), "1"], capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(lock.stat().st_mode & 0o777, 0o600)

    def test_lock_file_hardlink_is_refused_without_chmod(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = pathlib.Path(tmp.name)
        for d in ("canvas", "tmp", "proj"):
            (base / d).mkdir()
        shutil.copy(ROOT / "filmkit" / "canvas" / "render.sh", base / "canvas" / "render.sh")
        stub = base / "stub.sh"; stub.write_text("#!/usr/bin/env bash\nexit 0\n"); stub.chmod(0o755)
        env = dict(CLEAN_ENV, TMPDIR=str(base / "tmp"), PW="/none", FK_JS=str(stub))
        lock = base / "tmp" / f"filmkit-render-{os.getuid()}.lock"
        victim = base / "victim"; victim.write_text("KEEP"); victim.chmod(0o644)
        os.link(victim, lock)
        r = subprocess.run(["bash", str(base / "canvas" / "render.sh"), str(base / "proj"),
                            str(base / "out.mp4"), "1"], capture_output=True, text=True, env=env, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unsafe render lock file", r.stderr)
        self.assertEqual(victim.read_text(), "KEEP")
        self.assertEqual(stat.S_IMODE(victim.stat().st_mode), 0o644)


if __name__ == "__main__":
    unittest.main()
