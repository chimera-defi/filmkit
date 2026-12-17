"""filmkit render: spec resolution, preflight errors, frame-count verification on a tiny synthetic timeline."""
import contextlib, dataclasses, io, json, os, pathlib, shutil, sys, tempfile, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import env, render, styles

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

    def test_sandbox_main_not_yet_wired(self):
        film = make_film(self.d)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = render.main([str(film), "--where", "sandbox"])
        self.assertEqual(rc, 2)
        self.assertIn("not yet wired", out.getvalue())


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


if __name__ == "__main__":
    unittest.main()
