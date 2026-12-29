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


class PopsProbeMalformedRate(unittest.TestCase):
    def test_zero_or_malformed_frame_rate_raises_value_error(self):
        for raw in (b"640,360,0/0\n", b"640,360,30/0\n", b"640,360,N/A\n", b"640,360\n", b"0,360,30/1\n"):
            with self.subTest(raw=raw), mock.patch.object(pops.subprocess, "check_output", return_value=raw):
                with self.assertRaises(ValueError):
                    pops.probe("v.mp4")


class TranslateHyphenCue(unittest.TestCase):
    def test_hyphenated_word_cue_is_not_split_into_a_frame_offset(self):
        story = {"script": ["Covid-19 hit hard."],
                 "elements": [{"type": "x", "at": "Covid-19"}, {"type": "y", "at": "Covid-19+5"}]}
        out = translate(story, ["Covid-19 golpeo fuerte."], {}, {"Covid-19": "Covid-19"})
        self.assertEqual([e["at"] for e in out["elements"]], ["Covid-19", "Covid-19+5"])


if __name__ == "__main__":
    unittest.main()
