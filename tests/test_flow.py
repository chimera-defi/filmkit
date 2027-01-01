"""Offline tests for filmkit.gen.flow (no browser, no claude call)."""
import contextlib, io, os, pathlib, tempfile, time, unittest, warnings
from unittest import mock
from filmkit.gen import flow as F

class FlowTests(unittest.TestCase):
    def test_parse_text_and_frames(self):
        h, r = F.parse(
            "# comment\n"
            "Hand-painted gouache anime, 16:9.\n"
            "boy: boy blinks and reaches [frame /tmp/boy.png]\n"
            "bridge: train crosses bridge [frame /tmp/a.png /tmp/b.png]\n"
            "sky: clouds drift over lake\n"
        )
        self.assertEqual(h, "Hand-painted gouache anime, 16:9.")
        self.assertEqual([q["name"] for q in r], ["boy", "bridge", "sky"])
        self.assertEqual(r[0]["frames"], ["/tmp/boy.png"])
        self.assertEqual(r[1]["frames"], ["/tmp/a.png", "/tmp/b.png"])
        self.assertEqual(r[2]["frames"], [])

    def test_parse_ingredients(self):
        h, r = F.parse("Flat cartoon, 16:9.\nwave: waves at the camera [ingredients /tmp/s1.png]\n"
                       "meet: the two shake hands [ingredients /tmp/s1.png /tmp/s2.png]\n")
        self.assertEqual(r[0]["ingredients"], ["/tmp/s1.png"]); self.assertEqual(r[0]["frames"], [])
        self.assertEqual(r[1]["ingredients"], ["/tmp/s1.png", "/tmp/s2.png"])
        b = F.brief(h, r, credit_cap=20)
        self.assertIn("mode=ingredients-to-video ingredients=/tmp/s1.png /tmp/s2.png", b)
        self.assertIn("Ingredients to Video", b)
        with self.assertRaises(ValueError):
            F.parse("H\na: x [ingredients /1.png /2.png /3.png /4.png]\n")
        with self.assertRaises(ValueError):
            F.parse("H\na: x [ingredients /1.png] [frame /2.png]\n")

    def test_parse_errors(self):
        for bad in [
            "only header\n",
            "H\nno colon here\n",
            "H\na: x\na: y\n",
            "H\na: x [frame /a.png] trailing\n",
            "H\na: x [frame]\n",
            "H\na: x [frame /1.png /2.png /3.png]\n",
        ]:
            with self.assertRaises(ValueError, msg=bad):
                F.parse(bad)

    def test_whitespace_only_frame_or_ingredient_bracket_is_rejected(self):
        for t in ["H\na: x [frame   ]\n", "H\na: x [ingredients   ]\n"]:
            with self.assertRaises(ValueError, msg=t): F.parse(t)

    def test_brief_guardrails_and_browser(self):
        reqs = [dict(name="boy", prompt="blinks", frames=["/tmp/boy.png"])]
        b = F.brief("Gouache.", reqs, credit_cap=20)
        for token in [
            "list_connected_browsers",
            "STOP browser: <the exact error text>",
            "STOP composer:",
            "STOP page:",
            "STOP credits:",
            "outputs per prompt = 1",
            "Veo 3.1 Lite",
            "16:9",
            "20 Flow credits",
            "two 10 s computer waits",
            "SENT <name>",
            "frames-to-video",
            "Gouache. blinks",
        ]:
            self.assertIn(token, b)
        old, F.BROWSER = F.BROWSER, "browser-1-id"
        try:
            b2 = F.brief("Gouache.", reqs, project="https://labs.google/fx/tools/flow/project/xyz")
            self.assertIn("select_browser browser-1-id", b2)
            self.assertIn("https://labs.google/fx/tools/flow/project/xyz", b2)
        finally:
            F.BROWSER = old

    def test_assign_and_parse_log(self):
        got = F.assign([("a", 100), ("b", 200)], [("f0.mp4", 50), ("f1.mp4", 120), ("f2.mp4", 180), ("f3.mp4", 260)])
        self.assertEqual(got, {"a": "f2.mp4", "b": "f3.mp4"})
        log = (
            "BROWSER b1\n"
            "PROJECT https://labs.google/fx/tools/flow/project/x1\n"
            "SENT boy 2026-11-26 12:00:00\n"
            "DONE boy credits=240->230\n"
            "SENT wolf 2026-11-26 12:02:00\n"
            "FAIL wolf timeout\n"
        )
        ev = F.parse_log(log + "SENT bad 2026-99-99 99:99:99\n")
        self.assertEqual([n for n, _ in ev["sent"]], ["boy", "wolf"])
        self.assertEqual(ev["done"]["boy"], "credits=240->230")
        self.assertEqual(ev["notes"], ["PROJECT https://labs.google/fx/tools/flow/project/x1", "FAIL wolf timeout"])
        self.assertIn("close every tab you opened", F.brief("H.", [{"name": "a", "prompt": "p", "frames": [], "ingredients": []}]))

    def test_assign_in_order_handles_late_flowdrop_arrivals(self):
        # clip a was clicked at 100 but arrives at 210 (inside b's window); the window rule swaps them, the order rule does not
        files = [("a.mp4", 210), ("b.mp4", 230)]
        self.assertNotEqual(F.assign([("a", 100), ("b", 200)], files), {"a": "a.mp4", "b": "b.mp4"})
        self.assertEqual(F.assign_in_order(["a", "b"], files), {"a": "a.mp4", "b": "b.mp4"})
        self.assertIsNone(F.assign_in_order(["a", "b"], files[:1]))   # a missing arrival: no names guessed

    def test_dry_cli(self):
        with tempfile.TemporaryDirectory() as d:
            req = pathlib.Path(d, "req.txt")
            req.write_text("Header.\nclip1: waves roll in\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = F.main([str(req), "--out", os.path.join(d, "out"), "--credit-cap", "10", "--dry"])
            self.assertEqual(rc, 0)
            self.assertIn("name=clip1", out.getvalue())
            self.assertIn("10 Flow credits", out.getvalue())

    def test_missing_or_malformed_requests_are_clean_errors(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            with self.assertRaises(SystemExit) as cm: F.main([str(d / "missing.txt"), "--out", str(d), "--dry"])
            self.assertIn("flow:", str(cm.exception))
            bad = d / "bad.txt"; bad.write_text("only header\n")
            with self.assertRaises(SystemExit) as cm: F.main([str(bad), "--out", str(d), "--dry"])
            self.assertIn("flow:", str(cm.exception))

    def test_live_collection_mocked_no_resource_warnings(self):
        with tempfile.TemporaryDirectory() as d:
            req = pathlib.Path(d, "req.txt")
            req.write_text("Header.\nboy: reaches out\nwolf: pushes in\n")
            inbox = pathlib.Path(d, "inbox"); inbox.mkdir()
            out_dir = pathlib.Path(d, "out")
            now = int(time.time())
            ts1 = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now + 1))
            ts2 = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now + 10))
            fake_log = f"BROWSER b1\nSENT boy {ts1}\nDONE boy credits=240->230\nSENT wolf {ts2}\nFAIL wolf timeout\n"

            def fake_run(cmd, **kw):
                mp4 = inbox / "flow_boy.mp4"
                mp4.write_bytes(b"FAKE_MP4_DATA")
                os.utime(mp4, (now + 5, now + 5))
                return mock.Mock(stdout=fake_log, stderr="", returncode=0)

            old_inbox, F.INBOX = F.INBOX, str(inbox)
            try:
                buf = io.StringIO()
                with warnings.catch_warnings(record=True) as caught, mock.patch.object(F.subprocess, "run", side_effect=fake_run), contextlib.redirect_stdout(buf):
                    warnings.simplefilter("always", ResourceWarning)
                    rc = F.main([str(req), "--out", str(out_dir)])
                self.assertEqual(rc, 0)
                rw = [w for w in caught if issubclass(w.category, ResourceWarning)]
                self.assertEqual(rw, [], rw)
                text = buf.getvalue()
                self.assertIn("boy ->", text)
                self.assertIn("credits=240->230", text)
                self.assertIn("wolf -> FAILED: no inbox MP4", text)
                self.assertEqual((out_dir / "boy.mp4").read_bytes(), b"FAKE_MP4_DATA")
                self.assertIn("DONE boy", (out_dir / "flow_worker.log").read_text())
            finally:
                F.INBOX = old_inbox

    def test_worker_launch_failure_is_a_clean_error(self):
        with tempfile.TemporaryDirectory() as d:
            req = pathlib.Path(d, "req.txt"); req.write_text("Header.\nboy: reaches out\n")
            inbox = pathlib.Path(d, "inbox"); inbox.mkdir()
            old_inbox, F.INBOX = F.INBOX, str(inbox)
            try:
                with mock.patch.object(F.subprocess, "run", side_effect=FileNotFoundError("claude")):
                    with self.assertRaises(SystemExit) as cm:
                        F.main([str(req), "--out", str(pathlib.Path(d, "out"))])
                self.assertIn("flow: worker failed", str(cm.exception))
            finally:
                F.INBOX = old_inbox

    def test_malformed_numeric_env_is_refused_before_launching_worker(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            req = d / "req.txt"; req.write_text("Header.\nboy: reaches out\n")
            inbox = d / "inbox"; inbox.mkdir()
            old_inbox, old_cap = F.INBOX, F.CREDIT_CAP
            try:
                F.INBOX, F.CREDIT_CAP = str(inbox), "soon"
                with mock.patch.object(F.subprocess, "run", side_effect=AssertionError("worker must not launch")):
                    with self.assertRaises(SystemExit) as cm:
                        F.main([str(req), "--out", str(d / "out")])
                self.assertIn("FLOW_CREDIT_CAP", str(cm.exception))
                F.CREDIT_CAP = old_cap
                with mock.patch.dict(os.environ, {"FLOW_WAIT": "later"}), \
                     mock.patch.object(F.subprocess, "run", side_effect=AssertionError("worker must not launch")):
                    with self.assertRaises(SystemExit) as cm:
                        F.main([str(req), "--out", str(d / "out")])
                self.assertIn("FLOW_WAIT", str(cm.exception))
            finally:
                F.INBOX, F.CREDIT_CAP = old_inbox, old_cap

    def test_missing_inbox_is_refused_before_launching_worker(self):
        with tempfile.TemporaryDirectory() as d:
            req = pathlib.Path(d, "req.txt"); req.write_text("Header.\nboy: reaches out\n")
            old_inbox, F.INBOX = F.INBOX, str(pathlib.Path(d, "missing-inbox"))
            try:
                with mock.patch.object(F.subprocess, "run", side_effect=AssertionError("worker must not launch")):
                    with self.assertRaises(SystemExit) as cm:
                        F.main([str(req), "--out", str(pathlib.Path(d, "out"))])
                self.assertIn("FLOW_INBOX is not a directory", str(cm.exception))
            finally:
                F.INBOX = old_inbox

    def test_missing_arrived_file_reports_failure_and_collects_the_rest(self):
        with tempfile.TemporaryDirectory() as d:
            req = pathlib.Path(d, "req.txt"); req.write_text("Header.\nboy: reaches out\nwolf: pushes in\n")
            inbox = pathlib.Path(d, "inbox"); inbox.mkdir()
            out_dir = pathlib.Path(d, "out")
            now = int(time.time())
            ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now + 1))
            fake_log = f"SENT boy {ts}\nDONE boy credits=240->230\nSENT wolf {ts}\nDONE wolf credits=230->220\n"
            def fake_run(cmd, **kw):
                for n in ("boy.mp4", "wolf.mp4"):
                    mp4 = inbox / n; mp4.write_bytes(b"FAKE_MP4_DATA")
                    os.utime(mp4, (now + 5, now + 5))
                return mock.Mock(stdout=fake_log, stderr="", returncode=0)
            real_collect = F.collect_mp4
            def flaky_collect(src, out, name):
                if name == "boy": raise FileNotFoundError(src)
                return real_collect(src, out, name)
            old_inbox, F.INBOX = F.INBOX, str(inbox)
            try:
                buf = io.StringIO()
                with mock.patch.object(F.subprocess, "run", side_effect=fake_run), \
                     mock.patch.object(F, "collect_mp4", side_effect=flaky_collect), contextlib.redirect_stdout(buf):
                    self.assertEqual(F.main([str(req), "--out", str(out_dir)]), 0)
                text = buf.getvalue()
                self.assertIn("boy -> FAILED: inbox MP4 unreadable", text)
                self.assertIn("wolf ->", text)
                self.assertEqual((out_dir / "wolf.mp4").read_bytes(), b"FAKE_MP4_DATA")
            finally:
                F.INBOX = old_inbox

    def test_bare_done_line_does_not_swallow_the_next_log_line(self):
        with tempfile.TemporaryDirectory() as d:
            req = pathlib.Path(d, "req.txt"); req.write_text("Header.\nboy: reaches out\nwolf: pushes in\n")
            inbox = pathlib.Path(d, "inbox"); inbox.mkdir()
            out_dir = pathlib.Path(d, "out")
            now = int(time.time())
            ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now + 1))
            fake_log = f"SENT boy {ts}\nDONE boy\nSENT wolf {ts}\nDONE wolf credits=240->230\n"
            def fake_run(cmd, **kw):
                for i, n in enumerate(("boy.mp4", "wolf.mp4")):
                    mp4 = inbox / n; mp4.write_bytes(b"FAKE_MP4_DATA")
                    os.utime(mp4, (now + 5 + i, now + 5 + i))
                return mock.Mock(stdout=fake_log, stderr="", returncode=0)
            old_inbox, F.INBOX = F.INBOX, str(inbox)
            try:
                buf = io.StringIO()
                with mock.patch.object(F.subprocess, "run", side_effect=fake_run), contextlib.redirect_stdout(buf):
                    self.assertEqual(F.main([str(req), "--out", str(out_dir)]), 0)
                text = buf.getvalue()
                self.assertNotIn("COUNTS DIFFER", text)
                self.assertIn("boy ->", text); self.assertIn("wolf ->", text)
                self.assertEqual((out_dir / "boy.mp4").read_bytes(), b"FAKE_MP4_DATA")
                self.assertEqual((out_dir / "wolf.mp4").read_bytes(), b"FAKE_MP4_DATA")
            finally:
                F.INBOX = old_inbox

    def test_names_cannot_traverse_and_dot_names_are_rejected(self):
        with self.assertRaises(ValueError): F.parse("H\n..: bad\n")
        with self.assertRaises(ValueError): F.parse("H\n.: bad\n")
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src.mp4"; src.write_bytes(b"MP4")
            out = d / "out"; out.mkdir()
            with self.assertRaises(ValueError): F.collect_mp4(src, out, "../escaped")
            self.assertFalse((d / "escaped.mp4").exists())

if __name__ == "__main__": unittest.main()
