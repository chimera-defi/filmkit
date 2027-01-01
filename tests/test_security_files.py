import sys
"""File-handling security: importart must not read or write outside its art dirs through symlinks."""
import json, pathlib, shutil, subprocess, tempfile, types, unittest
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

    def test_film_dir_symlink_refused_without_writing(self):
        (self.src / "img/a.png").write_bytes(b"PNG")
        real = self.d / "real"; real.mkdir()
        link = self.d / "film"; link.symlink_to(real, target_is_directory=True)
        rc = importart.import_art(self.src / "manifest.json", link, ["a"])
        self.assertEqual(rc, 1)
        self.assertEqual(list(real.iterdir()), [])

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

    def test_collect_refuses_symlinked_out_dir_with_trailing_slash(self):
        from PIL import Image
        src = self.d / "in.png"; Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(src)
        real = self.d / "real"; real.mkdir(); link = self.d / "link"; link.symlink_to(real)
        with self.assertRaises(SystemExit):
            collect.main(["--src", str(src), "--name", "x.png", "--out", str(link) + "/"])
        self.assertFalse((real / "x.png").exists())

    def test_media_make_refuses_path_traversal_name(self):
        out = self.d / "out"; out.mkdir(); (out / "BUDGET").write_text("dollars=1 calls=9")
        with mock.patch.object(media, "_post", side_effect=AssertionError("must not call")):
            with self.assertRaises(media.Refused):
                media.make("still", "x", out, name="../escaped")
        self.assertFalse((self.d / "escaped.png").exists())

    def test_gen_tag_refuses_path_traversal_before_submitting(self):
        class P:
            def submit_image(self, *args): raise AssertionError("must not submit")
        out = self.d / "out"
        for bad in ("../escaped", "x/y", "\\x"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    genmod.Gen(provider=P(), out=out).image(bad, "prompt", model="m")
        self.assertFalse((self.d / "escaped.png").exists())
        self.assertFalse((out / "escaped.png.inflight").exists())

    def test_gen_refuses_line_separator_tag_or_model_before_claim_or_log(self):
        class P:
            def submit_image(self, *args): raise AssertionError("must not submit")
        for bad_tag, bad_model in (("a\u2028b", "m"), ("a\x85b", "m"), ("safe", "m\u2028x"), ("safe", "m\tx")):
            with self.subTest(bad_tag=bad_tag, bad_model=bad_model):
                out = self.d / "out"; out.mkdir(exist_ok=True)
                (out / "cost.log").write_text("prev\tm\t0.01\tdone t\n")
                with self.assertRaises(ValueError):
                    genmod.Gen(provider=P(), out=out).image(bad_tag, "prompt", model=bad_model)
                self.assertEqual((out / "cost.log").read_text(), "prev\tm\t0.01\tdone t\n")
                self.assertEqual([p.name for p in out.iterdir()], ["cost.log"])

    def test_media_make_still_accepts_plain_name(self):
        out = self.d / "out"; out.mkdir(); (out / "BUDGET").write_text("dollars=1 calls=9")
        get = mock.MagicMock(); resp = get.return_value.__enter__.return_value
        resp.iter_content = lambda n: iter([b"png"]); resp.raise_for_status = lambda: None
        with mock.patch.object(media, "load_key", return_value="k"), \
             mock.patch.object(media, "_post", return_value="t1"), \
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

    def test_symlinked_or_hardlinked_key_file_refused(self):
        with tempfile.TemporaryDirectory() as d:
            h = pathlib.Path(d); (h / "secrets").mkdir()
            target = h / "private"; target.write_text("SECRET"); os.chmod(target, 0o600)
            f = h / "secrets/apimart_api_key"
            with mock.patch.dict(os.environ, {"HOME": str(h)}):
                os.environ.pop("GEN_API_KEY", None)
                f.symlink_to(target)
                with self.assertRaises(RuntimeError): genmod.load_key("apimart")
                f.unlink(); os.link(target, f)
                with self.assertRaises(RuntimeError): genmod.load_key("apimart")


    def test_doctor_warns_on_symlinked_or_hardlinked_key_file(self):
        from filmkit import env
        with tempfile.TemporaryDirectory() as d:
            h = pathlib.Path(d); (h / "secrets").mkdir()
            target = h / "private"; target.write_text("SECRET"); os.chmod(target, 0o600)
            f = h / "secrets/apimart_api_key"; f.symlink_to(target)
            with mock.patch.dict(os.environ, {"HOME": str(h)}), \
                 mock.patch.object(env, "playwright", return_value=None), \
                 mock.patch.object(env, "inter_font", return_value=(True, "x")):
                os.environ.pop("GEN_API_KEY", None)
                detail = dict((n, det) for n, ok, det in env.doctor())["api key"]
                self.assertIn("not a regular, singly-linked file", detail)
                f.unlink(); os.link(target, f)
                detail = dict((n, det) for n, ok, det in env.doctor())["api key"]
                self.assertIn("not a regular, singly-linked file", detail)


class ManifestSymlinks(unittest.TestCase):
    def test_film_manifest_write_replaces_a_broken_symlink_not_its_target(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src"; (src / "img").mkdir(parents=True)
            (src / "img/a.png").write_bytes(b"PNG")
            (src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png", "w": 1, "h": 1, "ax": 0, "ay": 0}}}))
            film = d / "film"; film.mkdir()
            outside = d / "outside.json"
            (film / "manifest.json").symlink_to(outside)
            rc = importart.import_art(src / "manifest.json", film, ["a"])
            self.assertEqual(rc, 0)
            self.assertFalse(outside.exists())
            self.assertFalse((film / "manifest.json").is_symlink())
            self.assertIn("images", json.loads((film / "manifest.json").read_text()))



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


    def test_shot_input_dir_is_refused_before_ffmpeg(self):
        from filmkit.cut import render
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir(); (film / "shots").mkdir()
            (film / "timeline.json").write_text(json.dumps({"fps": 1, "w": 16, "h": 16, "duration": 1,
                "shots": [{"id": "a", "start": 0, "end": 1, "src": "shots"}]}))
            with self.assertRaises(SystemExit) as cm:
                render.render(film / "timeline.json", base / "final.mp4", workdir=base / "work")
            self.assertIn("not a regular file", str(cm.exception))
            self.assertFalse((base / "final.mp4").exists())

    def test_part_symlink_is_replaced_not_followed(self):
        from PIL import Image
        from filmkit.cut import render
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir()
            (base / "work").mkdir()
            Image.new("RGB", (16, 16), (200, 30, 30)).save(film / "a.png")
            (film / "timeline.json").write_text(json.dumps({"fps": 1, "w": 16, "h": 16, "duration": 1,
                "shots": [{"id": "a", "start": 0, "end": 1, "src": "a.png",
                           "move": [1, 1, .5, .5, .5, .5], "in": {"type": "cut"}}]}))
            victim = base / "victim.bin"; victim.write_bytes(b"KEEP")
            (base / "work/part_000000.mp4").symlink_to(victim)
            render.render(film / "timeline.json", base / "final.mp4", workdir=base / "work")
            self.assertEqual(victim.read_bytes(), b"KEEP")
            self.assertFalse((base / "work/part_000000.mp4").is_symlink())
            self.assertTrue((base / "final.mp4").is_file())



class FinishOutputPermissions(unittest.TestCase):
    def test_finish_keeps_existing_output_mode_and_private_temp(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d)
            src = base / "in.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                            "color=c=gray:s=64x36:d=0.2", "-pix_fmt", "yuv420p", str(src)], check=True)
            out = base / "out.mp4"; out.write_bytes(b"KEEP"); out.chmod(0o600)
            r = subprocess.run(["bash", str(pathlib.Path(__file__).resolve().parents[1] / "filmkit/cut/finish.sh"),
                                str(src), "", str(out)], capture_output=True, text=True,
                               preexec_fn=lambda: os.umask(0o022))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)

    def test_finish_replaces_output_symlink_to_a_directory(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); src, out = base / "in.mp4", base / "out.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                            "color=c=gray:s=64x36:d=0.2", "-pix_fmt", "yuv420p", str(src)], check=True)
            realdir = base / "realdir"; realdir.mkdir(); out.symlink_to(realdir)
            r = subprocess.run(["bash", str(pathlib.Path(__file__).resolve().parents[1] / "filmkit/cut/finish.sh"),
                                str(src), "", str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse(out.is_symlink())
            self.assertTrue(out.is_file())
            self.assertEqual(list(realdir.iterdir()), [])

    def test_finish_does_not_truncate_video_to_a_short_track(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d)
            src, wav, out = base / "in.mp4", base / "track.wav", base / "out.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                            "color=c=gray:s=64x36:d=1", "-pix_fmt", "yuv420p", str(src)], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                            "sine=frequency=440:duration=0.4", str(wav)], check=True)
            r = subprocess.run(["bash", str(pathlib.Path(__file__).resolve().parents[1] / "filmkit/cut/finish.sh"),
                                str(src), str(wav), str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                        "stream=duration", "-of", "csv=p=0", str(out)],
                                       capture_output=True, text=True, check=True).stdout.strip().rstrip(","))
            self.assertAlmostEqual(dur, 1.0, delta=0.05)

    def test_finish_does_not_consume_caller_stdin(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d)
            src = base / "in.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                            "color=c=gray:s=64x36:d=0.2", "-pix_fmt", "yuv420p", str(src)], check=True)
            script = pathlib.Path(__file__).resolve().parents[1] / "filmkit/cut/finish.sh"
            r = subprocess.run(["bash", "-c", 'read -r a; bash "$1" "$2" "" "$3" >/dev/null 2>&1; read -r b; printf "%s/%s" "$a" "$b"',
                                "_", str(script), str(src), str(base / "out.mp4")],
                               input="one\ntwo\n", capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout, "one/two")


class FinishInputValidation(unittest.TestCase):
    def test_finish_rejects_unsafe_grade_and_dash_paths(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); src = base / "in.mp4"; out = base / "out.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                            "color=c=gray:s=64x36:d=0.2", "-pix_fmt", "yuv420p", str(src)], check=True)
            script = pathlib.Path(__file__).resolve().parents[1] / "filmkit/cut/finish.sh"
            r = subprocess.run(["bash", str(script), str(src), "", str(out), "movie=/etc/passwd"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertIn("unsafe grade filter", r.stderr)
            self.assertFalse(out.exists())
            for args in (("in.mp4", "", "-out.mp4"), ("-in.mp4", "", "out.mp4")):
                r = subprocess.run(["bash", str(script), *args], cwd=base, capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0); self.assertIn("invalid path", r.stderr)
            self.assertFalse((base / "-out.mp4").exists())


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


class PredictableTempSafety(unittest.TestCase):
    def test_gen_download_and_marker_ignore_predictable_temp_symlinks(self):
        class P:
            sync = True
            def submit_image(self, *a): return "t"
            def poll(self, t): return "done", "http://x/y", 0.01
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); victim = d / "victim.txt"; victim.write_text("KEEP")
            (d / f"k.png.part.{os.getpid()}").symlink_to(victim)
            with mock.patch.object(genmod.requests, "get") as g:
                g.return_value.content = b"PNG"
                genmod.Gen(provider=P(), out=d).image("k", "p")
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertEqual((d / "k.png").read_bytes(), b"PNG")
            m = d / "z.inflight"; (d / f"z.inflight.tmp.{os.getpid()}").symlink_to(victim)
            genmod.Gen._mark(m, "t")
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertEqual(m.read_text(), "t")

    def test_flow_collect_ignores_predictable_temp_symlink(self):
        from filmkit.gen import flow
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src.mp4"; src.write_bytes(b"MP4")
            out = d / "out"; out.mkdir(); victim = d / "victim.txt"; victim.write_text("KEEP")
            (out / f".c.mp4.tmp.{os.getpid()}").symlink_to(victim)
            flow.collect_mp4(src, out, "c")
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertEqual((out / "c.mp4").read_bytes(), b"MP4")

    def test_chatgpt_export_ignores_predictable_temp_symlinks(self):
        from PIL import Image
        from filmkit.gen import chatgpt
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "a.png"; Image.new("RGB", (16, 16), (1, 2, 3)).save(src)
            out = d / "out"; out.mkdir(); victim = d / "victim.txt"; victim.write_text("KEEP")
            name, _, _ = chatgpt.export(src, out, "tag", write=False)
            (out / f".{name}.tmp").symlink_to(victim)
            side = out / ".sha-cache"; side.mkdir(); (side / f".{name}.json.tmp").symlink_to(victim)
            chatgpt.export(src, out, "tag", write=True)
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertTrue((out / name).is_file() and not (out / name).is_symlink())
            self.assertTrue((side / (name + ".json")).is_file())

    def test_loud_normalise_ignores_predictable_temp_symlink(self):
        from filmkit.cut import loud
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "in.wav"; src.write_bytes(b"IN")
            dst = d / "out.wav"; victim = d / "victim.txt"; victim.write_text("KEEP")
            (d / "out.wav.tmp.wav").symlink_to(victim)
            def fake_run(cmd, **kw):
                pathlib.Path(cmd[-1]).write_bytes(b"WAV")
                return type("R", (), {"returncode": 0, "stderr": ""})()
            with mock.patch.object(loud, "levels", return_value=(-16.0, -1.5)), \
                 mock.patch.object(loud.subprocess, "run", side_effect=fake_run):
                loud.normalise(src, dst)
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertEqual(dst.read_bytes(), b"WAV")

    def test_cut_render_replaces_symlink_part_and_final_outputs(self):
        from PIL import Image
        from filmkit.cut import render
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir(); work = base / "work"; work.mkdir()
            Image.new("RGB", (16, 16), (200, 30, 30)).save(film / "a.png")
            (film / "timeline.json").write_text(json.dumps({"fps": 1, "w": 16, "h": 16, "duration": 1,
                "shots": [{"id": "a", "start": 0, "end": 1, "src": "a.png",
                           "move": [1, 1, .5, .5, .5, .5], "in": {"type": "cut"}}]}))
            v1 = base / "victim1"; v1.write_bytes(b"KEEP1"); v2 = base / "victim2"; v2.write_bytes(b"KEEP2")
            (work / "part_000000.mp4").symlink_to(v1)
            final = base / "final.mp4"; final.symlink_to(v2)
            render.render(film / "timeline.json", final, workdir=work)
            self.assertEqual(v1.read_bytes(), b"KEEP1")
            self.assertEqual(v2.read_bytes(), b"KEEP2")
            self.assertFalse((work / "part_000000.mp4").is_symlink())
            self.assertFalse(final.is_symlink())
            self.assertTrue(final.is_file())

    def test_render_audio_temps_ignore_predictable_symlinks(self):
        from filmkit import render
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "in.wav"; src.write_bytes(b"IN")
            dst = d / "out.wav"; victim = d / "victim.txt"; victim.write_text("KEEP")
            def fake_run(cmd, **kw):
                if "print_format=json" in " ".join(cmd):
                    return type("R", (), {"returncode": 0, "stdout": "", "stderr":
                        '{"input_i":"-16","input_tp":"-1.5","input_lra":"7","input_thresh":"-26","target_offset":"0"}'})()
                pathlib.Path(cmd[-1]).write_bytes(b"WAV")
                return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()
            (d / "out.wav.tmp.wav").symlink_to(victim)
            with mock.patch.object(render.loud, "measure", return_value=(-16.0, -1.5)), \
                 mock.patch.object(render.subprocess, "run", side_effect=fake_run):
                render._normalise_two_pass(src, dst)
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertEqual(dst.read_bytes(), b"WAV")
            (d / "out.wav.pad.wav").symlink_to(victim)
            with mock.patch.object(render.subprocess, "run", side_effect=fake_run):
                render._pad_track(dst, 2.0)
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertEqual(dst.read_bytes(), b"WAV")


class PathAndNameValidation(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.d = pathlib.Path(self.t.name)

    def test_gen_tag_refuses_path_traversal_before_submitting(self):
        class P:
            def submit_image(self, *args): raise AssertionError("must not submit")
        out = self.d / "out"
        for bad in ("../escaped", "x/y", "\\x", "a\nb"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    genmod.Gen(provider=P(), out=out).image(bad, "prompt", model="m")
        self.assertFalse((self.d / "escaped.png").exists())
        self.assertFalse((out / "escaped.png.inflight").exists())

    def test_cells_build_rejects_traversing_name_and_replaces_output_symlink(self):
        from PIL import Image, ImageDraw
        from filmkit.cut import cells
        sheet = self.d / "sheet.png"; im = Image.new("RGB", (800, 400), (255, 0, 255)); g = ImageDraw.Draw(im)
        for r in range(2):
            for c in range(4):
                x, y = c * 200, r * 200; g.ellipse((x + 60, y + 30, x + 140, y + 170), fill=(40, 40, 90))
        im.save(sheet)
        out = self.d / "out"; out.mkdir()
        with self.assertRaises(ValueError): cells.build(sheet, out, "../escaped", 4, 2)
        self.assertFalse((self.d / "escaped_0.png").exists())
        victim = self.d / "victim.txt"; victim.write_text("KEEP")
        (out / "w_0.png").symlink_to(victim)
        cells.build(sheet, out, "w", 4, 2)
        self.assertEqual(victim.read_text(), "KEEP")
        self.assertTrue((out / "w_0.png").is_file() and not (out / "w_0.png").is_symlink())

    def test_import_manifest_symlink_outside_is_refused_without_writing(self):
        from filmkit import importart
        src = self.d / "src"; (src / "img").mkdir(parents=True)
        (src / "img/a.png").write_bytes(b"PNG")
        (src / "manifest.json").write_text(json.dumps({"images": {"a": {"file": "img/a.png", "w": 1, "h": 1, "ax": 0, "ay": 0}}}))
        outside = self.d / "outside.json"; outside.write_text('{"keep": true}')
        film = self.d / "film"; film.mkdir(); (film / "manifest.json").symlink_to(outside)
        rc = importart.import_art(src / "manifest.json", film, ["a"])
        self.assertEqual(rc, 1)
        self.assertEqual(outside.read_text(), '{"keep": true}')
        self.assertFalse((film / "art/a.png").exists())

    def test_media_collect_skips_names_that_would_inject_log_rows_and_symlinks(self):
        from filmkit.gen import media as M
        inbox = self.d / "in"; inbox.mkdir(); out = self.d / "out"
        bad = inbox / "evil\nFAKE DELIVERED.mp4"; bad.write_bytes(b"x")
        good = inbox / "ok.mp4"; good.write_bytes(b"ok")
        secret = self.d / "secret.mp4"; secret.write_bytes(b"secret")
        (inbox / "link.mp4").symlink_to(secret)
        lines = M.collect(out, inbox, since=0, n=5)
        self.assertEqual([p.name for p in out.iterdir() if p.name != "media.log"], ["ok.mp4"])
        self.assertEqual(len(lines), 1)
        log = (out / "media.log").read_text(); self.assertEqual(log.count("\n"), 1)
        self.assertNotIn("FAKE", log)
        self.assertNotIn("secret", log)


class ChildEnvSecrets(unittest.TestCase):
    def test_clean_env_and_children_do_not_receive_api_key(self):
        from filmkit import env
        from filmkit.gen import pick
        with mock.patch.dict(os.environ, {"GEN_API_KEY": "sk-secret-123"}):
            self.assertNotIn("GEN_API_KEY", env.clean_env())
            with tempfile.TemporaryDirectory() as d:
                d = pathlib.Path(d); seen = d / "seen.txt"
                script = d / "probe.py"
                script.write_text("import json, os, sys\nopen(sys.argv[1], 'w').write(repr(os.environ.get('GEN_API_KEY')))\n"
                                  "print(json.dumps({'answers': [True]}))\n")
                with mock.patch.dict(os.environ, {"FILMKIT_JUDGE": f"{__import__('sys').executable} {script} {seen}"}):
                    self.assertEqual(pick.command_judge()("x.png", ["q"]), [True])
                self.assertEqual(seen.read_text(), "None")
                seen2 = d / "seen2.txt"; script2 = d / "reader.py"
                script2.write_text("import os, sys\nopen(sys.argv[1], 'w').write(repr(os.environ.get('GEN_API_KEY')))\n"
                                   "print('{\"findings\": {}}')\n")
                from filmkit import loop
                with mock.patch.dict(os.environ, {"FILMKIT_READER": f"{__import__('sys').executable} {script2} {seen2}"}):
                    loop.command_reader()("keys", [str(d / "x.png")], {"s1": []}, "p")
                self.assertEqual(seen2.read_text(), "None")


class FilmDataPaths(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.d = pathlib.Path(self.t.name); self.film = self.d / "film"; self.film.mkdir()

    def test_timeline_audio_path_outside_film_or_symlink_is_refused(self):
        (self.d / "secret.wav").write_bytes(b"WAV"); (self.film / "ok.png").write_bytes(b"x"); (self.film / "ok.wav").write_bytes(b"x")
        (self.film / "link.wav").symlink_to(self.d / "secret.wav")
        def tl(audio): return {"fps": 30, "w": 8, "h": 8, "duration": 1, "audio": audio,
                               "shots": [{"id": "a", "start": 0, "end": 1, "src": "ok.png"}]}
        for bad in ("../secret.wav", "/etc/passwd", "link.wav"):
            self.assertTrue(any("inside the film" in e for e in timeline.validate(tl(bad), self.film)), bad)
        self.assertEqual(timeline.validate(tl("ok.wav"), self.film), [])

    def test_audio_mix_refuses_wav_events_outside_base(self):
        from filmkit.cut import audio
        (self.d / "secret.wav").write_bytes(b"WAV"); (self.film / "link.wav").symlink_to(self.d / "secret.wav")
        tl = {"duration": 0.1, "cues": {"a": 0.0}}
        for bad in ("../secret.wav", "/etc/passwd", "link.wav"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                audio.mix(tl, [{"cue": "a", "kind": "wav", "file": bad}], str(self.film))

    def test_vox_match_path_outside_film_is_refused(self):
        from filmkit.styles.vox_map import build as B
        outside = self.d / "timing.json"
        outside.write_text(json.dumps({"words": [{"w": "Hi.", "beat": 0, "i": 0, "t0": 0.0, "t1": 0.2}]}))
        (self.film / "story.json").write_text(json.dumps({
            "script": ["Hi."], "fps": 30, "size": "64x36", "match": "../timing.json",
            "map": {"bounds": [-180, -90, 180, 90], "land": [], "labels": []}, "camera": [], "elements": []}))
        with mock.patch.object(B, "sheet", return_value="skipped"):
            with self.assertRaises(SystemExit) as cm: B.main([str(self.film)])
        self.assertIn("inside the film", str(cm.exception))

    def test_blind_refuses_traversing_reviewer_and_beat_names(self):
        from filmkit.review import blind
        out = self.d / "out"; spec = self.d / "spec.json"
        spec.write_text(json.dumps({"cuts": {"a": {"video": "x.mp4", "beats": {"../owned": [0, 1]}}}}))
        with self.assertRaises(SystemExit): blind.main([str(spec), "--out", str(out), "--reviewers", "rev"])
        self.assertFalse((self.d / "owned.jpg").exists())
        spec.write_text(json.dumps({"cuts": {}}))
        with self.assertRaises(SystemExit): blind.main([str(spec), "--out", str(out), "--reviewers", "../escaped"])
        self.assertFalse((self.d / "escaped").exists())

    def test_canvas_prep_refuses_manifest_clip_outside_film(self):
        import subprocess
        (self.film / "timeline.json").write_text(json.dumps({"fps": 24, "w": 16, "h": 16, "duration": 1, "shots": []}))
        (self.film / "manifest.json").write_text(json.dumps({"clips": {"c": {"file": "../outside.mp4", "fps": 24}}}))
        (self.d / "outside.mp4").write_bytes(b"not a video")
        root = pathlib.Path(__file__).resolve().parents[1]
        r = subprocess.run(["node", str(root / "filmkit/canvas/render.js"), "--project", str(self.film), "--prep"],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("escapes the film", r.stderr)
        self.assertFalse((self.film / ".fk_cache/clip_c").exists())


class CanvasPrepWriteSafety(unittest.TestCase):
    def test_prep_ignores_predictable_temp_and_cache_symlinks(self):
        import subprocess
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; (film / "art").mkdir(parents=True)
            Image.new("RGB", (16, 16), (90, 120, 150)).save(film / "art/p.png")
            (film / "timeline.json").write_text(json.dumps({"fps": 24, "w": 16, "h": 16, "duration": 1, "shots": []}))
            (film / "manifest.json").write_text(json.dumps({"images": {"p": {"file": "art/p.png", "blur": [8]}}}))
            blur = film / ".fk_cache/blur"; blur.mkdir(parents=True)
            victim = d / "victim.txt"; victim.write_text("KEEP")
            (blur / "p_b8.jpg.tmp.jpg").symlink_to(victim)
            (film / ".fk_cache/clips.tmp").symlink_to(victim)
            root = pathlib.Path(__file__).resolve().parents[1]
            r = subprocess.run(["node", str(root / "filmkit/canvas/render.js"), "--project", str(film), "--prep"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertTrue((blur / "p_b8.jpg").is_file() and not (blur / "p_b8.jpg").is_symlink())
            self.assertTrue((film / ".fk_cache/clips.json").is_file())

    def test_prep_preserves_existing_output_mode(self):
        import subprocess
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; (film / "art").mkdir(parents=True)
            Image.new("RGB", (16, 16), (90, 120, 150)).save(film / "art/p.png")
            (film / "timeline.json").write_text(json.dumps({"fps": 24, "w": 16, "h": 16, "duration": 1, "shots": []}))
            (film / "manifest.json").write_text(json.dumps({"images": {"p": {"file": "art/p.png", "blur": [8]}}}))
            root = pathlib.Path(__file__).resolve().parents[1]
            cmd = ["node", str(root / "filmkit/canvas/render.js"), "--project", str(film), "--prep"]
            run = lambda: subprocess.run(cmd, capture_output=True, text=True, preexec_fn=lambda: os.umask(0o022))
            self.assertEqual(run().returncode, 0)
            clips, blur = film / ".fk_cache/clips.json", film / ".fk_cache/blur/p_b8.jpg"
            clips.chmod(0o600); blur.chmod(0o600)
            (film / ".fk_cache/blur/p_b8.jpg.stamp").unlink()
            r = run(); self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(clips.stat().st_mode & 0o777, 0o600)
            self.assertEqual(blur.stat().st_mode & 0o777, 0o600)


class CanvasGradeFilter(unittest.TestCase):
    def test_render_refuses_unsafe_grade_filter(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            film = pathlib.Path(d) / "film"; film.mkdir()
            (film / "timeline.json").write_text(json.dumps({"fps": 24, "w": 16, "h": 16, "duration": 1, "shots": []}))
            out = pathlib.Path(d) / "out.mp4"
            root = pathlib.Path(__file__).resolve().parents[1]
            r = subprocess.run(["node", str(root / "filmkit/canvas/render.js"), "--project", str(film),
                                "--out", str(out), "--grade", "movie=/etc/passwd;format=yuv420p"],
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("unsafe grade filter", r.stderr)
            self.assertFalse(out.exists())


class GenTempSymlinks(unittest.TestCase):
    def test_inflight_marker_and_download_temp_do_not_follow_symlinks(self):
        import base64
        from filmkit.gen import gen as G
        class P:
            sync = True
            def submit_image(self, *a): return "t1"
            def poll(self, tid): return "done", "data:image/png;base64," + base64.b64encode(b"NEWPNG").decode(), 0.01
        for target in ("mark", "part"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                d = pathlib.Path(d); out = d / "art"; out.mkdir()
                victim = d / "victim.txt"; victim.write_bytes(b"KEEP")
                name = f"k.png.inflight.tmp.{os.getpid()}" if target == "mark" else f"k.png.part.{os.getpid()}"
                os.symlink(victim, out / name)
                G.Gen(provider=P(), out=out).image("k", "prompt", model="gpt-image-2", est=0)
                self.assertEqual(victim.read_bytes(), b"KEEP")
                self.assertEqual((out / "k.png").read_bytes(), b"NEWPNG")
                self.assertFalse((out / "k.png").is_symlink())

class FlowTempSymlinks(unittest.TestCase):
    def test_collect_mp4_and_worker_log_do_not_follow_symlinks(self):
        from filmkit.gen import flow
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"; out.mkdir(); src = d / "src.mp4"; src.write_bytes(b"MP4")
            victim = d / "victim.txt"; victim.write_bytes(b"KEEP")
            os.symlink(victim, out / f".clip.mp4.tmp.{os.getpid()}")
            dest, size = flow.collect_mp4(src, out, "clip")
            self.assertEqual(victim.read_bytes(), b"KEEP")
            self.assertEqual(pathlib.Path(dest).read_bytes(), b"MP4")
            self.assertFalse(pathlib.Path(dest).is_symlink())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"; out.mkdir(); inbox = d / "inbox"; inbox.mkdir()
            req = d / "req.txt"; req.write_text("header\nclip: a clip\n")
            victim = d / "victim.txt"; victim.write_text("KEEP")
            (out / "flow_worker.log").symlink_to(victim)
            with mock.patch.object(flow, "INBOX", str(inbox)), \
                 mock.patch.object(flow, "FLOW_WAIT", "0", create=True), \
                 mock.patch.object(flow.subprocess, "run", return_value=mock.Mock(stdout="")):
                flow.main([str(req), "--out", str(out)])
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertFalse((out / "flow_worker.log").is_symlink())

class ChatgptTempSymlinks(unittest.TestCase):
    def test_export_and_sidecar_and_worker_log_do_not_follow_symlinks(self):
        from PIL import Image
        from filmkit.gen import chatgpt
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "outbox"; out.mkdir(); src = d / "src.png"
            Image.new("RGB", (32, 32), (200, 30, 30)).save(src)
            name, _, _ = chatgpt.export(src, out, "t", write=False)
            victim = d / "victim.txt"; victim.write_bytes(b"KEEP")
            os.symlink(victim, out / f".{name}.tmp")
            os.makedirs(out / ".sha-cache", exist_ok=True)
            os.symlink(victim, out / ".sha-cache" / f".{name}.json.tmp")
            chatgpt.export(src, out, "t", write=True)
            self.assertEqual(victim.read_bytes(), b"KEEP")
            self.assertFalse((out / name).is_symlink())
            self.assertFalse((out / ".sha-cache" / f"{name}.json").is_symlink())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"; out.mkdir(); inbox = d / "inbox"; inbox.mkdir()
            req = d / "req.txt"; req.write_text("header\nclip: a clip\n")
            victim = d / "victim.txt"; victim.write_text("KEEP")
            (out / "chatgpt_worker.log").symlink_to(victim)
            with mock.patch.object(chatgpt, "INBOX", str(inbox)), \
                 mock.patch.object(chatgpt.subprocess, "run", return_value=mock.Mock(stdout="")):
                chatgpt.main([str(req), "--out", str(out)])
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertFalse((out / "chatgpt_worker.log").is_symlink())

class PickSymlinks(unittest.TestCase):
    def test_pick_json_write_replaces_a_broken_symlink_not_its_target(self):
        from PIL import Image
        from filmkit.gen import pick
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "art"; out.mkdir()
            class G:
                def __init__(self): self.out = out
                def image(self, tag, prompt, refs=(), size="16:9", **kw):
                    p = out / f"{tag}.png"; Image.new("RGB", (8, 8), (100, 0, 0)).save(p); return p
            outside = d / "outside.json"
            (out / "k.pick.json").symlink_to(outside)
            pick.best_of(G(), "k", "prompt", 2, [("is it ok", True, True)], judge=lambda p, q: [True] * len(q), log=lambda *a: None)
            self.assertFalse(outside.exists())
            self.assertFalse((out / "k.pick.json").is_symlink())
            self.assertIn("winner", (out / "k.pick.json").read_text())

class SourceNoticeSymlinks(unittest.TestCase):
    def test_notice_replaces_a_symlink_not_its_target(self):
        from filmkit.image._source import Source
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "src"; src.mkdir(); (src / "LICENSE").write_text("MIT")
            out = d / "out"; out.mkdir(); victim = d / "victim.txt"; victim.write_text("KEEP")
            (out / "NOTICE.md").symlink_to(victim)
            Source("x", "https://github.com/a/b", "a" * 40, "FILMKIT_X").notice(src, out, "used")
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertFalse((out / "NOTICE.md").is_symlink())
            self.assertIn("https://github.com/a/b", (out / "NOTICE.md").read_text())

class StaleWrites(unittest.TestCase):
    def test_key_sidecar_and_rejected_log_do_not_follow_symlinks(self):
        from filmkit import stale
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); art = d / "art"; art.mkdir(); dest = art / "a.png"; dest.write_bytes(b"PNG")
            outside = d / "outside.key"
            (art / "a.png.key").symlink_to(outside)
            stale.stamp(dest, "abc")
            self.assertFalse(outside.exists())
            self.assertFalse((art / "a.png.key").is_symlink())
            self.assertEqual((art / "a.png.key").read_text(), "abc")
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); art = d / "art"; art.mkdir(); dest = art / "a.png"; dest.write_bytes(b"PNG")
            (art / "rejected").mkdir(); victim = d / "victim.log"; victim.write_text("KEEP")
            (art / "rejected/rejected.log").symlink_to(victim)
            stale.archive(dest, "test")
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertFalse((art / "rejected/rejected.log").is_symlink())
            self.assertIn("test", (art / "rejected/rejected.log").read_text())

class MakeKeyTempSymlink(unittest.TestCase):
    def test_keyed_png_temp_does_not_follow_a_symlink(self):
        from PIL import Image
        from filmkit import make
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d); art = f / "art"; art.mkdir(); (f / "review").mkdir()
            (f / "manifest.json").write_text(json.dumps({"images": {}, "cycles": {}, "clips": {}, "helpers": []}))
            plan = {"seconds": 2, "size": "64x36", "fps": 30, "style": "s", "caps": {"total": 10, "video": 10},
                    "sound": {"bed": "none", "cues": []}, "shots": [{"id": "s1", "seconds": 2, "beat": "a hill",
                        "plate": "hill", "subject": {"prompt": "a cat on magenta", "h": .5, "y": .9, "x": .5, "motion": "breathe"},
                        "props": [], "fg": None, "mid": None}]}
            class FakeGen:
                def __init__(self, out, cap=None, cap_video=None): self.out = pathlib.Path(out)
                def image(self, tag, prompt, refs=(), size="16:9", **kw):
                    p = self.out / f"{tag}.png"; Image.new("RGB", (32, 32), (255, 0, 255)).save(p); return p
            victim = f / "victim.png"; Image.new("RGB", (8, 8), (10, 20, 30)).save(victim); keep = victim.read_bytes()
            (art / "s1_subj.tmp.png").symlink_to(victim)
            with mock.patch.object(make, "Gen", FakeGen):
                ok, msg = make.s_keys(f, plan, types.SimpleNamespace(shots=None, pick=None, redo=False))
            self.assertTrue(ok, msg)
            self.assertEqual(victim.read_bytes(), keep)
            self.assertFalse((art / "s1_subj.png").is_symlink())

class BrokenInboxSymlinks(unittest.TestCase):
    def test_flow_and_chatgpt_skip_broken_inbox_symlinks(self):
        from filmkit.gen import chatgpt, flow
        for mod, name in ((flow, "bad.mp4"), (chatgpt, "bad.png")):
            with self.subTest(mod=mod.__name__), tempfile.TemporaryDirectory() as d:
                d = pathlib.Path(d); out = d / "out"; out.mkdir(); inbox = d / "inbox"; inbox.mkdir()
                (inbox / name).symlink_to(d / "missing")
                req = d / "req.txt"; req.write_text("header\nclip: a clip\n")
                patches = [mock.patch.object(mod, "INBOX", str(inbox)),
                           mock.patch.object(mod.subprocess, "run", return_value=mock.Mock(stdout=""))]
                if mod is chatgpt: patches.append(mock.patch.object(mod, "COLLECT", "true"))
                for p in patches: p.start()
                try: rc = mod.main([str(req), "--out", str(out)])
                finally:
                    for p in reversed(patches): p.stop()
                self.assertIn(rc, (0, None))

class AppendAndWriteSymlinks(unittest.TestCase):
    def test_media_gen_tier_loop_appends_replace_symlinks(self):
        from filmkit import loop, tier
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"; out.mkdir(); victim = d / "victim.txt"; victim.write_text("KEEP")
            (out / "media.log").symlink_to(victim); (out / "cost.log").symlink_to(victim)
            media._log(out, "still", "m", "t", 0.1, 1, "ab" * 32, out / "x.png")
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertFalse((out / "media.log").is_symlink()); self.assertFalse((out / "cost.log").is_symlink())
            self.assertIn("DELIVERED", (out / "media.log").read_text())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"; out.mkdir(); victim = d / "victim.txt"
            (out / "BUDGET").write_text("dollars=1 calls=9"); (out / "media.cache").symlink_to(victim)
            get = mock.MagicMock(); resp = get.return_value.__enter__.return_value
            resp.iter_content = lambda n: iter([b"png"]); resp.raise_for_status = lambda: None
            with mock.patch.object(media, "load_key", return_value="k"), \
                 mock.patch.object(media, "_post", return_value="t1"), \
                 mock.patch.object(media, "_wait", return_value=("http://x", 0.01)), \
                 mock.patch.object(media.requests, "get", get):
                media.make("still", "x", out, name="ok")
            self.assertFalse(victim.exists()); self.assertFalse((out / "media.cache").is_symlink())
            self.assertIn("\tok.png\t", (out / "media.cache").read_text())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); victim = d / "victim.txt"; victim.write_text("KEEP")
            log = d / "cost.log"; log.symlink_to(victim)
            genmod.Gen(provider=object(), out=d, log=log)._record("a", "m", 0.1, "note")
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(log.is_symlink())
            self.assertIn("a\tm\t0.1\tnote", log.read_text())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); victim = d / "victim.txt"; victim.write_text("KEEP")
            (d / "tier_curve.tsv").symlink_to(victim)
            with mock.patch.object(tier, "cost_table", return_value={"rows": [("s1", "still", 0.0)]}):
                tier.log_curve(d, {"shots": [{"id": "s1", "tier": "still"}]})
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse((d / "tier_curve.tsv").is_symlink())
            self.assertIn("s1\tstill", (d / "tier_curve.tsv").read_text())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); victim = d / "victim.txt"; victim.write_text("KEEP")
            (d / "loop.log").symlink_to(victim); (d / "KIT_FAULTS.md").symlink_to(victim)
            loop.log_ledger(d, "plan", 0.0, 1, "pass")
            loop.append_faults(d, "keys", [("s1", ["bad"], "reason")])
            self.assertEqual(victim.read_text(), "KEEP")
            self.assertFalse((d / "loop.log").is_symlink()); self.assertFalse((d / "KIT_FAULTS.md").is_symlink())
            self.assertIn("plan\t0.0000\t1\tpass", (d / "loop.log").read_text())
            self.assertIn("s1: bad", (d / "KIT_FAULTS.md").read_text())

    def test_port_key_image_and_env_cache_replace_symlinks(self):
        import subprocess
        from PIL import Image
        from filmkit.cut import key as K
        from filmkit import image_cli
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "a.js"; src.write_text("L.shot(1);"); into = d / "shots"; into.mkdir()
            victim = d / "victim.txt"; victim.write_text("KEEP"); (into / "a.js").symlink_to(victim)
            r = subprocess.run([sys.executable, "-m", "filmkit.port", str(src), "--into", str(into)],
                               cwd=pathlib.Path(__file__).resolve().parents[1], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr); self.assertEqual(victim.read_text(), "KEEP")
            self.assertFalse((into / "a.js").is_symlink()); self.assertIn("FK.shot", (into / "a.js").read_text())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); src = d / "in.png"; im = Image.new("RGB", (32, 32), (255, 0, 255)); im.paste((0, 255, 0), (8, 8, 24, 24)); im.save(src)
            victim = d / "victim.txt"; victim.write_text("KEEP"); dst = d / "out.png"; dst.symlink_to(victim)
            K.key(src, dst, trim=False, require=0)
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(dst.is_symlink()); self.assertEqual(dst.read_bytes()[:4], b"\x89PNG")
            dst.unlink(); dst.symlink_to(victim)
            image_cli._save(Image.new("RGB", (4, 4), (1, 2, 3)), dst)
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(dst.is_symlink())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); cache = d / "pw"; victim = d / "victim.txt"; victim.write_text("KEEP"); cache.symlink_to(victim)
            pw = d / "pwdir"; pw.mkdir(); (pw / "package.json").write_text("{}")
            with mock.patch.object(env, "CACHE", cache), mock.patch.object(env, "_sh", return_value=str(pw / "index.js")), \
                 mock.patch.dict(os.environ, {}, clear=True):
                self.assertEqual(env.playwright(), pw)
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(cache.is_symlink()); self.assertEqual(cache.read_text(), str(pw))

    def test_render_queue_and_collect_reject_symlink_writes(self):
        from filmkit import render
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; film.mkdir(); outside = d / "outside.md"
            q = d / "queue"; q.mkdir(); (q / "render-film-x.md").symlink_to(outside)
            spec = types.SimpleNamespace(film=film, preset="draft", jobs=1, engine="canvas",
                                         out=film / "out/film.mp4", raw=film / "out/raw.mp4", report=film / "REPORT.md", final_720p=film / "out/final.mp4",
                                         poster=film / "out/poster.jpg", checks=film / "review/checks.json")
            job, path, cwd, rel = render.write_queue(spec, None, swarm=d, stamp="x")
            self.assertFalse(outside.exists()); self.assertFalse(path.is_symlink()); self.assertIn("cwd:", path.read_text())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; film.mkdir(); outside = d / "outside"; outside.mkdir()
            (film / "out").symlink_to(outside)
            src = d / "out/job.files"; src.mkdir(parents=True); (src / "final.mp4").write_bytes(b"MP4")
            with self.assertRaises(render.RenderError): render.collect_results(d, "job", film)
            self.assertFalse((outside / "final.mp4").exists())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; (film / "out").mkdir(parents=True)
            src = d / "out/job.files"; src.mkdir(parents=True); (src / "final.mp4").write_bytes(b"MP4")
            victim = d / "victim.txt"; victim.write_text("KEEP"); (film / "out/final.mp4").symlink_to(victim)
            copied = render.collect_results(d, "job", film)
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse((film / "out/final.mp4").is_symlink())
            self.assertEqual((film / "out/final.mp4").read_bytes(), b"MP4")
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; film.mkdir()
            (film / "render.sh").write_text("#!/bin/bash\ntrue\n")
            (film / "timeline.json").write_text(json.dumps({"fps": 1, "w": 16, "h": 16, "duration": 1,
                "shots": [{"id": "a", "start": 0, "end": 1, "src": "a.png"}]}))
            (film / "a.png").write_bytes(b"PNG")
            outside = d / "outside"; outside.mkdir()
            (film / "out").symlink_to(outside)
            spec = render.resolve_spec(film, preset="final", where="host", engine="script")
            errs = render.preflight(spec)
            self.assertTrue(any("symlinked output path" in e for e in errs), errs)
            self.assertEqual(list(outside.iterdir()), [])


class DownloadUrlValidation(unittest.TestCase):
    def test_media_and_gen_reject_non_http_or_credentialed_download_urls(self):
        from filmkit.gen import gen as G
        for bad in ("file:///etc/passwd", "ftp://example.com/a.png", "http://user:pw@example.com/a.png", "not-a-url",
                    "http://localhost/a.png", "http://127.0.0.1/a.png", "http://169.254.169.254/latest/meta-data/",
                    "http://[::1]/a.png", "http://10.0.0.1/a.png"):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as d:
                out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
                with mock.patch.object(media, "load_key", return_value="k"), \
                     mock.patch.object(media, "_post", return_value="t1"), \
                     mock.patch.object(media, "_wait", return_value=(bad, 0.01)), \
                     mock.patch.object(media.requests, "get", side_effect=AssertionError("must not fetch")):
                    with self.assertRaises(RuntimeError):
                        media.make("still", "x", out, name="ok")
                self.assertFalse((out / "ok.png").exists())
                class P:
                    sync = True
                    def submit_image(self, *a): return "t1"
                    def poll(self, tid): return "done", bad, 0.01
                if not bad.startswith("file:"):
                    with mock.patch.object(G.requests, "get", side_effect=AssertionError("must not fetch")):
                        with self.assertRaises(RuntimeError):
                            G.Gen(provider=P(), out=out).image("k", "prompt", model="m")


    def test_redirect_to_non_public_host_is_refused_before_following(self):
        from filmkit.gen import gen as G
        from requests.structures import CaseInsensitiveDict
        class R:
            status_code = 302; headers = CaseInsensitiveDict({"Location": "http://127.0.0.1/secret"}); url = "https://example.com/a.png"
            def close(self): pass
            def raise_for_status(self): pass
            def __enter__(self): return self
            def __exit__(self, *a): pass
        for target in ("gen", "media"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as d:
                out = pathlib.Path(d); (out / "BUDGET").write_text("dollars=1 calls=9")
                if target == "gen":
                    class P:
                        sync = True
                        def submit_image(self, *a): return "t1"
                        def poll(self, tid): return "done", "https://example.com/a.png", 0.01
                    get = mock.patch.object(G.requests, "get", return_value=R())
                    call = lambda: G.Gen(provider=P(), out=out).image("k", "prompt", model="m")
                else:
                    get = mock.patch.object(media.requests, "get", return_value=R())
                    call = lambda: media.make("still", "x", out, name="ok")
                with get as g, mock.patch.object(media, "_post", return_value="t1") if target == "media" else mock.MagicMock(), \
                     mock.patch.object(media, "_wait", return_value=("https://example.com/a.png", 0.01)) if target == "media" else mock.MagicMock(), \
                     mock.patch.object(media, "load_key", return_value="k") if target == "media" else mock.MagicMock():
                    with self.assertRaises(RuntimeError): call()
                    self.assertEqual(g.call_count, 1)
                self.assertEqual(list(out.glob("*.png")), [])


class MoreWriteSymlinks(unittest.TestCase):
    def test_translate_music_collect_preview_and_vox_scaffold_do_not_follow_symlinks(self):
        from filmkit.styles.vox_map import translate
        from filmkit.cut import music
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); tr = d / "tr.json"; tr.write_text(json.dumps({"script": ["a"], "text": {}, "cue": {}}))
            story = d / "story.json"; story.write_text(json.dumps({"script": ["a"]}))
            victim = d / "victim.txt"; victim.write_text("KEEP"); out = d / "out.json"; out.symlink_to(victim)
            translate.main([str(story), str(tr), str(out)])
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(out.is_symlink())
            self.assertIn('"script"', out.read_text())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); victim = d / "victim.txt"; victim.write_text("KEEP"); wav = d / "x.wav"; wav.symlink_to(victim)
            music.write(wav, __import__("numpy").zeros(10))
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(wav.is_symlink())
            self.assertEqual(wav.read_bytes()[:4], b"RIFF")
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); inbox = d / "in"; inbox.mkdir(); out = d / "out"; out.mkdir()
            from PIL import Image
            src = inbox / "a.png"; Image.new("RGBA", (16, 16), (200, 30, 30, 255)).save(src)
            victim = d / "victim.txt"; victim.write_text("KEEP"); prev = d / "p.jpg"; prev.symlink_to(victim)
            with mock.patch.object(collect, "INBOX", str(inbox)):
                collect.main(["--name", "a.png", "--out", str(out), "--preview", str(prev)])
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(prev.is_symlink())
            self.assertEqual(prev.read_bytes()[:2], b"\xff\xd8")
        from filmkit.styles import vox_map
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); victim = d / "victim.txt"; victim.write_text("KEEP")
            # scaffold: a planted symlink at each generated file must be replaced, not followed
            target = d / "film"; (target / "shots").mkdir(parents=True); (target / "art").mkdir()
            for rel in ("story.json", "script.txt", "manifest.json", "shots/vox.js", "art/paper.png", "README.txt"):
                (target / rel).symlink_to(victim)
            from PIL import Image
            with mock.patch.dict(sys.modules, {"filmkit.styles.vox_map.paper": types.SimpleNamespace(paper=lambda: Image.new("RGB", (4, 4)))}):
                vox_map.scaffold(target, script_text="One. Two.")
            self.assertEqual(victim.read_text(), "KEEP")
            for rel in ("story.json", "script.txt", "manifest.json", "shots/vox.js", "art/paper.png", "README.txt"):
                self.assertFalse((target / rel).is_symlink(), rel)
            self.assertIn("One.", (target / "script.txt").read_text())

    def test_audio_and_rd_montage_outputs_replace_symlinks(self):
        from filmkit.cut import audio
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); victim = d / "victim.txt"; victim.write_text("KEEP"); wav = d / "x.wav"; wav.symlink_to(victim)
            audio.write([0.0] * 10, wav)
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(wav.is_symlink())
            self.assertEqual(wav.read_bytes()[:4], b"RIFF")
            for i in range(2):
                Image.new("RGB", (4, 4), (i * 100, 20, 30)).save(d / f"b_{i:03d}.png")
            out = d / "out.png"; out.symlink_to(victim)
            r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parents[1] / "filmkit/image/rd/montage.py"), str(d), "0,1", str(out)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(victim.read_text(), "KEEP"); self.assertFalse(out.is_symlink())
            with Image.open(out) as im: self.assertEqual(im.size, (360, 225))


class SymlinkedFilmDirs(unittest.TestCase):
    def test_rd_bake_refuses_symlinked_out_dir(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); outside = base / "outside"; outside.mkdir()
            link = base / "link"; link.symlink_to(outside, target_is_directory=True)
            r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parents[1] / "filmkit/image/rd/bake.py"),
                                str(link), "f=0.039&k=0.0585&spf=1&nf=1&seeds=[]"], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertIn("symlinked output dir", r.stderr)
            self.assertEqual(list(outside.iterdir()), [])

    def test_make_keys_sheet_and_loop_refuse_symlinked_review_dir(self):
        from PIL import Image
        from filmkit import make, loop
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); f = base / "film"; (f / "art").mkdir(parents=True)
            (f / "manifest.json").write_text(json.dumps({"images": {}, "cycles": {}, "clips": {}, "helpers": []}))
            outside = base / "outside"; outside.mkdir()
            (f / "review").symlink_to(outside)
            plan = {"seconds": 2, "size": "64x36", "fps": 30, "style": "s", "caps": {"total": 10, "video": 10},
                    "sound": {"bed": "none", "cues": []}, "shots": [{"id": "s1", "seconds": 2, "beat": "a hill",
                        "plate": "hill", "subject": {"prompt": "a cat on magenta", "h": .5, "y": .9, "x": .5, "motion": "breathe"},
                        "props": [], "fg": None, "mid": None}]}
            class FakeGen:
                def __init__(self, out, cap=None, cap_video=None): self.out = pathlib.Path(out)
                def image(self, tag, prompt, refs=(), size="16:9", **kw):
                    p = self.out / f"{tag}.png"; Image.new("RGB", (32, 32), (255, 0, 255)).save(p); return p
            with mock.patch.object(make, "Gen", FakeGen):
                ok, msg = make.s_keys(f, plan, types.SimpleNamespace(shots=None, pick=None, redo=False))
            self.assertFalse(ok); self.assertIn("symlinked review", msg)
            self.assertEqual(list(outside.iterdir()), [])
            (f / "plan.json").write_text(json.dumps(plan))
            with self.assertRaises(SystemExit) as cm: loop.run_loop(f, stage="keys")
            self.assertIn("symlinked film dir", str(cm.exception))

    def test_vox_build_and_music_refuse_symlinked_out_dir(self):
        from filmkit.styles.vox_map import build as B
        from filmkit.cut import music
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir()
            (film / "story.json").write_text(json.dumps({"script": ["Hi."], "fps": 30, "size": "64x36",
                "map": {"bounds": [-180, -90, 180, 90], "land": [], "labels": []}, "camera": [], "elements": []}))
            outside = base / "outside"; outside.mkdir(); (film / "out").symlink_to(outside)
            with self.assertRaises(SystemExit) as cm: B.main([str(film)])
            self.assertIn("symlinked out dir", str(cm.exception))
            self.assertEqual(list(outside.iterdir()), [])
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); film = base / "film"; film.mkdir()
            (film / "story_resolved.json").write_text(json.dumps({"fps": 30, "frames": 30, "beats": [0]}))
            outside = base / "outside"; outside.mkdir(); (film / "out").symlink_to(outside)
            with self.assertRaises(SystemExit) as cm: music.main([str(film)])
            self.assertIn("symlinked out dir", str(cm.exception))
            self.assertEqual(list(outside.iterdir()), [])

    def test_vox_build_refuses_symlinked_film_dir(self):
        from filmkit.styles.vox_map import build as B
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); real = base / "real"; real.mkdir()
            (real / "story.json").write_text(json.dumps({"script": ["Hi."], "fps": 30, "size": "64x36",
                "map": {"bounds": [-180, -90, 180, 90], "land": [], "labels": []}, "camera": [], "elements": []}))
            link = base / "film"; link.symlink_to(real)
            with self.assertRaises(SystemExit) as cm: B.main([str(link)])
            self.assertIn("symlinked film dir", str(cm.exception))
            self.assertFalse((real / "timing.json").exists())

    def test_dream_refuses_symlinked_output_dir_before_work(self):
        from filmkit.image import dream
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d); outside = base / "outside"; outside.mkdir()
            link = base / "link"; link.symlink_to(outside, target_is_directory=True)
            with mock.patch.object(dream, "setup", side_effect=AssertionError("must not load model")):
                for out in (link, link / "sub", f"{base}/missing/../link/sub"):
                    with self.subTest(out=str(out)), self.assertRaises(SystemExit) as cm:
                        dream.main(["in.png", str(out)])
                    self.assertIn("symlinked output dir", str(cm.exception))
            self.assertEqual(list(outside.iterdir()), [])
            self.assertFalse((base / "missing").exists())
            self.assertTrue(dream.check_out(base / "fresh" / "out").is_dir())


