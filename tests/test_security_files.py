import sys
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
            with mock.patch.object(loud, "measure", return_value=(-16.0, -1.5)), \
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
