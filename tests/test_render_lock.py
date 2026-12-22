"""Host-wide render lock: two processes queue behind one flock, and the opt-outs skip it."""
import os, pathlib, subprocess, sys, tempfile, time, unittest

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


if __name__ == "__main__":
    unittest.main()
