import os, pathlib, tempfile, unittest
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

    def test_build_handles_empty_cells_without_crashing_or_bad_stride(self):
        with tempfile.TemporaryDirectory() as d:
            im = Image.new("RGB", (400, 100), (255, 0, 255)); g = ImageDraw.Draw(im)
            for i in range(3): g.rectangle((i * 100 + 20, 10, i * 100 + 80, 90), fill=(40, 40, 90))
            p = os.path.join(d, "s.png"); im.save(p)
            r = cells.build(p, d, "w", 4, 1)
            self.assertEqual(len(r["frames"]), 4)
            self.assertEqual(len({Image.open(f).size for f in r["frames"]}), 1)
            self.assertIsNone(Image.open(r["frames"][3]).getchannel("A").getbbox())
            self.assertLess(r["stride"], 170)                 # the empty cell's full width must not enter the feet span
            ref = os.path.join(d, "ref.png"); ri = Image.new("RGBA", (80, 90), (0, 0, 0, 0)); ImageDraw.Draw(ri).rectangle((10, 10, 70, 89), fill=(40, 40, 90, 255)); ri.save(ref)
            r2 = cells.build(p, d, "v", 4, 1, ref=ref, scale=1.0, align=ref)
            self.assertEqual(len(r2["frames"]), 4)
            self.assertIsNone(Image.open(r2["frames"][3]).getchannel("A").getbbox())

    def test_grid_larger_than_sheet_is_rejected_before_writing(self):
        with tempfile.TemporaryDirectory() as d:
            p = sheet(os.path.join(d, "s.png"), 2, 2)
            with self.assertRaisesRegex(ValueError, "grid 900x2 does not fit a 800x400 sheet"): cells.grid_mismatch(p, 900, 2)
            with self.assertRaisesRegex(ValueError, "grid 4x401 does not fit a 800x400 sheet"): cells.grid_ok(p, 4, 401)
            out = os.path.join(d, "out")
            with self.assertRaisesRegex(ValueError, "grid 900x2 does not fit a 800x400 sheet"): cells.build(p, out, "w", 900, 2)
            self.assertFalse(os.path.exists(out))

class SymlinkOutdir(unittest.TestCase):
    def test_symlinked_parent_outdir_is_refused_before_writing(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); outside = d / "outside"; outside.mkdir(); link = d / "link"; link.symlink_to(outside, target_is_directory=True)
            p = figs(str(d / "s.png"), 4, 2)
            with self.assertRaisesRegex(ValueError, "refusing a symlinked outdir"): cells.build(p, link / "sub", "w", 4, 2)
            self.assertEqual(list(outside.iterdir()), [])

if __name__ == "__main__": unittest.main()

class GridMessageAndCli(unittest.TestCase):
    def crossing(self, path):   # 4x2 sheet, one figure straddling the line between cells 0 and 1
        im = Image.new("RGB", (800, 400), (255, 0, 255)); g = ImageDraw.Draw(im)
        for i in range(8): x, y = i % 4 * 200 + 100, i // 4 * 200 + 100; g.ellipse([x - 40 - (70 if i == 1 else 0), y - 60, x + 40, y + 70], fill=(60, 40, 40))
        im.save(path); return path
    def test_same_or_unknown_grid_names_the_cut_line_not_a_sheet_grid(self):
        with tempfile.TemporaryDirectory() as d:
            p = self.crossing(os.path.join(d, "x.png")); m = cells.grid_mismatch(p, 4, 2)
            self.assertRegex(m, r"^a figure crosses a 4x2 cut line \(a column cut crosses a figure\)"); self.assertNotIn("sheet looks", m)
            with self.assertRaisesRegex(ValueError, "a figure crosses a 4x2 cut line"): cells.build(p, d, "w", 4, 2)
            self.assertEqual(len(cells.build(p, d, "w", 4, 2, check=False)["frames"]), 8)
    def test_different_grid_keeps_sheet_looks(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIn("sheet looks 2x2, sliced as 4x1", cells.grid_mismatch(sheet(os.path.join(d, "b.png"), 2, 2), 4, 1))
    def test_cli_check_0_skips_the_grid_check(self):
        import subprocess, sys, json, pathlib
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            p = self.crossing(os.path.join(d, "x.png")); run = lambda *x: subprocess.run([sys.executable, "-m", "filmkit.cut.cells", p, d, "w", *x], cwd=root, capture_output=True, text=True)
            r = run(); self.assertNotEqual(r.returncode, 0); self.assertIn("cut line", r.stderr)
            r = run("--check", "0"); self.assertEqual(r.returncode, 0, r.stderr); self.assertEqual(len(json.loads(r.stdout)["frames"]), 8)
