"""filmkit glsl list/add on a fake glsl-studies tree (no network), and the "glsl" helper in the browser."""
import json, os, pathlib, subprocess, sys, tempfile, unittest
from unittest import mock
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tests"))
from filmkit import glsl_studies as G

FRAG = """#version 300 es
// Fake study
// Credits: https://github.com/gokayfem/glsl-studies/blob/main/credit.md#shader-print-lib-07-fake-wash
precision highp float;
uniform vec2 uResolution;
uniform float uOpen, uTime;
out vec4 fragColor;
void main(){ vec2 p = gl_FragCoord.xy / uResolution; fragColor = vec4(p.x, uOpen, 0.25, 1.); }
"""


def fake_tree(d):
    (d / "print/lib").mkdir(parents=True); (d / "sculpt/lib").mkdir(parents=True); (d / "previews/print").mkdir(parents=True)
    (d / "print/lib/07_fake_wash.glsl").write_text(FRAG)
    (d / "sculpt/lib/01_module.glsl").write_text("float f(){return 1.;}\n")
    (d / "LICENSE").write_text("MIT License\n\nCopyright (c) 2026 Test Author\n")
    (d / "THIRD_PARTY_NOTICES.md").write_text("# Notices\n\nSee [credit.md](credit.md).\n")
    (d / "credit.md").write_text("# Credits\n\n#### Shader `print-lib-07-fake-wash`\n\n- **Study** [Fake](print/lib/07_fake_wash.glsl)"
                                 " · [formula](#distance-formulas) · [mail](mailto:a@b.c)\n\n#### Shader `print-lib-08-other`\n\n- other\n")


