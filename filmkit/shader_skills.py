"""filmkit shader fetch | search TERM... | bundle FILM NAME FUNCS... [--modules MODULE...].

Fetch the pinned shader-skills library into a cache; bundle only used functions and dependencies.
Write your mainImage scene in FILM/glsl/NAME.scene.glsl first (docs/SHADER_SKILLS.md).
"""
import argparse
import os
import pathlib
import re
import runpy
import stat
import subprocess
import sys
from . import env, safeio

REPO = "https://github.com/gokayfem/shader-skills"
SHA = "2e3d0b30d9b588d727159cc7e21b4a0dce50bb3e"
SKILL = "skills/shader-art-coding"
INPUTS = ["LICENSE", "CREDITS.md", f"{SKILL}/glsl", f"{SKILL}/scripts/glsl_tools.py"]


def root():
    return pathlib.Path(os.environ.get("FILMKIT_SHADER_SKILLS") or
                        pathlib.Path.home() / ".cache/filmkit/shader-skills")


def git(d, *args):
    return subprocess.run(["git", "-C", str(d), *args], capture_output=True, text=True, check=True, env=env.clean_env()).stdout.strip()


def _private(d, st):
    if st.st_uid != os.getuid() or stat.S_IMODE(st.st_mode) & 0o022:
        sys.exit(f"{d} is writable by other users; set FILMKIT_SHADER_SKILLS to a private directory")


def tree():
    d = root()
    try:
        st = os.stat(d)
    except OSError:
        sys.exit(f"no shader-skills checkout at {d}: run `filmkit shader fetch` first")
    if not d.is_dir():
        sys.exit(f"no shader-skills checkout at {d}: run `filmkit shader fetch` first")
    _private(d, st)
    try:
        h = git(d, "rev-parse", "HEAD")
    except subprocess.CalledProcessError:
        sys.exit(f"no shader-skills checkout at {d}: run `filmkit shader fetch` first")
    if h != SHA:
        sys.exit(f"{d} is at {h}, not the pinned commit {SHA}; set FILMKIT_SHADER_SKILLS to a fresh cache")
    # Executable tooling and copied attribution must match the pin, including untracked modules.
    if (git(d, "diff", "--no-ext-diff", "--no-textconv", SHA, "--", *INPUTS) or
            git(d, "ls-files", "--others", "--", *INPUTS)):
        sys.exit("shader-skills cache has modified inputs; use a clean pinned checkout")
    for path in ("LICENSE", "CREDITS.md", f"{SKILL}/scripts/glsl_tools.py"):
        if not (d / path).is_file():
            sys.exit(f"shader-skills cache is missing {path}; run `filmkit shader fetch` in a fresh cache")
    return d


def fetch():
    d = root()
    if d.exists() and not d.is_dir():
        sys.exit(f"{d} is not a directory; set FILMKIT_SHADER_SKILLS to an empty directory")
    if not d.exists() or not any(d.iterdir()):
        d.mkdir(mode=0o700, parents=True, exist_ok=True)
        d.chmod(0o700)
        git(d, "init", "-q")
    else:
        _private(d, os.stat(d))
    if not (d / ".git").exists():
        sys.exit(f"{d} is not a cache checkout; set FILMKIT_SHADER_SKILLS to an empty directory")
    try:
        git(d, "rev-parse", "--verify", "HEAD")
    except subprocess.CalledProcessError:  # also resumes an interrupted first fetch
        git(d, "fetch", "-q", "--depth", "1", REPO, SHA)
        git(d, "-c", "core.hooksPath=/dev/null", "checkout", "-q", "--detach", "FETCH_HEAD")
    return tree()


def tools(d):
    # Audited at SHA: stdlib only. Loading defines the parser/bundler; it does not run its CLI.
    return runpy.run_path(str(d / SKILL / "scripts/glsl_tools.py"))


def glsl_dir(film):
    """FILM/glsl, refusing to write through a symlinked directory."""
    out = pathlib.Path(film) / "glsl"
    if out.is_symlink(): raise ValueError(f"refusing a symlinked glsl dir: {out}")
    return out


def uniforms(source):
    """(name, type) for each uniform declaration, with comments removed first."""
    code = re.sub(r"/\*.*?\*/|//[^\n]*", " ", source, flags=re.S)
    return [(name.strip(), typ) for typ, names in
            re.findall(r"\buniform\s+(?:(?:lowp|mediump|highp)\s+)?(\w+)\s+([^;]+);", code)
            for name in names.split(",")]


