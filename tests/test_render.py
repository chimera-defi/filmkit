"""filmkit render: spec resolution, preflight errors, frame-count verification on a tiny synthetic timeline."""
import contextlib, dataclasses, io, json, os, pathlib, shutil, sys, tempfile, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import env, render, styles, timeline

DRAW = """FK.shot({
  id: 'a', assets: [],
  draw(g, t) {
    g.fillStyle = '#204060'; g.fillRect(0, 0, FK.W, FK.H);
    g.fillStyle = '#e0b060'; g.fillRect(((t * 60) % FK.W), 0, 32, FK.H);
  },
});
"""


def make_film(tmp, *, w=1920, h=1080, fps=30, duration=2.0, draw=True, render_sh=False, plan=None):
    film = pathlib.Path(tmp) / "film"
    film.mkdir(parents=True)
    shot = {"id": "a", "start": 0, "end": duration}
    if draw:
        (film / "shots").mkdir()
        (film / "shots" / "a.js").write_text(DRAW)
        shot["draw"] = "shots/a.js"
    else:
        (film / "a.png").write_bytes(b"x")
        shot["src"] = "a.png"
    tl = {"fps": fps, "w": w, "h": h, "duration": duration,
          "shots": [shot], "end_fade": {"start": duration - 0.4, "dur": 0.4}}
    (film / "timeline.json").write_text(json.dumps(tl))
    (film / "manifest.json").write_text(json.dumps({"images": {}, "clips": {}}))
    if render_sh:
        rs = film / "render.sh"
        rs.write_text("#!/usr/bin/env bash\nexit 0\n")
        rs.chmod(0o755)
    if plan is not None:
        (film / "plan.json").write_text(json.dumps(plan))
    return film


ALL_OK = [("PIL", True, ""), ("requests", True, ""), ("numpy", True, ""), ("scipy", True, ""),
          ("node", True, "/usr/bin/node"), ("ffmpeg", True, "/usr/bin/ffmpeg"),
          ("ffprobe", True, "/usr/bin/ffprobe"), ("playwright", True, "/pw"),
          ("chrome", True, "/usr/bin/google-chrome"), ("api key", True, "present")]


