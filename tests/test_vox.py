"""vox-map python side: cue resolution, timing paths, sfx merge, audio kinds, scaffold + build."""
from concurrent.futures import ThreadPoolExecutor
import json, math, os, pathlib, shutil, struct, subprocess, sys, tempfile, unittest, wave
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

    def test_end_cue(self):
        c = cues(); self.assertEqual(c("beat:end"), c.frames); self.assertEqual(c("beat:end-10"), c.frames - 10)
        with self.assertRaisesRegex(ValueError, r'beats are 0\.\.2; use "beat:end"'): c("beat:3")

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

    def test_malformed_script_is_rejected_before_any_output(self):
        for bad in ("Hello.", [], [1], [""], None):
            with self.subTest(script=bad), self.assertRaises(ValueError): B.timing(bad)
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d)
            (f / "story.json").write_text(json.dumps({**example(["Hi."]), "script": []}))
            with self.assertRaises(SystemExit) as cm: B.main([str(f)])
            self.assertIn("script", str(cm.exception))
            self.assertFalse((f / "timing.json").exists())

    def test_match_keeps_beats_and_length(self):
        es = ["La flota salió de Sevilla rumbo al oeste.", "Sevilla era el puerto, y el rey pagaba todo.", "Un solo barco volvió."]
        en, w = B.model_timing(SCRIPT), B.match_timing(B.model_timing(es), B.model_timing(SCRIPT))
        first = lambda ws: [next(x["t0"] for x in ws if x["beat"] == b) for b in range(3)]
        self.assertEqual(first(w), first(en)); self.assertAlmostEqual(w[-1]["t1"], en[-1]["t1"], places=2)
        flat = [t for x in w for t in (x["t0"], x["t1"])]; self.assertEqual(flat, sorted(flat))
        with self.assertRaises(ValueError): B.match_timing(B.model_timing(es[:2]), en)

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

class Earth(unittest.TestCase):
    def test_plain_name_for_first_in_bounds_copy_and_cut_edges(self):
        m = {"bounds": [-400, -58, -250, 62], "natural_earth": True, "featured": ["Spain"]}; B.earth(m)   # only the -360 copy of Spain
        self.assertIn("Spain", [l["name"] for l in m["land"]]); self.assertTrue(all(l["ne"] for l in m["land"]))
        m = {"bounds": [150, -90, 200, 80], "natural_earth": True}; B.earth(m)
        self.assertTrue(any(l["cut"] for l in m["land"]))                                              # Chukotka, Fiji, Antarctica

    def test_unknown_featured_suggests(self):
        with self.assertRaisesRegex(ValueError, "Spain"): B.earth({"bounds": [-10, 30, 10, 50], "featured": ["Spian"]})

    def test_invalid_map_is_left_untouched(self):
        m = {"bounds": [0, 0, 10, 10], "featured": ["Spian"]}
        with self.assertRaisesRegex(ValueError, "Spain"): B.earth(m)
        self.assertEqual(m, {"bounds": [0, 0, 10, 10], "featured": ["Spian"]})
        m = {"bounds": [0, 0, 10, 10], "natural_earth": "false"}
        with self.assertRaisesRegex(ValueError, "natural_earth"): B.earth(m)
        self.assertNotIn("land", m)

    def test_malformed_map_fields_raise_value_error(self):
        cases = [{"bounds": [0, 0, 10], "featured": []},
                 {"bounds": [0, 0, float("nan"), 10], "featured": []},
                 {"bounds": [10, 0, 0, 10], "featured": []},
                 {"bounds": ["a", "b", "c", "d"], "featured": []},
                 {"bounds": [0, 0, 10, 10], "featured": [["Spain"]]},
                 {"bounds": [0, 0, 10, 10], "featured": "Spain"},
                 {"bounds": [0, 0, 10, 10], "featured": None},
                 {"bounds": [0, 0, 10, 10], "featured": [], "land": "oops", "natural_earth": True}]
        for m in cases:
            with self.subTest(m=m), self.assertRaisesRegex(ValueError, "map"):
                B.earth(dict(m))

    def test_malformed_land_entry_is_rejected(self):
        for bad in (1, {"name": "x", "pts": [[0, 0], [1, "a"]]}, {"name": "x", "pts": []}, {"name": 2, "pts": [[0, 0]]}):
            m = {"bounds": [0, 0, 10, 10], "land": [bad]}
            with self.subTest(land=bad), self.assertRaisesRegex(ValueError, "land"):
                B.earth(m)
            self.assertEqual(m["land"], [bad])

    def test_plain_region_name_when_the_biggest_ring_is_out_of_bounds(self):
        m = {"bounds": [8.5, 41.5, 9.6, 43], "featured": ["France"]}; B.earth(m)   # Corsica; the mainland ring is outside
        self.assertIn("France", [l["name"] for l in m["land"]])
        m = {"bounds": [-180, -90, 180, -60], "natural_earth": True}; B.earth(m)   # south of the pole: only Antarctica is in
        self.assertIn("land", [l["name"] for l in m["land"] if min(p[1] for p in l["pts"]) < -89])