class MakeOutputSymlinks(unittest.TestCase):
    def test_w_and_brief_writes_replace_broken_symlinks_not_their_targets(self):
        from filmkit import make
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); outside = d / "outside.json"
            p = d / "plan.json"; p.symlink_to(outside)
            make.W(p, {"a": 1})
            self.assertFalse(outside.exists())
            self.assertFalse(p.is_symlink())
            self.assertEqual(json.loads(p.read_text()), {"a": 1})
            outside = d / "outside.md"
            f = d / "film"; (f / "review").mkdir(parents=True)
            (f / "brief.md").symlink_to(outside)
            make.init_from_brief(f, None, "seconds: 2\n- a hill\n")
            self.assertFalse(outside.exists())
            self.assertFalse((f / "brief.md").is_symlink())


class BlindTileConfigValidation(unittest.TestCase):
    def test_blind_refuses_non_numeric_ffmpeg_tile_values(self):
        from filmkit.review import blind
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"
            base = {"cuts": {"a": {"video": "missing.mp4", "beats": {"b": [0, 1]}}}}
            for bad in ({"fps": 2, "cols": 2, "w": "80:-2,drawtext=text=x"},
                        {"fps": "2,drawtext=text=x", "cols": 2, "w": 80},
                        {"fps": 2, "cols": "2,drawtext=text=x", "w": 80},
                        {"fps": 2, "cols": 2, "w": 80.5},
                        {"fps": True, "cols": 2, "w": 80}):
                with self.subTest(bad=bad):
                    spec = d / "spec.json"
                    spec.write_text(json.dumps({**base, "tiles": {"b": bad}}))
                    self.assertEqual(blind.main([str(spec), "--out", str(out), "--reviewers", "r"]), 2)
                    self.assertFalse(out.exists())
            spec = d / "spec.json"
            spec.write_text(json.dumps({**base, "tiles": {"b": {"fps": 2, "cols": 2, "w": 80}},
                                        "reference": {"video": "missing.mp4", "fps": "2,drawtext=text=x"}}))
            self.assertEqual(blind.main([str(spec), "--out", str(out), "--reviewers", "r"]), 2)
            self.assertFalse(out.exists())


