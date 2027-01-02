"""Edge cases at the CLI entry points: malformed timelines, new() paths/sizes, negative collect counts."""
import io, json, os, pathlib, tempfile, threading, time, unittest
from contextlib import redirect_stdout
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

    def test_null_duration_defaults_to_last_shot_end(self):
        t = {"fps": 24, "w": 8, "h": 8, "duration": None, "end_fade": {"dur": 0.5},
             "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]}
        self.assertEqual(timeline.validate(t, "/tmp"), [])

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

    def test_new_rounding_seconds_keeps_end_fade_inside_duration(self):
        with tempfile.TemporaryDirectory() as d:
            target = pathlib.Path(d, "film")
            with redirect_stdout(io.StringIO()): cli.new(str(target), seconds=2.006, size=(64, 36), fps=30)
            self.assertEqual(timeline.validate(json.loads((target / "timeline.json").read_text()), target), [])

    def test_new_tiny_seconds_keeps_chime_inside_duration(self):
        with tempfile.TemporaryDirectory() as d:
            target = pathlib.Path(d, "film")
            with redirect_stdout(io.StringIO()): cli.new(str(target), seconds=0.009, size=(64, 36), fps=30)
            self.assertEqual(timeline.validate(json.loads((target / "timeline.json").read_text()), target), [])

class CollectEdges(unittest.TestCase):
    def test_missing_inbox_is_clean_and_negative_n_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d, "out")
            with self.assertRaises(M.Refused): M.collect(out, pathlib.Path(d, "missing"), n=1)
            inbox = pathlib.Path(d, "inbox"); inbox.mkdir()
            for n in ("a.mp4", "b.mp4"): (inbox / n).write_bytes(b"x")
            with self.assertRaises(M.Refused): M.collect(out, inbox, n=-1)
            with self.assertRaises(M.Refused): M.collect(out, inbox, n=True)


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

    def test_null_byte_paths_are_reported_not_raised(self):
        t = {"fps": 24, "w": 8, "h": 8, "duration": 2, "audio": "a\x00b",
             "shots": [{"id": "a", "start": 0, "end": 2, "draw": "a\x00b"}]}
        for allow in (False, True):
            e = timeline.validate(t, "/tmp", allow_missing_audio=allow)
            self.assertTrue(e)
            self.assertTrue(all(isinstance(x, str) for x in e))

    def test_symlink_loop_paths_are_reported_not_raised(self):
        import pathlib, tempfile
        with tempfile.TemporaryDirectory() as d:
            loop = pathlib.Path(d, "loop")
            loop.symlink_to(loop)
            for field in ("audio", "draw"):
                t = {"fps": 24, "w": 8, "h": 8, "duration": 2,
                     "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]}
                if field == "audio": t["audio"] = "loop"
                else: t["shots"][0]["draw"] = "loop"
                e = timeline.validate(t, d, allow_missing_audio=True)
                self.assertTrue(e, msg=field)
                self.assertTrue(all(isinstance(x, str) for x in e))

    def test_huge_integers_are_reported_not_raised(self):
        t = {"fps": 24, "w": 8, "h": 8, "shots": [{"id": "a", "start": 0, "end": 10**400, "draw": "."}]}
        self.assertTrue(timeline.validate(t, "/tmp"))

    def test_nonpositive_end_fade_and_negative_transition_dur(self):
        bad = [
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "end_fade": {"dur": -0.5}, "shots": [{"id": "a", "start": 0, "end": 2, "draw": "."}]},
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "shots": [{"id": "a", "start": 0, "end": 2, "draw": ".", "in": {"type": "fade", "dur": "x"}}]},
            {"fps": 24, "w": 8, "h": 8, "duration": 2, "shots": [{"id": "a", "start": 0, "end": 2, "draw": ".", "in": {"type": "fade", "dur": -1}}]},
        ]
        for t in bad:
            self.assertTrue(timeline.validate(t, "/tmp"), msg=repr(t))

    def test_non_regular_src_and_clip_are_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); (base / "dir").mkdir(); (base / "ok.png").write_bytes(b"x")
            for field in ("src", "clip"):
                t = {"fps": 24, "w": 8, "h": 8, "duration": 1,
                     "shots": [{"id": "a", "start": 0, "end": 1, field: "dir"}]}
                e = timeline.validate(t, base)
                self.assertTrue(any("not a regular file" in x for x in e), (field, e))
            t = {"fps": 24, "w": 8, "h": 8, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "src": "ok.png"}]}
            self.assertEqual(timeline.validate(t, base), [])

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

    def test_huge_seconds_rejected_without_creating_dir(self):
        with tempfile.TemporaryDirectory() as d:
            target = pathlib.Path(d, "film")
            with self.assertRaises(SystemExit) as c: cli.new(str(target), seconds=10**400)
            self.assertIn("finite", str(c.exception)); self.assertFalse(target.exists())

    def test_bad_brief_plan_fields_leave_no_partial_directory(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for label, body in (("size", "seconds: 2\nsize: 0x0\n- A fox waves.\n"),
                                ("fps", "seconds: 2\nfps: 0\n- A fox waves.\n")):
                target = d / ("film_" + label); brief = d / (label + ".md"); brief.write_text(body)
                with self.assertRaises(SystemExit) as c: cli.new(str(target), brief=str(brief))
                self.assertIn("plan " + ("size" if label == "size" else "fps"), str(c.exception))
                self.assertFalse(target.exists())

    def test_non_utf8_brief_is_a_clean_error(self):
        from filmkit import make
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); brief = d / "brief.md"; brief.write_bytes(b"\xff\xfe")
            with self.assertRaises(SystemExit) as c: make.init_from_brief(d / "film", brief)
            self.assertIn("brief", str(c.exception))
            target = d / "newfilm"
            with self.assertRaises(SystemExit) as c: cli.new(str(target), brief=str(brief))
            self.assertIn("brief", str(c.exception)); self.assertFalse(target.exists())