class Resolve(unittest.TestCase):
    def test_short_scripts_build(self):
        for sc in (["One sentence only."], ["One.", "Two sentences."]):
            r = B.resolve(example(sc), B.model_timing(sc))
            for e in r["elements"]: self.assertGreater(e["end"], e["at"])
            lo0, _, lo1, _ = r["map"]["bounds"]; seen = lambda k: 1920 * (lo1 - lo0) / (r["map"]["width"] * k["zoom"])
            self.assertGreaterEqual(min(map(seen, r["camera"])), 25)        # no key is so close that the map magnifies
        r = B.resolve(example(SCRIPT), B.model_timing(SCRIPT))
        self.assertGreaterEqual(max(map(seen, r["camera"])), 60)            # the template has one wide key that shows the voyage

    def test_hyphen_word_beats_offset(self):
        c = B.Cues(B.model_timing(["Covid-19 hit hard."]), 30)
        self.assertEqual(c("Covid-19"), c("Covid-19+0")); self.assertEqual(c("Covid-19+5"), c("Covid-19") + 5)
        self.assertEqual(c("hit-3"), c("hit") - 3)


    def test_every_element_ends(self):
        s = example(SCRIPT); r = B.resolve(s, B.model_timing(SCRIPT))
        for e in r["elements"]:
            self.assertIsInstance(e["at"], int); self.assertIsInstance(e["end"], int); self.assertGreater(e["end"], e["at"])
        for k in r["camera"]: self.assertIsInstance(k["at"], int)
        self.assertEqual(r["frames"], cues().frames); self.assertEqual(r["fps"], 30)
        tag = [e for e in r["elements"] if e["type"] == "tag"][0]; self.assertEqual(tag["end"], r["beats"][2])  # explicit end kept
        full = B.resolve(example(SCRIPT + SCRIPT[:2]), B.model_timing(SCRIPT + SCRIPT[:2]))                                   # 5 beats: circle is on the last
        self.assertEqual([e for e in full["elements"] if e["type"] == "circle"][0]["end"], full["frames"])  # last beat: runs to the end

    def test_unknown_word(self):
        s = example(SCRIPT); s["elements"][0]["at"] = "Zanzibar"
        with self.assertRaisesRegex(ValueError, "Zanzibar"): B.resolve(s, B.model_timing(SCRIPT))

    def test_malformed_events_name_the_event_and_field(self):
        w = B.model_timing(SCRIPT)
        cases = [({"elements": [{"type": "x"}]}, r"element 0 \(x\): missing field 'at'"),
                 ({"elements": [{"type": "x", "at": ""}]}, r"element 0 \(x\) field 'at': cue"),
                 ({"elements": [{"type": "x", "at": None}]}, r"element 0 \(x\) field 'at': .*has no attribute 'strip'"),
                 ({"elements": [{"type": "x", "at": []}]}, r"element 0 \(x\) field 'at': .*has no attribute 'strip'"),
                 ({"elements": [{"type": "x", "at": float("inf")}]}, r"element 0 \(x\) field 'at': .*infinity"),
                 ({"elements": [{"type": "x", "at": "beat:0", "end": "Zanzibar"}]}, r"element 0 \(x\) field 'end': cue"),
                 ({"elements": [3]}, r"element 0: not an object"),
                 ({"camera": [{"lon": 0}]}, r"camera 0: missing field 'at'"),
                 ({"cue_fields": ["sink"], "elements": [{"type": "x", "at": "beat:0", "sink": [[]]}]}, r"element 0 \(x\) field 'sink'"),
                 ({"cue_fields": ["sink"], "elements": [{"type": "x", "at": "beat:0", "sink": [None]}]}, r"element 0 \(x\) field 'sink': .*has no attribute 'strip'"),
                 ({"cue_fields": ["sink"], "elements": [{"type": "x", "at": "beat:0", "sink": float("inf")}]}, r"element 0 \(x\) field 'sink': .*infinity")]
        for over, msg in cases:
            with self.subTest(msg=msg), self.assertRaisesRegex(ValueError, msg): B.resolve({**example(SCRIPT), **over}, w)

