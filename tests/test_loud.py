"""filmkit.cut.loud (ffmpeg loudness) and audio edge fades / peak scale."""
import math, pathlib, shutil, struct, sys, tempfile, unittest, wave
from unittest import mock
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from filmkit.cut import audio, loud

def sr(path):
    with wave.open(str(path)) as w: return w.getframerate()

class Loud(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = pathlib.Path(tmp.name)
    def test_fades_and_peak_scale(self):
        audio.write([1.0] * 4410, self.d / "one.wav")
        buf = audio.mix({"duration": 0.5, "cues": {"a": 0.1}}, [{"cue": "a", "kind": "wav", "file": "one.wav"}], str(self.d))
        o = int(.1 * audio.SR); self.assertAlmostEqual(buf[o], 0, 2); self.assertAlmostEqual(buf[o + 4409], 0, 2)
        self.assertGreater(buf[o + 2000], .9)
        src = [1.6 * math.sin(i / 20) for i in range(2000)]; audio.write(src, self.d / "p.wav")
        with wave.open(str(self.d / "p.wav")) as w: back = struct.unpack("<2000h", w.readframes(2000))
        self.assertLessEqual(max(map(abs, back)), .98 * 32767)
        self.assertTrue(all(a * b > 0 for a, b in zip(src, back) if abs(a) > .1))
    def test_read_wav_rejects_non_16_bit_samples(self):
        for width in (1, 3):
            with self.subTest(width=width):
                p = self.d / f"w{width}.wav"
                with wave.open(str(p), "wb") as w:
                    w.setnchannels(1); w.setsampwidth(width); w.setframerate(audio.SR)
                    w.writeframes(bytes([128] * width * 400))
                with self.assertRaisesRegex(ValueError, "16-bit PCM"):
                    audio.read_wav(p)
    def test_nan_before_peak_does_not_skip_peak_scale(self):
        audio.write([float("nan"), 2.0, 0.0], self.d / "n.wav")
        with wave.open(str(self.d / "n.wav")) as w: back = struct.unpack("<3h", w.readframes(3))
        self.assertEqual(back[1], int(.98 * 32767))
    def test_normalise_validates_targets_and_filter_injection(self):
        class F(float):
            def __format__(self, spec): return "0,volume=20dB"
        for bad in (float("nan"), float("inf"), "0", True, None):
            for name in ("I", "TP"):
                with self.subTest(name=name, bad=bad), self.assertRaises(ValueError):
                    loud.normalise(self.d / "in.wav", **{name: bad})
        seen = []
        def fake_run(cmd, **kw):
            seen.append(cmd)
            pathlib.Path(cmd[-1]).write_bytes(b"WAV")
            return type("R", (), {"returncode": 0, "stderr": ""})()
        with mock.patch.object(loud, "levels", return_value=(-16.0, -1.5)), \
             mock.patch.object(loud.subprocess, "run", side_effect=fake_run):
            loud.normalise(self.d / "in.wav", self.d / "out.wav", I=F(-16), TP=F(-1.5))
        af = seen[0][seen[0].index("-af") + 1]
        self.assertEqual(af, "aformat=channel_layouts=mono,loudnorm=I=-16.0:TP=-1.5:LRA=11")
    @unittest.skipIf(shutil.which("ffmpeg") is None, "no ffmpeg")
    def test_normalise_tone(self):
        n = 3 * audio.SR; v = 10 ** (-30 / 20)
        audio.write([v * math.sin(2 * math.pi * 440 * i / audio.SR) for i in range(n)], self.d / "t.wav")
        I, TP = loud.normalise(self.d / "t.wav", self.d / "o.wav")
        self.assertLessEqual(abs(I + 16), 1.5); self.assertLessEqual(TP, -1.0); self.assertEqual(sr(self.d / "o.wav"), 44100)
    @unittest.skipIf(shutil.which("ffmpeg") is None, "no ffmpeg")
    def test_short_tone_is_normalised_not_treated_as_silent(self):
        n = int(0.1 * audio.SR); v = 10 ** (-30 / 20)
        audio.write([v * math.sin(2 * math.pi * 440 * i / audio.SR) for i in range(n)], self.d / "short.wav")
        before = (self.d / "short.wav").read_bytes()
        m = loud.normalise(self.d / "short.wav")
        self.assertIsNotNone(m); self.assertNotEqual((self.d / "short.wav").read_bytes(), before)
        self.assertLessEqual(loud.levels(self.d / "short.wav")[1], -1.0)
    @unittest.skipIf(shutil.which("ffmpeg") is None, "no ffmpeg")
    def test_normalise_stereo_tone(self):
        n = 3 * audio.SR; v = 10 ** (-30 / 20)
        with wave.open(str(self.d / "st.wav"), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(audio.SR)
            w.writeframes(b"".join(struct.pack("<hh", int(v * 32767 * math.sin(2 * math.pi * 440 * i / audio.SR)),
                                               int(v * 32767 * math.sin(2 * math.pi * 440 * i / audio.SR))) for i in range(n)))
        I, TP = loud.normalise(self.d / "st.wav", self.d / "sto.wav")
        self.assertLessEqual(abs(I + 16), 1.5); self.assertLessEqual(TP, -1.0)
    @unittest.skipIf(shutil.which("ffmpeg") is None, "no ffmpeg")
    def test_silent(self):
        audio.write([0.0] * audio.SR, self.d / "s.wav"); b = (self.d / "s.wav").read_bytes()
        self.assertIsNone(loud.measure(self.d / "s.wav")); self.assertIsNone(loud.normalise(self.d / "s.wav"))
        self.assertEqual((self.d / "s.wav").read_bytes(), b)

if __name__ == "__main__": unittest.main()
