"""filmkit clean: dry run lists regenerable junk with sizes, --apply deletes only those paths."""
import pathlib, shutil, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import clean


def junk(film):
    (film / "timeline.json").write_text('{"fps": 30, "w": 160, "h": 90, "duration": 1, "shots": []}')
    (film / ".fk_cache" / "clip_a").mkdir(parents=True)
    (film / ".fk_cache" / "clip_a" / "f.jpg").write_bytes(b"x" * 1000)
    (film / "art" / "rejected").mkdir(parents=True)
    (film / "art" / "rejected" / "old.png").write_bytes(b"x" * 500)
    (film / "art" / "good.png").write_bytes(b"x" * 900)
    (film / "out" / "draft").mkdir(parents=True)
    (film / "out" / "draft" / "draft.mp4").write_bytes(b"x" * 800)
    (film / "out" / "film.mp4").write_bytes(b"x" * 7000)
    (film / "out" / "track.wav").write_bytes(b"x" * 390)
    (film / "out" / "final.mp4").write_bytes(b"x" * 4800)
    (film / "out" / "final_720p.mp4").write_bytes(b"x" * 1200)
    (film / "out" / "poster.jpg").write_bytes(b"x" * 50)
    (film / "review" / "gate" / "j1").mkdir(parents=True)
    (film / "review" / "gate" / "ref_twin.mp4").write_bytes(b"x" * 5700)
    (film / "review" / "reader").mkdir(parents=True)
    (film / "review" / "reader" / "x.png").write_bytes(b"x" * 300)
    (film / "review" / "strip.jpg").write_bytes(b"x" * 520)
    now = film / "out" / "final.mp4"
    import os, time
    time.sleep(0.01)
    os.utime(now)          # final newer than the raw outputs: they are regenerable


class Clean(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.film = pathlib.Path(self.tmp.name) / "film"
        self.film.mkdir()
        junk(self.film)

    def test_dry_run_lists_and_deletes_nothing(self):
        rc = clean.main([str(self.film)])
        self.assertEqual(rc, 0)
        self.assertTrue((self.film / ".fk_cache" / "clip_a" / "f.jpg").is_file())
        self.assertTrue((self.film / "out" / "film.mp4").is_file())

    def test_apply_deletes_only_regenerable_paths(self):
        rc = clean.main([str(self.film), "--apply"])
        self.assertEqual(rc, 0)
        for rel in (".fk_cache", "art/rejected", "out/draft", "out/film.mp4", "out/track.wav",
                    "review/gate", "review/reader"):
            self.assertFalse((self.film / rel).exists(), rel)
        for rel in ("art/good.png", "out/final.mp4", "out/final_720p.mp4", "out/poster.jpg",
                    "review/strip.jpg"):
            self.assertTrue((self.film / rel).is_file(), rel)

    def test_stale_final_keeps_raw_outputs(self):
        import os, time
        time.sleep(0.01)
        os.utime(self.film / "out" / "film.mp4")       # raw newer than final: keep it
        rc = clean.main([str(self.film), "--apply"])
        self.assertEqual(rc, 0)
        self.assertTrue((self.film / "out" / "film.mp4").is_file())
        self.assertFalse((self.film / "out" / "track.wav").exists())
        self.assertFalse((self.film / "review" / "gate").exists())

    def test_apply_cleans_draft_output_without_a_final(self):
        (self.film / "out" / "final.mp4").unlink()
        rc = clean.main([str(self.film), "--apply"])
        self.assertEqual(rc, 0)
        self.assertFalse((self.film / "out" / "draft").exists())
        self.assertTrue((self.film / "out" / "film.mp4").is_file())

    def test_refuses_symlinked_paths_and_deletes_nothing(self):
        shutil.rmtree(self.film / "review" / "gate")
        (self.film / "review" / "gate").symlink_to("/tmp")
        rc = clean.main([str(self.film), "--apply"])
        self.assertEqual(rc, 2)
        self.assertTrue((self.film / ".fk_cache").exists())
        self.assertTrue((self.film / "review" / "reader").exists())

    def test_apply_refuses_a_directory_that_is_not_a_film(self):
        other = pathlib.Path(self.tmp.name) / "art-project"
        (other / "art" / "rejected").mkdir(parents=True)
        (other / "art" / "rejected" / "keep.png").write_bytes(b"x" * 10)
        (other / "out" / "draft").mkdir(parents=True)
        (other / "out" / "draft" / "d.mp4").write_bytes(b"x" * 10)
        self.assertEqual(clean.main([str(other)]), 0)          # dry run still shows what it would delete
        self.assertEqual(clean.main([str(other), "--apply"]), 2)
        self.assertTrue((other / "art" / "rejected" / "keep.png").is_file())
        self.assertTrue((other / "out" / "draft" / "d.mp4").is_file())

    def test_dir_bytes_counts_file_contents_only(self):
        cache = pathlib.Path(self.tmp.name) / "empty"
        (cache / "nested").mkdir(parents=True)
        self.assertEqual(clean._entry_bytes(cache), 0)
        (cache / "nested" / "f").write_bytes(b"x" * 10)
        self.assertEqual(clean._entry_bytes(cache), 10)

    def test_missing_film_is_an_error(self):
        rc = clean.main([str(self.tmp.name) + "/nope"])
        self.assertNotEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
