"""vox-map python side: cue resolution, timing paths, sfx merge, audio kinds, scaffold + build."""
import json, math, pathlib, struct, subprocess, sys, tempfile, unittest, wave
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from filmkit.cut import audio
from filmkit.styles.vox_map import build as B, story as example

SCRIPT = ["The fleet left Seville.", "Seville was the port, and the king paid.", "One ship came home."]

def cues(fps=30): return B.Cues(B.model_timing(SCRIPT), fps)

class Cue(unittest.TestCase):
    def test_forms(self):
        c = cues(); w = B.model_timing(SCRIPT); sev = [x for x in w if x["w"].startswith("Seville")]
        self.assertEqual(c("Seville"), 4 + round(sev[0]["t0"] * 30)); self.assertEqual(c("seville#2"), 4 + round(sev[1]["t0"] * 30))
        self.assertEqual(c("Seville+5"), c("Seville") + 5); self.assertEqual(c("Seville-3"), c("Seville") - 3)
        self.assertEqual(c("beat:1"), c.beats[1]); self.assertEqual(c("beat:1+7"), c.beats[1] + 7); self.assertEqual(c(2.0), 60)

    def test_errors(self):
        for bad in ("Lisbon", "Seville#3", "beat:9"):
            with self.assertRaises(ValueError) as cm: cues()(bad)
            self.assertIn(bad.split("#")[0].split(":")[0] if bad != "Lisbon" else "Lisbon", str(cm.exception))

    def test_bad_occurrence(self):
        for bad in ("Seville#0", "Seville#x"):
            with self.assertRaisesRegex(ValueError, "occurrence"): cues()(bad)

    def test_natural_earth_wraps_and_features(self):
        m = {"bounds": [-400, -58, 12, 62], "natural_earth": True, "featured": ["Spain"]}; B.earth(m)
        names = [l["name"] for l in m["land"]]
        self.assertIn("Spain", names); self.assertIn("Spain#-1.0", names)          # the second copy, 360 deg west
        self.assertTrue(all(l.get("region") for l in m["land"] if l["name"].startswith("Spain")))
        self.assertTrue(any(min(x for x, _ in l["pts"]) < -360 for l in m["land"] if l["name"].startswith("land")))

class Timing(unittest.TestCase):
    def test_model_monotone_start_and_duration(self):
        w = B.model_timing(SCRIPT); c = cues()
        self.assertEqual(c.fr(0.0), 4); self.assertEqual(c.beats[0], 0)
        flat = [t for x in w for t in (x["t0"], x["t1"])]; self.assertEqual(flat, sorted(flat))
        self.assertEqual(c.frames, 4 + round(w[-1]["t1"] * 30) + math.ceil(1.3 * 30))
        self.assertEqual(c.beats[1], 4 + round([x for x in w if x["beat"] == 1][0]["t0"] * 30) - 6)
        self.assertEqual(B.timing(SCRIPT)[1], "model")

    def test_silencedetect_spans(self):
        tmp = pathlib.Path(tempfile.mkdtemp()); p = tmp / "v.wav"; sr = 44100; buf = []
        for burst, gap in ((1.0, .5), (.8, .5), (1.2, .3)):          # three tone bursts with gaps
            buf += [int(12000 * math.sin(2 * math.pi * 220 * i / sr)) for i in range(int(burst * sr))] + [0] * int(gap * sr)
        with wave.open(str(p), "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(struct.pack("<%dh" % len(buf), *buf))
        sp = B.speech_spans(p); self.assertEqual(len(sp), 3); self.assertAlmostEqual(sp[0][1], 1.0, delta=.1); self.assertAlmostEqual(sp[1][0], 1.5, delta=.1)
        w, src = B.timing(SCRIPT, p); self.assertEqual(src, "silencedetect")
        by = lambda b: [x for x in w if x["beat"] == b]
        self.assertGreaterEqual(by(1)[0]["t0"], 1.4); self.assertLessEqual(by(1)[-1]["t1"], 2.4); self.assertGreaterEqual(by(2)[0]["t0"], 2.7)
        flat = [t for x in w for t in (x["t0"], x["t1"])]; self.assertEqual(flat, sorted(flat))
        evs, cu = B.audio_events({"fps": 30, "frames": 150, "elements": [{"type": "x", "at": 10}, {"type": "piece", "at": 40}], "camera": []}, p, tmp)
        self.assertEqual(evs[-1]["kind"], "wav"); self.assertIn("voice", cu)

class Resolve(unittest.TestCase):
    def test_every_element_ends(self):
        s = example(SCRIPT); r = B.resolve(s, B.model_timing(SCRIPT))
        for e in r["elements"]:
            self.assertIsInstance(e["at"], int); self.assertIsInstance(e["end"], int); self.assertGreater(e["end"], e["at"])
        for k in r["camera"]: self.assertIsInstance(k["at"], int)
        self.assertEqual(r["frames"], cues().frames); self.assertEqual(r["fps"], 30)
        tag = [e for e in r["elements"] if e["type"] == "tag"][0]; self.assertEqual(tag["end"], r["beats"][2])  # explicit end kept
        self.assertEqual([e for e in r["elements"] if e["type"] == "circle"][0]["end"], r["frames"])      # last beat: runs to the end

    def test_unknown_word(self):
        s = example(SCRIPT); s["elements"][0]["at"] = "Zanzibar"
        with self.assertRaisesRegex(ValueError, "Zanzibar"): B.resolve(s, B.model_timing(SCRIPT))

class Sfx(unittest.TestCase):
    def test_merge_within_3_frames(self):
        self.assertEqual(B.merge([(10, "slap"), (12, "slap"), (13, "slap"), (11, "tick"), (30, "slap")]), [(10, "slap"), (11, "tick"), (13, "slap"), (30, "slap")])

    def test_kinds_not_silent(self):
        for k, d in B.DUR.items():
            s = audio.synth(k, d); self.assertGreater(max(map(abs, s)), .05, k); self.assertEqual(len(s), int(audio.SR * d))

    def test_no_voice_peak(self):
        r = B.resolve(example(SCRIPT), B.model_timing(SCRIPT)); evs, cu = B.audio_events(r)
        tl = B.timeline(r, cu); pk = max(map(abs, audio.mix(tl, evs))); self.assertAlmostEqual(pk, 10 ** (-.3 / 20), delta=.01)
        self.assertEqual({e["kind"] for e in evs} - set(B.DUR), set())

class Scaffold(unittest.TestCase):
    def test_new_and_build(self):
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t) / "f"
            subprocess.run([sys.executable, "-m", "filmkit", "new", str(d), "--style", "vox-map"], cwd=ROOT, check=True, capture_output=True)
            for f in ("story.json", "script.txt", "manifest.json", "render.sh", "README.txt", "art/paper.png", "shots/vox.js", "review/strip.sh"):
                self.assertTrue((d / f).is_file(), f)
            self.assertEqual(json.loads((d / "manifest.json").read_text())["helpers"], ["styles/vox_map/vox"])
            o = subprocess.run([sys.executable, "-m", "filmkit.styles.vox_map.build", str(d)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(o.returncode, 0, o.stderr)
            for f in ("story_resolved.json", "timeline.json", "timing.json", "audio/events.json", "out/track.wav"):
                self.assertTrue((d / f).is_file(), f)
            from filmkit import timeline; self.assertEqual(timeline.validate(json.loads((d / "timeline.json").read_text()), d), [])
            self.assertEqual(json.loads((d / "timing.json").read_text())["source"], "model")

if __name__ == "__main__":
    unittest.main()
