"""Edge cases at the CLI entry points: malformed timelines, new() paths/sizes, negative collect counts."""
import io, json, os, pathlib, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock
from filmkit import timeline, __main__ as cli
from filmkit.gen import media as M

class TimelineEdges(unittest.TestCase):
    def test_malformed_structures_are_errors_not_crashes(self):
        bad = [
            [], {"fps": 30},
            {"fps": 30, "w": 64, "h": 36, "shots": "x"},
            {"fps": 30, "w": 64, "h": 36, "shots": [1, None]},
            {"fps": 30, "w": 64, "h": 36, "duration": "N/A", "shots": [{"id": "a", "start": 0, "end": 1, "draw": "a.js"}]},
            {"fps": 30, "w": 64, "h": 36, "duration": 1, "shots": [{"id": "a", "start": "x", "end": None, "draw": "a.js"}],
             "end_fade": {"start": "x"}, "cues": []},
            {"fps": 30, "w": 64, "h": 36, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "draw": 4, "move": 3, "in": "fade"}],
             "cues": {"a": "soon"}},
        ]
        for t in bad:
            e = timeline.validate(t, ".")
            self.assertTrue(e, msg=repr(t))
            self.assertTrue(all(isinstance(x, str) for x in e))

    def test_valid_timeline_still_passes(self):
        with tempfile.TemporaryDirectory() as d:
            pathlib.Path(d, "a.js").write_text("//")
            t = {"fps": 30, "w": 64, "h": 36, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "draw": "a.js"}],
                 "end_fade": {"start": 0.8, "dur": 0.2}, "cues": {"hit": 0.5}}
            self.assertEqual(timeline.validate(t, d), [])

class NewEdges(unittest.TestCase):
    def test_existing_file_and_bad_size(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d, "file"); f.write_text("x")
            with self.assertRaises(SystemExit) as c: cli.new(str(f), size=(64, 36))
            self.assertIn("not a directory", str(c.exception))
            with self.assertRaises(SystemExit) as c: cli.main(["new", str(pathlib.Path(d, "film")), "--size", "junk"])
            self.assertIn("--size", str(c.exception))
            with self.assertRaises(SystemExit) as c: cli.new(str(pathlib.Path(d, "zero")), seconds=0)
            self.assertIn("seconds", str(c.exception))
            self.assertFalse(pathlib.Path(d, "zero").exists())

    def test_clean_new_with_valid_args(self):
        with tempfile.TemporaryDirectory() as d:
            target = pathlib.Path(d, "film")
            with redirect_stdout(io.StringIO()): cli.new(str(target), seconds=2, size=(64, 36), fps=30)
            self.assertTrue((target / "timeline.json").is_file())

class CollectEdges(unittest.TestCase):
    def test_missing_inbox_is_clean_and_negative_n_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d, "out")
            with self.assertRaises(M.Refused): M.collect(out, pathlib.Path(d, "missing"), n=1)
            inbox = pathlib.Path(d, "inbox"); inbox.mkdir()
            for n in ("a.mp4", "b.mp4"): (inbox / n).write_bytes(b"x")
            with self.assertRaises(M.Refused): M.collect(out, inbox, n=-1)


