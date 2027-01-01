"""Audit reproductions: money caps, stale locks, budget log reconciliation, brief/plan parsing."""
import json, pathlib, tempfile, unittest
from unittest import mock
from filmkit import make, timeline
from filmkit.gen import gen, media as M


class GenMoneyAndLocks(unittest.TestCase):
    def test_video_cost_counts_model_at_resolution_alias(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d); log = root / "cost.log"
            log.write_text("c1\tseedance-2.5@720p\t1.089\tdone\nc2\tgpt-image-2\t0.03\tdone\n")
            self.assertAlmostEqual(gen.video_cost(log), 1.089)
            g = gen.Gen(provider=object(), out=root / "o", log=log, cap_video=1.5)
            with self.assertRaisesRegex(RuntimeError, "video cap"):
                g.video("v", "p", image=root / "x.png", model="seedance-2.5@720p", est=0.5)

    def test_delivered_media_clip_counts_against_video_cap(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d); log = root / "cost.log"
            (root / "media.log").write_text(
                "DELIVERED 2026-12-15 10:00:00 clip gemini-omni-1.2-flash task=t1 cost=0.168 1B sha256=ab c.mp4\n")
            log.write_text("c\tgemini-omni-1.2-flash\t0.168\tmedia clip t1\n")
            self.assertAlmostEqual(gen.video_cost(log), 0.168)
            g = gen.Gen(provider=object(), out=root / "o", log=log, cap_video=0.2)
            with self.assertRaisesRegex(RuntimeError, "video cap"):
                g.video("v", "p", image=root / "x.png", model="seedance-2.5", est=0.1)

    def test_empty_or_nonpositive_poll_lock_is_stale(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d); src = root / "src.png"; src.write_bytes(b"png")
            (root / "k.png.inflight").write_text("task1")
            (root / "k.png.inflight.poll").write_text("")
            import os, time; old = time.time() - 120; os.utime(root / "k.png.inflight.poll", (old, old))   # an empty lock is stale once it is old
            class P:
                sync = True
                def poll(self, t): return "done", src.as_uri(), 0.01
            dest = gen.Gen(provider=P(), out=root).image("k", "p")
            self.assertEqual(dest.read_bytes(), b"png")
            self.assertFalse((root / "k.png.inflight.poll").exists())


class MediaBudgetParsing(unittest.TestCase):
    def test_call_cap_counts_distinct_tasks_across_legacy_and_new_rows(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=10 calls=2")
            (out / "cost.log").write_text("a\tgpt-image-2\t0.0085\tmedia still t_old\n")
            (out / "media.log").write_text(
                "DELIVERED 2026-12-15 10:00:00 still gpt-image-2 task=t_old cost=0.0085 1B sha256=ab a.png\n"
                "SUBMITTED 2026-12-15 10:01:00 still gpt-image-2 key=k1 task=t_new est=0.0087 b.png\n")
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))

    def test_delivered_numeric_cost_missing_from_cost_log_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=5 calls=10")
            (out / "media.log").write_text(
                "DELIVERED 2026-12-15 10:00:00 still gpt-image-2 task=t_legacy cost=1.0 1B sha256=ab a.png\n")
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))


