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

def figs(path, cols, rows, fw=.4, jit=0, puff=False, line=False, w=800, h=400):
    """Figures of fw x the cell width per cell, shifted by up to `jit` px inside the cell; a detached puff and a ground line on request."""
    im = Image.new("RGB", (w, h), (255, 0, 255)); g = ImageDraw.Draw(im); cw, ch = w // cols, h // rows
    for r in range(rows):
        for c in range(cols):
            x, y = c * cw, r * ch; m = int(cw * (1 - fw) / 2); j = max(-m + 4, min(m - 4, (c * 7 % 3 - 1) * jit)); x0 = x + m + j
            g.ellipse((x0, y + ch * .15, x0 + cw * fw, y + ch * .8), fill=(40, 40, 90))
            if puff: g.ellipse((x0 + cw * fw + 6, y + ch * .6, x0 + cw * fw + 14, y + ch * .66), fill=(200, 200, 200))
            if line and c >= 2: g.rectangle((x0 - 10, y + ch * .8, x0 + cw * fw + 10, y + ch * .8 + 2), fill=(245, 245, 245))
    im.save(path); return path

class GridCheck2(unittest.TestCase):
    def test_valid_sheets_pass_and_wrong_grids_fail(self):
        with tempfile.TemporaryDirectory() as d:
            P = lambda n, *a, **k: figs(os.path.join(d, n), *a, **k)
            for n, a, k in (("line.png", (4, 2), {"line": True, "fw": .8}), ("jit.png", (4, 2), {"fw": .82, "jit": 20}), ("puff.png", (4, 2), {"fw": .3, "puff": True})):
                with self.subTest(n): self.assertEqual(cells.grid_mismatch(P(n, *a, **k), 4, 2), ""); cells.build(os.path.join(d, n), d, "w", 4, 2)   # builds
            cells.build(os.path.join(d, "line.png"), d, "x", 4, 2, check=False)
            two, four = P("2.png", 2, 2, fw=.5), P("4.png", 4, 2)
            self.assertIn("sheet looks 2x2, sliced as 4x1", cells.grid_ok(two, 4, 1)[0])
            self.assertIn("sheet looks 4x2, sliced as 4x1", cells.grid_ok(four, 4, 1)[0])
            with self.assertRaises(ValueError): cells.build(four, d, "w", 4, 1)
            cells.build(four, d, "w", 4, 1, check=False)       # the opt-out
            self.assertEqual(cells.grid_mismatch(sheet(os.path.join(d, "n.png"), 2, 2, gutters=False), 4, 1), "")      # no gutters: inconclusive

if __name__ == "__main__": unittest.main()