class Cli(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = pathlib.Path(self.t.name)
        self.src = self.d / "studies"; fake_tree(self.src); self.film = self.d / "film"
        self.env = {**os.environ, "FILMKIT_GLSL_STUDIES": str(self.src)}
    def tearDown(self): self.t.cleanup()
    def run_cli(self, *a):
        return subprocess.run([sys.executable, "-m", "filmkit", "glsl", *map(str, a)], cwd=ROOT, env=self.env,
                              capture_output=True, text=True)

    def test_list_shows_standalone_with_uniforms(self):
        r = self.run_cli("list"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("print/07_fake_wash\tuOpen uTime", r.stdout); self.assertNotIn("sculpt", r.stdout)

    def test_list_accepts_a_module_collection(self):  # only add needs the standalone check
        r = self.run_cli("list", "sculpt"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sculpt/01_module\t-", r.stdout)

    def test_add_copies_shader_and_notice_with_pinned_links(self):
        r = self.run_cli("add", self.film, "print/7"); self.assertEqual(r.returncode, 0, r.stderr)
        g = self.film / "glsl"; self.assertEqual((g / "print_07_fake_wash.glsl").read_text(), FRAG)
        n = (g / "NOTICE.md").read_text()
        self.assertIn("Copyright (c) 2026 Test Author", n); self.assertIn("# Notices", n)
        self.assertIn(f"blob/{G.SHA}/print/lib/07_fake_wash.glsl", n)             # relative link made absolute
        self.assertIn(f"blob/{G.SHA}/credit.md#distance-formulas", n)
        self.assertIn(f"blob/{G.SHA}/credit.md)", n)                               # notices' own link too
        self.assertIn("](mailto:a@b.c)", n)
        self.assertNotIn("print-lib-08-other", n)                                  # only this study's credit entry
        self.run_cli("add", self.film, "print/07_fake_wash")                       # same study again: one entry
        self.assertEqual((g / "NOTICE.md").read_text().count("# print_07_fake_wash.glsl\n"), 1)

    def test_add_refuses_modules_and_unknown(self):
        self.assertIn("not a standalone", self.run_cli("add", self.film, "sculpt/1").stderr)
        self.assertIn("0 matches", self.run_cli("add", self.film, "print/99").stderr)

    def test_add_refuses_a_checkout_off_the_pin(self):  # it would copy code the NOTICE attributes to SHA
        for c in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", str(self.src), *c], check=True)
        r = self.run_cli("add", self.film, "print/7")
        self.assertNotEqual(r.returncode, 0); self.assertIn("not the pinned commit", r.stderr)
        self.assertFalse((self.film / "glsl").exists())

    def test_add_refuses_a_study_without_credit(self):
        f = self.src / "print/lib/07_fake_wash.glsl"; f.write_text(FRAG.replace("credit.md#shader-", "x#"))
        r = self.run_cli("add", self.film, "print/7")
        self.assertIn("without attribution", r.stderr); self.assertFalse((self.film / "glsl").exists())

    def test_missing_tree_says_fetch(self):
        self.env["FILMKIT_GLSL_STUDIES"] = str(self.d / "none")
        self.assertIn("filmkit glsl fetch", self.run_cli("list").stderr)

    def test_add_does_not_follow_symlinks(self):
        (self.film / "glsl").mkdir(parents=True)
        victim = self.d / "victim.txt"; victim.write_text("KEEP")
        os.symlink(victim, self.film / "glsl/print_07_fake_wash.glsl")
        os.symlink(victim, self.film / "glsl/NOTICE.md")
        r = self.run_cli("add", self.film, "print/7")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(victim.read_text(), "KEEP")
        self.assertFalse((self.film / "glsl/print_07_fake_wash.glsl").is_symlink())
        self.assertFalse((self.film / "glsl/NOTICE.md").is_symlink())
        self.assertEqual((self.film / "glsl/print_07_fake_wash.glsl").read_text(), FRAG)

    def test_add_refuses_symlinked_glsl_dir(self):
        outside = self.d / "outside"; outside.mkdir()
        self.film.mkdir(); (self.film / "glsl").symlink_to(outside)
        r = self.run_cli("add", self.film, "print/7")
        self.assertNotEqual(r.returncode, 0); self.assertIn("symlinked glsl dir", r.stderr)
        self.assertEqual(list(outside.iterdir()), [])

    def test_add_refuses_modified_tracked_input_at_the_pin(self):
        for c in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", str(self.src), *c], check=True)
        pin = subprocess.check_output(["git", "-C", str(self.src), "rev-parse", "HEAD"], text=True).strip()
        (self.src / "print/lib/07_fake_wash.glsl").write_text(FRAG + "// tampered\n")
        orig, oldenv = G.SHA, os.environ.get("FILMKIT_GLSL_STUDIES")
        try:
            G.SHA = pin
            os.environ["FILMKIT_GLSL_STUDIES"] = str(self.src)
            with self.assertRaises(SystemExit) as cm:
                G.add(self.film, "print/7")
        finally:
            G.SHA = orig
            if oldenv is None: os.environ.pop("FILMKIT_GLSL_STUDIES", None)
            else: os.environ["FILMKIT_GLSL_STUDIES"] = oldenv
        self.assertIn("modified inputs", str(cm.exception.code))
        self.assertFalse((self.film / "glsl").exists())


class Fetch(unittest.TestCase):  # the guards run before any git command can touch the network
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.cache = pathlib.Path(self.t.name) / "cache"
        self.env = mock.patch.dict(os.environ, {"FILMKIT_GLSL_STUDIES": str(self.cache)}); self.env.start()
    def tearDown(self):
        self.env.stop(); self.t.cleanup()

    def test_fetch_refuses_a_non_checkout_directory(self):
        self.cache.mkdir(); (self.cache / "keep.txt").write_text("x")
        run = mock.Mock()
        with mock.patch.object(G.subprocess, "run", run):
            with self.assertRaises(SystemExit) as cm:
                G.fetch()
        self.assertIn("not a cache checkout", str(cm.exception.code))
        run.assert_not_called()
        self.assertEqual((self.cache / "keep.txt").read_text(), "x")

    def test_fetch_refuses_a_path_that_is_not_a_directory(self):
        self.cache.write_text("x")
        with self.assertRaises(SystemExit) as cm:
            G.fetch()
        self.assertIn("not a directory", str(cm.exception.code))

    def test_fetch_clones_the_pin_into_an_empty_directory(self):
        self.cache.mkdir()
        calls = []
        def fake_run(cmd, **kw):
            calls.append(cmd[3:]); return subprocess.CompletedProcess(cmd, 0, "", "")
        with mock.patch.object(G.subprocess, "run", side_effect=fake_run), \
                mock.patch.object(G, "head", return_value=G.SHA):
            self.assertEqual(G.fetch(), self.cache)
        self.assertEqual([c[0] for c in calls], ["init", "remote", "fetch", "checkout"])
        self.assertEqual(calls[2], ["fetch", "-q", "--depth", "1", "origin", G.SHA])


class Helper(unittest.TestCase):  # FK.glsl draws a shader into the frame, passes uniforms, and fails loudly
    def setUp(self):
        from pwskip import no_pw
        why = no_pw()
        if why: self.skipTest(why)
        self.t = tempfile.TemporaryDirectory(); self.p = pathlib.Path(self.t.name)
        (self.p / "glsl").mkdir(); (self.p / "shots").mkdir()
        (self.p / "glsl/a.glsl").write_text(FRAG)
        (self.p / "manifest.json").write_text(json.dumps({"helpers": ["glsl"]}))
        (self.p / "timeline.json").write_text(json.dumps({"fps": 30, "w": 64, "h": 32, "duration": 1,
            "shots": [{"id": "s", "start": 0, "end": 1, "draw": "shots/s.js", "in": {"type": "cut"}}]}))
    def tearDown(self): self.t.cleanup()
    def still(self, shader):
        (self.p / "shots/s.js").write_text(
            f"(() => {{ const S = FK.glsl('glsl/{shader}'); FK.shot({{id: 's', assets: [], draw(g, t) {{"
            " S.draw(g, t, {u: {uOpen: 1}}); }}); })();")
        out = self.p / "o.png"
        r = subprocess.run(["node", str(ROOT / "filmkit/canvas/render.js"), "--project", str(self.p), "--still", str(out),
                            "--t", "0.5"], capture_output=True, text=True, timeout=120)
        return r, out

    def test_draws_with_uniforms(self):
        r, out = self.still("a.glsl"); self.assertEqual(r.returncode, 0, r.stderr)
        im = Image.open(out).convert("RGB"); left, right = im.getpixel((2, 16)), im.getpixel((61, 16))
        self.assertGreater(left[1], 230); self.assertGreater(right[0] - left[0], 180)  # uOpen=1 in green, x ramp in red

    def test_bad_shader_fails_the_render(self):
        (self.p / "glsl/bad.glsl").write_text(FRAG.replace("fragColor = ", "fragColor = nope + "))
        r, out = self.still("bad.glsl"); self.assertNotEqual(r.returncode, 0)
        self.assertIn("does not compile", r.stderr)

    def test_link_error_keeps_the_gl_log(self):
        script = """
const fs = require('fs'), FK = require(process.cwd() + '/filmkit/canvas/core.js');
global.window = { FK };
let alive = true;
const gl = {
  VERTEX_SHADER: 1, FRAGMENT_SHADER: 2, COMPILE_STATUS: 3, LINK_STATUS: 4,
  createShader: () => ({}), shaderSource() {}, compileShader() {}, getShaderParameter: () => true,
  createProgram: () => ({}), attachShader() {}, linkProgram() {}, deleteShader() {},
  getProgramParameter: () => false, getProgramInfoLog: () => alive ? 'broken varying' : null,
  deleteProgram: () => { alive = false; },
};
FK.mk = () => ({ width: 1, height: 1, getContext: () => gl });
new Function(fs.readFileSync(process.cwd() + '/filmkit/helpers/glsl.js', 'utf8'))();
try { FK.glsl('x', 'src').draw({}, 0); process.exit(2); }
catch (e) { if (!e.message.includes('broken varying')) { console.error(e.message); process.exit(1); } }
"""
        r = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr or r.stdout)


if __name__ == "__main__":
    unittest.main()
