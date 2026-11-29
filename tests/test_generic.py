"""The kit names no film, cut number or host path outside CHANGELOG.md (this file holds the patterns, so it is skipped)."""
import pathlib, re, subprocess, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
BANNED = re.compile(r"(?i)ghibli|\bastra\b|\bcuts?[ _-]?(?:[5-9]|1[0-9])\b(?! ?(?:s|sec|secs|seconds)\b)"
                    r"|/home/|/Users/|/tmp/claude-|~/workspace|kit-oneshot|kit-film|chimericlabs|CUT10_WORK|boy_close|duskboy")


class TestGeneric(unittest.TestCase):
    def test_no_film_names_or_host_paths(self):
        files = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).split("\n")
        hits = []
        for f in files:
            if not f or f in ("CHANGELOG.md", "tests/test_generic.py"): continue
            try: text = (ROOT / f).read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError): continue
            for n, line in enumerate(text.split("\n"), 1):
                if BANNED.search(line): hits.append(f"{f}:{n}: {line.strip()[:100]}")
        self.assertEqual(hits, [], "film-specific text:\n" + "\n".join(hits))


if __name__ == "__main__":
    unittest.main()
