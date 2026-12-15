import pathlib, tempfile, unittest
from PIL import Image
from filmkit.cut import key


class PerfEdges(unittest.TestCase):
    def test_zero_width_gradient_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            src = pathlib.Path(d) / "a.png"; Image.new("RGBA", (4, 4)).save(src)
            with self.assertRaises(ZeroDivisionError): key.fade_alpha(str(src), str(pathlib.Path(d) / "b.png"), .5, .5)

    def test_nan_sample_still_writes(self):
        from filmkit.cut import audio
        with tempfile.TemporaryDirectory() as d:
            audio.write([float("nan"), .1], pathlib.Path(d) / "a.wav")
            self.assertTrue((pathlib.Path(d) / "a.wav").stat().st_size > 44)