class EndFadeStartOptional(unittest.TestCase):
    """core.js defaults end_fade.start to duration - dur, so a timeline without it is valid."""
    def test_end_fade_without_start_is_valid(self):
        from filmkit import timeline
        t = {"fps": 24, "w": 8, "h": 8, "duration": 2, "end_fade": {"dur": 0.5},
             "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]}
        self.assertEqual(timeline.validate(t, "/tmp"), [])


class ReviewedEdges(unittest.TestCase):
    def test_empty_shots_still_checks_duration(self):
        self.assertTrue(any("duration" in m for m in timeline.validate({"fps": 24, "w": 1, "h": 1, "shots": [], "duration": 5}, "/tmp")))

    def test_unhashable_id_is_reported_not_raised(self):
        t = {"fps": 24, "w": 1, "h": 1, "shots": [{"id": ["x"], "start": 0, "end": 1, "draw": "."}]}
        self.assertTrue(timeline.validate(t, "/tmp"))

class TimelineNumberEdges(unittest.TestCase):
    def test_non_finite_and_malformed_numbers_are_rejected(self):
        bad = [
            {"fps": 24, "w": 8, "h": 8, "shots": [{"id": "a", "start": 0, "end": float("inf"), "draw": "."}]},
            {"fps": 24, "w": 8, "h": 8, "duration": float("inf"), "shots": [{"id": "a", "start": 0, "end": 1, "draw": "."}]},
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "end_fade": {"dur": float("inf")}, "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]},
            {"fps": "30", "w": 8, "h": 8, "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]},
            {"fps": 24, "w": 8.5, "h": 8, "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]},
        ]
        for t in bad:
            self.assertTrue(timeline.validate(t, "/tmp"), msg=repr(t))

    def test_huge_integers_are_reported_not_raised(self):
        t = {"fps": 24, "w": 8, "h": 8, "shots": [{"id": "a", "start": 0, "end": 10**400, "draw": "."}]}
        self.assertTrue(timeline.validate(t, "/tmp"))

    def test_falsey_malformed_end_fade_and_negative_transition_dur(self):
        bad = [
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "end_fade": [], "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]},
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "end_fade": {}, "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]},
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "end_fade": {"dur": -0.5}, "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]},
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "shots": [{"id": "a", "start": 0, "end": 2, "draw": ".", "in": {"type": "fade", "dur": "x"}}]},
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "shots": [{"id": "a", "start": 0, "end": 2, "draw": ".", "in": {"type": "fade", "dur": -1}}]},
        ]
        for t in bad:
            self.assertTrue(timeline.validate(t, "/tmp"), msg=repr(t))

class NewFailureEdges(unittest.TestCase):
    def test_missing_brief_leaves_no_partial_directory_and_retry_works(self):
        with tempfile.TemporaryDirectory() as d:
            target = pathlib.Path(d, "film"); brief = pathlib.Path(d, "brief.md")
            with self.assertRaises(SystemExit) as c: cli.new(str(target), brief=str(brief))
            self.assertIn("brief", str(c.exception))
            self.assertFalse(target.exists())
            brief.write_text("seconds: 2\n- A fox waves.\n")
            with redirect_stdout(io.StringIO()): cli.new(str(target), brief=str(brief))
            self.assertTrue((target / "plan.json").is_file())

    def test_non_finite_seconds_rejected_without_creating_dir(self):
        for bad in (float("inf"), float("-inf"), float("nan")):
            with tempfile.TemporaryDirectory() as d:
                target = pathlib.Path(d, "film")
                with self.assertRaises(SystemExit) as c: cli.new(str(target), seconds=bad)
                self.assertIn("finite", str(c.exception)); self.assertFalse(target.exists())

    def test_bool_list_or_empty_size_and_fps_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            for kw in ({"size": (True, 36)}, {"fps": True}, {"fps": 0}):
                target = pathlib.Path(d, "film")
                with self.assertRaises(SystemExit): cli.new(str(target), **kw)
                self.assertFalse(target.exists())

    def test_huge_seconds_and_unreadable_brief_exit_cleanly(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); target = d / "film"
            with self.assertRaises(SystemExit): cli.new(str(target), seconds=10**400)
            brief = d / "brief.md"; brief.write_bytes(b"\xff\xfe")
            with self.assertRaises(SystemExit) as c: cli.new(str(target), brief=str(brief))
            self.assertIn("brief", str(c.exception)); self.assertFalse(target.exists())

class MalformedManifestEdges(unittest.TestCase):
    def test_make_and_blocking_report_bad_plan_json_without_traceback(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            film = pathlib.Path(d, "film"); film.mkdir()
            for body in ("{oops", "[]"):
                (film / "plan.json").write_text(body)
                for cmd in (["make", str(film), "--dry"], ["blocking", str(film)], ["tier", str(film)]):
                    r = subprocess.run([sys.executable, "-m", "filmkit", *cmd], capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0, cmd)
                    self.assertNotIn("Traceback", r.stderr, (cmd, r.stderr))

    def test_import_missing_malformed_and_bad_entry_manifest(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"
            missing = d / "missing.json"; bad = d / "bad.json"; bad.write_text("{oops")
            listm = d / "list.json"; listm.write_text("[]")
            ent = d / "ent.json"; ent.write_text(json.dumps({"images": {"a": {"w": 1, "h": 1}}}))
            for src, needle in ((missing, "cannot read"), (bad, "cannot read"), (listm, "JSON object")):
                r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src), str(film), "--all"],
                                   capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)
                self.assertIn(needle, r.stderr)
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(ent), str(film), "a"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)
            self.assertIn("malformed manifest entry", r.stderr)

    def test_import_rejects_malformed_sections_entries_and_groups(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src"; src.mkdir()
            (src / "x.png").write_bytes(b"x"); film = d / "film"
            bodies = [
                ({"images": None}, ["--all"], 1),
                ({"images": {"a": {"file": "x.png", "w": 0, "h": 1, "ax": 0, "ay": 0}}}, ["a"], 1),
                ({"images": {"a": {"file": "x.png"}}, "groups": {"g": {"members": [["a"]]}}}, ["g"], 1),
                ({"images": {"a": {"file": "x.png"}}, "groups": {"g": {"members": [["a"]]}}}, ["--all"], 0),
            ]
            for body, extra, rc in bodies:
                (src / "manifest.json").write_text(json.dumps(body))
                r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(film), *extra],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, rc, (body, extra, r.stderr)); self.assertNotIn("Traceback", r.stderr)
            (src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "x.png"}}}))
            film.mkdir(exist_ok=True); (film / "manifest.json").write_text(json.dumps({"images": None}))
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(film), "a"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)

