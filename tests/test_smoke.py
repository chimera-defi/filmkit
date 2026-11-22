"""Offline smoke test (no network, no key): python -m unittest discover tests"""
import unittest, subprocess, tempfile, pathlib, sys, shutil
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from lib9 import timeline, route, render, strip, audio

class Smoke(unittest.TestCase):
    def test_route(self):
        self.assertEqual(route.pick("image")["model"], "gpt-image-2")
        self.assertEqual(route.pick("video", 4.0)["model"], "veo3.1-fast")
    def test_validate_catches_gap(self):
        t = {"fps": 30, "w": 64, "h": 36, "shots": [{"id": "a", "start": 0, "end": 1, "src": "x"}, {"id": "b", "start": 2, "end": 3, "src": "x"}]}
        self.assertTrue(any("gap" in e for e in timeline.validate(t, "/nonexistent")))
    def test_render_and_strip(self):
        d = pathlib.Path(tempfile.mkdtemp()); ex = pathlib.Path(__file__).parents[1] / "examples"
        for n, c in (("a", "red"), ("b", "blue")):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color={c}:s=640x360", "-frames:v", "1", d / f"{n}.png"], check=True)
        shutil.copy(ex / "timeline.json", d)
        self.assertEqual(timeline.validate(timeline.load(d / "timeline.json"), d), [])
        mp4 = render.render(d / "timeline.json", d / "cut.mp4")
        strip.compare(mp4, mp4, d / "s.jpg", n=4, w=80)
        self.assertTrue((d / "s.jpg").stat().st_size > 0)
    def test_audio_cue_placed(self):
        t = {"duration": 1.0, "cues": {"hit": 0.5}, "shots": []}
        b = audio.mix(t, [{"cue": "hit", "kind": "thud", "dur": .2}])
        self.assertEqual(max(abs(v) for v in b[:audio.SR // 2 - 1]), 0)
        self.assertGreater(max(abs(v) for v in b[audio.SR // 2:]), .1)
    def test_canvas_node_syntax_and_playwright(self):
        import importlib.util
        js = pathlib.Path(__file__).parents[1] / "lib9" / "canvas" / "lib.js"
        if shutil.which("node"): subprocess.run(["node", "--check", str(js)], check=True)
        if importlib.util.find_spec("playwright") is None: self.skipTest("playwright not installed")
        from lib9 import canvas
        d = pathlib.Path(tempfile.mkdtemp())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=red:s=32x32", "-frames:v", "1", d / "a.png"], check=True)
        canvas.render({"w": 64, "h": 64, "layers": [{"img": "a", "x": [[0, 10], [1, 50]], "y": 60, "shadow": {"w": 30, "h": 8}}]}, {"a": d / "a.png"}, d, frames=2)
        self.assertTrue((d / "f00001.png").exists())
if __name__ == "__main__": unittest.main()
