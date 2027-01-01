"""Offline tests for filmkit.gen.media: the pieces that do not call the API (live proof is in recipes/media-route.md)."""
import contextlib, gc, io, os, pathlib, tempfile, threading, time, unittest, warnings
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

    def test_collect_skips_control_char_names(self):
        with tempfile.TemporaryDirectory() as d:
            inbox, out = pathlib.Path(d, "in"), pathlib.Path(d, "out"); inbox.mkdir()
            (inbox / "a\nDELIVERED x.png").write_bytes(b"bad"); (inbox / "ok.png").write_bytes(b"ok")
            lines = M.collect(out, inbox, since=0, n=1)
            self.assertEqual(len(lines), 1); self.assertIn("ok.png", lines[0])
            self.assertFalse(any("DELIVERED x" in p.name for p in out.iterdir()))

    def test_collect_skips_unicode_line_separators_that_would_inject_log_rows(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); inbox = d / "in"; inbox.mkdir(); out = d / "out"; out.mkdir()
            (out / "BUDGET").write_text("dollars=0.01 calls=5")
            (out / "media.log").write_text("SUBMITTED 2026-12-15 10:00:00 still gpt-image-2 key=k task=t_pending est=0.009 x.png\n")
            for bad in ("bad\u2028FAILED x still gpt-image-2 task=t_pending x.mp4",
                        "bad\x85FAILED x still gpt-image-2 task=t_pending x.mp4"):
                (inbox / bad).write_bytes(b"x")
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "y", {}))
            self.assertEqual(M.collect(out, inbox, since=0, n=5), [])
            self.assertEqual((out / "media.log").read_text().splitlines(),
                             ["SUBMITTED 2026-12-15 10:00:00 still gpt-image-2 key=k task=t_pending est=0.009 x.png"])
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "y", {}))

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
            with mock.patch.object(M, "load_key", return_value="k"), \
                 mock.patch.object(M, "_post", return_value="t1") as post, \
                 mock.patch.object(M, "_wait", return_value=("http://x", 0.0085)), \
                 mock.patch.object(M.requests, "get") as get:
                get.return_value.__enter__.return_value.iter_content = lambda n: iter([b"png"])
                get.return_value.__enter__.return_value.raise_for_status = lambda: None
                self.assertTrue(M.make("still", "a boat", out, name="a").startswith("DELIVERED"))
                self.assertTrue(M.make("still", "a boat", out, name="b").startswith("CACHED"))         # same call, no spend
                self.assertEqual(post.call_count, 1); self.assertEqual((out / "b.png").read_bytes(), b"png")
                with self.assertRaises(M.Refused): M.make("still", "a boat", out, name="c", fresh=True)  # calls=1 used up

    def _paid(self, out, **kw):
        with mock.patch.object(M, "load_key", return_value="k"), \
             mock.patch.object(M, "_post", return_value="t1") as post, mock.patch.object(M, "_wait", return_value=("http://x", 0.0085)), \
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

    def test_wait_retries_transient_5xx_and_network_errors(self):
        r502 = mock.Mock(status_code=502)
        rok = mock.Mock(status_code=200)
        rok.raise_for_status = lambda: None
        rok.json.return_value = {"data": {"status": "succeeded", "result": {"images": [{"url": ["http://ok"]}]}, "cost": 0.0085}}
        with mock.patch.object(M, "_h", return_value={}), \
             mock.patch.object(M.requests, "get", side_effect=[r502, M.requests.ConnectionError("reset"), rok]):
            url, cost = M._wait("t_retry", "still", timeout=10, poll_interval=0)
            self.assertEqual((url, cost), ("http://ok", 0.0085))

    def test_ambiguous_submit_keeps_marker_and_refusal_frees_it(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(M, "load_key", return_value="k"):
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            with mock.patch.object(M, "_post", side_effect=RuntimeError("submit may have been accepted: HTTP 502")):
                with self.assertRaises(RuntimeError): M.make("still", "x", out, name="a")
            mark = out / "a.png.inflight"
            self.assertTrue(mark.is_file() and not mark.is_symlink())
            with mock.patch.object(M, "_post", side_effect=AssertionError("must not retry")), \
                 self.assertRaises(M.Refused):
                M.make("still", "x", out, name="a")
            mark.unlink()
            with mock.patch.object(M, "_post", side_effect=M.Refused("HTTP 400")), self.assertRaises(M.Refused):
                M.make("still", "x", out, name="a")
            self.assertFalse(mark.exists())

    def test_resume_keeps_a_marker_that_guards_another_submit(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(M, "load_key", return_value="k"):
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=100 calls=9")
            with mock.patch.object(M, "_post", return_value="t_old"), mock.patch.object(M, "_wait", side_effect=TimeoutError):
                with self.assertRaises(TimeoutError): M.make("still", "old prompt", out, name="x")
            with mock.patch.object(M, "_post", side_effect=RuntimeError("submit may have been accepted: HTTP 502")):
                with self.assertRaises(RuntimeError): M.make("still", "new prompt", out, name="x")
            mark = out / "x.png.inflight"; held = mark.read_text()
            with mock.patch.object(M, "_post", side_effect=AssertionError("must not post")), \
                 mock.patch.object(M, "_wait", return_value=("http://ok", 0.01)), \
                 mock.patch.object(M.requests, "get") as get:
                get.return_value.__enter__.return_value.iter_content = lambda n: iter([b"png"])
                get.return_value.__enter__.return_value.raise_for_status = lambda: None
                M.make("still", "old prompt", out, name="x")
            self.assertEqual(mark.read_text(), held)      # the other call may have been accepted: its marker stays
            with mock.patch.object(M, "_post", side_effect=AssertionError("must not retry")), self.assertRaises(M.Refused):
                M.make("still", "new prompt", out, name="x")

    def test_resume_clears_its_own_marker_so_a_later_call_is_not_wedged(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(M, "load_key", return_value="k"):
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=100 calls=9")
            key = M._key("still", "old prompt", "gpt-image-2", M._norm("still", "x", {}), None)
            dest = out / "x.png"; mark = dest.with_name(dest.name + ".inflight")
            (out / "media.log").write_text(f"SUBMITTED t still gpt-image-2 key={key} task=t_old est=0.0087 {dest}\n")
            mark.write_text(key)                          # a submit that crashed after logging SUBMITTED, before clearing its marker
            def download():                               # a fresh response per call
                resp = mock.MagicMock(); resp.iter_content.return_value = iter([b"png"]); resp.raise_for_status.return_value = None
                get = mock.MagicMock(); get.return_value.__enter__.return_value = resp
                return get
            with mock.patch.object(M, "_post", side_effect=AssertionError("must not resubmit")), \
                 mock.patch.object(M, "_wait", return_value=("http://ok", 0.0085)), \
                 mock.patch.object(M.requests, "get", download()):
                self.assertTrue(M.make("still", "old prompt", out, name="x").startswith("DELIVERED"))
            self.assertFalse(mark.exists())               # its own settled marker is gone, not left to wedge the name
            with mock.patch.object(M, "_post", return_value="t_new"), \
                 mock.patch.object(M, "_wait", return_value=("http://ok", 0.0085)), \
                 mock.patch.object(M.requests, "get", download()):
                self.assertTrue(M.make("still", "new prompt", out, name="x").startswith("DELIVERED"))

    def test_missing_key_fails_before_inflight_marker(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            with mock.patch.object(M, "load_key", side_effect=RuntimeError("no apimart key")), \
                 mock.patch.object(M, "_post", side_effect=AssertionError("must not submit")):
                with self.assertRaises(RuntimeError): M.make("still", "x", out, name="a")
            self.assertFalse((out / "a.png.inflight").exists())

    def test_make_resumes_pending_task_id_without_reposting(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=0.01 calls=1")
            with mock.patch.object(M, "load_key", return_value="k"), \
                 mock.patch.object(M, "_post", return_value="t_resume") as post, \
                 mock.patch.object(M, "_wait", side_effect=TimeoutError("poll aborted")):
                with self.assertRaises(TimeoutError):
                    M.make("still", "a lighthouse", out, name="lh")
                self.assertEqual(post.call_count, 1)
            # Re-run: must resume t_resume without calling _post again or tripping calls=1 budget
            with mock.patch.object(M, "load_key", return_value="k"), \
                 mock.patch.object(M, "_post", side_effect=AssertionError("must not resubmit")) as post2, \
                 mock.patch.object(M, "_wait", return_value=("http://ok", 0.0085)) as wait2, \
                 mock.patch.object(M.requests, "get") as get:
                get.return_value.__enter__.return_value.iter_content = lambda n: iter([b"png"])
                get.return_value.__enter__.return_value.raise_for_status = lambda: None
                line = M.make("still", "a lighthouse", out, name="lh")
                self.assertTrue(line.startswith("DELIVERED "))
                self.assertEqual(post2.call_count, 0)
                wait2.assert_called_once_with("t_resume", "still")

    def test_gen_honors_shared_budget_file(self):
        from filmkit.gen.gen import Gen, CapRefused
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            (out / "BUDGET").write_text("dollars=0.05 calls=5")
            g = Gen(provider=mock.Mock(), out=out, cap=10.0)       # BUDGET tightens explicit cap
            self.assertAlmostEqual(g.cap, 0.05)
            with self.assertRaises(CapRefused):
                g.image("k1", "prompt", model="gpt-image-2", est=0.10)
            # Pending media.log reservation counts against Gen's dollar cap
            (out / "media.log").write_text("SUBMITTED t still gpt-image-2 key=abc task=t_pend est=0.04 x.png\n")
            with self.assertRaises(CapRefused):
                g.image("k2", "prompt", model="gpt-image-2", est=0.02)
            # calls=0 in BUDGET blocks Gen even when dollars=10
            (out / "BUDGET").write_text("dollars=10 calls=0")
            g2 = Gen(provider=mock.Mock(), out=out)
            with self.assertRaises(CapRefused):
                g2.image("k3", "prompt", model="gpt-image-2", est=0.01)
            # Mixed media.log (legacy DELIVERED without SUBMITTED + new SUBMITTED) counts distinct task IDs
            (out / "BUDGET").write_text("dollars=10 calls=2")
            (out / "media.log").write_text(
                "DELIVERED t still gpt-image-2 task=t_old cost=0.0085 1B sha256=ab a.png\n"
                "SUBMITTED t still gpt-image-2 key=k1 task=t_new est=0.0087 b.png\n"
            )
            g3 = Gen(provider=mock.Mock(), out=out)
            with self.assertRaises(CapRefused):
                g3.image("k4", "prompt", model="gpt-image-2", est=0.01)

    def test_budget_calls_count_distinct_tasks_in_mixed_log(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            (out / "BUDGET").write_text("dollars=10 calls=2")
            (out / "media.log").write_text(
                "DELIVERED t still gpt-image-2 task=t_old cost=0.0085 1B sha256=ab a.png\n"
                "SUBMITTED t still gpt-image-2 key=k1 task=t_new est=0.0087 b.png\n")
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))

    def test_budget_refuses_task_less_delivered_line(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d)
            (out / "BUDGET").write_text("dollars=10 calls=5")
            (out / "media.log").write_text(
                "SUBMITTED t still gpt-image-2 key=k1 task=t1 est=0.0087 a.png\n"
                "DELIVERED t still gpt-image-2 cost=0.0085 1B sha256=ab a.png\n")
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))

    def test_make_poll_survives_408_and_delivers(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            r408 = mock.Mock(status_code=408, text="timeout")
            ok = mock.MagicMock(); ok.status_code = 200
            ok.json.return_value = {"data": {"status": "succeeded", "result": {"images": [{"url": ["http://ok/x.png"]}]}, "cost": 0.0085}}
            resp = mock.MagicMock(); resp.__enter__.return_value = resp; resp.url = "http://ok/x.png"
            resp.iter_content.return_value = iter([b"png"]); resp.raise_for_status.return_value = None
            with mock.patch.object(M, "load_key", return_value="k"), \
                 mock.patch.object(M, "_post", return_value="t408"), \
                 mock.patch.object(M.time, "sleep"), \
                 mock.patch.object(M.requests, "get", side_effect=[r408, ok, resp]):
                line = M.make("still", "x", out, name="a")
            self.assertTrue(line.startswith("DELIVERED"))
            self.assertEqual((out / "a.png").read_bytes(), b"png")
            self.assertNotIn("FAILED", (out / "media.log").read_text())

    def test_wait_fails_fast_on_4xx(self):
        r404 = mock.Mock(status_code=404, text="not found")
        with mock.patch.object(M, "_h", return_value={}), \
             mock.patch.object(M.requests, "get", return_value=r404):
            with self.assertRaises(RuntimeError):
                M._wait("t_404", "still", timeout=10, poll_interval=0)


class MediaBranches(unittest.TestCase):
    def test_post_errors_are_refused_and_redacted(self):
        bad = mock.Mock(status_code=400, text="HTTP 400 echo SECRETKEY bad request")
        with mock.patch.object(M, "load_key", return_value="SECRETKEY"), \
             mock.patch.object(M.requests, "post", return_value=bad):
            with self.assertRaises(M.Refused) as cm: M._post("/v1/images/generations", {})
            self.assertIn("HTTP 400", str(cm.exception)); self.assertNotIn("SECRETKEY", str(cm.exception))
        ok = mock.Mock(status_code=200, text="no task"); ok.json.return_value = {"data": []}
        with mock.patch.object(M, "load_key", return_value="SECRETKEY"), \
             mock.patch.object(M.requests, "post", return_value=ok):
            with self.assertRaises(M.Refused) as cm: M._post("/v1/images/generations", {})
            self.assertIn("no task id", str(cm.exception))

    def test_post_refuses_missing_or_malformed_task_id(self):
        for tid in (None, "", "t1\nFAILED x still m task=t0", "a b", 123):
            ok = mock.Mock(status_code=200, text="ok"); ok.json.return_value = {"data": [{"task_id": tid}]}
            with self.subTest(tid=tid), mock.patch.object(M, "load_key", return_value="SECRETKEY"), \
                 mock.patch.object(M.requests, "post", return_value=ok):
                with self.assertRaises(M.Refused) as cm: M._post("/v1/images/generations", {})
                self.assertIn("no task id", str(cm.exception))

    def _download(self):
        resp = mock.MagicMock(); resp.iter_content.return_value = iter([b"data"]); resp.raise_for_status.return_value = None
        get = mock.MagicMock(); get.return_value.__enter__.return_value = resp
        return get

    def test_make_clip_upload_and_music_request(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            img = out / "ref.png"; img.write_bytes(b"img")
            up = mock.Mock(); up.raise_for_status = lambda: None; up.json.return_value = {"url": "http://up/x.png"}
            with mock.patch.object(M, "load_key", return_value="k"), \
                 mock.patch.object(M.requests, "post", return_value=up) as post, \
                 mock.patch.object(M, "_post", return_value="tc") as p, \
                 mock.patch.object(M, "_wait", return_value=("http://x/clip", 0.02)), \
                 mock.patch.object(M.requests, "get", self._download()), \
                 mock.patch.object(M, "_h", return_value={"Authorization": "test"}):
                line = M.make("clip", "a clip", out, name="c", image=str(img), seconds=5, res="720p")
                self.assertTrue(line.startswith("DELIVERED ") and " clip " in line)
                self.assertEqual(post.call_args[0][0], M.BASE + "/v1/uploads/images")
                self.assertIn("file", post.call_args[1]["files"])
                self.assertEqual(p.call_args[0][0], "/v1/videos/generations")
                self.assertEqual(p.call_args[0][1]["image_urls"], ["http://up/x.png"])
                self.assertEqual((p.call_args[0][1]["duration"], p.call_args[0][1]["resolution"]), (5, "720p"))
            with mock.patch.object(M, "load_key", return_value="k"), \
                 mock.patch.object(M, "_post", return_value="tm") as p, \
                 mock.patch.object(M, "_wait", return_value=("http://x/song", 0.06)), \
                 mock.patch.object(M.requests, "get", self._download()):
                line = M.make("music", "a song", out, name="song", seconds=12, bpm=120)
                self.assertTrue(line.startswith("DELIVERED ") and " music " in line)
                self.assertEqual(p.call_args[0][0], "/v1/music/generations")
                body = p.call_args[0][1]
                self.assertEqual((body["model"], body["version"], body["title"], body["sound_prompt"], body["length"], body["bpm"]),
                                 ("flowmusic", "lyria-3.5", "song", "a song", 12, "120"))
            self.assertEqual(M._url({"music": [{"audio_url": "a.m4a"}]}, "music"), "a.m4a")

    def test_nonpositive_seconds_are_refused_before_submit(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            with mock.patch.object(M, "_post", side_effect=AssertionError("must not submit")):
                for kind in ("clip", "music"):
                    for sec in (0, -2):
                        with self.assertRaises(M.Refused, msg=(kind, sec)):
                            M.make(kind, "x", out, seconds=sec)
            err = io.StringIO()
            with mock.patch.object(M, "_post", side_effect=AssertionError("must not submit")), \
                 contextlib.redirect_stderr(err):
                self.assertEqual(M.main(["music", "x", "--out", str(out), "--seconds", "0"]), 2)
            self.assertIn("seconds > 0", err.getvalue())

    def test_missing_clip_image_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            with mock.patch.object(M, "_post", side_effect=AssertionError("must not submit")):
                with self.assertRaises(M.Refused): M.make("clip", "a clip", out, name="c", image=str(out / "missing.png"))

    def test_clip_upload_failure_is_refused_and_redacted(self):
        from filmkit.gen import media as MM
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            img = out / "ref.png"; img.write_bytes(b"img")
            up = mock.Mock(); up.raise_for_status.side_effect = MM.requests.HTTPError("401 SECRETKEY")
            with mock.patch.object(MM, "load_key", return_value="SECRETKEY"), \
                 mock.patch.object(MM.requests, "post", return_value=up), \
                 mock.patch.object(MM, "_post", side_effect=AssertionError("must not submit")):
                with self.assertRaises(MM.Refused) as cm: MM.make("clip", "a clip", out, name="c", image=str(img))
                self.assertNotIn("SECRETKEY", str(cm.exception))
            self.assertFalse((out / "media.log").exists())

    def test_pricing_and_key_close_files_no_resource_warnings(self):
        with tempfile.TemporaryDirectory() as d:
            img = pathlib.Path(d, "ref.png"); img.write_bytes(b"img")
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", ResourceWarning)
                M._key("clip", "p", "gemini-omni-1.2-flash", {"seconds": 3, "res": "360p"}, str(img))
                M._price("clip", "veo3.1-fast", {"seconds": 3, "res": "360p"})
                gc.collect()
            rw = [w for w in caught if issubclass(w.category, ResourceWarning)]
            self.assertEqual(rw, [], [f"{w.filename}:{w.lineno}: {w.message}" for w in rw])

    def test_clip_upload_malformed_response_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            img = out / "ref.png"; img.write_bytes(b"img")
            up = mock.Mock(); up.raise_for_status = lambda: None; up.json.return_value = []
            with mock.patch.object(M, "load_key", return_value="SECRETKEY"), \
                 mock.patch.object(M.requests, "post", return_value=up), \
                 mock.patch.object(M, "_post", side_effect=AssertionError("must not submit")):
                with self.assertRaises(M.Refused): M.make("clip", "a clip", out, name="c", image=str(img))

    def test_main_cli_collect_prompt_and_refused(self):
        with tempfile.TemporaryDirectory() as d:
            inbox, out = pathlib.Path(d, "in"), pathlib.Path(d, "out"); inbox.mkdir()
            (inbox / "a.png").write_bytes(b"123")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(M.main(["collect", "--out", str(out), "--inbox", str(inbox)]), 0)
            self.assertIn("DELIVERED", buf.getvalue()); self.assertTrue((out / "a.png").is_file())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(M.main(["collect", "--out", str(out), "--inbox", str(inbox)]), 0)
                inbox2 = pathlib.Path(d, "empty"); inbox2.mkdir()
                self.assertEqual(M.main(["collect", "--out", str(out), "--inbox", str(inbox2)]), 1)
            with self.assertRaises(SystemExit): M.main(["still", "--out", str(out)])
            err = io.StringIO()
            with mock.patch.object(M, "make", side_effect=M.Refused("over budget")), \
                 contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(M.main(["still", "a boat", "--out", str(out)]), 2)
            self.assertIn("REFUSED: over budget", err.getvalue())

    def test_main_reports_a_poll_timeout_as_error_not_refusal(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            err = io.StringIO()
            with mock.patch.object(M, "load_key", return_value="k"), \
                 mock.patch.object(M, "_post", return_value="t1"), \
                 mock.patch.object(M, "_wait", side_effect=TimeoutError("task t1 still pending")), \
                 contextlib.redirect_stderr(err):
                self.assertEqual(M.main(["still", "x", "--out", str(out)]), 1)
            self.assertIn("ERROR:", err.getvalue()); self.assertNotIn("REFUSED:", err.getvalue())


if __name__ == "__main__": unittest.main()

class MediaBudgetReconcile(unittest.TestCase):
    def test_cost_row_matches_task_id_only_in_note(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=5 calls=9")
            (out / "media.log").write_text("DELIVERED t still gpt-image-2 task=0.0085 cost=? 1B sha256=ab f.png\n")
            (out / "cost.log").write_text("other\tgpt-image-2\t0.0085\tsome note\n")   # the number is not the task id
            with self.assertRaises(M.Refused):
                M.make("still", "x", out)
            (out / "cost.log").write_text("f\tgpt-image-2\t0.0085\tmedia still 0.0085\n")
            M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))

    def test_malformed_media_log_lines_do_not_crash_budget(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=5 calls=9")
            (out / "media.log").write_text("SUBMITTED t still gpt-image-2 key=k f.png\nDELIVERED t still gpt-image-2 f.png\n")
            with self.assertRaises(M.Refused):          # a task-less SUBMITTED cannot be counted: refuse, never spend
                M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))

class MediaOverlapPoll(unittest.TestCase):
    def test_overlapping_caller_for_same_task_does_not_submit_or_poll_again(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            poll_started, release_poll = threading.Event(), threading.Event()
            results = {}
            def fake_wait(tid, kind):
                poll_started.set()
                if not release_poll.wait(5):
                    raise AssertionError("first caller's poll was never released")
                return ("http://example.test/out.png", 0.0085)
            def run(key):
                try: results[key] = ("ok", M.make("still", "a boat", out, name="a"))
                except Exception as e: results[key] = ("err", e)
            resp = mock.MagicMock(); resp.iter_content.return_value = iter([b"png"]); resp.raise_for_status.return_value = None
            get = mock.MagicMock(); get.return_value.__enter__.return_value = resp
            with mock.patch.object(M, "load_key", return_value="k"), \
                 mock.patch.object(M, "_post", return_value="t_overlap") as post, \
                 mock.patch.object(M, "_wait", side_effect=fake_wait) as wait, \
                 mock.patch.object(M.requests, "get", get):
                first = threading.Thread(target=run, args=("first",))
                second = threading.Thread(target=run, args=("second",))
                try:
                    first.start()
                    self.assertTrue(poll_started.wait(5), "first caller did not reach poll")
                    second.start(); second.join(5)
                    self.assertFalse(second.is_alive(), "second caller did not return while first was polling")
                    self.assertEqual(results["second"][0], "err")
                    self.assertIsInstance(results["second"][1], M.Refused)
                    self.assertEqual(post.call_count, 1)
                    self.assertEqual(wait.call_count, 1)
                    self.assertEqual(get.call_count, 0)
                finally:
                    release_poll.set()
                    first.join(5); second.join(5)
                self.assertFalse(first.is_alive(), "first caller did not finish after release")
                self.assertFalse(second.is_alive(), "second caller did not finish")
            self.assertEqual(results["first"][0], "ok")
            self.assertTrue(results["first"][1].startswith("DELIVERED "))
            self.assertEqual(post.call_count, 1)
            self.assertEqual(wait.call_count, 1)
            self.assertEqual(get.call_count, 1)
            self.assertEqual((out / "a.png").read_bytes(), b"png")

class MediaPendingEstimateEdges(unittest.TestCase):
    def test_malformed_pending_estimate_is_refused_not_crashed_or_bypassed(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            for est in ("junk", "nan", "inf", "-5", "0", ""):
                (out / "media.log").write_text(f"SUBMITTED t still gpt-image-2 key=k task=t0 est={est} f.png\n")
                with self.assertRaises(M.Refused, msg=est):
                    M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))
            (out / "media.log").write_text("SUBMITTED t still gpt-image-2 key=k task=t0 est= f.png\n")
            with self.assertRaises(M.Refused): M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))
            (out / "media.log").write_text("SUBMITTED t still gpt-image-2 key=k task=t0 est=0.02 f.png\n")
            (out / "BUDGET").write_text("dollars=0.025 calls=9")
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))

    def test_unreadable_media_log_is_refused_not_crashed(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
            (out / "media.log").write_bytes(b"SUBMITTED \xff\xfe\n")
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))
            with self.assertRaises(M.Refused):
                M._pending_task(out, "k")
