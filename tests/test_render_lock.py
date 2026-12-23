"""Host-wide render lock: two processes queue behind one flock, and the opt-outs skip it."""
import os, pathlib, shutil, subprocess, sys, tempfile, time, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
HOLD = f"""
import sys, time
sys.path.insert(0, {str(ROOT)!r})
from filmkit.safeio import render_lock
with render_lock():
    print("held", flush=True)
    time.sleep(1.5)
"""


def _run(code, env_extra=None):
    env = {k: v for k, v in os.environ.items() if k not in ("FK_RENDER_LOCK", "FK_RENDER_LOCK_HELD")}
    if env_extra:
        env.update(env_extra)
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, timeout=60)


CLEAN_ENV = {k: v for k, v in os.environ.items() if k not in ("FK_RENDER_LOCK", "FK_RENDER_LOCK_HELD")}


WAIT_CODE = ("import sys,time\nsys.path.insert(0, __ROOT__)\n"
             "from filmkit.safeio import render_lock\nt=time.time()\n"
             "with render_lock():\n    print('waited %.1f' % (time.time()-t))\n").replace("__ROOT__", repr(str(ROOT)))
OK_CODE = ("import sys\nsys.path.insert(0, __ROOT__)\n"
           "from filmkit.safeio import render_lock\nwith render_lock():\n    print('ok')\n").replace("__ROOT__", repr(str(ROOT)))


class RenderLock(unittest.TestCase):
    def test_second_process_waits_for_the_lock(self):
        a = subprocess.Popen([sys.executable, "-c", HOLD], stdout=subprocess.PIPE, text=True, env=CLEAN_ENV)
        try:
            a.stdout.readline()          # "held": the lock is taken
            t0 = time.time()
            r = _run(WAIT_CODE)
            self.assertGreaterEqual(time.time() - t0, 1.0)
            self.assertIn("waiting for render lock", r.stdout + r.stderr)
        finally:
            a.wait(timeout=60)

    def test_lock_off_skips_the_wait(self):
        a = subprocess.Popen([sys.executable, "-c", HOLD], stdout=subprocess.PIPE, text=True, env=CLEAN_ENV)
        try:
            a.stdout.readline()
            t0 = time.time()
            r = _run(OK_CODE, {"FK_RENDER_LOCK": "off"})
            self.assertLess(time.time() - t0, 1.0)
            self.assertNotIn("waiting", r.stdout + r.stderr)
        finally:
            a.wait(timeout=60)

    def test_lock_held_skips_the_wait(self):
        a = subprocess.Popen([sys.executable, "-c", HOLD], stdout=subprocess.PIPE, text=True, env=CLEAN_ENV)
        try:
            a.stdout.readline()
            t0 = time.time()
            r = _run(OK_CODE, {"FK_RENDER_LOCK_HELD": "1"})
            self.assertLess(time.time() - t0, 1.0)
            self.assertNotIn("waiting", r.stdout + r.stderr)
        finally:
            a.wait(timeout=60)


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


if __name__ == "__main__":
    unittest.main()
