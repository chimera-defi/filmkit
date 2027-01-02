"""filmkit.port: rename table and CLI (offline)."""
import pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import port


class PortRules(unittest.TestCase):
    def test_rename_table_and_wrapper_options(self):
        src = """(() => {
  SHOTS.register({ id: 'a', draw(g, t) {
    const p = L.plate('art/scene.png', { x: 0, y: 0 });
    L.cue('hit'); L.img('boat'); L.cyc('walk');
    L.clip.breathe(g, 'take', P, box, t);
    L.clip.lock = true;
    L.splash.ring(g, x, y, 1, t);
    L.glints(g, P, r, t);
    L.train3d.make(cam);
    L.rig.part(g, 'arm', t);
    L.motes(g, t, { n: 10 });
    Rail.make({ steps: [] });
    const s = L.shot;
    return L.water(g, t) + s;
  }});
})();
"""
        out = port.port(src)
        for want in ("FK.shot({", "FK.at('hit')", "FK.need('boat')", "FK.need('walk')",
                     "FK.clipfx.breathe(", "FK.lock = true", "FK.surf.ring(", "FK.surf.glints(",
                     "FK.vehicle.make(cam)", "FK.rig.cut(", "FK.motes(g, t, { soft: true,  n: 10 })",
                     "FK.rail({", "const s = FK.shotNow", "FK.water(g, t)"):
            self.assertIn(want, out)
        self.assertIn("FK.plate('art/scene.png', { free: true,  x: 0, y: 0 })", out)
        for gone in ("L.", "SHOTS.register", "FK.splashes", "FK.clipfx.lock"):
            self.assertNotIn(gone, out)

    def test_wrapper_options_added_without_object_literal(self):
        out = port.port("L.plate('art/a.png'); L.motes(g, t); L.plate('b.png', { x: 1 }); L.motes(g, t, { n: 2 });")
        self.assertIn("FK.plate('art/a.png', { free: true })", out)
        self.assertIn("FK.motes(g, t, { soft: true })", out)
        self.assertIn("FK.plate('b.png', { free: true,  x: 1 })", out)
        self.assertIn("FK.motes(g, t, { soft: true,  n: 2 })", out)
        trail = port.port("L.plate('a.png',); L.motes(g, t,);")
        self.assertIn("FK.plate('a.png', { free: true });", trail)
        self.assertIn("FK.motes(g, t, { soft: true });", trail)
        self.assertNotIn(",,", trail)

    def test_wrapper_options_do_not_cross_strings_or_calls(self):
        out = port.port("const p = L.plate(`art/${name}.png`);\nconst q = L.plate(asset('a.png'))\nconst o = { x: 1 };\nconst m = L.motes(g, t, r || { n: 2 });\n")
        self.assertIn("FK.plate(`art/${name}.png`)", out)
        self.assertNotIn("free: true,  x", out)
        self.assertIn("const o = { x: 1 };", out)
        self.assertIn("FK.motes(g, t, r || { n: 2 })", out)

    def test_leaves_strings_comments_and_template_text_alone(self):
        src = "const s = 'L.cue and L.shot'; // L.rig.part(g)\nconst t = `L.cue ${L.cue('x')} ${L.plate('a.png')}`;\n"
        out = port.port(src)
        self.assertIn("'L.cue and L.shot'", out)
        self.assertIn("// L.rig.part(g)", out)
        self.assertIn("`L.cue ${FK.at('x')} ${FK.plate('a.png', { free: true })}`", out)

    def test_leaves_regex_literals_alone(self):
        src = "const r = /L\\.cue/g; const d = a / L.b / 2; const t = `L.cue ${L.cue('x')}`;\n"
        out = port.port(src)
        self.assertIn("/L\\.cue/g", out)
        self.assertIn("a / FK.b / 2", out)
        self.assertIn("`L.cue ${FK.at('x')}`", out)

    def test_bare_L_and_kit_names(self):
        self.assertEqual(port.port("const a = L; use(L); 'L'"), "const a = FK; use(FK); 'L'")
        names = port.kit_names()
        self.assertTrue({"shot", "need", "at", "surf", "clipfx"}.issubset(names))


