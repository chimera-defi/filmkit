"""Offline tests for filmkit.gen.media: the pieces that do not call the API (live proof is in recipes/media-route.md)."""
import os, pathlib, tempfile, time, unittest
from unittest import mock
from filmkit.gen import media as M

class MediaTests(unittest.TestCase):
    def test_result_urls(self):
        self.assertEqual(M._url({"images": [{"url": ["u1"]}]}, "still"), "u1")
        self.assertEqual(M._url({"videos": [{"url": ["v1"]}]}, "clip"), "v1")
        self.assertEqual(M._url({"music": [{"audio_url": "a.m4a", "wav_url": "a.wav"}]}, "music"), "a.wav")

    def test_collect_takes_finished_files_oldest_first_and_logs(self):
        with tempfile.TemporaryDirectory() as d:
            inbox, out = pathlib.Path(d, "in"), pathlib.Path(d, "out"); inbox.mkdir()
            for n, age, body in (("b.mp4", 5, b"22"), ("a.mp4", 9, b"1"), (".in.x.part", 1, b"zz"), ("empty.mp4", 2, b"")):
                f = inbox / n; f.write_bytes(body); os.utime(f, (time.time() - age,) * 2)
            lines = M.collect(out, inbox, since=0, n=2)
            self.assertEqual(sorted(x.name for x in out.iterdir()), ["a.mp4", "b.mp4", "media.log"])   # hidden and empty skipped
            self.assertTrue(lines[0].startswith("DELIVERED ") and " flowdrop " in lines[0] and "a.mp4" in lines[0])
            self.assertEqual(len((out / "media.log").read_text().splitlines()), 2)
            self.assertTrue((inbox / "a.mp4").exists())                                                   # inbox left alone

    def test_collect_skips_non_media_files(self):
        with tempfile.TemporaryDirectory() as d:
            inbox, out = pathlib.Path(d, "in"), pathlib.Path(d, "out"); inbox.mkdir()
            (inbox / "notes.pdf").write_bytes(b"x"); (inbox / "clip.MP4").write_bytes(b"y")
            lines = M.collect(out, inbox, since=0, n=1)
            self.assertEqual(len(lines), 1); self.assertIn("clip.MP4", lines[0]); self.assertFalse((out / "notes.pdf").exists())

    def test_errors_never_carry_the_key(self):
        with mock.patch.object(M, "load_key", return_value="SECRETKEY"):
            self.assertEqual(M._red("HTTP 400 echo SECRETKEY end"), "HTTP 400 echo [KEY] end")

    def test_empty_download_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError): M._save(iter([]), pathlib.Path(d, "x.png"))

    def test_paid_delivery_writes_a_cost_log_row(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            M._log(out, "clip", "gemini-omni-1.2-flash", "task_1", 0.168188, 10, "ab" * 32, out / "c.mp4")
            M._log(out, "flowdrop", "flow", "-", None, 10, "ab" * 32, out / "f.mp4")   # no cost: no row
            self.assertEqual((out / "cost.log").read_text(), "c\tgemini-omni-1.2-flash\t0.168188\tmedia clip task_1\n")
            self.assertEqual(len((out / "media.log").read_text().splitlines()), 2)

if __name__ == "__main__": unittest.main()
