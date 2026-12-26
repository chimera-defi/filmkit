"""Every relative link in tracked Markdown files resolves to tracked repo content."""
import os
import pathlib
import re
import subprocess
import unittest
from urllib.parse import unquote

ROOT = pathlib.Path(__file__).resolve().parents[1]
LINK = re.compile(r'!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^)\s]+))(?:\s+["\'][^"\']*["\'])?\s*\)')
REF = re.compile(r'^\s{0,3}\[[^\]]+\]:\s*(?:<([^>]+)>|(\S+))', re.M)
FENCE = re.compile(r'^\s*(```|~~~)')
SCHEME = re.compile(r'^[a-zA-Z][a-zA-Z0-9+.-]*:')


def tracked_files():
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True
    ).stdout.decode()
    return {p for p in out.split("\0") if p}


def links_in(text):
    fenced = False
    kept = []
    for line in text.splitlines():
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            kept.append(line)
    body = "\n".join(kept)
    for m in [*LINK.finditer(body), *REF.finditer(body)]:
        yield m.group(1) or m.group(2)


def broken_links(root, tracked):
    dirs = set()
    for f in tracked:
        parts = f.split("/")
        for i in range(1, len(parts)):
            dirs.add("/".join(parts[:i]))
    broken = []
    for md in sorted(f for f in tracked if f.endswith(".md")):
        path = root / md
        if not path.exists():
            continue
        for raw in links_in(path.read_text(encoding="utf-8", errors="replace")):
            target = unquote(raw.strip())
            if not target or target.startswith("#") or SCHEME.match(target):
                continue
            rel = target.split("#", 1)[0].split("?", 1)[0]
            if not rel:
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(md), rel))
            if resolved.startswith(("..", "/")) or (
                resolved not in tracked and resolved not in dirs
            ):
                broken.append((md, raw))
    return broken


class TestMarkdownLinks(unittest.TestCase):
    def test_all_relative_links_resolve(self):
        tracked = tracked_files()
        broken = broken_links(ROOT, tracked)
        self.assertEqual(broken, [], f"broken Markdown links: {broken}")
