"""File-handling security: importart must not read or write outside its art dirs through symlinks."""
import json, pathlib, tempfile, unittest
from filmkit import importart

class SymlinkEscapes(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.d = pathlib.Path(self.t.name); self.src = self.d / "src"; self.src.mkdir()
        (self.src / "img").mkdir()
        (self.d / "secret.txt").write_text("SECRET")
        (self.src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png", "w": 1, "h": 1, "ax": 0, "ay": 0}}}))

    def test_source_symlink_outside_refused(self):
        (self.src / "img/a.png").symlink_to(self.d / "secret.txt")
        film = self.d / "film"
        rc = importart.import_art(self.src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 1)
        self.assertFalse((film / "art/img/a.png").exists())
        self.assertFalse((film / "manifest.json").exists() and "a" in json.loads((film / "manifest.json").read_text()).get("images", {}))

    def test_destination_symlink_outside_refused(self):
        (self.src / "img/a.png").write_bytes(b"PNG")
        film = self.d / "film"; (film / "art").mkdir(parents=True)
        outside = self.d / "outside"; outside.mkdir()
        (film / "art/img").symlink_to(outside)
        rc = importart.import_art(self.src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 1)
        self.assertFalse((outside / "a.png").exists())

    def test_art_root_symlink_outside_refused(self):
        (self.src / "img/a.png").write_bytes(b"PNG")
        film = self.d / "film"; film.mkdir()
        outside = self.d / "outside"; outside.mkdir()
        (film / "art").symlink_to(outside)
        rc = importart.import_art(self.src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 1)
        self.assertFalse((outside / "img/a.png").exists())

import os
from unittest import mock
from filmkit import env, make, timeline
from filmkit.gen import collect, gen as genmod, media


class OutputNames(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.d = pathlib.Path(self.t.name)

    def test_collect_refuses_path_traversal_name(self):
        from PIL import Image
        src = self.d / "in.png"; Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(src)
        out = self.d / "out"; out.mkdir()
        with self.assertRaises(SystemExit):
            collect.main(["--src", str(src), "--name", "../escaped.png", "--out", str(out)])
        self.assertFalse((self.d / "escaped.png").exists())

    def test_collect_replaces_destination_symlink_not_target(self):
        from PIL import Image
        src = self.d / "in.png"; Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(src)
        out = self.d / "out"; out.mkdir()
        target = self.d / "target.png"; target.write_bytes(b"KEEP")
        (out / "x.png").symlink_to(target)
        collect.main(["--src", str(src), "--name", "x.png", "--out", str(out)])
        self.assertEqual(target.read_bytes(), b"KEEP")
        self.assertTrue((out / "x.png").is_file() and not (out / "x.png").is_symlink())

    def test_media_make_refuses_path_traversal_name(self):
        out = self.d / "out"; out.mkdir(); (out / "BUDGET").write_text("dollars=1 calls=9")
        with mock.patch.object(media, "_post", side_effect=AssertionError("must not call")):
            with self.assertRaises(media.Refused):
                media.make("still", "x", out, name="../escaped")
        self.assertFalse((self.d / "escaped.png").exists())

    def test_media_make_still_accepts_plain_name(self):
        out = self.d / "out"; out.mkdir(); (out / "BUDGET").write_text("dollars=1 calls=9")
        get = mock.MagicMock(); resp = get.return_value.__enter__.return_value
        resp.iter_content = lambda n: iter([b"png"]); resp.raise_for_status = lambda: None
        with mock.patch.object(media, "_post", return_value="t1"), \
             mock.patch.object(media, "_wait", return_value=("http://x", 0.01)), \
             mock.patch.object(media.requests, "get", get):
            line = media.make("still", "x", out, name="ok")
        self.assertTrue(line.startswith("DELIVERED")); self.assertTrue((out / "ok.png").is_file())


class KeyPermissions(unittest.TestCase):
    def test_world_readable_key_refused_and_mode_600_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            h = pathlib.Path(d); (h / "secrets").mkdir()
            f = h / "secrets/apimart_api_key"; f.write_text("SECRET")
            os.chmod(f, 0o644)
            with mock.patch.dict(os.environ, {"HOME": str(h)}):
                os.environ.pop("GEN_API_KEY", None)
                with self.assertRaises(RuntimeError):
                    genmod.load_key("apimart")
                os.chmod(f, 0o600)
                self.assertEqual(genmod.load_key("apimart"), "SECRET")


class HardLinkEscapes(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.d = pathlib.Path(self.t.name); self.src = self.d / "src"; (self.src / "img").mkdir(parents=True)
        (self.d / "secret.txt").write_text("SECRET")
        (self.src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png", "w": 1, "h": 1, "ax": 0, "ay": 0}}}))

    def test_hardlinked_source_imports_like_a_copy(self):
        os.link(self.d / "secret.txt", self.src / "img/a.png")
        rc = importart.import_art(self.src / "manifest.json", self.d / "film", ["a"])
        self.assertEqual(rc, 0)
        self.assertEqual((self.d / "film/art/img/a.png").read_text(), "SECRET")
        self.assertEqual((self.d / "secret.txt").read_text(), "SECRET")

    def test_destination_hardlink_not_modified(self):
        (self.src / "img/a.png").write_bytes(b"NEWDATA")
        film = self.d / "film"; (film / "art/img").mkdir(parents=True)
        os.link(self.d / "secret.txt", film / "art/img/a.png")
        rc = importart.import_art(self.src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 0)
        self.assertEqual((self.d / "secret.txt").read_text(), "SECRET")
        self.assertEqual((film / "art/img/a.png").read_bytes(), b"NEWDATA")

    def test_import_ignores_predictable_temp_symlink(self):
        (self.src / "img/a.png").write_bytes(b"NEW")
        victim = self.d / "victim.txt"; victim.write_text("KEEP")
        film = self.d / "film"; (film / "art/img").mkdir(parents=True)
        os.symlink(victim, film / "art/img" / f".a.png.tmp.{os.getpid()}")
        rc = importart.import_art(self.src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 0)
        self.assertEqual(victim.read_text(), "KEEP")
        self.assertEqual((film / "art/img/a.png").read_bytes(), b"NEW")

    def test_destination_hardlink_with_same_content_is_broken(self):
        (self.src / "img/a.png").write_bytes(b"SECRET")
        film = self.d / "film"; (film / "art/img").mkdir(parents=True)
        os.link(self.d / "secret.txt", film / "art/img/a.png")
        rc = importart.import_art(self.src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 0)
        self.assertEqual((film / "art/img/a.png").stat().st_nlink, 1)
        self.assertEqual((self.d / "secret.txt").read_text(), "SECRET")


class PlanAndTimelinePaths(unittest.TestCase):
    def test_plan_refuses_traversing_ids(self):
        p = make.parse_brief("seconds: 2\ncharacter: a girl\n- a hill\n")
        p["shots"][0]["id"] = "../../escaped"
        self.assertTrue(any("shot id" in e for e in make.check_plan(p)))
        p["shots"][0]["id"] = "s1"; p["characters"] = {"../escaped": "a girl"}
        self.assertTrue(any("character id" in e for e in make.check_plan(p)))

    def test_timeline_refuses_paths_outside_film(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d) / "film"; base.mkdir()
            (pathlib.Path(d) / "secret.png").write_bytes(b"x")
            (base / "a.png").write_bytes(b"x")
            for bad in ("../secret.png", "/etc/passwd"):
                t = {"fps": 30, "w": 8, "h": 8, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "src": bad}]}
                self.assertTrue(any("inside the film" in e for e in timeline.validate(t, base)), bad)
            (base / "link.png").symlink_to(pathlib.Path(d) / "secret.png")
            t = {"fps": 30, "w": 8, "h": 8, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "draw": "link.png"}]}
            self.assertTrue(any("inside the film" in e for e in timeline.validate(t, base)))
            t["shots"][0]["draw"] = "."                    # the film root itself is a legal draw path
            self.assertEqual(timeline.validate(t, base), [])
            t = {"fps": 30, "w": 8, "h": 8, "duration": 1, "shots": [{"id": "a", "start": 0, "end": 1, "src": "a.png"}]}
            self.assertEqual(timeline.validate(t, base), [])


class FfmpegRenderPaths(unittest.TestCase):
    def test_shot_id_cannot_name_a_part_file_outside_the_workdir(self):
        from PIL import Image
        from filmkit.cut import render
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir()
            (base / "work").mkdir(); (base / "escape").mkdir()
            Image.new("RGB", (16, 16), (200, 30, 30)).save(film / "a.png")
            (film / "timeline.json").write_text(json.dumps({"fps": 1, "w": 16, "h": 16, "duration": 1,
                "shots": [{"id": "../escape/pwned", "start": 0, "end": 1, "src": "a.png",
                           "move": [1, 1, .5, .5, .5, .5], "in": {"type": "cut"}}]}))
            render.render(film / "timeline.json", base / "final.mp4", workdir=base / "work")
            self.assertTrue((base / "final.mp4").is_file())
            self.assertFalse((base / "escape/pwned.mp4").exists())
            self.assertTrue((base / "work/part_000000.mp4").is_file())


class SubprocessEnv(unittest.TestCase):
    def test_api_key_not_passed_to_child_processes(self):
        with mock.patch.dict(os.environ, {"GEN_API_KEY": "sk-secret-123"}):
            e = env.env()
            self.assertNotIn("GEN_API_KEY", e)
            self.assertIn("FILMKIT_HOME", e)


class MediaWriteSafety(unittest.TestCase):
    def test_media_save_ignores_predictable_temp_symlink(self):
        from filmkit.gen import media as M
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"; out.mkdir()
            victim = d / "victim.txt"; victim.write_text("KEEP")
            dest = out / "x.png"
            (out / f".{dest.name}.tmp.{os.getpid()}").symlink_to(victim)
            n, _ = M._save(iter([b"PNG"]), dest)
            self.assertEqual(n, 3)
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertEqual(dest.read_bytes(), b"PNG")

    def test_media_cache_copy_replaces_broken_symlink_not_its_target(self):
        import hashlib
        from filmkit.gen import media as M
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"; out.mkdir()
            (out / "src.png").write_bytes(b"PNG")
            sha = hashlib.sha256(b"PNG").hexdigest()
            (out / "media.cache").write_text(f"k\tsrc.png\t{sha}\n")
            outside = d / "outside.png"
            dest = out / "dst.png"; dest.symlink_to(outside)
            self.assertTrue(M._cached(out, "k", dest, "still", "x").startswith("CACHED"))
            self.assertFalse(outside.exists())
            self.assertFalse(dest.is_symlink())
            self.assertEqual(dest.read_bytes(), b"PNG")

    def test_output_name_rejects_control_characters(self):
        from filmkit.gen.collect import out_name
        for bad in ("a\nb.png", "a\tb.png", "a\x00b.png"):
            with self.assertRaises(ValueError): out_name(bad)