class SpecResolution(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = pathlib.Path(self.tmp.name)

    def test_final_defaults(self):
        film = make_film(self.d)
        s = render.resolve_spec(film)
        self.assertEqual((s.preset, s.where, s.engine), ("final", "host", "canvas"))
        self.assertEqual((s.width, s.height, s.scale), (1920, 1080, 1.0))
        self.assertEqual((s.fps, s.duration, s.frames), (30.0, 2.0, 60))
        self.assertEqual(s.x264, "-crf 16 -preset fast")
        self.assertTrue(s.finish)
        self.assertEqual(s.grade, styles.look()["grade"])
        self.assertEqual(s.raw, film / "out" / "film.mp4")
        self.assertEqual(s.out, film / "out" / "final.mp4")
        self.assertEqual(s.final_720p, film / "out" / "final_720p.mp4")
        self.assertEqual(s.poster, film / "out" / "poster.jpg")
        self.assertEqual(s.track, film / "out" / "track.wav")
        self.assertEqual(s.log, film / "out" / "renders.log")
        self.assertEqual(s.report, film / "REPORT.md")
        self.assertEqual(s.checks, film / "review" / "checks.json")

    def test_draft_defaults_to_540p_under_out_draft(self):
        film = make_film(self.d, w=1920, h=1080)
        s = render.resolve_spec(film, preset="draft")
        self.assertEqual((s.width, s.height, s.scale), (960, 540, 0.5))
        self.assertEqual(s.frames, 60)
        self.assertEqual(s.x264, "-crf 20 -preset fast")
        self.assertFalse(s.finish)
        self.assertIsNone(s.grade)
        self.assertIsNone(s.final_720p)
        self.assertIsNone(s.poster)
        self.assertEqual(s.output_dir, film / "out" / "draft")
        self.assertEqual(s.raw, film / "out" / "draft" / "raw.mp4")
        self.assertEqual(s.out, film / "out" / "draft" / "draft.mp4")
        self.assertEqual(s.track, film / "out" / "draft" / "track.wav")
        self.assertEqual(s.log, film / "out" / "draft" / "renders.log")
        self.assertEqual(s.report, film / "out" / "draft" / "REPORT.md")
        self.assertEqual(s.checks, film / "out" / "draft" / "checks.json")

    def test_res_overrides_and_even_dimensions(self):
        film = make_film(self.d)
        s = render.resolve_spec(film, preset="final", res="960x540")
        self.assertEqual((s.width, s.height, s.scale), (960, 540, 0.5))
        s = render.resolve_spec(film, preset="draft", res="1080p")
        self.assertEqual((s.width, s.height, s.scale), (1920, 1080, 1.0))
        portrait = make_film(self.d / "p", w=1080, h=1350)
        s = render.resolve_spec(portrait, preset="draft")
        self.assertEqual((s.width, s.height, s.scale), (432, 540, 0.4))
        s = render.resolve_spec(portrait, preset="final", res="1080p")
        self.assertEqual((s.width, s.height, s.scale), (864, 1080, 0.8))

    def test_integral_float_dimensions_match_timeline_validation(self):
        film = make_film(self.d, w=1920.0, h=1080.0)
        tl = json.loads((film / "timeline.json").read_text())
        self.assertEqual(timeline.validate(tl, film), [])
        s = render.resolve_spec(film)
        self.assertEqual((s.width, s.height), (1920, 1080))
        with self.assertRaises(render.RenderError):
            render.resolve_spec(make_film(self.d / "half", w=1920.5, h=1080))

    def test_engine_auto_script_and_custom_error(self):
        script = make_film(self.d / "script", draw=False, render_sh=True)
        self.assertEqual(render.resolve_spec(script).engine, "script")
        self.assertEqual(render.resolve_spec(script, engine="script").engine, "script")
        custom = make_film(self.d / "custom", draw=False, render_sh=False)
        with self.assertRaises(render.RenderError) as cm:
            render.resolve_spec(custom)
        self.assertIn("render.sh", str(cm.exception))
        # explicit canvas resolves even without a draw shot (canvas handles src/clip too)
        self.assertEqual(render.resolve_spec(custom, engine="canvas").engine, "canvas")

    def test_plan_look_and_title(self):
        film = make_film(self.d, plan={"title": "Tiny Test", "look": "ink-wash"})
        s = render.resolve_spec(film)
        self.assertEqual(s.title, "Tiny Test")
        self.assertEqual(s.grade, styles.look("ink-wash")["grade"])
        self.assertIsNone(render.resolve_spec(film, preset="draft").grade)

    def test_timeline_audio_file_is_normalised_from_its_path(self):
        film = make_film(self.d)
        (film / "audio").mkdir()
        score = film / "audio" / "score.wav"
        score.write_bytes(b"RIFFscore")
        tl = json.loads((film / "timeline.json").read_text())
        tl["audio"] = "audio/score.wav"
        (film / "timeline.json").write_text(json.dumps(tl))
        spec = render.resolve_spec(film, preset="final")
        with mock.patch.object(render, "_normalise_two_pass", side_effect=lambda p: p), \
             mock.patch.object(render, "_pad_track"):
            src = render.synthesize_audio(spec)
        self.assertEqual(src, spec.track)
        self.assertEqual(spec.track.read_bytes(), b"RIFFscore")
        self.assertEqual(score.read_bytes(), b"RIFFscore")

    def test_invalid_arguments_and_missing_timeline(self):
        film = make_film(self.d)
        for kw in ({"preset": "rough"}, {"where": "elsewhere"}, {"res": "720p"}, {"jobs": 0},
                   {"jobs": True}, {"engine": "magic"}):
            with self.subTest(**kw), self.assertRaises(render.RenderError):
                render.resolve_spec(film, **kw)
        empty = self.d / "empty"
        empty.mkdir()
        with self.assertRaises(render.RenderError) as cm:
            render.resolve_spec(empty)
        self.assertIn("timeline.json", str(cm.exception))
        bad = self.d / "badjson"
        bad.mkdir()
        (bad / "timeline.json").write_text("{oops")
        with self.assertRaises(render.RenderError) as cm:
            render.resolve_spec(bad)
        self.assertIn("timeline.json", str(cm.exception))
        with self.assertRaises(render.RenderError):
            render.resolve_spec(self.d / "nope")

    def _fake_swarm(self, rows, files=None):
        swarm = self.d / "swarm"
        (swarm / "queue").mkdir(parents=True, exist_ok=True)
        (swarm / "out").mkdir(parents=True, exist_ok=True)
        (swarm / "STATUS.tsv").write_text("\n".join("\t".join(r) for r in rows) + "\n")
        if files:
            base = swarm / "out" / f"{rows[-1][2]}.files"
            for rel, data in files.items():
                p = base / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
        return swarm

    def test_sandbox_queue_content_and_success_collect(self):
        film = make_film(self.d, w=1920, h=1080)
        job_id = "render-film-20261217-000000"
        swarm = self._fake_swarm([
            ["06:00Z", "devin", job_id, "start"],
            ["06:01Z", "devin", job_id, "ok", "no-change", "20s", f"{job_id}.devin.log"],
        ], files={
            "out/final.mp4": b"MP4",
            "REPORT.md": b"# report\n",
        })
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, {"FILMKIT_SWARM_DIR": str(swarm)}), \
             mock.patch.object(render, "_stamp", return_value="20261217-000000"), \
             contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = render.main([str(film), "--where", "sandbox", "--preset", "final", "--res", "1080p"])
        self.assertEqual(rc, 0, out.getvalue() + err.getvalue())
        queues = list((swarm / "queue").glob("render-film-*.md"))
        self.assertEqual([q.name for q in queues], [f"{job_id}.md"])
        text = queues[0].read_text()
        lines = text.splitlines()
        headers = {ln.split(":", 1)[0]: ln.split(":", 1)[1].strip() for ln in lines[:6]}
        self.assertEqual(headers["cwd"], str(film.parent))
        self.assertEqual(headers["lane"], "devin")
        self.assertEqual(headers["where"], "sandbox")
        self.assertIn(":(exclude)*.mp4", headers["paths"])
        run = headers["run"]
        self.assertTrue(run.startswith("set -o pipefail"))
        self.assertIn("/tmp/pw", run)
        self.assertIn("command -v ffprobe", run)
        self.assertIn("apt-get install -y ffmpeg", run)
        self.assertIn("DEBIAN_FRONTEND=noninteractive", run)
        self.assertIn("</dev/null", run)
        self.assertIn("timeout 300 apt-get update", run)
        self.assertIn("timeout 300 apt-get install -y ffmpeg", run)
        self.assertNotIn("set +e", run)  # would switch errexit off for the whole run line
        self.assertIn("filmkit-ffmpeg-install.log", run)
        self.assertIn("PW=/tmp/pw/node_modules/playwright", run)
        self.assertIn("command -v google-chrome", run)
        self.assertIn("CHROME", run)
        self.assertIn("npx playwright install --with-deps chromium", run)
        self.assertIn("filmkit render film --preset final --res 1080p --where host", run)
        self.assertNotIn("\n", run)
        self.assertIn("out/final.mp4", headers["collect"])
        self.assertIn("REPORT.md", headers["collect"])
        self.assertEqual((film / "out" / "final.mp4").read_bytes(), b"MP4")
        self.assertEqual((film / "out" / "REPORT.md").read_bytes(), b"# report\n")

    def test_sandbox_poll_waits_for_status_and_failure_never_runs_host(self):
        film = make_film(self.d, w=1920, h=1080)
        job_id = "render-film-20261217-000000"
        swarm = self._fake_swarm([["06:00Z", "devin", job_id, "start"]])
        status = swarm / "STATUS.tsv"

        def finish(_seconds):
            with open(status, "a") as fh:
                fh.write("\t".join(["06:01Z", "devin", job_id, "ok", "no-change", "5s", f"{job_id}.devin.log"]) + "\n")

        with mock.patch.object(render.time, "sleep", side_effect=finish):
            kind, state, log = render.poll_status(swarm, job_id, interval=0, timeout=5)
        self.assertEqual((kind, state), ("ok", "ok"))
        self.assertEqual(log, swarm / "out" / f"{job_id}.devin.log")

        fail_swarm = self.d / "fail-swarm"
        (fail_swarm / "out").mkdir(parents=True)
        log = fail_swarm / "out" / f"{job_id}.devin.log"
        log.write_text("boom\n")
        (fail_swarm / "STATUS.tsv").write_text(
            "\t".join(["06:02Z", "devin", job_id, "fail rc=2", "no-change", "9s", log.name]) + "\n")
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, {"FILMKIT_SWARM_DIR": str(fail_swarm)}), \
             mock.patch.object(render, "_stamp", return_value="20261217-000000"), \
             contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = render.main([str(film), "--where", "sandbox", "--preset", "final", "--res", "1080p"])
        self.assertNotEqual(rc, 0)
        self.assertIn(str(log), out.getvalue() + err.getvalue())
        self.assertFalse((film / "out" / "final.mp4").exists())

    def test_sandbox_collect_keeps_nested_outputs_when_film_name_matches_out_subdir(self):
        make_film(self.d)
        film = self.d / "draft"
        (self.d / "film").rename(film)
        job_id = "render-draft-20261217-000000"
        swarm = self._fake_swarm(
            [["06:00Z", "devin", job_id, "ok"]],
            files={
                "draft/out/draft/draft.mp4": b"DRAFT",
                "draft/out/draft/REPORT.md": b"# draft\n",
                "draft/out/draft/checks.json": b"[]\n",
            })
        copied = render.collect_results(swarm, job_id, film)
        self.assertEqual((film / "out/draft/draft.mp4").read_bytes(), b"DRAFT")
        self.assertEqual((film / "out/draft/REPORT.md").read_bytes(), b"# draft\n")
        self.assertEqual((film / "out/draft/checks.json").read_bytes(), b"[]\n")
        self.assertFalse((film / "out/draft.mp4").exists())
        self.assertEqual(len(copied), 3)

    def test_sandbox_without_runner_fails_fast_and_writes_no_queue(self):
        film = make_film(self.d)
        empty = self.d / "empty-swarm"
        empty.mkdir()
        not_a_dir = self.d / "swarm-file"
        not_a_dir.write_text("x")
        for swarm in (self.d / "no-such-swarm", empty, not_a_dir):
            out, err = io.StringIO(), io.StringIO()
            with mock.patch.dict(os.environ, {"FILMKIT_SWARM_DIR": str(swarm), "FILMKIT_SWARM_TIMEOUT": "1"}), \
                 mock.patch.object(render.time, "sleep", side_effect=AssertionError("must not poll")), \
                 contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = render.main([str(film), "--where", "sandbox", "--preset", "draft"])
            self.assertEqual(rc, 1)
            self.assertIn("FILMKIT_SWARM_DIR", err.getvalue())
            self.assertIn("--where host", err.getvalue())
            self.assertNotIn("sandbox job:", out.getvalue())
            self.assertFalse((swarm / "queue").exists())


