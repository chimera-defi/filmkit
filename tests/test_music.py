"""filmkit.cut.music: duration, peak ceiling, sections, determinism (offline)."""
import json, pathlib, shutil, subprocess, sys, tempfile, unittest
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from filmkit.cut import music as M

def film(d, music=None, track=False):
    d = pathlib.Path(d); (d / "out").mkdir(exist_ok=True)
    r = {"fps": 30, "frames": 180, "beats": [0, 40, 85, 130]}
    if music: r["music"] = music
    (d / "story_resolved.json").write_text(json.dumps(r))
    if track:
        t = np.arange(int(6 * M.SR)) / M.SR; fx = np.where((t > 2) & (t < 2.3), .9 * np.sin(2 * np.pi * 300 * t), 0)
        M.write(d / "out/track.wav", fx)
    M.main([str(d)])
    return M.read(d / "out/music.wav")[0], d

class Music(unittest.TestCase):
    def test_duration_and_default(self):
        with tempfile.TemporaryDirectory() as t:
            y, _ = film(t); self.assertAlmostEqual(len(y) / M.SR, 6.0, delta=.05); self.assertGreater(np.abs(y).max(), .1)

    def test_tense_differs_from_calm(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            c, _ = film(a); s, _ = film(b, {"bpm": 96, "sections": [[0, "calm"], [2, "tense"]]})
            i = int(3.2 * M.SR); rms = lambda v: np.sqrt(np.mean(v[i:] ** 2)); self.assertGreater(abs(rms(c) - rms(s)) / rms(c), .02)
            lo = lambda v: np.abs(np.fft.rfft(v[i:i + M.SR]))[40:90].sum(); self.assertNotAlmostEqual(lo(c) / lo(s), 1, delta=.1)

    def test_mix_peak_ducks_and_repeats(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            y, d = film(a, track=True); film(b, track=True)
            m = M.read(d / "out/mix.wav")[0]; self.assertLessEqual(20 * np.log10(np.abs(m).max()), -1 + .01)
            self.assertAlmostEqual(len(m) / M.SR, 6.0, delta=.05)
            i, j = int(2.05 * M.SR), int(2.25 * M.SR); fx = np.zeros(len(y)); fx[i:j] = .1 * np.sin(np.arange(j - i))   # loud enough to duck, too quiet to limit
            r = lambda v: np.sqrt(np.mean(v ** 2)); mm = M.mix(y, fx)
            self.assertLess(r(mm[i:j] - fx[i:j]), r(y[i:j]) * .75)                                                      # music is ducked under the effect
            for f in ("music.wav", "mix.wav"): self.assertEqual((d / "out" / f).read_bytes(), (pathlib.Path(b) / "out" / f).read_bytes())

    def test_mix_silent_effects_leaves_music_unattenuated_at_edges(self):
        y = np.ones(M.SR); m = M.mix(y, np.zeros(M.SR))
        self.assertTrue(np.allclose(m, M.CEIL))

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_mux_takes_the_mix_and_keeps_peaks(self):
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t); (d / "out").mkdir()
            subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=64x36:r=30:d=6",
                            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "6", "-shortest", str(d / "out/film.mp4")], check=True)
            film(d, track=True); M.main([str(d), "--mux"])
            raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(d / "out/final.mp4"), "-map", "0:a",
                                  "-f", "s16le", "-ac", "1", "-"], capture_output=True, check=True).stdout
            a = np.frombuffer(raw, "<i2") / 32767; self.assertGreater(np.abs(a).max(), .05)   # the mix, not the film's silent track
            self.assertLessEqual(20 * np.log10(np.abs(a).max()), -1 + .3)

    def test_tune_melody_does_not_repeat_from_float_drift(self):
        from unittest import mock
        calls = []; orig = M.pluck
        def spy(f, dur, bright):
            if bright == .8: calls.append(f)
            return orig(f, dur, bright)
        r = {"fps": 30, "frames": 180, "beats": [0]}
        with mock.patch.object(M, "pluck", spy):
            M.compose(r, {"bpm": 120, "sections": [[0, "tune"]]})
        self.assertEqual(calls[:2], [M.hz(M.TUNE[0] + 12), M.hz(M.TUNE[1] + 12)])

    def test_bad_section(self):
        with self.assertRaises(ValueError): M.compose({"fps": 30, "frames": 90, "beats": [0]}, {"sections": [[0, "loud"]]})

    def test_refuses_symlinked_film_dir(self):
        with tempfile.TemporaryDirectory() as t:
            base = pathlib.Path(t); real = base / "real"; real.mkdir()
            (real / "story_resolved.json").write_text(json.dumps({"fps": 30, "frames": 30, "beats": [0]}))
            link = base / "film"; link.symlink_to(real, target_is_directory=True)
            with self.assertRaises(SystemExit) as cm: M.main([str(link)])
            self.assertIn("symlinked film dir", str(cm.exception))
            self.assertFalse((real / "out").exists())

    def test_bad_bpm_and_music_type(self):
        for bad in (0, -96, float("nan"), float("inf"), True, "fast", 1e9):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                M.compose({"fps": 30, "frames": 90, "beats": [0]}, {"bpm": bad})
        with self.assertRaises(ValueError):
            M.compose({"fps": 30, "frames": 90, "beats": [0]}, [])

if __name__ == "__main__":
    unittest.main()
