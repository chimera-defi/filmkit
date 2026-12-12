"""Offline smoke test (no network, no key): python -m unittest discover tests"""
from unittest.mock import patch
import unittest, subprocess, tempfile, pathlib, sys, shutil
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from filmkit import timeline
from filmkit.gen import route
from filmkit.cut import render, audio
from filmkit.review import strip

class Smoke(unittest.TestCase):
    def test_route(self):
        self.assertEqual(route.pick("image")["model"], "gpt-image-2")
        v = route.pick("video", 4.0)
        self.assertEqual((v["model"], v["cost"], v["cost_per_clip"]), ("veo3.1-fast", 0.075, 0.6))
        sd = next(m for m in route._DB["video"] if m["model"] == "seedance-2.5")
        self.assertEqual((sd["durations"], sd["cost_per_clip"], round(route._price(sd, 8), 3)), ([5, 8], 1.089, 1.737))
    def test_validate_catches_gap(self):
        t = {"fps": 30, "w": 64, "h": 36, "shots": [{"id": "a", "start": 0, "end": 1, "src": "x"}, {"id": "b", "start": 2, "end": 3, "src": "x"}]}
        self.assertTrue(any("gap" in e for e in timeline.validate(t, "/nonexistent")))
    def test_render_and_strip(self):
        d = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        ex = pathlib.Path(__file__).parents[1] / "examples"
        for n, c in (("a", "red"), ("b", "blue")):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color={c}:s=640x360", "-frames:v", "1", d / f"{n}.png"], check=True)
        shutil.copy(ex / "timeline.json", d)
        self.assertEqual(timeline.validate(timeline.load(d / "timeline.json"), d), [])
        with patch.object(tempfile, "tempdir", str(d)):
            mp4 = render.render(d / "timeline.json", d / "cut.mp4")
        strip.compare(mp4, mp4, d / "s.jpg", n=4, w=80)
        self.assertTrue((d / "s.jpg").stat().st_size > 0)
    def test_audio_cue_placed(self):
        t = {"duration": 1.0, "cues": {"hit": 0.5}, "shots": []}
        b = audio.mix(t, [{"cue": "hit", "kind": "thud", "dur": .2}])
        self.assertEqual(max(abs(v) for v in b[:audio.SR // 2 - 1]), 0)
        self.assertGreater(max(abs(v) for v in b[audio.SR // 2:]), .1)
if __name__ == "__main__": unittest.main()
