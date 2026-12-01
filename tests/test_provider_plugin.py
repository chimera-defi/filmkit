import os, sys, tempfile, types, unittest
from unittest import mock
from filmkit.gen import gen

class Echo(gen.Provider):
    name = "echo"
    def submit_image(self, model, prompt, refs, size): return "t1"
    def submit_video(self, model, prompt, image, seconds): return "t2"
    def poll(self, task_id): return "done", "file:///dev/null", 0.0

class Plugin(unittest.TestCase):
    def test_module_class_loads_your_provider(self):
        m = types.ModuleType("fk_test_echo"); m.Echo = Echo
        with mock.patch.dict(sys.modules, {"fk_test_echo": m}), mock.patch.dict(os.environ, {"GEN_PROVIDER": "fk_test_echo:Echo"}):
            self.assertIsInstance(gen.select_provider(), Echo)
            with tempfile.TemporaryDirectory() as d: self.assertIsInstance(gen.Gen(out=d).p, Echo)

if __name__ == "__main__": unittest.main()
