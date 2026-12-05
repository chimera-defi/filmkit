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

    def test_budget_gate_and_cache(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            with mock.patch.object(M, "_post", side_effect=AssertionError("no call expected")):
                with self.assertRaises(M.Refused): M.make("still", "a boat", out)                     # no BUDGET file
                (out / "BUDGET").write_text("dollars=0.01 calls=1")
                with self.assertRaises(M.Refused): M.make("clip", "a boat", out, seconds=3, res="720p")  # ~$0.168 > $0.01
                with self.assertRaises(M.Refused): M.make("still", "a boat", out, model="no-such-model")  # unknown price
            with mock.patch.object(M, "_post", return_value="t1") as post, \
                 mock.patch.object(M, "_wait", return_value=("http://x", 0.0085)), \
                 mock.patch.object(M.requests, "get") as get:
                get.return_value.__enter__.return_value.iter_content = lambda n: iter([b"png"])
                get.return_value.__enter__.return_value.raise_for_status = lambda: None
                self.assertTrue(M.make("still", "a boat", out, name="a").startswith("DELIVERED"))
                self.assertTrue(M.make("still", "a boat", out, name="b").startswith("CACHED"))         # same call, no spend
                self.assertEqual(post.call_count, 1); self.assertEqual((out / "b.png").read_bytes(), b"png")
                with self.assertRaises(M.Refused): M.make("still", "a boat", out, name="c", fresh=True)  # calls=1 used up

    def _paid(self, out, **kw):
        with mock.patch.object(M, "_post", return_value="t1") as post, mock.patch.object(M, "_wait", return_value=("http://x", 0.0085)), \
             mock.patch.object(M.requests, "get") as get:
            get.return_value.__enter__.return_value.iter_content = lambda n: iter([kw.pop("body", b"png")])
            get.return_value.__enter__.return_value.raise_for_status = lambda: None
            return M.make("still", kw.pop("prompt", "a boat"), out, **kw), post

    def test_cache_key_uses_defaults_and_checks_the_file(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            self.assertTrue(self._paid(out, name="a")[0].startswith("DELIVERED"))
            line, post = self._paid(out, name="b", size="16:9")                       # explicit default = same call
            self.assertTrue(line.startswith("CACHED")); self.assertEqual(post.call_count, 0)
            (out / "a.png").write_bytes(b"other")                                      # the cached file was overwritten: not a hit
            self.assertEqual(self._paid(out, name="c")[1].call_count, 1)
            (out / "d.png").write_bytes(b"mine")
            with self.assertRaises(M.Refused): self._paid(out, name="d")               # a different file sits at that name

    def test_budget_edge_cases(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=nan calls=9")
            with self.assertRaises(M.Refused): M.make("still", "x", out)               # nan cap
            (out / "BUDGET").write_text("dollars=1 calls=9"); (out / "cost.log").write_text("\n")   # blank row is skipped
            (out / "media.log").write_text("DELIVERED t still gpt-image-2 task=t0 cost=? 1B sha256=ab f.png\n")
            with self.assertRaises(M.Refused): M.make("still", "x", out)               # a delivery with no billed cost
            (out / "cost.log").write_text("f\tgpt-image-2\t0.0085\tmedia still t0\n")     # reconciled by task id: not blocked on that
            M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))
            (out / "cost.log").write_text("\n")
            (out / "media.log").write_text("SUBMITTED t still gpt-image-2 task=t0 f.png\n" * 3)   # 3 sent, none delivered
            (out / "BUDGET").write_text("dollars=0.03 calls=9")
            with self.assertRaises(M.Refused): M.make("still", "x", out)               # 3 pending at ~$0.0087 + this one > $0.03
            self.assertGreater(M._price("still", "gpt-image-2.6-flare", {"size": "16:9"}), 0.1)   # billed price, not the stale bench one
            with self.assertRaises(M.Refused): M.make("clip", "x", out, res="4k")      # unknown resolution
            with self.assertRaises(M.Refused): M.make("music", "x", out, model="gpt-image-2")   # an image price is not a music price

if __name__ == "__main__": unittest.main()
