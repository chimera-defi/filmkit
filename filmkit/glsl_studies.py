"""filmkit glsl fetch | list [COLLECTION] | add FILM STUDY: shader studies from gokayfem/glsl-studies at a pinned commit.

fetch  clone the pinned commit into $FILMKIT_GLSL_STUDIES (default ~/.cache/filmkit/glsl-studies); nothing is vendored.
list   the standalone studies (they render a whole frame alone) with their extra uniforms and preview image.
add    copy one study into FILM/glsl/ with a NOTICE.md (MIT licence, third-party notices, its credit entry).
       STUDY is COLLECTION/NN or COLLECTION/NN_name, e.g. print/11. Draw it with the "glsl" helper (docs/GLSL_STUDIES.md).
"""
import os, pathlib, re, subprocess, sys
from . import env, safeio
from .shader_skills import glsl_dir, uniforms

REPO = "https://github.com/gokayfem/glsl-studies"
SHA = "bda440a49f1601735a5247e66304b60281463c2d"  # 2026-11-29; bump with care: re-read LICENSE and notices first
STANDALONE = ("mechanical construction textiles wear liquids ice plants animal minerals print optics deformation "
              "fur fibres leaves terrain").split()  # the rest (sculpt, materials, volumes, interfaces) are modules


def root():
    return pathlib.Path(os.environ.get("FILMKIT_GLSL_STUDIES") or pathlib.Path.home() / ".cache/filmkit/glsl-studies")


def head(d):
    r = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True, env=env.clean_env())
    return r.stdout.strip() if r.returncode == 0 else ""


def fetch():
    d = root()
    if d.exists() and not d.is_dir():
        sys.exit(f"{d} is not a directory; set FILMKIT_GLSL_STUDIES to an empty directory")
    if not (d / ".git").exists():
        if d.exists() and any(d.iterdir()):
            sys.exit(f"{d} is not a cache checkout; set FILMKIT_GLSL_STUDIES to an empty directory")
        d.mkdir(parents=True, exist_ok=True)
        for c in (["init", "-q"], ["remote", "add", "origin", REPO], ["fetch", "-q", "--depth", "1", "origin", SHA],
                  ["checkout", "-q", "FETCH_HEAD"]):
            subprocess.run(["git", "-C", str(d), *c], check=True, env=env.clean_env())
    h = head(d)
    if h != SHA:
        sys.exit(f"{d} is at {h or 'no commit'}, not the pinned {SHA}; remove it or set FILMKIT_GLSL_STUDIES")
    print(f"{d} at {SHA[:12]}")
    return d


def tree(strict=False):  # strict (add): a checkout at another commit would copy code the NOTICE misattributes
    d = root()
    if not (d / "LICENSE").exists():
        sys.exit(f"no glsl-studies checkout at {d}: run `filmkit glsl fetch` first")
    h = head(d)
    if h not in ("", SHA):
        msg = f"{d} is at {h[:12]}, not the pinned commit {SHA[:12]}"
        if strict:
            sys.exit(msg + "; remove it and run `filmkit glsl fetch`")
        print("warning: " + msg, file=sys.stderr)
    if strict:
        def symlinked(rel):
            p = d
            for part in pathlib.Path(rel).parts:
                p = p / part
                if p.is_symlink(): return True
            return False
        bad = [rel for rel in ("LICENSE", "credit.md", "THIRD_PARTY_NOTICES.md", *(f"{c}/lib" for c in STANDALONE)) if symlinked(rel)]
        bad += [str(f.relative_to(d)) for _, f in studies(d) if f.is_symlink()]
        if bad:
            sys.exit(f"{d} has symlinked inputs ({', '.join(bad)}); use a clean pinned checkout")
        if h == SHA:
            inputs = ["LICENSE", "credit.md", "THIRD_PARTY_NOTICES.md", *(f"{c}/lib" for c in STANDALONE)]
            def git(*args):
                r = subprocess.run(["git", "-C", str(d), *args], capture_output=True, text=True, env=env.clean_env())
                return r.returncode, r.stdout
            if any(rc or out for rc, out in (git("diff", "--no-ext-diff", "--no-textconv", SHA, "--", *inputs),
                                             git("ls-files", "--others", "--", *inputs))):
                sys.exit(f"{d} has modified inputs; use a clean pinned checkout")
    return d


def extras(src):  # uniforms beyond uResolution, as the study declares them
    return [n for n, _ in uniforms(src) if n and n != "uResolution"]