class PartialPlanCaps(unittest.TestCase):
    def test_missing_caps_fields_are_reported_without_traceback(self):
        import subprocess, sys
        from filmkit import make
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "film"; f.mkdir()
            p = make.parse_brief("seconds: 4\n- a hill\n")
            for bad in ({"video": 1, "renders": 1}, {"total": 1, "renders": 1}, {"total": 1, "video": 1}):
                p["caps"] = bad; (f / "plan.json").write_text(json.dumps(p))
                for cmd in (["make", str(f), "--dry"], ["make", str(f), "--only", "plan"]):
                    r = subprocess.run([sys.executable, "-m", "filmkit", *cmd], capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0, (bad, cmd, r.stdout))
                    self.assertNotIn("Traceback", r.stderr, (bad, cmd, r.stderr))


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

class ImportMoreMalformedEdges(unittest.TestCase):
    def test_bad_sections_entries_and_shots_path_are_clean_errors(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src"; (src / "img").mkdir(parents=True)
            (src / "img/a.png").write_bytes(b"x")
            (src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png", "w": 0, "h": 1, "ax": 0, "ay": 0}}}))
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(d / "film"), "a"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr); self.assertIn("malformed manifest entry", r.stderr)
            (src / "manifest.json").write_text(json.dumps({"images": []}))
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(d / "film"), "--all"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr); self.assertIn("section images", r.stderr)
            (src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png", "w": 1, "h": 1, "ax": 0, "ay": 0}}}))
            film = d / "film"; film.mkdir(parents=True, exist_ok=True); (film / "manifest.json").write_text(json.dumps({"images": []}))
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(film), "a"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr); self.assertIn("section images", r.stderr)
            (film / "manifest.json").unlink()
            for args in (["--shots"], ["--shots", str(d / "missing.js")]):
                r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(film), *args],
                                   capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)

    def test_malformed_groups_are_reported_or_skipped(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src"; src.mkdir()
            (src / "x.png").write_bytes(b"x"); film = d / "film"
            (src / "manifest.json").write_text(json.dumps(
                {"images": {"a": {"file": "x.png"}}, "groups": {"g": {"members": [["a"]]}}}))
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(film), "g"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(film), "--all"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr); self.assertNotIn("Traceback", r.stderr)

    def test_bad_cycle_frames_are_a_clean_error(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src"; (src / "img").mkdir(parents=True)
            (src / "img/a.png").write_bytes(b"x")
            for entry in ({"frames": []}, {"frames": "img/a.png"}, {"frames": [1]}, {"frames": ["img/a.png", 2]}):
                (src / "manifest.json").write_text(json.dumps({"cycles": {"c": entry}}))
                r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(d / "film"), "c"],
                                   capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0, entry); self.assertNotIn("Traceback", r.stderr)
                self.assertIn("malformed manifest entry", r.stderr)
            (src / "manifest.json").write_text(json.dumps({"cycles": {"c": {"frames": ["img/a.png"]}}}))
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(d / "film"), "c"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((d / "film/art/img/a.png").is_file())


    def test_film_path_is_a_file_is_a_clean_error(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src"; (src / "img").mkdir(parents=True)
            (src / "img/a.png").write_bytes(b"x")
            (src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png"}}}))
            film = d / "filmfile"; film.write_text("keep")
            r = subprocess.run([sys.executable, "-m", "filmkit", "import", str(src / "manifest.json"), str(film), "a"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertNotIn("Traceback", r.stderr)
            self.assertIn("not a directory", r.stderr)
            self.assertEqual(film.read_text(), "keep")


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
            bodies = {"empty": "{}", "list": "[]", "bad": "{oops",
                      "noshots": json.dumps({"title": "t"})}
            for name, body in bodies.items():
                f = d / name; f.mkdir(); (f / "plan.json").write_text(body)
                for cmd in (["make", str(f), "--only", "plan"], ["make", str(f), "--dry"], ["loop", str(f), "--dry"],
                            ["blocking", str(f)], ["tier", str(f)]):
                    r = subprocess.run([sys.executable, "-m", "filmkit", *cmd], capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0, (name, cmd, r.stdout))
                    self.assertNotIn("Traceback", r.stderr, (name, cmd, r.stderr))


class FalseyEndFadeEdges(unittest.TestCase):
    def test_non_dict_falsey_end_fade_is_rejected_but_empty_object_stays_legal(self):
        base = {"fps": 24, "w": 8, "h": 8, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "draw": "."}]}
        self.assertFalse(any("end_fade" in m for m in timeline.validate({**base, "end_fade": {}}, "/tmp")))
        for bad in ([], 0, False, ""):
            with self.subTest(bad=bad):
                self.assertTrue(any("end_fade" in m for m in timeline.validate({**base, "end_fade": bad}, "/tmp")))


class StillAccepted(unittest.TestCase):
    def test_short_film_and_empty_end_fade_stay_legal(self):
        t = {"fps": 24, "w": 8, "h": 8, "duration": 0.3, "end_fade": {"start": -0.1, "dur": 0.4},
             "shots": [{"id": "a", "start": 0, "end": 0.3, "draw": "."}]}
        self.assertFalse(any("end_fade" in m for m in timeline.validate(t, "/tmp")))
        t["end_fade"] = {}
        self.assertFalse(any("end_fade" in m for m in timeline.validate(t, "/tmp")))


class MalformedPlanFields(unittest.TestCase):
    def test_malformed_fields_fail_cleanly_at_every_cli_entry(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            valid = {"title": "t", "seconds": 2, "size": "8x8", "fps": 24, "caps": {"total": 1, "video": 1, "renders": 1},
                     "sound": {"bed": "none", "cues": []},
                     "shots": [{"id": "a", "seconds": 2, "camera": {"move": "still"}, "in": "cut"}]}
            bodies = {"utf8": b"\xff\xfe",
                      "bad_caps": json.dumps({**valid, "caps": {"total": "x"}}),
                      "bad_camera": json.dumps({**valid, "shots": [{**valid["shots"][0], "camera": {}}]}),
                      "bad_sound": json.dumps({**valid, "sound": {}}),
                      "bad_seconds": json.dumps({**valid, "seconds": "2"}),
                      "bad_size": json.dumps({**valid, "size": "0x8"})}
            for name, body in bodies.items():
                f = d / name; f.mkdir()
                if isinstance(body, bytes): (f / "plan.json").write_bytes(body)
                else: (f / "plan.json").write_text(body)
                for cmd in (["make", str(f), "--only", "plan"], ["make", str(f), "--dry"], ["loop", str(f), "--dry"],
                            ["blocking", str(f)], ["tier", str(f)]):
                    r = subprocess.run([sys.executable, "-m", "filmkit", *cmd], capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0, (name, cmd, r.stdout))
                    self.assertNotIn("Traceback", r.stderr, (name, cmd, r.stderr))


class JsonHugeDeepEdges(unittest.TestCase):
    def test_huge_deep_json_rejected_cleanly_at_entry_points(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); huge = "9" * 5000; deep = "[" * 200000 + "]" * 200000
            for body in ('{"fps": 30, "seconds": %s, "shots":[{"id":"a","seconds":1}]}' % huge, deep):
                f = d / "plan"; f.mkdir(exist_ok=True); (f / "plan.json").write_text(body)
                for cmd in (["make", str(f), "--dry"], ["blocking", str(f)], ["tier", str(f)]):
                    r = subprocess.run([sys.executable, "-m", "filmkit", *cmd], capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0, cmd); self.assertNotIn("Traceback", r.stderr)
            tl = d / "tl.json"; tl.write_text('{"fps":30,"w":64,"h":36,"duration":%s,"shots":[]}' % huge)
            r = subprocess.run([sys.executable, "-m", "filmkit.timeline", str(tl)], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)

    def test_render_and_check_reject_float_overflow_and_deep_manifest(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for name, tl in (("w", {"fps": 30, "w": 10**400, "h": 36, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "draw": "."}]}),
                             ("dur", {"fps": 30, "w": 64, "h": 36, "duration": 10**400, "shots": [{"id": "a", "start": 0, "end": 1, "draw": "."}]})):
                f = d / name; f.mkdir(); (f / "timeline.json").write_text(json.dumps(tl))
                r = subprocess.run([sys.executable, "-m", "filmkit", "render", str(f), "--preset", "draft"], capture_output=True, text=True)
                self.assertEqual(r.returncode, 2); self.assertNotIn("Traceback", r.stderr)
            f = d / "deep"; f.mkdir(); (f / "timeline.json").write_text(json.dumps({"fps": 30, "w": 64, "h": 36, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "draw": "."}]}))
            (f / "manifest.json").write_text("[" * 200000 + "]" * 200000)
            r = subprocess.run([sys.executable, "-m", "filmkit", "render", str(f), "--preset", "draft"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2); self.assertNotIn("Traceback", r.stderr)
            tlh = d / "tlh.json"; tlh.write_text(json.dumps({"fps": 10**400, "w": 64, "h": 36}))
            r = subprocess.run([sys.executable, "-m", "filmkit.check", "/no.mp4", "--timeline", str(tlh)], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)

    def test_dry_with_malformed_manifest_is_a_clean_failure(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d, "film")
            with redirect_stdout(io.StringIO()): cli.new(str(f), seconds=2, size=(64, 36), fps=30)
            (f / "manifest.json").write_text("{oops")
            for cmd in (["make", str(f), "--dry"], ["loop", str(f), "--dry"]):
                r = subprocess.run([sys.executable, "-m", "filmkit", *cmd], capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, cmd); self.assertNotIn("Traceback", r.stderr)


class NewStyleScriptEdges(unittest.TestCase):
    def test_bad_script_leaves_no_dir_and_retry_works(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); target = d / "vox"; bad = d / "bad.txt"; bad.write_bytes(b"\xff\xfe")
            for script in (str(d / "missing.txt"), str(bad), str(d)):
                with self.assertRaises(SystemExit) as c: cli.new(str(target), style="vox-map", script=script)
                self.assertIn("script", str(c.exception)); self.assertFalse(target.exists())
            good = d / "s.txt"; good.write_text("One line.\nTwo lines.\n")
            with redirect_stdout(io.StringIO()): cli.new(str(target), style="vox-map", script=str(good))
            self.assertEqual(json.loads((target / "story.json").read_text())["script"], ["One line.", "Two lines."])

    def test_empty_script_and_brief_values_are_errors_not_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            for name, kw, needle in (("vox", {"style": "vox-map", "script": ""}, "script"),
                                     ("plain", {"brief": ""}, "brief"),
                                     ("flag", None, "--script needs --style")):
                target = d / name
                with self.assertRaises(SystemExit) as c:
                    if kw is None: cli.main(["new", str(target), "--script", ""])
                    else: cli.new(str(target), **kw)
                self.assertIn(needle, str(c.exception)); self.assertFalse(target.exists())

    def test_make_rejects_reversed_stage_range(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d, "film")
            with redirect_stdout(io.StringIO()): cli.new(str(f), seconds=2, size=(64, 36), fps=30)
            r = __import__("subprocess").run([__import__("sys").executable, "-m", "filmkit", "make", str(f),
                                              "--from", "report", "--until", "plan", "--dry"], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)

    def test_plan_requires_core_fields(self):
        p = {"seconds": 1, "caps": {"total": 1, "video": 1, "renders": 1}, "sound": {"bed": "none", "cues": []},
             "shots": [{"id": "s1", "seconds": 1, "camera": {"move": "push"}, "in": "cut"}]}
        errs = " ".join(__import__("filmkit.make", fromlist=["make"]).check_plan(p))
        for needle in ("title", "style", "size", "fps"): self.assertIn(needle, errs)


class ConcurrentEdges(unittest.TestCase):
    def test_import_concurrent_remembers_both_entries_and_rejects_bad_dst(self):
        from filmkit import importart
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src"; (src / "img").mkdir(parents=True)
            for n in ("a", "b"): (src / f"img/{n}.png").write_bytes(n.encode())
            (src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png"}, "b": {"file": "img/b.png"}}}))
            for bad in ("a=", "a=../x", "a=*"):
                self.assertEqual(importart.import_art(src / "manifest.json", d / "bad", [bad]), 1)
                self.assertFalse((d / "bad").exists())
            film = d / "film"; film.mkdir(); (film / "manifest.json").write_text("{}")
            orig = importart.shutil.copyfile
            def slow(a, b): time.sleep(0.15); return orig(a, b)
            with mock.patch.object(importart.shutil, "copyfile", slow):
                ts = [threading.Thread(target=importart.import_art, args=(src / "manifest.json", film, [i])) for i in ("a", "b")]
                for t in ts: t.start()
                for t in ts: t.join()
            man = json.loads((film / "manifest.json").read_text())
            self.assertEqual(sorted(man.get("images", {})), ["a", "b"])

    def test_media_concurrent_calls_respect_call_cap(self):
        from filmkit.gen import media as M
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=5 calls=1"); posts = []
            def post(path, body): posts.append(body); time.sleep(0.2); return "t1"
            get = mock.MagicMock(); resp = get.return_value.__enter__.return_value
            resp.iter_content = lambda n: iter([b"png"]); resp.raise_for_status = lambda: None
            res = []
            def go(p):
                try: res.append(M.make("still", p, out, name=p))
                except M.Refused as e: res.append(e)
            with mock.patch.object(M, "load_key", return_value="k"), mock.patch.object(M, "_post", side_effect=post), mock.patch.object(M, "_wait", return_value=("http://x", 0.01)), \
                 mock.patch.object(M.requests, "get", get):
                ts = [threading.Thread(target=go, args=(p,)) for p in ("one", "two")]
                for t in ts: t.start()
                for t in ts: t.join()
            self.assertEqual(len(posts), 1); self.assertTrue(any(isinstance(x, M.Refused) for x in res))


class RenderInputEdges(unittest.TestCase):
    def _film(self, d, tl=None, plan=None):
        film = pathlib.Path(d) / "film"; film.mkdir(parents=True)
        (film / "shots").mkdir(); (film / "shots/a.js").write_text("//\n")
        tl = tl or {"fps": 30, "w": 64, "h": 36, "duration": 1,
                    "shots": [{"id": "a", "start": 0, "end": 1, "draw": "shots/a.js"}]}
        (film / "timeline.json").write_text(json.dumps(tl))
        if plan is not None:
            (film / "plan.json").write_text(plan if isinstance(plan, str) else json.dumps(plan))
        return film

    def test_render_rejects_malformed_plan_look_without_traceback(self):
        import subprocess, sys
        from filmkit import render
        with tempfile.TemporaryDirectory() as d:
            for i, bad in enumerate(([], 3, {}, True, float("nan"))):
                plan = '{"look": NaN}' if isinstance(bad, float) else {"look": bad}
                film = self._film(pathlib.Path(d) / str(i), plan=plan)
                with self.assertRaises(render.RenderError):
                    render.resolve_spec(film, preset="draft")
                r = subprocess.run([sys.executable, "-m", "filmkit", "render", str(film), "--preset", "draft"],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (bad, r.stderr))
                self.assertNotIn("Traceback", r.stderr)

    def test_render_rejects_huge_finite_dimensions_and_durations(self):
        import subprocess, sys
        from filmkit import render
        huge = 10**308
        shot = {"id": "a", "start": 0, "end": 1, "draw": "shots/a.js"}
        cases = [
            {"fps": 30, "w": huge, "h": 36, "duration": 1, "shots": [shot]},
            {"fps": 30, "w": 64, "h": huge, "duration": 1, "shots": [shot]},
            {"fps": 1e308, "w": 64, "h": 36, "duration": 30, "shots": [{**shot, "end": 30}]},
            {"fps": 30, "w": 64, "h": 36, "duration": 1e308, "shots": [{**shot, "end": 1e308}]},
        ]
        with tempfile.TemporaryDirectory() as d:
            for i, tl in enumerate(cases):
                film = self._film(pathlib.Path(d) / str(i), tl=tl)
                with self.assertRaises(render.RenderError):
                    render.resolve_spec(film, preset="draft")
                r = subprocess.run([sys.executable, "-m", "filmkit", "render", str(film), "--preset", "draft"],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (tl, r.stderr))
                self.assertNotIn("Traceback", r.stderr)
            film = self._film(pathlib.Path(d) / "jobs")
            with self.assertRaises(render.RenderError):
                render.resolve_spec(film, preset="draft", jobs=10**308)


class RenderSandboxEdges(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.d = pathlib.Path(self.t.name)
        self.film = self.d / "film"; (self.film / "shots").mkdir(parents=True)
        (self.film / "shots/a.js").write_text("//\n")
        (self.film / "timeline.json").write_text(json.dumps(
            {"fps": 30, "w": 64, "h": 36, "duration": 1,
             "shots": [{"id": "a", "start": 0, "end": 1, "draw": "shots/a.js"}]}))

    def test_bad_swarm_dir_and_collect_destination_are_clean_errors(self):
        import subprocess, sys
        from filmkit import render
        bad_swarm = self.d / "swarm-file"; bad_swarm.write_text("x")
        spec = render.resolve_spec(self.film, preset="draft")
        with self.assertRaises(render.RenderError):
            render.write_queue(spec, None, swarm=bad_swarm)
        env = dict(os.environ, FILMKIT_SWARM_DIR=str(bad_swarm))
        r = subprocess.run([sys.executable, "-m", "filmkit", "render", str(self.film), "--where", "sandbox", "--preset", "draft"],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        swarm = self.d / "swarm"; src = swarm / "out/job.files"; src.mkdir(parents=True)
        (src / "final.mp4").write_bytes(b"MP4")
        (self.film / "out").write_text("not a dir")
        with self.assertRaises(render.RenderError):
            render.collect_results(swarm, "job", self.film)

    def test_bad_poll_env_and_timeout_are_clean_errors(self):
        import subprocess, sys
        from filmkit import render
        swarm = self.d / "swarm"; (swarm / "queue").mkdir(parents=True); (swarm / "out").mkdir()
        for key, val in (("FILMKIT_SWARM_POLL", "abc"), ("FILMKIT_SWARM_TIMEOUT", "nan"), ("FILMKIT_SWARM_POLL", "-1")):
            env = dict(os.environ, FILMKIT_SWARM_DIR=str(swarm), **{key: val, "FILMKIT_SWARM_TIMEOUT": "0.1" if key == "FILMKIT_SWARM_POLL" else val})
            r = subprocess.run([sys.executable, "-m", "filmkit", "render", str(self.film), "--where", "sandbox", "--preset", "draft"],
                               capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 1, (key, val, r.stderr))
            self.assertNotIn("Traceback", r.stderr)
        with self.assertRaises(render.RenderError):
            render.poll_status(swarm, "job", interval="bad", timeout=1)


class NewPathAndHugeEdges(unittest.TestCase):
    def test_new_parent_file_empty_name_and_huge_values_fail_cleanly(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); parent_file = d / "file"; parent_file.write_text("x")
            r = subprocess.run([sys.executable, "-m", "filmkit", "new", str(parent_file / "film")],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)
            self.assertIn("cannot create film directory", r.stderr)
            empty = d / "empty"; empty.mkdir()
            r = subprocess.run([sys.executable, "-m", "filmkit", "new", ""], cwd=empty, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertNotIn("Traceback", r.stderr)
            self.assertEqual(list(empty.iterdir()), [])
            huge = 10**308
            for label, extra in (("size", ["--size", f"{huge}x36"]), ("fps", ["--fps", str(huge)]),
                                 ("seconds", ["--seconds", "1e308"])):
                target = d / label
                r = subprocess.run([sys.executable, "-m", "filmkit", "new", str(target), *extra],
                                   capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0, (label, r.stderr))
                self.assertNotIn("Traceback", r.stderr)
                self.assertFalse(target.exists(), label)


class PlanClipEdges(unittest.TestCase):
    def test_bad_clip_config_is_reported_not_a_traceback(self):
        import subprocess, sys
        from filmkit import make
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d, "film"); f.mkdir()
            base = {"title": "T", "seconds": 2, "size": "64x36", "fps": 30, "style": "x",
                    "caps": {"total": 1, "video": 1, "renders": 1}, "sound": {"bed": "wind", "cues": []},
                    "shots": [{"id": "s1", "seconds": 2, "in": "cut", "plate": "x", "camera": {"move": "push"}}]}
            bads = [
                ({"clip": {"prompt": "x", "model": "nope"}}, "unknown video model"),
                ({"clip": {"prompt": "x", "model": 123}}, "clip.model"),
                ({"clip": {"prompt": "x", "min_motion": "high"}}, "min_motion"),
            ]
            for extra, want in bads:
                p = json.loads(json.dumps(base)); p["shots"][0].update(extra)
                (f / "plan.json").write_text(json.dumps(p))
                with self.assertRaises(SystemExit) as c: make.load_plan(f)
                self.assertIn(want, str(c.exception))
            p = json.loads(json.dumps(base)); p["clips"] = []
            (f / "plan.json").write_text(json.dumps(p))
            with self.assertRaises(SystemExit) as c: make.load_plan(f)
            self.assertIn("clips", str(c.exception))
            for extra in ({"clips": {"model": "nope"}}, {"shots": [dict(base["shots"][0], clip={"prompt": "x", "model": "nope"})]}):
                p = {**base, **extra}; (f / "plan.json").write_text(json.dumps(p))
                for cmd in (["make", str(f), "--dry"], ["make", str(f), "--until", "plan"], ["blocking", str(f)]):
                    r = subprocess.run([sys.executable, "-m", "filmkit", *cmd], capture_output=True, text=True)
                    self.assertNotEqual(r.returncode, 0, (cmd, r.stdout, r.stderr))
                    self.assertNotIn("Traceback", r.stderr, (cmd, r.stderr))


class StandaloneCliErrorEdges(unittest.TestCase):
    """Malformed/missing/huge input to the standalone review, cut, gen and image entry points exits cleanly."""

    def test_bad_inputs_report_clean_errors_without_tracebacks(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); bad = d / "bad.json"; bad.write_text("{oops")
            arr = d / "arr.json"; arr.write_text("[]")
            (d / "req.txt").write_text("header\nname: a prompt\n")
            (d / "outfile").write_text("x")
            (d / "m").mkdir(); (d / "m/story_resolved.json").write_text(json.dumps({"fps": 0, "frames": 10, "beats": []}))
            (d / "vx").mkdir(); (d / "vx/story.json").write_text(json.dumps({
                "script": ["Hello world."], "fps": 10, "size": "64x36",
                "map": {"bounds": [-180, -90, 180, 90], "land": [], "labels": []}, "camera": [], "elements": []}))
            (d / "huge_tl.json").write_text(json.dumps({"duration": 10**400, "cues": {}, "shots": []}))
            (d / "events.json").write_text("[]")
            cases = [
                (["filmkit.review.cues", "/no/a.wav", "--timeline", str(bad)], {}),
                (["filmkit.review.pops", "/no/a.mp4", "--timeline", str(bad)], {}),
                (["filmkit.review.drift", "/no/a.png", "/no/a.mp4", str(d / "o.jpg"), "--times", "nan,nan,nan"], {}),
                (["filmkit.review.continuity", "/no/a.mp4", "--every", "nan"], {}),
                (["filmkit.review.blind", str(arr), "--out", str(d / "b"), "--reviewers", "r"], {}),
                (["filmkit.review.surfaces", "float-path", str(bad)], {}),
                (["filmkit.review.strip", "/no/a.mp4", "/no/b.mp4", str(d / "o.jpg")], {}),
                (["filmkit.review.camcheck", "/no/a.mp4", str(bad), str(d / "o.jpg")], {}),
                (["filmkit.cut.seam", "/no/a.mp4", str(d / "o.mp4")], {}),
                (["filmkit.cut.cells", "/no/a.png", str(d / "c"), "n", "--cols", "0"], {}),
                (["filmkit.cut.music", str(d / "m")], {}),
                (["filmkit.cut.render", str(bad), str(d / "o.mp4")], {}),
                (["filmkit.cut.audio", str(d / "huge_tl.json"), str(d / "events.json"), str(d / "o.wav")], {}),
                (["filmkit.gen.chatgpt", "/no/req.txt", "--out", str(d / "out")], {}),
                (["filmkit.gen.chatgpt", str(d / "req.txt"), "--out", str(d / "outfile")], {"CHATGPT_INBOX": str(d)}),
                (["filmkit.styles.vox_map.build", str(d / "vx"), "--voice", "/no/voice.wav"], {}),
                (["filmkit", "image", "gen", "x", str(d / "outfile/o.png"), "--route", "gpt-image-2"], {}),
            ]
            for args, extra in cases:
                with self.subTest(args=args):
                    r = subprocess.run([sys.executable, "-m", *args], capture_output=True, text=True,
                                       env=dict(os.environ, **extra))
                    self.assertNotEqual(r.returncode, 0)
                    self.assertNotIn("Traceback", r.stderr)
                    self.assertTrue(r.stderr.strip())

    def test_audio_corrupt_wav_event_reports_clean_error(self):
        import subprocess, sys
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "tl.json").write_text(json.dumps({
                "fps": 30, "w": 64, "h": 36, "duration": 0.1, "cues": {"a": 0.05},
                "shots": [{"id": "a", "start": 0, "end": 0.1, "draw": "a.js"}]}))
            (d / "events.json").write_text(json.dumps([{"cue": "a", "kind": "wav", "file": "bad.wav"}]))
            import wave
            with wave.open(str(d / "good.wav"), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b"\1\0" * 100)
            good = (d / "good.wav").read_bytes()
            root = pathlib.Path(__file__).resolve().parents[1]
            for bad in (b"not a wav", b"", good[:-1], good[:-2]):  # wrong header, empty, partial or missing sample
                with self.subTest(size=len(bad)):
                    (d / "bad.wav").write_bytes(bad)
                    # event files are relative to the working directory: run inside the film so the wav is really opened
                    r = subprocess.run([sys.executable, "-m", "filmkit.cut.audio", "tl.json", "events.json", "o.wav"],
                                       capture_output=True, text=True, cwd=d, env=dict(os.environ, PYTHONPATH=str(root)))
                    self.assertNotEqual(r.returncode, 0)
                    self.assertNotIn("Traceback", r.stderr)
                    self.assertTrue(r.stderr.startswith("audio:"), r.stderr)
                    self.assertNotIn("No such file", r.stderr)
