"""Plugin manifests, SKILL frontmatter and the Lantern example (offline). Manifest idea from makevoid/claude-make-an-anime, MIT."""
import json, pathlib, re, shutil, subprocess, sys, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from filmkit import make

def load(rel): return json.loads((ROOT / rel).read_text())

class Package(unittest.TestCase):
    def test_manifests_and_version(self):
        plugin = load(".claude-plugin/plugin.json"); load(".claude-plugin/marketplace.json")
        ver = re.search(r'(?m)^version\s*=\s*"([^"]+)"', (ROOT / "pyproject.toml").read_text())[1]
        self.assertEqual(plugin["version"], ver)

    def test_skills_paths(self):
        for p in load(".claude-plugin/plugin.json")["skills"]:
            d = ROOT / p
            self.assertTrue(d.is_dir() and list(d.glob("*/SKILL.md")) or (d / "SKILL.md").is_file(), p)

    def test_frontmatter(self):
        fm = (ROOT / "skills/code-animation/SKILL.md").read_text().split("---")[1]
        for k in ("license:", "compatibility:"): self.assertRegex(fm, r"(?m)^" + k)

    def test_clean_install_copy(self):
        with tempfile.TemporaryDirectory() as t:
            dst = pathlib.Path(t) / "kit"
            # Stage the plugin and its runtime without copying unrelated checkout artifacts.
            for directory in (".claude-plugin", "skills", "filmkit"):
                shutil.copytree(ROOT / directory, dst / directory, ignore=shutil.ignore_patterns("__pycache__"))
            plugin = json.loads((dst / ".claude-plugin/plugin.json").read_text())
            json.loads((dst / ".claude-plugin/marketplace.json").read_text())
            names = set()
            for p in plugin["skills"]:
                d = dst / p
                dirs = [d] if (d / "SKILL.md").is_file() else sorted(x.parent for x in d.glob("*/SKILL.md"))
                self.assertTrue(dirs, p)
                for sd in dirs:
                    m = re.match(r"---\n(.*?)\n---", (sd / "SKILL.md").read_text(), re.S)
                    self.assertTrue(m, sd)
                    self.assertRegex(m[1], r"(?m)^name:\s*\S")
                    self.assertRegex(m[1], r"(?m)^description:\s*\S")
                    names.add(sd.name)
            self.assertEqual(names, {"code-animation", "cinematic-grammar"})
            r = subprocess.run([sys.executable, "-m", "filmkit", "doctor"], cwd=dst, capture_output=True, text=True)
            self.assertIn(r.returncode, (0, 1), r.stderr)
            self.assertNotIn("Traceback", r.stderr)
            self.assertIn("playwright", r.stdout)

    def test_lantern_example(self):
        plan = load("examples/lantern/plan.json"); plan.pop("_doc")
        self.assertEqual(make.parse_brief((ROOT / "examples/lantern/brief.md").read_text()), plan)
        self.assertEqual(make.check_plan(plan), [])

if __name__ == "__main__": unittest.main()
