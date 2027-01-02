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
    (r"\bRail\.make\(", "FK.rail("),
    (r"\bL\.", "FK."),
    (r"(?<![\w.$'\"])L(?![\w'\"])", "FK"),                        # L passed around as a value or a parameter
]
KIT = pathlib.Path(__file__).resolve().parent

_WRAP_CALL = re.compile(r"\bL\.(plate|motes)\(")
_WRAP_OPT = {"plate": " free: true, ", "motes": " soft: true, "}
_WRAP_MISSING = {"plate": "{ free: true }", "motes": "{ soft: true }"}

def _regex_end(src, i):
    """End of a regex literal at i, or i if '/' is division or not a literal."""
    j = i - 1
    while j >= 0 and src[j] in " \t\r\n": j -= 1
    if j >= 0:
        p = src[j]
        if p.isalnum() or p in "_$":
            k = j
            while k >= 0 and (src[k].isalnum() or src[k] in "_$"): k -= 1
            if src[k + 1:j + 1] not in {"return", "case", "throw", "typeof", "void", "delete", "in", "of", "yield", "await", "else", "do"}:
                return i
        elif p not in "([{,;:=!?&|+-*%^~<>":
            return i
    j = i + 1; cls = False
    while j < len(src):
        c = src[j]
        if c == "\\": j += 2; continue
        if c in "\r\n": return i
        if c == "[": cls = True
        elif c == "]": cls = False
        elif c == "/" and not cls:
            j += 1
            while j < len(src) and (src[j].isalnum() or src[j] in "_$"): j += 1
            return j
        j += 1
    return i

def _atom_end(src, i):
    """End of a string/template/comment/regex starting at i, plus whether it is code."""
    c = src[i]
    if c in "'\"":  # string
        q, j = c, i + 1
        while j < len(src):
            if src[j] == "\\": j += 2; continue
            if src[j] == q: return j + 1, True
            j += 1
        return j, True
    if c == "`":  # template literal, including ${...}
        j = i + 1
        while j < len(src):
            if src[j] == "\\": j += 2; continue
            if src[j] == "`": return j + 1, True
            if src[j] == "$" and j + 1 < len(src) and src[j + 1] == "{":
                j = _braced_end(src, j + 2)
            else:
                j += 1
        return j, True
    if c == "/" and i + 1 < len(src):
        if src[i + 1] == "/":
            j = src.find("\n", i + 2)
            return (len(src) if j < 0 else j), False
        if src[i + 1] == "*":
            j = src.find("*/", i + 2)
            return (len(src) if j < 0 else j + 2), False
    if c == "/":
        j = _regex_end(src, i)
        if j > i: return j, True
    return i, False

def _braced_end(src, i):
    depth = 1
    while i < len(src):
        j, _ = _atom_end(src, i)
        if j > i: i = j; continue
        if src[i] == "{": depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0: return i + 1
        i += 1
    return i

def _call_info(src, i):
    """Scan a call from just after '(' to its ')'. Returns (close, insert_at, has_brace, has_nested_call)."""
    paren = 1; brace = 0; bracket = 0
    arg_has_code = False; insert_at = None
    has_brace = False; nested = False
    while i < len(src):
        j, code = _atom_end(src, i)
        if j > i:
            if code and paren == 1 and brace == 0 and bracket == 0: arg_has_code = True
            i = j; continue
        c = src[i]
        if paren == 1 and brace == 0 and bracket == 0:
            if c in " \t\r\n": i += 1; continue
            if c == ")": return i, insert_at, has_brace, nested
            if c == ",": arg_has_code = False; i += 1; continue
            if c == "{" and not arg_has_code and insert_at is None:
                insert_at = i + 1; has_brace = True; arg_has_code = True; brace += 1; i += 1; continue
            if c == "{":
                has_brace = True; arg_has_code = True; brace += 1; i += 1; continue
            if c == "(":
                nested = True; arg_has_code = True; paren += 1; i += 1; continue
            arg_has_code = True
            if c == "[": bracket += 1
            i += 1; continue
        if c == "(": paren += 1
        elif c == ")": paren -= 1
        elif c == "{": brace += 1
        elif c == "}": brace -= 1
        elif c == "[": bracket += 1
        elif c == "]": bracket -= 1
        i += 1
    return None, insert_at, has_brace, nested

def _rewrite_template(src, i, fn, code_inner=False):
    """Rewrite the code in ${...} of the template literal at i, keeping its text."""
    out = ["`"]; j = i + 1
    while j < len(src):
        if src[j] == "\\":
            out.append(src[j:j + 2]); j += 2; continue
        if src[j] == "`":
            out.append("`"); return "".join(out), j + 1
        if src[j] == "$" and j + 1 < len(src) and src[j + 1] == "{":
            end = _braced_end(src, j + 2)
            inner = src[j + 2:end]
            tail = ""
            if inner.endswith("}"): inner, tail = inner[:-1], "}"
            out.append("${" + (_map_code(inner, fn) if code_inner else fn(inner)) + tail)
            j = end; continue
        out.append(src[j]); j += 1
    return "".join(out), j

def _map_code(src, fn):
    """Apply fn to code only; strings, comments and template text are kept."""
    out = []; i = start = 0
    while i < len(src):
        c = src[i]
        if c in "'\"" or c == "`" or (c == "/" and _atom_end(src, i)[0] > i):
            if start < i: out.append(fn(src[start:i]))
            if c == "`":
                text, i = _rewrite_template(src, i, fn, True)
            else:
                j, _ = _atom_end(src, i); text, i = src[i:j], j
            out.append(text); start = i; continue
        i += 1
    if start < len(src): out.append(fn(src[start:]))
    return "".join(out)

def _rewrite_wrappers(src):
    out = []; i = 0
    while i < len(src):
        if src[i] == "`":
            text, i = _rewrite_template(src, i, _rewrite_wrappers)
            out.append(text); continue
        j, _ = _atom_end(src, i)
        if j > i:
            out.append(src[i:j]); i = j; continue
        m = _WRAP_CALL.match(src, i)
        if not m:
            out.append(src[i]); i += 1; continue
        name = m.group(1); open_at = m.end()
        close, insert_at, has_brace, nested = _call_info(src, open_at)
        if close is None:
            out.append(src[i]); i += 1; continue
        inner = src[open_at:close]
        if insert_at is not None:
            k = insert_at - open_at
            inner = inner[:k] + _WRAP_OPT[name] + inner[k:]
        elif not has_brace and not nested and not any(ch in inner for ch in "(){};"):
            body = inner.strip()
            if body.endswith(","): body = body[:-1].rstrip()
            if body:
                inner = body + ", " + _WRAP_MISSING[name]
        out.append(f"FK.{name}({inner})")
        i = close + 1
    return "".join(out)

def _uses_fk(src):
    found = False
    def check(seg):
        nonlocal found
        if re.search(r"\bFK\b", seg):
            found = True
        return seg
    _map_code(src, check)
    return found

def port(src):
    src = _rewrite_wrappers(src)
    def rules(seg):
        for pat, rep in RULES:
            seg = re.sub(pat, rep, seg)
        return seg
    return _map_code(src, rules)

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
        if _uses_fk(src):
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