class MakeParsing(unittest.TestCase):
    def test_negative_or_invalid_seconds_rejected(self):
        for bad in ("seconds: -5\n- a hill\n", "seconds: 0\n- a hill\n", "seconds: abc\n- a hill\n"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                make.parse_brief(bad)
        self.assertEqual(make.parse_brief("seconds: 22 s\n- a hill\n")["seconds"], 22.0)
        with self.assertRaises(ValueError): make.parse_brief("seconds: " + "9" * 400 + "\n- a hill\n")

    def test_unsafe_shot_id_rejected(self):
        for sid in ("*", "../escape", "a/b", "s?1", ["x"], {"a": 1}, True):
            p = make.parse_brief("seconds: 4\n- a hill\n")
            p["shots"][0]["id"] = sid
            with self.subTest(sid=sid):
                self.assertTrue(any("shot id" in e for e in make.check_plan(p)), make.check_plan(p))
        for sid in ("hero close", "sh\u00f6t", 7):
            p = make.parse_brief("seconds: 4\n- a hill\n")
            p["shots"][0]["id"] = sid
            self.assertFalse(any("shot id" in e for e in make.check_plan(p)), (sid, make.check_plan(p)))

    def test_numeric_shot_id_builds_a_valid_timeline_and_string_collisions_duplicate(self):
        p = make.parse_brief("seconds: 4\n- a hill\n"); p["shots"][0]["id"] = 7
        self.assertFalse(any("shot id" in e for e in make.check_plan(p)))
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); (base / "shots").mkdir(); (base / "shots/7.js").write_text("//")
            tl = make.build_timeline({**p, "size": "64x36", "fps": 30})
            self.assertEqual(tl["shots"][0]["id"], "7")
            self.assertEqual(timeline.validate(tl, base), [])
        q = make.parse_brief("seconds: 4\n- a\n- b\n")
        q["shots"][0]["id"] = 7; q["shots"][1]["id"] = "7"
        self.assertTrue(any("not unique" in e for e in make.check_plan(q)))
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "plan.json").write_text(json.dumps({"shots": [{"id": 7}]}))
            self.assertEqual(make.load_plan(pathlib.Path(d))["shots"][0]["id"], "7")


class LocksAndBriefForms(unittest.TestCase):
    def test_fresh_empty_poll_lock_is_live_old_one_is_stale(self):
        import os, time
        G = [c for c in vars(gen).values() if isinstance(c, type) and hasattr(c, "_lock_poll")][0]
        with tempfile.TemporaryDirectory() as d:
            mark = pathlib.Path(d) / "x.png.inflight"; pl = mark.with_name(mark.name + ".poll")
            pl.write_text("")
            with self.assertRaises(RuntimeError): G._lock_poll(mark)
            old = time.time() - 120; os.utime(pl, (old, old))
            self.assertEqual(G._lock_poll(mark), pl)
            pl.unlink()

    def test_brief_seconds_forms_main_accepted_still_parse(self):
        for raw, want in (("24 seconds", 24.0), ("~24s", 24.0), ("22s total", 22.0), ("3 s.", 3.0)):
            self.assertEqual(make.parse_brief(f"seconds: {raw}\n- a hill\n")["seconds"], want)
        with self.assertRaises(ValueError): make.parse_brief("seconds: 2m\n- a hill\n")


class GenMediaLogHardening(unittest.TestCase):
    class P:
        sync = True
        def __init__(self): self.submits = 0
        def submit_image(self, *a): self.submits += 1; return "t_gen"
        def poll(self, tid): return "failed", None, 0.01

    def _gen(self, out, dollars="5", calls="10"):
        (out / "BUDGET").write_text(f"dollars={dollars} calls={calls}")
        prov = self.P()
        return gen.Gen(provider=prov, out=out), prov

    def test_malformed_or_nonfinite_media_pending_blocks_before_submit(self):
        for est in ("nan", "inf", "junk", "-5", "0", ""):
            with self.subTest(est=est), tempfile.TemporaryDirectory() as d:
                out = pathlib.Path(d); g, prov = self._gen(out)
                (out / "media.log").write_text(f"SUBMITTED t still gpt-image-2 key=k task=t0 est={est} x.png\n")
                with self.assertRaises(gen.CapRefused): g.image("k", "p", model="gpt-image-2", est=0.01)
                self.assertEqual(prov.submits, 0)

    def test_delivered_media_row_must_reconcile_with_cost_log(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); g, prov = self._gen(out)
            (out / "media.log").write_text("DELIVERED t still gpt-image-2 task=t_old cost=1.0 1B sha256=ab a.png\n")
            with self.assertRaises(gen.CapRefused): g.image("k", "p", model="gpt-image-2", est=0.01)
            self.assertEqual(prov.submits, 0)
            (out / "cost.log").write_text("a\tgpt-image-2\t1.0\tmedia still t_old\n")
            (out / "BUDGET").write_text("dollars=5 calls=10")
            with self.assertRaises(RuntimeError): g.image("k", "p", model="gpt-image-2", est=0.01)
            self.assertEqual(prov.submits, 1)

    def test_pending_media_clip_counts_against_video_cap(self):
        class P:
            sync = True
            def __init__(self): self.submits = 0
            def submit_video(self, *a): self.submits += 1; return "t_new"
            def poll(self, tid): return "done", "data:video/mp4;base64,", 0.3
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); prov = P()
            (out / "media.log").write_text("SUBMITTED 2026-12-17 00:00:00 clip seedance-2.5 key=k task=t_pend est=0.7 v.mp4\n")
            g = gen.Gen(provider=prov, out=out, cap_video=1.0)
            with self.assertRaises(gen.CapRefused): g.video("v", "p", image=out / "x.png", model="seedance-2.5", est=0.5)
            self.assertEqual(prov.submits, 0)

    def test_task_less_media_rows_and_failed_calls_match_budget(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); g, prov = self._gen(out)
            (out / "media.log").write_text("SUBMITTED t still gpt-image-2 key=k x.png\n")
            with self.assertRaises(gen.CapRefused): g.image("k", "p", model="gpt-image-2", est=0.01)
            self.assertEqual(prov.submits, 0)
            (out / "media.log").write_text("FAILED t still gpt-image-2 task=t_dead\n")
            (out / "BUDGET").write_text("dollars=5 calls=1")
            g2 = gen.Gen(provider=prov, out=out)
            with self.assertRaises(gen.CapRefused): g2.image("k", "p", model="gpt-image-2", est=0.01)
            self.assertEqual(prov.submits, 0)


