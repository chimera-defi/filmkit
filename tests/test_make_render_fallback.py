"""make's render stage: a film with its own render.sh uses it; without one it calls the kit's canvas renderer."""
import argparse, os, pathlib, sys, tempfile, unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from filmkit import env, make


class RenderStage(unittest.TestCase):
    def _cmd(self, own_script):
        with tempfile.TemporaryDirectory() as tmp:
            f = pathlib.Path(tmp)
            if own_script:
                (f / "render.sh").write_text("")
            fail = mock.Mock(returncode=1, stdout="", stderr="stop")
            with mock.patch.object(make, "run", return_value=fail) as run:
                make.s_render(f, {"caps": {"renders": 3}, "seconds": 1, "fps": 30}, argparse.Namespace(force_render=False))
            return f, run.call_args[0][0]

    def test_own_script(self):
        f, cmd = self._cmd(True)
        rj = min(3, max(1, os.cpu_count() or 1))
        self.assertEqual(cmd, ["bash", f / "render.sh", f / "out/film.mp4", rj])

    def test_no_script(self):
        f, cmd = self._cmd(False)
        rj = min(3, max(1, os.cpu_count() or 1))
        self.assertEqual(cmd, ["bash", env.kit() / "filmkit/canvas/render.sh", f, f / "out/film.mp4", rj])


if __name__ == "__main__":
    unittest.main()
