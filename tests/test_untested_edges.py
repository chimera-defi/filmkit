"""Edge cases in cut render, pops probe and vox-map translate that existing tests miss."""
import json
import pathlib
import tempfile
import unittest
from unittest import mock

from PIL import Image

from filmkit.cut import render as cut_render
from filmkit.review import pops
from filmkit.styles.vox_map.translate import translate


class CutRenderEndFadeNullStart(unittest.TestCase):
    def test_null_end_fade_start_defaults_to_duration_minus_dur(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir(); work = base / "work"; work.mkdir()
            Image.new("RGB", (32, 32), (10, 20, 30)).save(film / "a.png")
            (film / "timeline.json").write_text(json.dumps({
                "fps": 10, "w": 32, "h": 32, "duration": 1,
                "shots": [{"id": "a", "start": 0, "end": 1, "src": "a.png",
                           "move": [1, 1, .5, .5, .5, .5], "in": {"type": "cut"}}],
                "end_fade": {"start": None, "dur": 0.2}}))
            out = base / "out.mp4"
            cut_render.render(film / "timeline.json", out, workdir=work)
            self.assertTrue(out.is_file() and out.stat().st_size > 0)


class CutRenderEndFadeMissingDuration(unittest.TestCase):
    def test_end_fade_uses_the_last_shot_when_duration_is_omitted(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir(); work = base / "work"; work.mkdir()
            Image.new("RGB", (32, 32), (10, 20, 30)).save(film / "a.png")
            tl = {"fps": 10, "w": 32, "h": 32,
                  "shots": [{"id": "a", "start": 0, "end": 1, "src": "a.png",
                             "move": [1, 1, .5, .5, .5, .5]}], "end_fade": {"dur": 0.2}}
            (film / "timeline.json").write_text(json.dumps(tl))
            out = base / "out.mp4"
            cut_render.render(film / "timeline.json", out, workdir=work)
            self.assertTrue(out.is_file() and out.stat().st_size > 0)


class CutRenderNullMove(unittest.TestCase):
    def test_null_move_uses_the_static_default(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir(); work = base / "work"; work.mkdir()
            Image.new("RGB", (32, 32), (10, 20, 30)).save(film / "a.png")
            tl = {"fps": 10, "w": 32, "h": 32, "duration": 1,
                  "shots": [{"id": "a", "start": 0, "end": 1, "src": "a.png", "move": None}]}
            (film / "timeline.json").write_text(json.dumps(tl))
            out = base / "out.mp4"
            cut_render.render(film / "timeline.json", out, workdir=work)
            self.assertTrue(out.is_file() and out.stat().st_size > 0)


class PopsProbeMalformedRate(unittest.TestCase):
    def test_zero_or_malformed_frame_rate_raises_value_error(self):
        for raw in (b"640,360,0/0\n", b"640,360,30/0\n", b"640,360,N/A\n", b"640,360\n", b"0,360,30/1\n"):
            with self.subTest(raw=raw), mock.patch.object(pops.subprocess, "check_output", return_value=raw):
                with self.assertRaises(ValueError):
                    pops.probe("v.mp4")


class TranslateDropsInheritedLang(unittest.TestCase):
    def test_a_translation_does_not_keep_the_source_films_lang(self):
        story = {"lang": "es", "script": ["hola"], "elements": []}
        self.assertNotIn("lang", translate(story, ["hello"], {}, {}))
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d); s = p / "story.json"; t = p / "tr.json"; o = p / "out.json"
            s.write_text(json.dumps(story))
            t.write_text(json.dumps({"script": ["hello"], "text": {}, "cue": {}}))
            from filmkit.styles.vox_map import translate as translate_mod
            translate_mod.main([str(s), str(t), str(o)])
            self.assertNotIn("lang", json.loads(o.read_text()))
            t.write_text(json.dumps({"script": ["hello"], "text": {}, "cue": {}, "lang": "es"}))
            o2 = p / "out2.json"
            translate_mod.main([str(s), str(t), str(o2)])
            self.assertEqual(json.loads(o2.read_text())["lang"], "es")


class TranslateHyphenCue(unittest.TestCase):
    def test_hyphenated_word_cue_is_not_split_into_a_frame_offset(self):
        story = {"script": ["Covid-19 hit hard."],
                 "elements": [{"type": "x", "at": "Covid-19"}, {"type": "y", "at": "Covid-19+5"}]}
        out = translate(story, ["Covid-19 golpeo fuerte."], {}, {"Covid-19": "Covid-19"})
        self.assertEqual([e["at"] for e in out["elements"]], ["Covid-19", "Covid-19+5"])


if __name__ == "__main__":
    unittest.main()