class MediaConcurrency(unittest.TestCase):
    def test_parallel_calls_cannot_both_pass_the_call_cap(self):
        import threading, time
        from filmkit.gen import media
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=10 calls=1")
            tids = []; lock = threading.Lock()
            def fake_post(path, body):
                time.sleep(0.1)
                with lock:
                    tids.append(len(tids) + 1); return f"t{len(tids)}"
            def fake_wait(tid, kind): raise RuntimeError("simulated fail")
            errs = []
            def run(name):
                try: media.make("still", "prompt", out, name=name, model="gpt-image-2")
                except Exception as e: errs.append(type(e).__name__)
            with mock.patch.object(media, "load_key", return_value="k"), mock.patch.object(media, "_post", fake_post), mock.patch.object(media, "_wait", fake_wait):
                ts = [threading.Thread(target=run, args=(n,)) for n in ("a", "b")]
                for t in ts: t.start()
                for t in ts: t.join()
            self.assertEqual(len(tids), 1)
            self.assertIn("Refused", errs)



class PollLockOwnerParsing(unittest.TestCase):
    def test_huge_pid_and_undecodable_lock_are_reclaimed(self):
        G = [c for c in vars(gen).values() if isinstance(c, type) and hasattr(c, "_lock_poll")][0]
        for raw in (b"9" * 100, b"\xff\xfe"):
            with self.subTest(raw=raw[:8]), tempfile.TemporaryDirectory() as d:
                mark = pathlib.Path(d) / "x.png.inflight"; pl = mark.with_name(mark.name + ".poll")
                pl.write_bytes(raw)
                self.assertEqual(G._lock_poll(mark), pl)
                pl.unlink()


