import os, tempfile, unittest
from PIL import Image, ImageDraw
from filmkit.cut import cells

def sheet(path, cols, rows, w=800, h=400, gutters=True):
    im = Image.new("RGB", (w, h), (255, 0, 255)); g = ImageDraw.Draw(im); cw, ch = w // cols, h // rows
    for r in range(rows):
        for c in range(cols):
            x, y = c * cw, r * ch
            if gutters: g.ellipse((x + cw * .3, y + ch * .15, x + cw * .7, y + ch * .85), fill=(40, 40, 90))
            else: g.rectangle((x, y, x + cw, y + ch), fill=(40, 40, 90))   # fills the sheet: no gutter at all
    im.save(path); return path

class GridCheck(unittest.TestCase):
    def test_matching_grid_passes_mismatch_refused_no_gutters_inconclusive(self):
        with tempfile.TemporaryDirectory() as d:
            p4x2, p2x2, flat = (sheet(os.path.join(d, n), *a) for n, a in (("a.png", (4, 2)), ("b.png", (2, 2)), ("c.png", (2, 2, 800, 400, False))))
            self.assertEqual(cells.grid_mismatch(p4x2, 4, 2), ""); self.assertFalse([x for x in cells.grid_ok(p4x2, 4, 2) if "sheet looks" in x])
            self.assertEqual(cells.grid_mismatch(flat, 4, 1), "")                     # no gutters: inconclusive, never blocks
            self.assertEqual(cells.grid_mismatch(p2x2, 2, 2), "")
            self.assertIn("sheet looks 2x2, sliced as 4x1", cells.grid_ok(p2x2, 4, 1)[0])
            with self.assertRaisesRegex(ValueError, "sheet looks 2x2, sliced as 4x1"): cells.build(p2x2, d, "w", 4, 1)

if __name__ == "__main__": unittest.main()