class PortCli(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = pathlib.Path(self.t.name)

    def tearDown(self):
        self.t.cleanup()

    def run_cli(self, *a):
        return subprocess.run([sys.executable, "-m", "filmkit.port", *map(str, a)], cwd=ROOT,
                              capture_output=True, text=True)

    def test_ports_file_and_reports_unknown_names(self):
        src = self.d / "shot.js"
        src.write_text("SHOTS.register({ id: 's', draw(g, t) { L.cue('hit'); L.filmOnly(L.x); } });\n")
        out = self.d / "shots"
        r = self.run_cli(src, "--into", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (out / "shot.js").read_text()
        self.assertIn("FK.shot(", text); self.assertIn("FK.at('hit')", text)
        self.assertIn("not in kit: filmOnly", r.stdout)

    def test_lib_flag_and_refusal(self):
        lib = self.d / "lib.js"
        lib.write_text("window.helper = (g) => L.cue('x');\n")
        out = self.d / "libs"
        r = self.run_cli("--lib", lib, "--into", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("FK.at('x')", (out / "lib.js").read_text())

        bad = self.d / "bad.js"
        bad.write_text("const FK = 1; L.cue('x');\n")
        r = self.run_cli(bad, "--into", self.d / "badout")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("already uses the name FK", r.stderr)
        self.assertFalse((self.d / "badout" / "bad.js").exists())

    def test_fk_in_string_or_comment_does_not_refuse(self):
        src = self.d / "shot.js"
        src.write_text("// old FK note\nconst tag = 'FK';\nL.cue('x');\n")
        out = self.d / "shots"
        r = self.run_cli(src, "--into", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("FK.at('x')", (out / "shot.js").read_text())

    def test_usage_without_into(self):
        r = self.run_cli(self.d / "x.js")
        self.assertNotEqual(r.returncode, 0)
        r = self.run_cli(self.d / "x.js", "--into")
        self.assertNotEqual(r.returncode, 0)

    def test_refuses_overwrite_collision_and_into_source(self):
        src = self.d / "shot.js"
        src.write_text("L.cue('x');\n")
        out = self.d / "shots"
        out.mkdir()
        dest = out / "shot.js"
        dest.write_text("USER\n")
        r = self.run_cli(src, "--into", out)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("refusing", r.stderr)
        self.assertEqual(dest.read_text(), "USER\n")
        dest.unlink()

        (self.d / "a").mkdir(); (self.d / "b").mkdir()
        (self.d / "a" / "same.js").write_text("L.cue('a');\n")
        (self.d / "b" / "same.js").write_text("L.cue('b');\n")
        out2 = self.d / "out2"
        r = self.run_cli(self.d / "a" / "same.js", self.d / "b" / "same.js", "--into", out2)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(out2.exists())

        orig = self.d / "orig.js"
        orig.write_text("L.cue('orig');\n")
        r = self.run_cli(orig, "--into", self.d)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(orig.read_text(), "L.cue('orig');\n")

    def test_replaces_symlink_destination(self):
        src = self.d / "shot.js"
        src.write_text("L.cue('x');\n")
        out = self.d / "shots"
        out.mkdir()
        target = self.d / "target.js"
        target.write_text("TARGET\n")
        link = out / "shot.js"
        link.symlink_to(target)
        r = self.run_cli(src, "--into", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(link.is_symlink())
        self.assertIn("FK.at", link.read_text())
        self.assertEqual(target.read_text(), "TARGET\n")
        dangling = out / "d.js"
        dangling.symlink_to(self.d / "missing.js")
        (self.d / "d.js").write_text("L.cue('d');\n")
        r = self.run_cli(self.d / "d.js", "--into", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(dangling.is_symlink())
        self.assertIn("FK.at", dangling.read_text())
        self.assertFalse((self.d / "missing.js").exists())

    def test_requires_a_file(self):
        out = self.d / "out"
        r = self.run_cli("--into", out, "--lib")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