def wrap(source):
    """Turn a bundled mainImage scene into a full FK.glsl WebGL2 fragment shader."""
    code = re.sub(r"/\*.*?\*/|//[^\n]*", " ", source, flags=re.S)
    if re.search(r"^\s*#\s*version\b|\bvoid\s+main\s*\(", code, re.M):
        raise ValueError("scene must provide mainImage, without #version or main()")
    if not re.search(r"\bvoid\s+mainImage\s*\(\s*out\s+vec4\s+\w+\s*,\s*in\s+vec2\s+\w+\s*\)\s*\{", code):
        raise ValueError("scene needs void mainImage(out vec4 color, in vec2 coord)")
    declared = dict(uniforms(code))
    prelude = ["#version 300 es", "precision highp float;", "precision highp int;",
               "precision mediump sampler3D;"]
    for name, typ in (("uResolution", "vec2"), ("uTime", "float")):
        if name in declared and declared[name] != typ:
            raise ValueError(f"{name} must be {typ}")
        if name not in declared:
            prelude.append(f"uniform {typ} {name};")
    return "\n".join(prelude) + "\nout vec4 fkShaderColor;\n" + source + (
        "\nvoid main() { vec4 c; mainImage(c, gl_FragCoord.xy); fkShaderColor = c; }\n")


def bundle(film, name, funcs, modules=()):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError("NAME must contain only letters, digits, underscores or hyphens")
    d = tree()
    api = tools(d)
    lib = api["Library"]()
    out = glsl_dir(film)
    scene = out / f"{name}.scene.glsl"
    source = scene.read_text(encoding="utf-8")
    defined = {it.name for it in api["parse"](source) if it.kind in ("fn", "struct", "const", "define")}
    for fn in funcs:
        if fn not in lib.by_name or not any(it.kind == "fn" for it in lib.by_name[fn]):
            raise ValueError(f"unknown function {fn}; try `filmkit shader search {fn}`")
        if fn in defined:
            raise ValueError(f"scene redefines requested library function {fn}")
    if set(modules) - set(lib.modules):
        raise ValueError(f"unknown modules: {sorted(set(modules) - set(lib.modules))}")
    roots = (lib.idents(source) | set(funcs)) - defined
    if modules and any(not any(it.module in modules for it in lib.by_name[n]) for n in roots):
        raise ValueError("a requested/scene function is outside --modules (dependencies may cross modules)")
    # Use upstream dependency resolution and declaration ordering; explicit functions are additional roots.
    idents = lib.idents
    lib.idents = lambda code: idents(code) | set(funcs)
    result = wrap(api["bundle_source"](lib, source))
    licence = (d / "LICENSE").read_text(encoding="utf-8").strip()
    notice = out / "NOTICE.md"
    marker = f"# {name}.glsl\n"
    old = notice.read_text(encoding="utf-8") if notice.exists() and not notice.is_symlink() else ""
    note = (f"{marker}\nFrom [{REPO}]({REPO}) at commit `{SHA}` (MIT).\n\n"
            f"Sources and technique credits: [CREDITS.md]({REPO}/blob/{SHA}/CREDITS.md).\n\n"
            f"## MIT licence\n\n```text\n{licence}\n```\n")
    with safeio.atomic_replace(out / f"{name}.glsl") as tmp:
        tmp.write_text(result, encoding="utf-8")
    if marker not in old:
        with safeio.atomic_replace(notice) as tmp:
            tmp.write_text(old + ("\n---\n\n" if old else "") + note, encoding="utf-8")
    print(f"{out / (name + '.glsl')} (+ NOTICE.md); draw with FK.glsl and manifest helper 'glsl'")
    return out / f"{name}.glsl"


def listing(lib, module=None):
    """Lines 'module: fn fn ...' (functions only), or one module's functions with their signatures."""
    if module is not None and module not in lib.modules:
        raise ValueError(f"unknown module: {module}")
    by = {}
    for it in lib.items:
        if it.kind == "fn" and module in (None, it.module):
            by.setdefault(it.module, []).append(it)
    if module:
        return list(dict.fromkeys(it.signature or it.name for it in by.get(module, [])))
    return [f"{m}: {' '.join(dict.fromkeys(i.name for i in by[m]))}" for m in lib.modules if m in by]


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        print(f"shader: {message}", file=sys.stderr)
        sys.exit(2)


def main(a):
    ap = _Parser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch")
    sub.add_parser("list").add_argument("module", nargs="?")
    sub.add_parser("search").add_argument("terms", nargs="+")
    b = sub.add_parser("bundle")
    b.add_argument("film"); b.add_argument("name"); b.add_argument("funcs", nargs="+")
    b.add_argument("--modules", nargs="+", default=[])
    args = ap.parse_args(a)
    try:
        if args.cmd == "fetch":
            print(f"{fetch()} at {SHA}")
        elif args.cmd == "list":
            print("\n".join(listing(tools(tree())["Library"](), args.module)))
        elif args.cmd == "search":
            api = tools(tree())
            return api["cmd_search"](api["Library"](), args.terms)
        else:
            bundle(args.film, args.name, args.funcs, args.modules)
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        sys.exit(str(e))
    return 0
