"""The kit names no film, cut number or host path outside CHANGELOG.md and examples/ (examples/ is checked for host paths only; this file holds the patterns, so it is skipped).
An example's end-card credit file (credits.md, credits.js or credits_lines.json under examples/) may name the exact domain chimericlabs.xyz.
The other exception: in README rows that link to a page made with the kit (`| [name](https://<site>/research/<slug>/) | text |`),
the link, its name and "Ghibli-style" are allowed; the rest of the row is still scanned."""
import pathlib, re, subprocess, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
BANNED = re.compile(r"(?i)ghibli|\bastra\b|\bcuts?[ _-]?(?:[5-9]|1[0-9])\b(?! ?(?:s|sec|secs|seconds)\b)"
                    r"|/home/|/Users/|/tmp/claude-|~/workspace|~/.config/crss|~/agent-memory|kit-oneshot|kit-film|chimericlabs|CUT10_WORK|boy_close|duskboy|\b--model\s+fable\b")
HOST = re.compile(r"/home/|/Users/|/tmp/claude-|~/workspace|chimericlabs|CUT10_WORK")  # example films may name themselves and their builder model, never a host path
CREDIT_FILES = {"credits.md", "credits.js", "credits_lines.json"}  # end-card credit files in examples/
SITE = re.compile(r"(?<![\w.%-])chimericlabs\.xyz(?![\w%-]|\.\w)")  # the exact domain, not a sub- or look-alike domain
SHOWCASE = re.compile(r"^\| \[[^\]]+\]\(https://chimericlabs\.xyz/research/[a-z0-9-]+/\) \| [^|]+ \|$")


END_CARD_FILES = {"README.md", "BOOT.md", "HOST.md", "QUICKSTART.md", "docs/LESSONS.md", "skills/film-reach/SKILL.md", "filmkit/helpers/endcard.js", "tests/endcard.test.js", "tests/test_endcard_site.py", "examples/tools_v2/X_POST.md", "examples/whale_cloud/index.html"}


class TestGeneric(unittest.TestCase):
    def test_no_film_names_or_host_paths(self):
        files = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).split("\n")
        hits = []
        for f in files:
            if not f or f in ("CHANGELOG.md", "tests/test_generic.py"): continue
            try: text = (ROOT / f).read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError): continue
            for n, line in enumerate(text.split("\n"), 1):
                if f == "README.md" and SHOWCASE.match(line.strip()): line = re.sub(r"\[(?:[^\]]*ghibli[^\]]*)\]|https://chimericlabs\.xyz/research/[a-z0-9-]+/|(?i:\bghibli-style\b)", "", line, flags=re.I)
                if f.startswith("examples/") and pathlib.PurePath(f).name in CREDIT_FILES: line = SITE.sub("", line)  # an example's end-card credit file may name the site
                if f in END_CARD_FILES: line = SITE.sub("", line)  # the standard end card shows the site, so the files that document and test it name it
                if (HOST if f.startswith("examples/") else BANNED).search(line): hits.append(f"{f}:{n}: {line.strip()[:100]}")
        self.assertEqual(hits, [], "film-specific text:\n" + "\n".join(hits))


    def test_credit_file_exception_is_exact_domain(self):
        ok = ['"chimericlabs.xyz/research/filmkit"', "see chimericlabs.xyz, then"]
        bad = ["chimericlabs.xyz.evil.com", "notchimericlabs.xyz", "sub.chimericlabs.xyz", "https://chimericlabs.xyz%2eevil.com/c", "/home/a chimericlabs.xyz"]
        for s in ok: self.assertIsNone(HOST.search(SITE.sub("", s)), s)
        for s in bad: self.assertIsNotNone(HOST.search(SITE.sub("", s)), s)


if __name__ == "__main__":
    unittest.main()
