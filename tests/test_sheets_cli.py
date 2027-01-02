"""End-to-end tests for `filmkit sheet` and `filmkit ratchet` CLI commands."""
import pathlib, subprocess, sys, tempfile, unittest
from unittest import mock
from PIL import Image, ImageStat
from filmkit import __main__ as cli
from filmkit.review import sheets

class SheetsCliTests(unittest.TestCase):
    def _make_clip(self, path, color):
        r = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={color}:s=320x240:d=4:r=10",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_sheet_and_ratchet_cli(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = pathlib.Path(d)
            v1, v2 = tmp / "old.mp4", tmp / "new.mp4"
            self._make_clip(v1, "red")
            self._make_clip(v2, "blue")
            out_dir = tmp / "sheets"
            self.assertEqual(cli.main(["sheet", str(v1), "--out", str(out_dir), "--w", "160"]), 0)
            self.assertTrue((out_dir / "first3.png").is_file())
            self.assertTrue((out_dir / "all.png").is_file())
            rat = tmp / "ratchet.png"
            self.assertEqual(cli.main(["ratchet", str(v1), str(v2), str(rat), "--old", "0,1,2", "--new", "0,1,2", "--w", "120"]), 0)
            im = Image.open(rat)
            self.assertEqual(im.width, 246)
            # Legacy bin/ratchet_sheet.py wrapper still works
            rat2 = tmp / "ratchet2.png"
            r = subprocess.run([sys.executable, "bin/ratchet_sheet.py", str(v1), str(v2), str(rat2), "--old", "0,1", "--new", "0,1", "--w", "100"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(rat2.is_file())

    def test_probe_failure_is_reported_not_zero(self):
        for kw in ({"returncode": 1, "stdout": "", "stderr": "bad"},
                   {"returncode": 0, "stdout": "N/A", "stderr": ""},
                   {"returncode": 0, "stdout": "nan", "stderr": ""},
                   {"returncode": 0, "stdout": "0", "stderr": ""}):
            r = subprocess.CompletedProcess(["ffprobe"], kw["returncode"], kw["stdout"], kw["stderr"])
            with mock.patch.object(sheets.subprocess, "run", return_value=r):
                with self.assertRaises(RuntimeError):
                    sheets._probe_duration("v.mp4")

    def test_probe_dims_swaps_width_and_height_for_quarter_turns(self):
        for meta, want in (("width=1920\nheight=1080\nrotation=90\n", (1080, 1920)),
                           ("width=1920\nheight=1080\nrotation=-270\n", (1080, 1920)),
                           ("width=1920\nheight=1080\nrotation=180\n", (1920, 1080)),
                           ("width=1920\nheight=1080\nTAG:rotate=270\n", (1080, 1920))):
            r = subprocess.CompletedProcess(["ffprobe"], 0, meta, "")
            with mock.patch.object(sheets.subprocess, "run", return_value=r):
                self.assertEqual(sheets._probe_dims("v.mp4"), want)
        for rot in ("inf", "-inf", "nan", "1e999"):
            r = subprocess.CompletedProcess(["ffprobe"], 0, f"width=1920\nheight=1080\nrotation={rot}\n", "")
            with mock.patch.object(sheets.subprocess, "run", return_value=r):
                with self.assertRaises(RuntimeError): sheets._probe_dims("v.mp4")

    def test_bad_sheet_widths_and_columns_are_rejected(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sheets, "_grab_frame",
                                                                 return_value=Image.new("RGB", (8, 8))):
            tmp = pathlib.Path(d); vid = tmp / "v.mp4"; vid.write_bytes(b"x")
            for bad in (0, -1, 10**12):
                with self.assertRaises(ValueError): sheets.make_sheet(vid, tmp / "o", bad)
                with self.assertRaises(ValueError): sheets.make_ratchet("a", "b", tmp / "r.png", "0", "0", bad)
                with self.assertRaises(ValueError): sheets.make_frames(vid, [0], tmp / "f.jpg", bad, 1)
            with self.assertRaises(ValueError): sheets.make_frames(vid, [0], tmp / "f.jpg", 8, 10**12)
            self.assertEqual(cli.main(["sheet", "v.mp4", "--out", str(tmp / "o"), "--w", "0"]), 2)

    def test_sheet_width_bounds_include_the_tile_grid(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sheets, "_grab_frame",
                                                                 return_value=Image.new("RGB", (8, 8))):
            tmp = pathlib.Path(d); vid = tmp / "v.mp4"; vid.write_bytes(b"x")
            with self.assertRaises(ValueError): sheets.make_sheet(vid, tmp / "o", 2049)
            with self.assertRaises(ValueError): sheets.make_ratchet("a", "b", tmp / "r.png", "0", "0", 8190)
            with self.assertRaises(ValueError): sheets.make_frames(vid, [0], tmp / "f.jpg", 8192, 2)

    def test_sheet_height_bounds_include_rows(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = pathlib.Path(d); vid = tmp / "v.mp4"; vid.write_bytes(b"x")
            with mock.patch.object(sheets, "_grab_frame", return_value=Image.new("RGB", (8, 8192))):
                with self.assertRaises(ValueError): sheets.make_frames(vid, [0, 1], tmp / "f.jpg", 8, 1)
                with self.assertRaises(ValueError): sheets.make_ratchet("a", "b", tmp / "r.png", "0,1", "0,1", 8)
            tall = tmp / "tall.mp4"
            r = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=180x320:d=1:r=5",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", str(tall)],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            with self.assertRaises(ValueError): sheets.make_sheet(tall, tmp / "o", 2048)

    def test_empty_ratchet_times_are_rejected(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sheets, "_grab_frame",
                                                                 return_value=Image.new("RGB", (8, 8))):
            with self.assertRaises(ValueError):
                sheets.make_ratchet("old.mp4", "new.mp4", pathlib.Path(d) / "r.png", "", "")

    def test_first3_stops_at_three_seconds_for_low_fps(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = pathlib.Path(d); vid = tmp / "slow.mp4"
            r = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x240:d=8:r=1",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", str(vid)],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            first3, _ = sheets.make_sheet(vid, tmp / "o", 80)
            with Image.open(first3) as im:
                self.assertEqual(im.size, (7 * 80, 60))
                means = [ImageStat.Stat(im.crop((i * 80, 0, (i + 1) * 80, 60)).convert("RGB")).mean[0]
                         for i in range(7)]
            self.assertTrue(all(m > 1 for m in means[:4]))
            self.assertTrue(all(m == 0 for m in means[4:]))

if __name__ == "__main__":
    unittest.main()