def studies(d, coll=None):
    if coll is not None and coll not in STANDALONE:
        sys.exit(f"{coll}: not a standalone collection ({', '.join(STANDALONE)}); "
                 "module collections need assembling by hand, see docs/GLSL_STUDIES.md")
    for c in [coll] if coll else STANDALONE:
        for f in sorted((d / c / "lib").glob("[0-9]*.glsl")):
            if f.is_file():
                yield c, f


def find(d, study):
    coll, _, key = study.partition("/")
    hits = [f for _, f in studies(d, coll) if f.stem == key or f.stem.split("_")[0] == key.zfill(2)]
    if len(hits) != 1:
        sys.exit(f"{study}: {len(hits)} matches; try `filmkit glsl list {coll}`")
    return coll, hits[0]


def credit(d, src):  # this study's entry in credit.md, found through the link in its header
    m = re.search(r"credit\.md#shader-([\w-]+)", src)
    s = m and re.search(r"^#### Shader `" + re.escape(m.group(1)) + "`\n(.*?)(?=^#{2,4} |\\Z)",
                        (d / "credit.md").read_text(), re.M | re.S)
    if not s:  # every standalone study at the pin has one; refuse rather than copy without its credit
        sys.exit("no credit.md entry for this study; not copying it without attribution")
    return f"{REPO}/blob/{SHA}/credit.md#shader-{m.group(1)}", s.group(1).strip()


def absolute(md, page):  # the copied markdown keeps working links: relative paths and anchors point at the pinned commit
    base = f"{REPO}/blob/{SHA}/"
    return re.sub(r"\]\((?!https?:|mailto:)([^)]*)\)",
                  lambda m: f"]({base}{page if m.group(1).startswith('#') else ''}{m.group(1)})", md)


def add(film, study):
    d = tree(strict=True); coll, f = find(d, study); src = f.read_text()
    url, entry = credit(d, src)  # before writing anything
    out = glsl_dir(film)
    out.mkdir(parents=True, exist_ok=True)
    name = f"{coll}_{f.stem}"
    with safeio.atomic_replace(out / f"{name}.glsl") as tmp:
        tmp.write_text(src)
    rel = f"{coll}/lib/{f.name}"
    note = [f"# {name}.glsl", "",
            f"From [gokayfem/glsl-studies]({REPO}), file `{rel}` at commit `{SHA}`:", f"{REPO}/blob/{SHA}/{rel}", "",
            "MIT licence (below). Keep this file next to the shader; it carries the attribution the project asks for.", "",
            f"## Credit entry ([credit.md]({url}))", "", absolute(entry, "credit.md"), "",
            "## Licence", "", "```text", (d / "LICENSE").read_text().strip(), "```", "",
            "## Third-party notices (the whole file; the notices that apply to this shader are among them)", "",
            absolute((d / "THIRD_PARTY_NOTICES.md").read_text().strip(), "THIRD_PARTY_NOTICES.md"), ""]
    notice = out / "NOTICE.md"
    old = notice.read_text() + "\n\n---\n\n" if notice.exists() and not notice.is_symlink() else ""
    if f"# {name}.glsl\n" not in old:
        with safeio.atomic_replace(notice) as tmp:
            tmp.write_text(old + "\n".join(note))
    u = ", ".join(x for x in extras(src) if x != "uTime")
    print(f"{out / (name + '.glsl')} (+ NOTICE.md). Add \"glsl\" to manifest helpers, then in a shot:\n"
          f"  const S = FK.glsl('glsl/{name}.glsl');  ...  S.draw(g, t{', {u: {...}}' if u else ''})"
          + (f"   // extra uniforms: {u}" if u else ""))
    return out / f"{name}.glsl"


def main(a):
    try:
        if a[:1] == ["fetch"] and len(a) == 1:
            fetch(); return 0
        if a[:1] == ["list"] and len(a) <= 2:
            d = tree()
            for c, f in studies(d, a[1] if len(a) > 1 else None):
                u = extras(f.read_text()); p = d / "previews" / c / f"{f.stem}.jpg"
                print(f"{c}/{f.stem}\t{' '.join(u) or '-'}\t{p if p.exists() else ''}")
            return 0
        if a[:1] == ["add"] and len(a) == 3:
            add(a[1], a[2]); return 0
    except (ValueError, OSError, subprocess.CalledProcessError, UnicodeDecodeError) as e:
        sys.exit(f"glsl: {e}")
    sys.exit("usage: filmkit glsl fetch | list [COLLECTION] | add FILM STUDY")
