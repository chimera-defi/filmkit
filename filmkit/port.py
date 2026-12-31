"""python3 -m filmkit.port OLD_SHOT.js [MORE ...] --into FILM/shots [--lib]
Port shot files written for an older canvas film engine (`L.*`, `SHOTS.register`) to filmkit (`FK.*`): a rename, by the
table below (recipes/port-old-film.md explains each row). Refuses a file that already uses the name `FK` for something
else. Prints, per file, the names the kit does not define (film-only helpers: move them to FILM/lib/ and list them in
manifest "libs").
--lib ports library files the same way (no shot wrapper expected)."""
import pathlib, re, sys
from .safeio import atomic_replace

RULES = [  # (regex, replacement), in order; the catch-all L. -> FK. is last
    (r"\bSHOTS\.register\(", "FK.shot("),
    (r"\bL\.cue\(", "FK.at("),
    (r"\bL\.(?:img|cyc)\(", "FK.need("),
    (r"\bL\.clip\.(breathe|flick|track)\b", r"FK.clipfx.\1"),
    (r"\bL\.clip\.lock\b", "FK.lock"),
    (r"\bL\.splash\.", "FK.surf."),
    (r"\bL\.glints\b", "FK.surf.glints"),
    (r"\bL\.train3d\.", "FK.vehicle."),
    (r"\bL\.shot\b", "FK.shotNow"),
    (r"\bL\.rig\.part\(", "FK.rig.cut("),                        # the kit's rig.part is a different function
    (r"\bL\.plate\(\s*([^(){};]*?[^(){};,\s])\s*,?\s*\)", r"FK.plate(\1, { free: true })"),
    (r"\bL\.plate\(([^{}();]*?[,(]\s*)\{", r"FK.plate(\1{ free: true, "),   # old plates were not clamped to the frame
    (r"\bRail\.make\(", "FK.rail("),
    (r"\bL\.motes\(\s*([^(){};]*?[^(){};,\s])\s*,?\s*\)", r"FK.motes(\1, { soft: true })"),
    (r"\bL\.motes\(([^{}();]*?[,(]\s*)\{", r"FK.motes(\1{ soft: true, "),   # the old motes were soft blobs
    (r"\bL\.", "FK."),
    (r"(?<![\w.$'\"])L(?![\w'\"])", "FK"),                        # L passed around as a value or a parameter
]
KIT = pathlib.Path(__file__).resolve().parent

def port(src):
    for pat, rep in RULES:
        src = re.sub(pat, rep, src)
    return src

def kit_names():
    """Every word in the kit JS: a loose list, good enough for a hint."""
    return set(re.findall(r"\w+", "\n".join(p.read_text() for p in KIT.rglob("*.js") if "template" not in p.parts)))

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--into" not in a:
        sys.exit(__doc__)
    if a.count("--into") != 1:
        sys.exit("port: give --into once")
    k = a.index("--into")
    if k + 1 >= len(a) or a[k + 1].startswith("--"):
        sys.exit("port: --into needs a directory")
    into = pathlib.Path(a[k + 1])
    files = [pathlib.Path(x) for x in a[:k] + a[k + 2:] if x != "--lib" and not x.startswith("--")]
    if not files:
        sys.exit(__doc__)
    try:
        srcs = [f.read_text() for f in files]
    except (OSError, UnicodeDecodeError) as e:
        sys.exit(f"port: {e}")
    outs = []
    for f, src in zip(files, srcs):
        if re.search(r"\bFK\b", src):
            sys.exit(f"{f}: already uses the name FK; rename that variable first")
        outs.append((f, port(src)))
    dests = [into / f.name for f, _ in outs]
    seen = {}
    for f, dest in zip(files, dests):
        if dest in seen:
            sys.exit(f"port: {seen[dest]} and {f} would both write {dest}")
        seen[dest] = f
        if dest.exists() and not dest.is_symlink():
            sys.exit(f"port: refusing to overwrite {dest}")
    try: into.mkdir(parents=True, exist_ok=True)
    except OSError as e: sys.exit(f"port: cannot create {into}: {e}")
    known = kit_names()
    for (f, out), dest in zip(outs, dests):
        try:
            with atomic_replace(dest) as tmp: tmp.write_text(out)
        except OSError as e: sys.exit(f"port: cannot write {dest}: {e}")
        missing = sorted(set(re.findall(r"FK[.](\w+)", out)) - known)
        print(f"{f.name}: not in kit: {', '.join(missing) or '-'}")