class Preflight(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = pathlib.Path(self.tmp.name)

    def test_clean_preflight_passes(self):
        film = make_film(self.d)
        spec = render.resolve_spec(film)
        with mock.patch.object(env, "doctor", return_value=ALL_OK):
            self.assertEqual(render.preflight(spec), [])

    def test_missing_tools_reported(self):
        film = make_film(self.d)
        spec = render.resolve_spec(film)
        rows = [(n, ok and n not in ("ffmpeg", "ffprobe", "playwright", "node"), d) for n, ok, d in ALL_OK]
        with mock.patch.object(env, "doctor", return_value=rows), \
             mock.patch.object(render.shutil, "which", return_value=None):
            errs = "\n".join(render.preflight(spec))
        self.assertIn("ffmpeg", errs)
        self.assertIn("ffprobe", errs)
        self.assertIn("playwright", errs)
        self.assertIn("node or bun", errs)

    def test_timeline_validation_error_reported(self):
        film = make_film(self.d)
        tl = json.loads((film / "timeline.json").read_text())
        tl["shots"][0]["draw"] = "shots/missing.js"
        (film / "timeline.json").write_text(json.dumps(tl))
        spec = render.resolve_spec(film)
        with mock.patch.object(env, "doctor", return_value=ALL_OK):
            errs = render.preflight(spec)
        self.assertTrue(any("file not found" in e for e in errs), errs)

    def test_unwritable_output_dir_reported(self):
        film = make_film(self.d, draw=False, render_sh=True)
        spec = render.resolve_spec(film)
        (film / "out").write_text("not a directory")
        with mock.patch.object(env, "doctor", return_value=ALL_OK):
            errs = render.preflight(spec)
        self.assertTrue(any("cannot create output dir" in e or "output dir not writable" in e for e in errs), errs)

    def test_missing_inter_font_fails_loudly_only_when_the_film_asks(self):
        ask = make_film(self.d / "ask")
        (ask / "shots" / "a.js").write_text((ask / "shots" / "a.js").read_text() + "\ng.font = '900 60px Inter, sans-serif';\n")
        spec = render.resolve_spec(ask)
        with mock.patch.object(env, "doctor", return_value=ALL_OK):   # ALL_OK has no inter row: missing
            errs = render.preflight(spec)
        self.assertTrue(any("Inter" in e for e in errs), errs)
        with mock.patch.object(env, "doctor", return_value=ALL_OK + [("inter", True, "/usr/share/fonts/opentype/inter/Inter.ttf")]):
            errs = render.preflight(spec)
        self.assertEqual(errs, [])
        quiet = make_film(self.d / "quiet")
        spec = render.resolve_spec(quiet)
        with mock.patch.object(env, "doctor", return_value=ALL_OK):
            errs = render.preflight(spec)
        self.assertEqual(errs, [])

    def test_inter_scan_does_not_read_outside_the_film(self):
        outside = self.d / "outside.js"
        outside.write_text("g.font = '900 60px Inter, sans-serif';\n")
        for name, libs in (("abs", [str(outside)]), ("rel", ["../outside.js"]), ("helper", [])):
            with self.subTest(name=name):
                film = make_film(self.d / name)
                (film / "manifest.json").write_text(json.dumps({"libs": libs, "helpers": ["../../outside"]}))
                if name == "helper":
                    (film / "shots" / "a.js").unlink()
                    (film / "shots" / "a.js").symlink_to(outside)
                spec = render.resolve_spec(film)
                with mock.patch.object(env, "doctor", return_value=ALL_OK):
                    errs = render.preflight(spec)
                self.assertFalse(any("Inter" in e for e in errs), errs)


def can_render():
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        return "ffmpeg/ffprobe missing"
    if not (shutil.which("node") or shutil.which("bun")):
        return "node/bun missing"
    chrome = os.environ.get("CHROME") or "/usr/bin/google-chrome"
    if not pathlib.Path(chrome).exists():
        return f"no browser at {chrome}"
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from pwskip import no_pw
    return no_pw()


SKIP = can_render()


@unittest.skipIf(SKIP, SKIP or "")
class FrameCount(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = pathlib.Path(self.tmp.name)

    def test_render_picture_and_frame_count_verification(self):
        film = make_film(self.d, w=160, h=90, fps=30, duration=2.0)
        spec = render.resolve_spec(film, preset="final", jobs=1)
        self.assertEqual(spec.frames, 60)
        render.prep(spec)
        rows = render.render_picture(spec)
        by_name = {n: (ok, detail) for n, ok, detail in rows}
        self.assertTrue(by_name["frames"][0], by_name["frames"][1])
        self.assertIn("60 frames", by_name["frames"][1])
        self.assertTrue(by_name["video"][0], by_name["video"][1])
        self.assertTrue(by_name["duration"][0], by_name["duration"][1])
        # wrong expected count fails the frame assertion
        bad = dataclasses.replace(spec, frames=59)
        bad_rows = {n: (ok, detail) for n, ok, detail in render.verify_output(bad, spec.raw)}
        self.assertFalse(bad_rows["frames"][0])
        self.assertIn("expected 59", bad_rows["frames"][1])
        # missing file is a clean failure row
        missing = {n: ok for n, ok, _ in render.verify_output(spec, film / "out" / "missing.mp4")}
        self.assertFalse(missing["file"])

    def test_main_final_end_to_end(self):
        film = make_film(self.d, w=160, h=90, fps=30, duration=2.0)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = render.main([str(film), "--preset", "final", "--jobs", "1"])
        self.assertEqual(rc, 0, out.getvalue() + err.getvalue())
        self.assertTrue((film / "out" / "final.mp4").is_file())
        self.assertTrue((film / "out" / "final_720p.mp4").is_file())
        self.assertTrue((film / "out" / "poster.jpg").is_file())
        self.assertTrue((film / "REPORT.md").is_file())
        checks = json.loads((film / "review" / "checks.json").read_text())
        rows = {n: (ok, detail) for n, ok, detail in checks}
        self.assertTrue(rows["frames"][0], rows["frames"][1])
        self.assertEqual(rows["frames"][1], "60 frames (expected 60 at 30fps)")
        log = (film / "out" / "renders.log").read_text()
        self.assertIn("60 frames", log)

    def test_silent_audio_events_render_without_an_audio_stream(self):
        from filmkit import check
        film = make_film(self.d, w=160, h=90, fps=30, duration=2.0)
        (film / "audio").mkdir()
        (film / "audio" / "events.json").write_text("[]")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = render.main([str(film), "--preset", "final", "--jobs", "1"])
        self.assertEqual(rc, 0, out.getvalue() + err.getvalue())
        p = check.probe(film / "out" / "final.mp4")
        self.assertIsNotNone(p)
        self.assertEqual(p["video_codec"], "h264")
        self.assertIsNone(p["audio_codec"], out.getvalue() + err.getvalue())


class JobsDefault(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_default_jobs_capped_at_the_cpu_count(self):
        film = make_film(pathlib.Path(self.tmp.name))
        s = render.resolve_spec(film)
        cap = min(3, max(1, os.cpu_count() or 1))
        self.assertEqual(s.jobs, cap)
        self.assertEqual(s.jobs, render._default_jobs())

    def test_explicit_jobs_still_overrides(self):
        film = make_film(pathlib.Path(self.tmp.name))
        self.assertEqual(render.resolve_spec(film, jobs=7).jobs, 7)
        self.assertEqual(render.resolve_spec(film, jobs=1).jobs, 1)


if __name__ == "__main__":
    unittest.main()
