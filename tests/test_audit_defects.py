"""Audit reproductions: money caps, stale locks, budget log reconciliation, brief/plan parsing."""
import pathlib, tempfile, unittest
from filmkit import make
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

    def test_empty_or_nonpositive_poll_lock_is_stale(self):
        for lock in (b"", b"0", b"-1", b"   ", b"\xff"):
            with self.subTest(lock=lock), tempfile.TemporaryDirectory() as d:
                root = pathlib.Path(d); src = root / "src.png"; src.write_bytes(b"png")
                (root / "k.png.inflight").write_text("task1")
                (root / "k.png.inflight.poll").write_bytes(lock)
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

    def test_cost_row_matches_task_id_only_in_note_column(self):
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
            (out / "media.log").write_text("SUBMITTED t still gpt-image-2 key=k f.png\n")
            with self.assertRaises(M.Refused):
                M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))
            (out / "media.log").write_text("FAILED t still gpt-image-2 f.png\n")
            M._budget(out, "still", "gpt-image-2", M._norm("still", "x", {}))


class MakeParsing(unittest.TestCase):
    def test_negative_or_invalid_seconds_rejected(self):
        for bad in ("seconds: -5\n- a hill\n", "seconds: 0\n- a hill\n", "seconds: abc\n- a hill\n"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                make.parse_brief(bad)
        self.assertEqual(make.parse_brief("seconds: 22 s\n- a hill\n")["seconds"], 22.0)

    def test_unsafe_shot_id_rejected(self):
        for sid in ("*", "../escape", "a/b", "s 1"):
            p = make.parse_brief("seconds: 4\n- a hill\n")
            p["shots"][0]["id"] = sid
            with self.subTest(sid=sid):
                self.assertTrue(any("shot id" in e for e in make.check_plan(p)), make.check_plan(p))


if __name__ == "__main__":
    unittest.main()
