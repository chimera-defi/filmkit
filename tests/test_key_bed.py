"""filmkit.cut.key (chroma key, alpha fade) and audio beds."""
import unittest, tempfile, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from PIL import Image
from filmkit.cut import key, audio

class KeyBed(unittest.TestCase):
    def test_key_and_fade(self):
        d = pathlib.Path(tempfile.mkdtemp()); im = Image.new("RGB", (100, 100), (255, 0, 255))
        im.paste((200, 120, 40), (30, 30, 70, 70)); im.save(d / "a.png")
        size = key.key(d / "a.png", d / "b.png", pad=0); out = Image.open(d / "b.png")
        self.assertLessEqual(size[0], 44); self.assertEqual(out.getpixel((size[0] // 2, size[1] // 2))[3], 255)
        Image.new("RGB", (10, 10), (9, 9, 9)).save(d / "c.png"); key.fade_alpha(d / "c.png", d / "d.png", 0.2, 0.6)
        o = Image.open(d / "d.png"); self.assertEqual(o.getpixel((5, 0))[3], 0); self.assertEqual(o.getpixel((5, 9))[3], 255)
    def test_bed(self):
        b = audio.bed("wind", 2.0); self.assertEqual(len(b), 2 * audio.SR); self.assertGreater(max(map(abs, b)), 0.01)
        self.assertLess(abs(b[0]), 0.01)
