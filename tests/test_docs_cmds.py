"""Documented filmkit subcommands and flags exist in the CLI (README, AGENTS, recipes, docs)."""
import os, pathlib, re, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", ROOT / "AGENTS.md", *sorted((ROOT / "recipes").glob("*.md")), *sorted((ROOT / "docs").glob("*.md"))]
MAIN_SRC = (ROOT / "filmkit" / "__main__.py").read_text()
MAIN_CMDS = set(re.findall(r'a\[:1\] == \["([a-z]+)"\]', MAIN_SRC)) | {"new", "repoint"}
NESTED = {
    "image": {"fetch", "dots", "sculpt-stills", "gen", "edit", "key", "finish", "paint-scene", "crop-review", "repaint"},
    "glsl": {"fetch", "list", "add"},
    "shader": {"fetch", "list", "search", "bundle"},
    "gen.media": {"still", "clip", "music", "collect"},
}
MODULE_FILES = {
    "filmkit": ["filmkit/__main__.py"], "filmkit.make": ["filmkit/make.py"], "filmkit.render": ["filmkit/render.py"],
    "filmkit.loop": ["filmkit/loop.py"], "filmkit.blocking": ["filmkit/blocking.py"],
    "filmkit.review.sheets": ["filmkit/review/sheets.py"], "filmkit.check": ["filmkit/check.py"],
    "filmkit.review.scan": ["filmkit/review/scan.py"], "filmkit.tier": ["filmkit/tier.py"],
    "filmkit.env": ["filmkit/env.py"], "filmkit.shader_skills": ["filmkit/shader_skills.py"],
    "filmkit.glsl_studies": ["filmkit/glsl_studies.py"], "filmkit.clean": ["filmkit/clean.py"],
    "filmkit.importart": ["filmkit/importart.py"], "filmkit.image": ["filmkit/image/__init__.py", "filmkit/image_cli.py"],
    "filmkit.image_cli": ["filmkit/image_cli.py"], "filmkit.gen.chatgpt": ["filmkit/gen/chatgpt.py"],
    "filmkit.gen.flow": ["filmkit/gen/flow.py"], "filmkit.gen.media": ["filmkit/gen/media.py"],
    "filmkit.gen.route": ["filmkit/gen/route.py"], "filmkit.cut.cells": ["filmkit/cut/cells.py"],
    "filmkit.cut.music": ["filmkit/cut/music.py"], "filmkit.cut.render": ["filmkit/cut/render.py"],
    "filmkit.cut.seam": ["filmkit/cut/seam.py"], "filmkit.cut.loud": ["filmkit/cut/loud.py"],
    "filmkit.review.strip": ["filmkit/review/strip.py"], "filmkit.review.same": ["filmkit/review/same.py"],
    "filmkit.review.align": ["filmkit/review/align.py"], "filmkit.review.drift": ["filmkit/review/drift.py"],
    "filmkit.review.blind": ["filmkit/review/blind.py"], "filmkit.review.pops": ["filmkit/review/pops.py"],
    "filmkit.review.continuity": ["filmkit/review/continuity.py"], "filmkit.review.cues": ["filmkit/review/cues.py"],
    "filmkit.review.camcheck": ["filmkit/review/camcheck.py"], "filmkit.looks_fx": ["filmkit/looks_fx.py"],
    "filmkit.port": ["filmkit/port.py"], "filmkit.timeline": ["filmkit/timeline.py"],
    "filmkit.judges.cli_judge": ["filmkit/judges/cli_judge.py"],
    "filmkit.styles.vox_map.build": ["filmkit/styles/vox_map/build.py"],
}
MAIN_MODULES = {
    "new": "filmkit", "repoint": "filmkit", "import": "filmkit.importart", "image": "filmkit.image",
    "make": "filmkit.make", "render": "filmkit.render", "loop": "filmkit.loop", "blocking": "filmkit.blocking",
    "sheet": "filmkit.review.sheets", "frames": "filmkit.review.sheets", "ratchet": "filmkit.review.sheets",
    "facts": "filmkit.check", "scan": "filmkit.review.scan", "tier": "filmkit.tier", "doctor": "filmkit.env",
    "pw": "filmkit.env", "shader": "filmkit.shader_skills", "glsl": "filmkit.glsl_studies", "clean": "filmkit.clean",
}
SHORTHAND = {
    "image": ("filmkit", ["image"]), "glsl": ("filmkit", ["glsl"]), "shader": ("filmkit", ["shader"]),
    "cells": ("filmkit.cut.cells", []), "continuity": ("filmkit.review.continuity", []),
    "looks_fx": ("filmkit.looks_fx", []), "port": ("filmkit.port", []),
}
for _m in ("cut.cells", "cut.music", "cut.seam", "cut.render", "cut.loud", "review.same", "review.strip",
           "review.align", "review.drift", "review.blind", "review.pops", "review.continuity", "review.cues",
           "review.camcheck", "gen.chatgpt", "gen.flow", "gen.media", "styles.vox_map.build", "judges.cli_judge"):
    SHORTHAND[_m] = ("filmkit." + _m, [])


def _snippets():
    for f in DOCS:
        fenced = False
        for n, line in enumerate(f.read_text().splitlines(), 1):
            if line.strip().startswith("```"):
                fenced = not fenced
                continue
            for span in re.findall(r"`([^`]+)`", line):
                for s in span.split(" / "):
                    yield s, f, n
            stripped = line.strip()
            if fenced and re.match(r"^(?:python3?\s+-m\s+filmkit|\$FK\s+|(?:film-kit/)?bin/filmkit|\bfilmkit\s+|node\s+filmkit/canvas/)", stripped):
                yield stripped, f, n