class BlindOutputSymlinks(unittest.TestCase):
    def test_blind_copies_replace_output_symlinks_not_their_targets(self):
        from unittest import mock
        from filmkit.review import blind
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); out = d / "out"; victim = d / "victim.jpg"
            victim.write_bytes(b"KEEP"); (out / "r").mkdir(parents=True)
            (out / "r/A_b.jpg").symlink_to(victim)
            spec = d / "spec.json"
            spec.write_text(json.dumps({"cuts": {"c": {"video": "x.mp4", "beats": {"b": [0, 1]}}}}))
            with mock.patch.object(blind, "probe", return_value=(1, 1, 1)), \
                 mock.patch.object(blind, "tile", side_effect=lambda *a: pathlib.Path(a[-1]).write_bytes(b"JPG")):
                self.assertEqual(blind.main([str(spec), "--out", str(out), "--reviewers", "r"]), 0)
            self.assertEqual(victim.read_bytes(), b"KEEP")
            self.assertFalse((out / "r/A_b.jpg").is_symlink())
            self.assertEqual((out / "r/A_b.jpg").read_bytes(), b"JPG")


class ReviewersScript(unittest.TestCase):
    def test_reviewers_launches_and_refuses_symlinked_outdir_with_trailing_slash(self):
        script = pathlib.Path(__file__).resolve().parents[1] / "filmkit/review/reviewers.sh"
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t); real = t / "real"; real.mkdir(); link = t / "link"; link.symlink_to(real)
            prompt = t / "prompt.txt"; prompt.write_text("review\n")
            bin_ = t / "bin"; bin_.mkdir(); claude = bin_ / "claude"
            claude.write_text("#!/bin/sh\ncat >/dev/null\nprintf 'VERDICT PASS\\n'\n"); claude.chmod(0o755)
            env = {**os.environ, "PATH": f"{bin_}:{os.environ.get('PATH', '')}", "FILMKIT_REVIEWERS": "opus"}
            r = subprocess.run(["bash", str(script), "1", str(prompt), str(link) + "/"], env=env,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertEqual(list(real.iterdir()), [])
            r = subprocess.run(["bash", str(script), "1", str(prompt), str(link) + "/."], env=env,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertEqual(list(real.iterdir()), [])
            r = subprocess.run(["bash", str(script), "1", str(prompt), str(real)], env=env,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue((real / "r1_pids.txt").is_file())
            self.assertTrue((real / "r1_opus.txt").is_file())

    def test_reviewers_rejects_glob_model_name_without_expanding_files(self):
        script = pathlib.Path(__file__).resolve().parents[1] / "filmkit/review/reviewers.sh"
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t); cwd = t / "cwd"; cwd.mkdir(); out = t / "out"; out.mkdir()
            (cwd / "opus").write_text("")
            prompt = t / "prompt.txt"; prompt.write_text("review\n")
            bin_ = t / "bin"; bin_.mkdir(); claude = bin_ / "claude"
            claude.write_text("#!/bin/sh\ncat >/dev/null\nprintf 'VERDICT PASS\\n'\n"); claude.chmod(0o755)
            env = {**os.environ, "PATH": f"{bin_}:{os.environ.get('PATH', '')}", "FILMKIT_REVIEWERS": "*"}
            r = subprocess.run(["bash", str(script), "1", str(prompt), str(out)], env=env, cwd=cwd,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertEqual(list(out.iterdir()), [])

    def test_reviewers_replaces_fifos_instead_of_blocking(self):
        import stat
        script = pathlib.Path(__file__).resolve().parents[1] / "filmkit/review/reviewers.sh"
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t); out = t / "out"; out.mkdir()
            prompt = t / "prompt.txt"; prompt.write_text("review\n")
            bin_ = t / "bin"; bin_.mkdir(); claude = bin_ / "claude"
            claude.write_text("#!/bin/sh\ncat >/dev/null\nprintf 'VERDICT PASS\\n'\n"); claude.chmod(0o755)
            env = {**os.environ, "PATH": f"{bin_}:{os.environ.get('PATH', '')}", "FILMKIT_REVIEWERS": "opus"}
            os.mkfifo(out / "r1_pids.txt")
            os.mkfifo(out / "r1_opus.txt")
            r = subprocess.run(["bash", str(script), "1", str(prompt), str(out)], env=env,
                               capture_output=True, text=True, timeout=5)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertFalse(stat.S_ISFIFO(os.stat(out / "r1_pids.txt").st_mode))
            self.assertFalse(stat.S_ISFIFO(os.stat(out / "r1_opus.txt").st_mode))
            (out / "r1_pids.txt").unlink(); (out / "r1_opus.txt").unlink()
            os.mkfifo(out / "r1_pids.txt"); os.mkfifo(out / "r1_opus.txt")
            r = subprocess.run(["bash", str(script), "1", "--done", str(out)], env=env,
                               capture_output=True, text=True, timeout=5)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class ScaffoldSymlink(unittest.TestCase):
    def test_new_refuses_symlinked_film_dir(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t); outside = t / "outside"; outside.mkdir()
            link = t / "film"; link.symlink_to(outside)
            r = subprocess.run([sys.executable, "-m", "filmkit", "new", str(link)],
                               cwd=pathlib.Path(__file__).resolve().parents[1], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(list(outside.iterdir()), [])


class CameraInputValidation(unittest.TestCase):
    def test_camera_rejects_bad_move_frame_count_and_depths(self):
        from filmkit.cut import camera
        for args in (((1, 1, .5, .5, .5, .5), 0, 64, 36, 30),
                     (("1,drawtext=text=x", 1, .5, .5, .5, .5), 5, 64, 36, 30),
                     ((0, 1, .5, .5, .5, .5), 5, 64, 36, 30),
                     ((1, 1, .5, .5, .5, .5), 5, 64, 36, "30,drawtext=text=x")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                camera.zoompan(*args)
        for depths in ((0, 2, 4), (1, 2, 4, "x")):
            with self.subTest(depths=depths), self.assertRaises(ValueError):
                camera.parallax(depths)

    def test_camera_filter_normalises_numeric_subclasses(self):
        from filmkit.cut import camera
        class F(float):
            def __format__(self, spec): return "1);drawtext=text=injected"
        class I(int):
            def __format__(self, spec): return "5);drawtext=text=injected"
        vf = camera.zoompan((F(1), F(1), F(.5), F(.5), F(.5), F(.5)), I(5), I(64), I(36), F(30))
        self.assertNotIn("drawtext", vf)
        self.assertEqual(vf, camera.zoompan((1.0, 1.0, .5, .5, .5, .5), 5, 64, 36, 30.0))


class OverlayInputValidation(unittest.TestCase):
    def test_hf_overlay_refuses_option_paths_and_bad_start_time(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        script = root / "bin" / "hf_overlay.sh"
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            cases = [("base.mp4", "ov.mov", "--suffix=EVIL"),
                     ("-base.mp4", "ov.mov", "out.mp4"),
                     ("base.mp4", "ov.mov", "out.mp4", "1;touch pwned"),
                     ("base.mp4", "ov.mov", "out.mp4", "nan")]
            for args in cases:
                with self.subTest(args=args):
                    r = subprocess.run(["bash", str(script), *args], cwd=d, capture_output=True, text=True)
                    self.assertEqual(r.returncode, 2, r.stderr)
                    self.assertFalse((d / "pwned").exists())
                    self.assertFalse((d / "out.mp4").exists())

    def test_hf_overlay_refuses_symlinked_output(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        script = root / "bin" / "hf_overlay.sh"
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "base.mp4").write_bytes(b"x"); (d / "ov.mov").write_bytes(b"x")
            real = d / "realdir"; real.mkdir()
            (d / "out.mp4").symlink_to(real, target_is_directory=True)
            r = subprocess.run(["bash", str(script), "base.mp4", "ov.mov", "out.mp4"],
                               cwd=d, capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertEqual(list(real.iterdir()), [])
            self.assertTrue((d / "out.mp4").is_symlink())

    def test_hf_overlay_keeps_temp_private_and_preserves_output_mode(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        script = root / "bin" / "hf_overlay.sh"
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "base.mp4").write_bytes(b"x"); (d / "ov.mov").write_bytes(b"x")
            (d / "out.mp4").write_bytes(b"x"); (d / "out.mp4").chmod(0o600)
            fakebin = d / "bin"; fakebin.mkdir()
            modefile = d / "mode"
            (fakebin / "ffmpeg").write_text('#!/usr/bin/env bash\nfor last; do :; done\nstat -c %a -- "$last" > "$MODE_FILE"\n: > "$last"\n')
            (fakebin / "ffprobe").write_text('#!/usr/bin/env bash\necho 2,2\n')
            for f in (fakebin / "ffmpeg", fakebin / "ffprobe"): f.chmod(0o755)
            env = {**os.environ, "PATH": f"{fakebin}:{os.environ['PATH']}", "MODE_FILE": str(modefile)}
            r = subprocess.run(["bash", str(script), "base.mp4", "ov.mov", "out.mp4"],
                               cwd=d, capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(modefile.read_text().strip(), "600")
            self.assertEqual((d / "out.mp4").stat().st_mode & 0o777, 0o600)


class StripInputValidation(unittest.TestCase):
    def test_review_strip_refuses_numeric_filter_injection(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        script = root / "filmkit" / "review" / "strip.sh"
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            marker = d / "pwned"
            bads = [[str(d / "in.mp4"), "0", "1", "1", str(d / "out.jpg"),
                     "a[$(touch " + str(marker) + ")]"],
                    [str(d / "in.mp4"), "0", "1", "1,drawtext=text=x", str(d / "out.jpg")],
                    [str(d / "in.mp4"), "0", "1", "1", str(d / "out.jpg"), "6", "480:-2"],
                    ["-in.mp4", "0", "1", "1", str(d / "out.jpg")]]
            for args in bads:
                with self.subTest(args=args):
                    r = subprocess.run(["bash", str(script), *args], cwd=d, capture_output=True, text=True,
                                       env={**os.environ, "a": "1"})
                    self.assertEqual(r.returncode, 2, r.stderr)
                    self.assertFalse(marker.exists())
                    self.assertFalse((d / "out.jpg").exists())

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_review_strip_preserves_existing_file_mode(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        script = root / "filmkit" / "review" / "strip.sh"
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); clip = d / "in.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "lavfi",
                            "-i", "color=c=red:s=64x36:d=1", "-pix_fmt", "yuv420p", str(clip)], check=True)
            out = d / "out.jpg"; out.write_bytes(b"KEEP"); out.chmod(0o600)
            r = subprocess.run(["bash", str(script), str(clip), "0", "1", "1", str(out)],
                               cwd=d, capture_output=True, text=True, preexec_fn=lambda: __import__("os").umask(0o022))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)
            self.assertNotEqual(out.read_bytes(), b"KEEP")

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_review_strip_formats_fractional_window_duration(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        script = root / "filmkit" / "review" / "strip.sh"
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); clip = d / "in.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "lavfi",
                            "-i", "color=c=red:s=64x36:d=2", "-pix_fmt", "yuv420p", str(clip)], check=True)
            out = d / "out.jpg"
            r = subprocess.run(["bash", str(script), str(clip), "0", "0.00001", "4", str(out)],
                               cwd=d, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(out.read_bytes()[:2], b"\xff\xd8")


class TemplateStripSymlink(unittest.TestCase):
    def test_template_strip_refuses_symlinked_review_dir(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; (film / "review").mkdir(parents=True)
            outside = d / "outside"; outside.mkdir()
            (film / "review").rmdir(); (film / "review").symlink_to(outside)
            (film / "out").mkdir(); (film / "out" / "film.mp4").write_bytes(b"x")
            kit = d / "kit"; (kit / "filmkit" / "review").mkdir(parents=True)
            inner = kit / "filmkit" / "review" / "strip.sh"
            inner.write_text('#!/usr/bin/env bash\n: > "$5"\n')
            fakebin = d / "bin"; fakebin.mkdir()
            (fakebin / "ffprobe").write_text('#!/usr/bin/env bash\necho 1.0\n')
            for f in (inner, fakebin / "ffprobe"): f.chmod(0o755)
            script = film / "review" / "strip.sh"
            script.write_text((root / "filmkit" / "template" / "review" / "strip.sh").read_text())
            r = subprocess.run(["bash", str(script)],
                               cwd=film, capture_output=True, text=True,
                               env={**os.environ, "FILMKIT_HOME": str(kit), "PATH": f"{fakebin}:{os.environ['PATH']}"})
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("symlink", r.stderr.lower())
            self.assertFalse((outside / "strip.jpg").exists())



class TemplateStripInputValidation(unittest.TestCase):
    def test_template_strip_refuses_non_regular_inputs_before_ffprobe(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; (film / "review").mkdir(parents=True); (film / "out").mkdir()
            os.mkfifo(film / "out/film.mp4"); os.mkfifo(film / "out/ref.mp4")
            real = film / "out/real.mp4"; real.write_bytes(b"x")
            kit = d / "kit"; (kit / "filmkit" / "review").mkdir(parents=True)
            inner = kit / "filmkit" / "review" / "strip.sh"; inner.write_text('#!/usr/bin/env bash\n: > "$5"\n'); inner.chmod(0o755)
            fakebin = d / "bin"; fakebin.mkdir(); marker = d / "probed"
            probe = fakebin / "ffprobe"; probe.write_text(f'#!/usr/bin/env bash\ntouch "{marker}"\necho 1.0\n'); probe.chmod(0o755)
            script = film / "review" / "strip.sh"
            script.write_text((root / "filmkit" / "template" / "review" / "strip.sh").read_text())
            env = {**os.environ, "FILMKIT_HOME": str(kit), "PATH": f"{fakebin}:{os.environ['PATH']}"}
            for args in ([], [str(real), str(film / "out/ref.mp4")]):
                with self.subTest(args=args):
                    r = subprocess.run(["bash", str(script), *args], cwd=film, capture_output=True, text=True, env=env, timeout=10)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertIn("not a regular file", r.stderr)
                    self.assertFalse(marker.exists())


class TemplateStripOutputSymlinks(unittest.TestCase):
    def test_template_strip_refuses_symlinked_output_paths(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; (film / "review").mkdir(parents=True); (film / "out").mkdir()
            film_mp4 = film / "out/film.mp4"; film_mp4.write_bytes(b"x")
            ref_mp4 = film / "out/ref.mp4"; ref_mp4.write_bytes(b"x")
            victim = d / "victim.jpg"; victim.write_bytes(b"KEEP")
            kit = d / "kit"; (kit / "filmkit" / "review").mkdir(parents=True)
            inner = kit / "filmkit" / "review" / "strip.sh"; inner.write_text('#!/usr/bin/env bash\n: > "$5"\n'); inner.chmod(0o755)
            fakebin = d / "bin"; fakebin.mkdir()
            probe = fakebin / "ffprobe"; probe.write_text('#!/usr/bin/env bash\necho 1.0\n'); probe.chmod(0o755)
            script = film / "review" / "strip.sh"
            script.write_text((root / "filmkit" / "template" / "review" / "strip.sh").read_text())
            env = {**os.environ, "FILMKIT_HOME": str(kit), "PATH": f"{fakebin}:{os.environ['PATH']}"}
            for name, args in (("strip.jpg", [str(film_mp4)]), ("compare.jpg", [str(film_mp4), str(ref_mp4)])):
                with self.subTest(name=name):
                    out = film / "review" / name
                    out.symlink_to(victim)
                    r = subprocess.run(["bash", str(script), *args], cwd=film, capture_output=True, text=True, env=env, timeout=10)
                    self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
                    self.assertIn("symlink", r.stderr.lower())
                    self.assertEqual(victim.read_bytes(), b"KEEP")
                    out.unlink()


class TemplateRenderOutputValidation(unittest.TestCase):
    def test_template_render_refuses_symlinked_output_path(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; film.mkdir(); (film / "out").mkdir()
            script = film / "render.sh"; script.write_text((root / "filmkit/template/render.sh").read_text())
            victim = d / "victim.mp4"; victim.write_bytes(b"KEEP")
            env = dict(os.environ, FILMKIT_HOME=str(root), PW="/none", TMPDIR=str(d), FK_JS="/bin/false")
            out = film / "out/film.mp4"; out.symlink_to(victim)
            r = subprocess.run(["bash", str(script), str(out)], cwd=str(film), capture_output=True, text=True, env=env)
            self.assertNotEqual(r.returncode, 0); self.assertIn("refusing symlinked output path", r.stdout + r.stderr)
            self.assertEqual(victim.read_bytes(), b"KEEP")
            out.unlink(); (film / "out").rmdir(); (film / "out").symlink_to(d)
            r = subprocess.run(["bash", str(script)], cwd=str(film), capture_output=True, text=True, env=env)
            self.assertNotEqual(r.returncode, 0); self.assertIn("refusing symlinked output path", r.stdout + r.stderr)
            self.assertEqual(victim.read_bytes(), b"KEEP")

    def test_template_render_refuses_symlinked_output_path_with_newline(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; (film / "line\nbreak").mkdir(parents=True)
            outside = d / "outside"; outside.mkdir()
            (film / "line\nbreak" / "out").symlink_to(outside)
            script = film / "render.sh"; script.write_text((root / "filmkit/template/render.sh").read_text())
            kit = d / "kit"; canvas = kit / "filmkit/canvas/render.sh"; canvas.parent.mkdir(parents=True)
            ran = d / "ran"; canvas.write_text('#!/usr/bin/env bash\n: > "$RAN"\n')
            env = dict(os.environ, FILMKIT_HOME=str(kit), PW="/none", TMPDIR=str(d), RAN=str(ran))
            r = subprocess.run(["bash", str(script), str(film / "line\nbreak/out/film.mp4")],
                               cwd=str(film), capture_output=True, text=True, env=env)
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("refusing symlinked output path", r.stdout + r.stderr)
            self.assertFalse(ran.exists())
            self.assertEqual(list(outside.iterdir()), [])

    def test_template_render_preserves_trailing_newline_in_output_path(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); film = d / "film"; film.mkdir()
            script = film / "render.sh"; script.write_text((root / "filmkit/template/render.sh").read_text())
            kit = d / "kit"; canvas = kit / "filmkit/canvas/render.sh"; canvas.parent.mkdir(parents=True)
            got = d / "got"; canvas.write_text('#!/usr/bin/env bash\nprintf "%s" "$2" > "$GOT"\n'); canvas.chmod(0o755)
            env = dict(os.environ, FILMKIT_HOME=str(kit), PW="/none", TMPDIR=str(d), GOT=str(got))
            out = film / "out/wanted.mp4\n"
            r = subprocess.run(["bash", str(script), str(out), "1", "1"], cwd=str(film), capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(got.read_text(), str(out))


class RenderArgValidation(unittest.TestCase):
    def test_render_sh_refuses_option_like_jobs_and_scale_before_running_renderer(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d)
            for name in ("proj", "tmp"):
                (base / name).mkdir()
            ran = base / "ran"
            stub = base / "stub.sh"; stub.write_text('#!/usr/bin/env bash\n: > "$RAN"\n'); stub.chmod(0o755)
            env = {**os.environ, "TMPDIR": str(base / "tmp"), "PW": "/none", "FK_JS": str(stub),
                   "RAN": str(ran), "FK_RENDER_LOCK": "off"}
            for args in (["--out", str(base / "victim.mp4"), "--scale", "1"], ["3", "--out"]):
                with self.subTest(args=args):
                    r = subprocess.run(["bash", str(root / "filmkit/canvas/render.sh"), str(base / "proj"),
                                        str(base / "out.mp4"), *args], capture_output=True, text=True, env=env)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertIn("render.sh:", r.stderr)
                    self.assertFalse(ran.exists())

    def test_render_sh_accepts_project_dir_starting_with_dash(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d)
            (base / "-proj").mkdir(); (base / "tmp").mkdir()
            log = base / "log"
            stub = base / "stub.sh"; stub.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$@" > "$LOG"\n'); stub.chmod(0o755)
            env = {**os.environ, "TMPDIR": str(base / "tmp"), "PW": "/none", "FK_JS": str(stub),
                   "LOG": str(log), "FK_RENDER_LOCK": "off"}
            r = subprocess.run(["bash", str(root / "filmkit/canvas/render.sh"), "-proj", "out.mp4"],
                               cwd=base, capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn(str(base / "-proj"), log.read_text())


class RenderPathNewlines(unittest.TestCase):
    def test_render_sh_preserves_trailing_newlines_in_project_and_output_paths(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d)
            proj = base / "proj\n"; proj.mkdir(); (base / "tmp").mkdir()
            out = base / "out.mp4\n"
            log = base / "log"
            stub = base / "stub.sh"; stub.write_text('#!/usr/bin/env bash\nprintf "%s\\0" "$@" >> "$LOG"\n'); stub.chmod(0o755)
            env = {**os.environ, "TMPDIR": str(base / "tmp"), "PW": "/none", "FK_JS": str(stub),
                   "LOG": str(log), "FK_RENDER_LOCK": "off"}
            r = subprocess.run(["bash", str(root / "filmkit/canvas/render.sh"), str(proj), str(out), "1"],
                               capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            args = [a for a in log.read_bytes().split(b"\0") if a]
            self.assertIn(str(proj).encode(), args)
            self.assertIn(str(out).encode(), args)