class Sfx(unittest.TestCase):
    def test_merge_within_3_frames(self):
        self.assertEqual(B.merge([(10, "slap"), (12, "slap"), (13, "slap"), (11, "tick"), (30, "slap")]), [(10, "slap"), (11, "tick"), (13, "slap"), (30, "slap")])

    def test_kinds_not_silent(self):
        for k, d in B.DUR.items():
            s = audio.synth(k, d); self.assertGreater(max(map(abs, s)), .05, k); self.assertEqual(len(s), int(audio.SR * d))

    def test_negative_sfx_frame_is_clamped_to_the_start(self):
        s = example(SCRIPT); s["elements"].append({"type": "tag", "text": "X", "at": "beat:0-10"})
        r = B.resolve(s, B.model_timing(SCRIPT)); evs, cu = B.audio_events(r)
        tl = B.timeline(r, cu)
        self.assertTrue(all(0 <= t <= tl["duration"] for t in tl["cues"].values()), tl["cues"])

    def test_no_voice_peak(self):
        r = B.resolve(example(SCRIPT), B.model_timing(SCRIPT)); evs, cu = B.audio_events(r)
        tl = B.timeline(r, cu); pk = max(map(abs, audio.mix(tl, evs))); self.assertAlmostEqual(pk, 10 ** (-.3 / 20), delta=.01)
        self.assertEqual({e["kind"] for e in evs} - set(B.DUR), set())

    def test_loud_voice_mix_stays_under_full_scale(self):
        with tempfile.TemporaryDirectory() as t:
            v = pathlib.Path(t) / "v.wav"; audio.write([.95 * math.sin(i / 20) for i in range(44100 * 6)], v)
            r = B.resolve(example(SCRIPT), B.model_timing(SCRIPT)); evs, cu = B.audio_events(r, v, t)
            mix = audio.mix(B.timeline(r, cu), evs, t); self.assertGreater(max(map(abs, mix)), 1.0)
            self.assertLessEqual(max(map(abs, B.master(mix))), 10 ** (-.3 / 20) + 1e-9)

    def test_silent_voice_keeps_sfx(self):
        with tempfile.TemporaryDirectory() as t:
            v = pathlib.Path(t) / "v.wav"; audio.write([0.0] * 44100, v)
            r = B.resolve(example(SCRIPT), B.model_timing(SCRIPT)); evs, cu = B.audio_events(r, v, t)
            self.assertTrue(all(e["gain"] > 0 for e in evs if e["kind"] != "wav"))
            self.assertAlmostEqual(max(map(abs, audio.mix(B.timeline(r, cu), evs, t))), B.REL, delta=.01)

    def test_ransom_hash_matches_js(self):      # values from FK.hash in canvas/core.js
        for (a, b), want in {(3, 1): 0.8548484118655324, (7, 5): 0.7110799700021744, (99, 2): 0.9815729721449316}.items():
            self.assertAlmostEqual(B.hash32(a, b), want, places=12)