def _commands():
    for raw, f, n in _snippets():
        s = raw.split(" #", 1)[0].strip()
        m = re.search(r"node\s+filmkit/canvas/render\.js\s+([^\n`|]*)", s)
        if m:
            rest = m.group(1)
            yield "canvas/render.js", [], re.findall(r"(?<![\w-])(--[a-z][a-z0-9-]*)", rest), f, n
            continue
        m = re.search(r"(?:python3?\s+-m\s+(filmkit(?:\.[A-Za-z0-9_.]+)?)|(?:film-kit/)?bin/filmkit|\$FK|\bfilmkit)\s+([^\n`|]*)", s)
        shorthand = False
        if not m:
            m = re.match(r"^([a-z][a-z0-9_.-]*)\s+([^\n`|]*)", s)
            if not m or m.group(1) not in SHORTHAND:
                continue
            mod, path = SHORTHAND[m.group(1)]
            path = list(path)
            rest = m.group(2)
            shorthand = True
        else:
            mod = m.group(1) or "filmkit"
            rest = m.group(2)
            path = []
        toks = rest.split()
        if shorthand:
            key = mod[len("filmkit."):] if mod.startswith("filmkit.") else mod
            if path and path[0] in NESTED and toks and re.fullmatch(r"[a-z][a-z0-9-]*", toks[0]):
                path.append(toks.pop(0))
            elif not path and mod == "filmkit" and toks and re.fullmatch(r"[a-z][a-z0-9-]*", toks[0]):
                cmd = toks.pop(0); path = [cmd]
        elif mod == "filmkit" and toks and re.fullmatch(r"[a-z][a-z0-9-]*", toks[0]):
            cmd = toks.pop(0)
            path = [cmd]
            if cmd in NESTED and toks and re.fullmatch(r"[a-z][a-z0-9-]*", toks[0]):
                path.append(toks.pop(0))
        elif mod != "filmkit" and mod != "canvas/render.js":
            key = mod[len("filmkit."):] if mod.startswith("filmkit.") else mod
            if key in NESTED and toks and re.fullmatch(r"[a-z][a-z0-9-]*", toks[0]):
                path = [toks.pop(0)]
        flags = re.findall(r"(?<![\w-])(--[a-z][a-z0-9-]*)", rest)
        yield mod, path, flags, f, n


def _module_path(mod):
    rel = mod.replace(".", "/")
    return ROOT / rel


def _accepted(mod, path):
    cache = _accepted.cache
    key = (mod, tuple(path))
    if key in cache:
        return cache[key]
    flags = set()
    if mod == "canvas/render.js":
        src = (ROOT / "filmkit/canvas/render.js").read_text()
        flags |= set(re.findall(r"A\.([a-z][a-z0-9-]*)", src))
        flags |= {"project", "still", "t", "sheet", "from", "to", "n", "times", "cols", "out", "prep", "scale",
                  "q", "lock", "shot", "audit", "jobs", "chunk", "x264", "grade"}
        flags = {"--" + x for x in flags}
    else:
        base = [sys.executable, "-m", mod] + list(path)
        env = {**os.environ, "PYTHONPATH": str(ROOT)}
        try:
            r = subprocess.run(base + ["--help"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=15)
            out = (r.stdout or "") + (r.stderr or "")
            flags |= set(re.findall(r"--[a-z][a-z0-9-]*", out))
        except (OSError, subprocess.SubprocessError):
            pass
        files = list(MODULE_FILES.get(mod, []))
        if mod == "filmkit" and path:
            files = [MODULE_FILES.get(MAIN_MODULES.get(path[0], "filmkit"), ["filmkit/__main__.py"])[0]]
        if mod == "filmkit.image":
            files = ["filmkit/image/__init__.py", "filmkit/image_cli.py"]
        for rel in files:
            p = ROOT / rel
            if p.exists():
                flags |= set(re.findall(r"--[a-z][a-z0-9-]*", p.read_text()))
        if mod == "filmkit.cut.cells":
            flags |= {"--" + x for x in ("cols", "rows", "key", "tol", "ref", "scale", "align", "alignfx", "spill", "check")}
    cache[key] = flags
    return flags


_accepted.cache = {}


def _valid_subcommand(mod, path):
    if mod == "canvas/render.js":
        return True
    if mod == "filmkit":
        if not path:
            return False
        if path[0] not in MAIN_CMDS:
            return False
        if path[0] in NESTED and len(path) > 1:
            return path[1] in NESTED[path[0]]
        return True
    key = mod[len("filmkit."):] if mod.startswith("filmkit.") else mod
    if not (_module_path(mod).with_suffix(".py").exists() or (_module_path(mod) / "__init__.py").exists()):
        return False
    if key in NESTED and path:
        return path[0] in NESTED[key]
    return True


class DocumentedCommands(unittest.TestCase):
    def test_subcommands_and_flags_exist(self):
        problems = []
        for mod, path, flags, f, n in _commands():
            if not _valid_subcommand(mod, path):
                problems.append(f"{f.relative_to(ROOT)}:{n}: unknown command {' '.join([mod] + path)}")
                continue
            accepted = _accepted(mod, path)
            for flag in flags:
                if flag not in accepted:
                    problems.append(f"{f.relative_to(ROOT)}:{n}: unknown flag {flag} for {' '.join([mod] + path)}")
        self.assertEqual(problems, [], "\n".join(problems))


if __name__ == "__main__":
    unittest.main()
