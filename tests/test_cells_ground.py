import os, tempfile, unittest
from PIL import Image, ImageDraw
from filmkit.cut import cells

class Ground(unittest.TestCase):
    def test_light_ground_line_removed_and_stride_from_feet(self):
        """gpt-image-2 draws a thin WHITE line under the feet; it must go, or feet() and the stride span the whole cell."""
        d = tempfile.mkdtemp(); sh = Image.new("RGB", (800, 400), (255, 0, 255)); g = ImageDraw.Draw(sh)
        for c in range(4):
            for r in range(2):
                x0, y0 = c * 200, r * 200
                g.ellipse((x0 + 80, y0 + 30, x0 + 120, y0 + 150), fill=(40, 40, 90))           # body
                g.ellipse((x0 + 70 + 4 * c, y0 + 145, x0 + 90 + 4 * c, y0 + 160), fill=(60, 30, 20))   # feet
                g.ellipse((x0 + 110, y0 + 145, x0 + 130, y0 + 160), fill=(60, 30, 20))
                g.rectangle((x0 + 15, y0 + 160, x0 + 185, y0 + 162), fill=(245, 245, 245))     # white ground line
        sh.save(os.path.join(d, "s.png")); r = cells.build(os.path.join(d, "s.png"), d, "w", 4, 2)
        self.assertLess(r["stride"], 2 * 90)               # feet span ~ 60-75 px, never the 170 px line
        self.assertLess(r["w"], 100)                       # frames cropped to the figure, not to the 170 px line

if __name__ == "__main__":
    unittest.main()