class Scaffold(unittest.TestCase):
    def test_story_and_scaffold_reject_malformed_inputs_before_writing(self):
        from filmkit.styles import vox_map
        for bad in ("text", [], [1], [""]):
            with self.subTest(script=bad), self.assertRaises(ValueError): vox_map.story(bad)
        for kw in ({"size": (0, 720)}, {"size": (True, 720)}, {"fps": 0}, {"fps": True}):
            with self.subTest(kw=kw), self.assertRaises(ValueError): vox_map.story(SCRIPT, **kw)
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t)
            for kw in ({"script_text": 123}, {"size": (0, 720)}, {"fps": 0}, {"script": 123}, {"script": "a\0b"}, {"script": ""}, {"script": []}):
                with self.subTest(kw=kw), self.assertRaises(ValueError): vox_map.scaffold(d, **kw)
            self.assertEqual(list(d.iterdir()), [])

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

class Extras(unittest.TestCase):
    """story fields for the no-voice model, the "word#N+K" cue, translate, cue_fields; absent fields change nothing"""
    SC = ["Hello, wide world. Again now.", "Second beat."]

    def test_pace_pauses_and_hold(self):
        w = {(x["beat"], x["i"]): x for x in B.paced_timing(self.SC, {"pace": {"syl": .27}, "hold": {"0": 2.0}})}
        self.assertEqual((w[0, 0]["t0"], w[0, 0]["t1"]), (0, .54)); self.assertEqual(w[0, 1]["t0"], .74)            # comma +.2
        self.assertEqual(w[0, 3]["t0"], round(w[0, 2]["t1"] + .5, 3))                                              # stop inside a beat +.5
        self.assertEqual(w[1, 0]["t0"], round(w[0, 4]["t1"] + 2.0, 3))                                             # hold replaces the .9 gap
        d = {(x["beat"], x["i"]): x for x in B.paced_timing(self.SC, {"pace": .27})}; self.assertEqual(d[1, 0]["t0"], round(d[0, 4]["t1"] + .9, 3))
        k = {(x["beat"], x["i"]): x for x in B.paced_timing(self.SC, {"pace": {"syl": .27, "comma": .3, "stop": .1, "beat": 1.5}})}
        self.assertEqual(k[0, 1]["t0"], .84); self.assertEqual(k[1, 0]["t0"], round(k[0, 4]["t1"] + 1.5, 3))

    def test_spanish(self):
        self.assertEqual([B.syl_es(x) for x in ("país", "más", "ciudad", "2026")], [2, 1, 2, 4])
        w = B.paced_timing(["país"], {"lang": "es"}); self.assertEqual(w[0]["t1"], .43)                              # .215 s/syllable
        self.assertEqual(B.paced_timing(["país"], {"lang": "es", "pace": .3})[0]["t1"], .6)

    def test_absent_fields_change_nothing_and_patched_model_wins(self):
        self.assertEqual(B.timing(SCRIPT), (B.model_timing(SCRIPT), "model")); self.assertEqual(B.timing(SCRIPT, None, {"title": "x"}), B.timing(SCRIPT))
        self.assertEqual(B.timing(SCRIPT, None, {"pace": .3})[0], B.paced_timing(SCRIPT, {"pace": .3}))
        from unittest import mock
        with mock.patch.object(B, "model_timing", lambda sc: B._MODEL(sc[:1])):
            self.assertEqual(B.timing(SCRIPT, None, {"pace": .3}), (B._MODEL(SCRIPT[:1]), "model"))                # a film's own model is kept
        s = example(SCRIPT); w = B.model_timing(SCRIPT); base = B.resolve(s, w)
        old = {"hold": {"0": 3}, "tail": 5, "lang": "es"}                                                            # no "pace": main's output, whatever else is there
        self.assertEqual(B.timing(SCRIPT, None, old), B.timing(SCRIPT)); self.assertEqual(B.resolve({**s, **old}, w), {**base, **old})
        self.assertEqual(B.resolve({**s, "tail": 2.6, "pace": .3}, w)["frames"], B.Cues(w, 30).fr(w[-1]["t1"]) + math.ceil(2.6 * 30))
        self.assertEqual(B.resolve({**s, "tail": 2.6, "pace": .3}, w, "silencedetect")["frames"], base["frames"])    # a voice that was heard: no tail field

    def test_word_occurrence_plus_frames(self):
        c = cues(); self.assertEqual(c("Seville#2+6"), c("Seville#2") + 6); self.assertEqual(c("seville#2-3"), c("Seville#2") - 3)
        with self.assertRaisesRegex(ValueError, "occurs only"): c("Seville#3+1")

    def test_translate(self):
        from filmkit.styles.vox_map.translate import translate
        st = {"title": "Hi", "credit": "C", "script": ["a b"], "elements": [{"type": "title", "lines": ["One", "Two"], "at": "go#2+5", "end": "beat:2"},
              {"type": "tag", "text": "T", "at": 1.5}, {"type": "x", "tag": "X", "at": "go"}]}
        o = translate(st, ["c d"], {"Hi": "Hola", "C": "Cr", "One": "Uno", "Two": "Dos", "T": "Te", "X": "Equis"}, {"go": "ve", "go#2": "ve#2"})
        self.assertEqual(o["script"], ["c d"]); self.assertEqual((o["title"], o["credit"]), ("Hola", "Cr"))
        self.assertEqual(o["elements"][0], {"type": "title", "lines": ["Uno", "Dos"], "at": "ve#2+5", "end": "beat:2"})
        self.assertEqual(o["elements"][1]["at"], 1.5); self.assertEqual(o["elements"][2], {"type": "x", "tag": "Equis", "at": "ve"})
        with self.assertRaises(KeyError): translate(st, [], {}, {})

    def test_translate_occurrence_uses_base_cue(self):
        from filmkit.styles.vox_map.translate import translate
        st = {"elements": [{"type": "x", "at": "go#2+5"}, {"type": "y", "at": "go#2"}]}
        o = translate(st, ["ve"], {}, {"go": "ve"})
        self.assertEqual([e["at"] for e in o["elements"]], ["ve#2+5", "ve#2"])

    def test_translate_rejects_malformed_script(self):
        from filmkit.styles.vox_map import translate as tm
        for bad in ("hola", [], [1], [None], [""], ["ok", 2]):
            with self.subTest(script=bad), self.assertRaises(ValueError):
                tm.translate({"elements": []}, bad, {}, {})
        self.assertEqual(tm.translate({"elements": []}, ("hola",), {}, {})["script"], ["hola"])
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d); s = p / "story.json"; t = p / "tr.json"; o = p / "out.json"
            s.write_text(json.dumps({"elements": []})); t.write_text(json.dumps({"script": "hola", "text": {}, "cue": {}}))
            with self.assertRaises(SystemExit) as cm: tm.main([str(s), str(t), str(o)])
            self.assertIn("script", str(cm.exception)); self.assertFalse(o.exists())

    def test_translate_rejects_malformed_json_cleanly(self):
        from filmkit.styles.vox_map import translate
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d); s = p / "story.json"; t = p / "tr.json"; o = p / "out.json"
            s.write_text("[]"); t.write_text(json.dumps({"script": [], "text": {}, "cue": {}}))
            with self.assertRaises(SystemExit) as cm: translate.main([str(s), str(t), str(o)])
            self.assertIn("story", str(cm.exception)); self.assertFalse(o.exists())
            for args in (([], [], {}, {}), ({}, [], [], {}), ({}, [], {}, []), ({}, {"a": 1}, {}, {}), ({}, "abc", {}, {}), ({}, [1], {}, {})):
                with self.assertRaises(ValueError): translate.translate(*args)

    def test_cue_fields(self):
        s = example(SCRIPT); w = B.model_timing(SCRIPT); c = cues()
        s["elements"] += [{"type": "piece", "kind": "ship", "lon": 0, "lat": 0, "at": "Seville", "sink": "Seville#2+6", "swap": ["king", "ship"], "steps": [["Seville", 3], ["beat:1", 4]]}]
        r = B.resolve({**s, "cue_fields": ["sink", "swap", "steps"]}, w)["elements"][-1]
        self.assertEqual(r["sink"], c("Seville#2") + 6); self.assertEqual(r["swap"], [c("king"), "ship"]); self.assertEqual(r["steps"], [[c("Seville"), 3], [c.beats[1], 4]])
        for bad in ("at", "end", "swap_sad"):
            with self.assertRaisesRegex(ValueError, bad): B.resolve({**s, "cue_fields": [bad]}, w)
        from filmkit.styles.vox_map.translate import translate
        t = translate({"cue_fields": ["sink", "steps"], "elements": [{"type": "x", "at": "a", "sink": "a#2+6", "steps": [["a", 3], ["b+2", 4]]}]}, ["a"], {}, {"a": "A", "a#2": "A#2", "b": "B"})["elements"][0]
        self.assertEqual((t["sink"], t["steps"]), ("A#2+6", [["A", 3], ["B+2", 4]]))
        self.assertEqual(B.resolve(s, w)["elements"][-1]["sink"], "Seville#2+6")                                     # no cue_fields: left as written

    def test_scaffold_opts_in(self):
        with tempfile.TemporaryDirectory() as t:
            from filmkit.styles import vox_map; (pathlib.Path(t) / "shots").mkdir(); (pathlib.Path(t) / "art").mkdir()
            vox_map.scaffold(t); self.assertIn("FK.vox({ extras: true })", (pathlib.Path(t) / "shots/vox.js").read_text())

    def test_scaffold_refuses_symlinked_film_dir(self):
        with tempfile.TemporaryDirectory() as t:
            from filmkit.styles import vox_map
            base = pathlib.Path(t); real = base / "real"; (real / "shots").mkdir(parents=True); (real / "art").mkdir()
            link = base / "film"; link.symlink_to(real)
            with self.assertRaises(ValueError): vox_map.scaffold(link)
            self.assertEqual(sorted(x.name for x in real.iterdir()), ["art", "shots"])

    def test_scaffold_refuses_symlinked_subdir_before_writing_anything(self):
        with tempfile.TemporaryDirectory() as t:
            from filmkit.styles import vox_map
            base = pathlib.Path(t); real = base / "real"; real.mkdir()
            film = base / "film"; (film / "shots").mkdir(parents=True); (film / "art").symlink_to(real)
            with self.assertRaises(ValueError): vox_map.scaffold(film)
            self.assertEqual(sorted(x.name for x in film.iterdir()), ["art", "shots"])
            self.assertEqual(list((film / "shots").iterdir()), [])
            self.assertEqual(list(real.iterdir()), [])

    def test_paper_rejects_invalid_dimensions_and_mean(self):
        from filmkit.styles.vox_map.paper import paper
        for kw in ({"w": 0}, {"h": 0}, {"w": -4}, {"h": 8.5}, {"w": True},
                   {"mean": float("nan")}, {"mean": float("inf")}, {"mean": -0.2}, {"mean": 1.5}, {"mean": True}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                paper(**{"w": 8, "h": 8, **kw})

    def test_paper_rejects_invalid_seed(self):
        from filmkit.styles.vox_map.paper import paper
        for seed in (-1, True, 1.5, "7"):
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                paper(w=8, h=8, seed=seed)

    def test_paper_honours_mean_when_clipping(self):
        import numpy as np
        from filmkit.styles.vox_map.paper import paper
        for mean in (0.5, 0.93, 0.999, 1.0):
            with self.subTest(mean=mean):
                a = np.asarray(paper(w=64, h=64, mean=mean))
                self.assertAlmostEqual(a.mean() / 255, mean, places=3)

try: from pwskip import no_pw
except ImportError: no_pw = lambda: "no pwskip"

@unittest.skipIf(no_pw(), "playwright not resolvable (set PW)")
class Hooks(unittest.TestCase):
    """browser: a film's element type, pieceFx, a registered kind as an arrow mover; bare FK.vox() ignores all of them"""
    HOOKS = """FK.vox_.elements.blob = (g, e, f, c) => { const [x, y] = c.s(e.lon, e.lat); g.fillStyle = '#ff0000'; g.fillRect(x - 60, y - 60, 120, 120); };
FK.vox_.pieceFx = (g, e, f, draw) => { draw(); g.fillStyle = '#00ff00'; g.fillRect(40, 40, 60, 60); };
FK.vox_.pieces.slab = [300, 300, 150, 150, g => { g.fillStyle = 'rgb(0,0,0)'; g.fillRect(0, 0, 300, 300); }];
FK.vox(%s);"""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.template = pathlib.Path(tmp.name) / "film"
        subprocess.run([sys.executable, "-m", "filmkit", "new", str(cls.template), "--style", "vox-map"],
                       cwd=ROOT, check=True, capture_output=True)

    def still(self, vox, extra):
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t) / "f"
            shutil.copytree(self.template, d)
            s = json.loads((d / "story.json").read_text()); s["elements"] += extra; (d / "story.json").write_text(json.dumps(s))
            (d / "shots/vox.js").write_text(vox)
            subprocess.run([sys.executable, "-m", "filmkit.styles.vox_map.build", str(d)], cwd=ROOT, check=True, capture_output=True)
            r = json.loads((d / "story_resolved.json").read_text()); t0 = (r["beats"][0] + 80) / r["fps"]
            subprocess.run(["node", str(ROOT / "filmkit/canvas/render.js"), "--project", str(d), "--still", str(d / "o.png"), "--t", str(t0)], check=True, capture_output=True, env=os.environ)
            from PIL import Image; import numpy as np
            return np.asarray(Image.open(d / "o.png").convert("RGB"), int)

    def test_hooks_only_with_extras(self):
        ex = [{"type": "blob", "lon": -6, "lat": 38, "at": "beat:0+20", "end": "beat:3"}, {"type": "piece", "kind": "slab", "lon": -30, "lat": 20, "at": "beat:0+20", "end": "beat:3"}]
        red = lambda a: int(((a[..., 0] > 150) & (a[..., 1] < 90) & (a[..., 2] < 90)).sum()); green = lambda a: int(((a[..., 1] > 150) & (a[..., 0] < 90) & (a[..., 2] < 90)).sum())
        mv = [{"type": "arrow", "pts": [[-6, 38], [-30, 20]], "at": "beat:0+10", "end": "beat:3", "mover": "slab"}]
        X = self.HOOKS % "{ extras: true }"
        with ThreadPoolExecutor(4) as pool:   # four independent ~9 s renders, run side by side
            on, off, withmv, nomv = [f.result() for f in [pool.submit(self.still, *a) for a in ((X, ex), (self.HOOKS % "", ex), (X, mv), (X, []))]]
        self.assertGreater(red(on), 8000); self.assertGreater(green(on), 2500); self.assertEqual((red(off), green(off)), (0, 0))
        dark = lambda a: int((a.sum(2) < 90).sum())
        self.assertGreater(dark(withmv) - dark(nomv), 3000)   # a registered kind rides a mover

if __name__ == "__main__":
    unittest.main()