class GenUnknownCostFailsClosed(unittest.TestCase):
    def test_delivery_without_a_billed_cost_blocks_the_next_capped_call(self):
        import base64
        class P:
            sync = True
            def __init__(self): self.submits = 0
            def submit_image(self, *a): self.submits += 1; return f"t{self.submits}"
            def poll(self, tid): return "done", "data:image/png;base64," + base64.b64encode(b"png").decode(), None
        with tempfile.TemporaryDirectory() as d:
            prov = P(); g = gen.Gen(provider=prov, out=d, cap=0.02)
            g.image("a", "prompt", model="gpt-image-2", est=0.005)
            self.assertIn("\t?\t", (pathlib.Path(d) / "cost.log").read_text())
            with self.assertRaises(gen.CapRefused): g.image("b", "prompt", model="gpt-image-2", est=0.005)
            self.assertEqual(prov.submits, 1)

    def test_failed_task_records_zero_not_none_so_capped_calls_continue(self):
        import base64
        class P:
            sync = True
            def __init__(self): self.submits = 0
            def submit_image(self, *a): self.submits += 1; return f"t{self.submits}"
            def poll(self, tid):
                if tid == "t1": return "failed", None, None
                return "done", "data:image/png;base64," + base64.b64encode(b"png").decode(), 0.005
        with tempfile.TemporaryDirectory() as d:
            prov = P(); g = gen.Gen(provider=prov, out=d, cap=0.02)
            with self.assertRaises(RuntimeError): g.image("a", "prompt", model="gpt-image-2", est=0.01)
            self.assertIn("\t0.0\t", (pathlib.Path(d) / "cost.log").read_text())
            self.assertTrue(g.image("b", "prompt", model="gpt-image-2", est=0.01).exists())
            self.assertEqual(prov.submits, 2)

    def test_nan_negative_or_malformed_cost_rows_block_the_next_capped_call(self):
        for raw in ("nan", "-1", "junk"):
            with self.subTest(raw=raw), tempfile.TemporaryDirectory() as d:
                out = pathlib.Path(d); (out / "cost.log").write_text(f"a\tgpt-image-2\t{raw}\tdone t0\n")
                with self.assertRaises(gen.CapRefused):
                    gen.Gen(provider=object(), out=out, cap=5).image("b", "prompt", model="gpt-image-2", est=0.01)


class GenUnreadableCostLog(unittest.TestCase):
    def test_non_utf8_cost_log_is_refused_not_crashed(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d); (out / "cost.log").write_bytes(b"\xff\xfe")
            with self.assertRaises(gen.CapRefused):
                gen.Gen(provider=object(), out=out, cap=5).image("b", "prompt", model="gpt-image-2", est=0.01)


class MediaPendingEstimateEdges(unittest.TestCase):
    def test_zero_or_empty_pending_estimates_are_refused(self):
        for est in ("0", ""):
            with self.subTest(est=est), tempfile.TemporaryDirectory() as d:
                out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=5 calls=9")
                (out / "media.log").write_text(f"SUBMITTED t still gpt-image-2 key=k task=t0 est={est} f.png\n")
                with self.assertRaises(M.Refused): M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))


if __name__ == "__main__":
    unittest.main()


class GenMarkerAndCostLogEdges(unittest.TestCase):
    def test_undecodable_marker_is_live_while_fresh_and_reclaimed_when_stale(self):
        import os, time
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            mark = root / "k.png.inflight"; mark.write_bytes(b"\xff\xfe")
            with self.assertRaises(RuntimeError): gen.Gen(provider=object(), out=root)._claim(root / "k.png", 900)
            old = time.time() - 1000; os.utime(mark, (old, old))
            self.assertEqual(gen.Gen(provider=object(), out=root)._claim(root / "k.png", 900)[1], None)

    def test_malformed_or_negative_cost_row_blocks_capped_call(self):
        class P:
            sync = True
            def submit_image(self, *a): raise AssertionError("must not submit")
        for raw in ("none", "nan", "-1", "junk"):
            with self.subTest(raw=raw), tempfile.TemporaryDirectory() as d:
                out = pathlib.Path(d); (out / "cost.log").write_text(f"a\tgpt-image-2\t{raw}\tdone t0\n")
                with self.assertRaises(gen.CapRefused):
                    gen.Gen(provider=P(), out=out, cap=5).image("b", "p", model="gpt-image-2", est=0.01)


class UnreadablePathEdges(unittest.TestCase):
    def test_timeline_and_import_report_overlong_paths_without_crashing(self):
        from filmkit import importart
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir()
            long = "a" * 300 + ".png"
            t = {"fps": 1, "w": 8, "h": 8, "duration": 1,
                 "shots": [{"id": "a", "start": 0, "end": 1, "src": long, "in": {"type": "cut"}}]}
            errs = timeline.validate(t, film)
            self.assertTrue(any("file not found" in e for e in errs), errs)
            (base / "src.json").write_text(json.dumps({"images": {"x": {"file": long}}}))
            r = importart.import_art(base / "src.json", film, ["x"])
            self.assertEqual(r, 1)
