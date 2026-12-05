"""Offline tests for filmkit.gen.media: the pieces that do not call the API (live proof is in recipes/media-route.md)."""
import os, pathlib, tempfile, time, unittest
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

    def test_empty_download_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError): M._save(iter([]), pathlib.Path(d, "x.png"))

if __name__ == "__main__": unittest.main()