class SheetRatchetErrorEdges(unittest.TestCase):
    def test_missing_video_and_bad_times_return_clean_error_exit(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d, "x.png")
            for c in (["sheet", "/no/such.mp4"], ["ratchet", "/no/a.mp4", "/no/b.mp4", str(out)],
                      ["ratchet", "/no/a.mp4", "/no/b.mp4", str(out), "--old", "0,bad"],
                      ["ratchet", "/no/a.mp4", "/no/b.mp4", str(out), "--old", "0,1", "--new", "0"]):
                r = subprocess.run([sys.executable, "-m", "filmkit", *c], capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (c, r.stderr))
                self.assertNotIn("Traceback", r.stderr); self.assertTrue(r.stderr.strip())
            self.assertFalse(out.exists())

class TimelineCliEdges(unittest.TestCase):
    def test_bad_args_missing_malformed_and_non_object_json_are_clean(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            bad = pathlib.Path(d, "bad.json"); bad.write_text("{oops")
            arr = pathlib.Path(d, "arr.json"); arr.write_text("[]")
            cases = [([], 1), (["/no/such.json"], 1), ([str(bad)], 1), ([str(arr)], 1)]
            for args, rc in cases:
                r = subprocess.run([sys.executable, "-m", "filmkit.timeline", *args], capture_output=True, text=True)
                self.assertEqual(r.returncode, rc, (args, r.stderr))
                self.assertNotIn("Traceback", r.stderr); self.assertTrue(r.stdout.strip() or r.stderr.strip())

class PlanShapeEdges(unittest.TestCase):
    def test_empty_and_partial_plan_fail_cleanly_at_every_cli_entry(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            valid = {"title": "t", "seconds": 2, "size": "8x8", "fps": 24, "caps": {"total": 1, "video": 1, "renders": 1},
                     "sound": {"bed": "none", "cues": []},
                     "shots": [{"id": "a", "seconds": 2, "camera": {"move": "still"}, "in": "cut"}]}
            bodies = {"empty": "{}", "list": "[]", "bad": "{oops", "utf8": b"\xff\xfe",
                      "partial": json.dumps({"title": "t", "seconds": 1, "size": "8x8", "fps": 24, "caps": {}, "sound": {},
                                             "shots": [{"id": "a"}]}),
                      "bad_caps": json.dumps({**valid, "caps": {}}),
                      "bad_camera": json.dumps({**valid, "shots": [{**valid["shots"][0], "camera": {}}]}),
                      "bad_seconds": json.dumps({**valid, "seconds": "2"})}
            for name, body in bodies.items():
                f = d / name; f.mkdir()
                if isinstance(body, bytes): (f / "plan.json").write_bytes(body)
                else: (f / "plan.json").write_text(body)
                for cmd in (["make", str(f), "--only", "plan"], ["make", str(f), "--dry"], ["loop", str(f), "--dry"],
                            ["blocking", str(f)], ["tier", str(f)]):
                    r = subprocess.run([sys.executable, "-m", "filmkit", *cmd], capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0, (name, cmd, r.stdout))
                    self.assertNotIn("Traceback", r.stderr, (name, cmd, r.stderr))
