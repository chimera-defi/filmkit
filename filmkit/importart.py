"""python -m filmkit import SRC_MANIFEST FILM_DIR [ids ...] [--all] [--shots PATH] [--keep]: copy images/cycles into
FILM_DIR/art/ and merge them into FILM_DIR/manifest.json. --shots PATH (a shot file or a dir of them) takes the ids
from the `assets: [...]` lists there. --keep refuses (exit 1, nothing written) when an id or file is already in the
film with other content, instead of replacing it. Clips are imported too. An id may be SRC=DST to take another
film's entry under this film's name (e.g. clip_hero_close=hero_close swaps in its take; the DST entry is replaced).
Source: engine style (ax, ay px; "groups"; blur {"8": file}) or film-kit
(fx, fy). Paths in the source are relative to its manifest. Re-running changes nothing; missing files exit non-zero."""
import contextlib, fcntl, json, os, pathlib, re, shutil, stat, sys, threading
from .safeio import atomic_replace

def _rel(p):
    q = pathlib.PurePosixPath(p)
    if q.is_absolute() or ".." in q.parts:
        raise ValueError(f"path escapes the art dir: {p}")
    return q

def _conv(e):
    e = dict(e)
    if any(e.get(d) == 0 for d in ("w", "h")): raise ValueError("zero-size entry")
    if "ax" in e and "w" in e:
        e["fx"] = e.pop("ax") / e["w"]; e["fy"] = e.pop("ay") / e["h"]
    if isinstance(e.get("blur"), dict):      # engine copies b8/b24 -> film-kit builds them: keep the sigmas only
        e["blur"] = sorted(int(k) for k in e["blur"])
    return e

def shot_ids(path):
    p = pathlib.Path(path); ids = []
    for f in sorted(p.glob("*.js")) if p.is_dir() else [p]:
        for m in re.finditer(r"assets:\s*\[([^\]]*)\]", f.read_text()):
            ids += [a or b for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", m.group(1))]
    return list(dict.fromkeys(ids))

_LOCKS, _LOCKS_GUARD = {}, threading.Lock()

@contextlib.contextmanager
def _film_lock(film):
    """Serialize read-modify-write of a film manifest across threads and processes (flock on the nearest existing parent dir)."""
    d = film.parent if str(film.parent) else pathlib.Path(".")
    try:
        while not d.is_dir() and d != d.parent: d = d.parent
        d = d.resolve()
    except OSError:
        d = pathlib.Path(".")
    with _LOCKS_GUARD: local = _LOCKS.setdefault(str(d), threading.Lock())
    with local:
        fd = os.open(d, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)

def _safe_dst(v):
    return isinstance(v, str) and v and not v.startswith(".") and not any(c in v for c in "/\\\0*?[]")

def _err(msg):
    print(f"ERROR {msg}", file=sys.stderr)
    return 1

def import_art(src, film, ids=(), all_=False, keep=False):
    src = pathlib.Path(src).resolve(); sd = src.parent; film = pathlib.Path(film)
    if film.is_symlink(): return _err(f"{film}: film dir is a symlink")
    try: st = film.stat()
    except FileNotFoundError:
        try: broken = film.is_symlink()
        except OSError: broken = False
        if broken: return _err(f"{film}: film dir is not a directory")
        st = None
    except (OSError, ValueError) as e:
        return _err(f"{film}: cannot access film dir: {e}")
    if st is not None and not stat.S_ISDIR(st.st_mode):
        return _err(f"{film}: film dir is not a directory")
    try: sm = json.loads(src.read_text())
    except (OSError, UnicodeDecodeError, ValueError, RecursionError) as e:
        return _err(f"{src}: cannot read source manifest: {e}")
    if not isinstance(sm, dict):
        return _err(f"{src}: source manifest must be a JSON object")
    for k in ("images", "cycles", "clips", "groups"):
        if not isinstance(sm.get(k, {}), dict):
            return _err(f"{src}: source manifest section {k} must be an object")
    ren = {}
    for i in ids:
        if "=" not in i: continue
        s, d = i.split("=", 1)
        if not _safe_dst(d):
            return _err(f"{d!r}: destination id must not be empty, start with '.', or contain '/', '\\', '*', '?', '[' or ']'")
        ren[s] = d
    mp = film / "manifest.json"
    with _film_lock(film):
        if mp.is_symlink() and mp.exists():
            return _err(f"{mp}: film manifest is a symlink")
        if mp.exists():
            try: dm = json.loads(mp.read_text())
            except (OSError, UnicodeDecodeError, ValueError, RecursionError) as e:
                return _err(f"{mp}: cannot read film manifest: {e}")
            if not isinstance(dm, dict):
                return _err(f"{mp}: film manifest must be a JSON object")
        else: dm = {}
        for k in ("images", "cycles", "clips", "groups"):
            if k in dm and not isinstance(dm[k], dict):
                return _err(f"{mp}: film manifest section {k} must be an object")
        groups = sm.get("groups", {})
        if not isinstance(groups, dict): groups = {}
        want = [i for k in ("images", "cycles", "clips") for i in sm.get(k, {})] if all_ else []
        for i in ids:
            i = i.split("=", 1)[0]
            if i in groups:
                gr = groups[i]
                if not isinstance(gr, dict) or not isinstance(gr.get("members"), list) or not all(isinstance(m, str) for m in gr["members"]):
                    return _err(f"{i}: malformed group in source manifest")
                want += gr["members"]
            else:
                want.append(i)
        missing, done, todo = [], 0, []
        art_root = (film / "art").resolve()
        art_is_symlink = (film / "art").is_symlink()
        for i in dict.fromkeys(want):
            kind = next((k for k in ("images", "cycles", "clips") if i in sm.get(k, {})), None)
            if not kind:
                missing.append(f"{i}: not in manifest"); continue
            try:
                e = _conv(sm[kind][i])
                if kind == "cycles":
                    files = e["frames"]
                    if not isinstance(files, (list, tuple)) or not files or not all(isinstance(f, str) for f in files):
                        raise ValueError("frames must be a non-empty list of paths")
                else:
                    files = [e["file"]]
                    if not isinstance(files[0], str): raise ValueError("file must be a path")
                rel = [_rel(f) for f in files]
            except (KeyError, TypeError, AttributeError, ValueError, ZeroDivisionError) as x:
                missing.append(f"{i}: malformed manifest entry: {x}"); continue
            try:
                gone = [f for f in rel if not (sd / f).is_file()]
                if gone:
                    missing += [f"{i}: missing {sd / f}" for f in gone]; continue
                esc = [f for f in rel if (sd / f).is_symlink() or (sd / f).resolve() == sd or sd not in (sd / f).resolve().parents]
                if esc:
                    missing += [f"{i}: path escapes the art dir: {f}" for f in esc]; continue
                bad_dst = [f for f in rel if art_is_symlink or (art_root / f).is_symlink() or (art_root / f).resolve() != art_root and art_root not in (art_root / f).resolve().parents]
                if bad_dst:
                    missing += [f"{i}: destination escapes the art dir: {f}" for f in bad_dst]; continue
                if kind == "cycles":
                    e["frames"] = [f"art/{f}" for f in rel]
                else:
                    e["file"] = f"art/{rel[0]}"
                for f in rel:
                    with open(sd / f, "rb"): pass
                diff = [f for f in rel if (film / "art" / f).exists()
                        and (film / "art" / f).read_bytes() != (sd / f).read_bytes()]
            except OSError as x:
                missing.append(f"{i}: cannot read path: {x}"); continue
            d = ren.get(i, i)
            if keep and (diff or dm.get(kind, {}).get(d, e) != e):
                missing.append(f"{i}: already in the film with other content (--keep)"); continue
            todo += rel; dm.setdefault(kind, {})[d] = e
        if keep and missing:
            for m in missing:
                print("ERROR", m, file=sys.stderr)
            return 1
        merged = []
        for n, gr in groups.items():
            members = gr.get("members") if isinstance(gr, dict) else None
            if not isinstance(members, list) or not all(isinstance(m, str) for m in members): continue
            mapped = [ren.get(m, m) for m in members]
            if mapped and all(m in dm.get("images", {}) or m in dm.get("cycles", {}) for m in mapped):
                merged.append((ren.get(n, n), dict(gr, members=mapped)))
        if keep:
            bad = [n for n, gr in merged if dm.get("groups", {}).get(n, gr) != gr]
            if bad:
                for n in bad:
                    print("ERROR", f"{n}: already in the film with other content (--keep)", file=sys.stderr)
                return 1
        failed = set()
        for f in dict.fromkeys(todo):
            dst = film / "art" / f; srcf = sd / f
            try:
                if dst.is_symlink() or not dst.exists() or dst.stat().st_nlink > 1 or dst.read_bytes() != srcf.read_bytes():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    with atomic_replace(dst) as tmp: shutil.copyfile(srcf, tmp)
                    done += 1
            except OSError as x:
                missing.append(f"{f}: cannot read path: {x}"); failed.add(f)
        if failed:
            for kind in ("images", "cycles", "clips"):
                for k, e in list(dm.get(kind, {}).items()):
                    refs = e.get("frames") if kind == "cycles" else [e.get("file")]
                    if any(isinstance(r, str) and r.startswith("art/") and r[4:] in failed for r in refs or []):
                        del dm[kind][k]
        for n, gr in merged:
            if all(m in dm.get("images", {}) or m in dm.get("cycles", {}) for m in gr["members"]):
                dm.setdefault("groups", {})[n] = gr
        try:
            film.mkdir(parents=True, exist_ok=True)
            new = json.dumps(dm, indent=1) + "\n"
            if not mp.exists() or mp.read_text() != new:
                with atomic_replace(mp) as tmp: tmp.write_text(new)
        except OSError as x:
            return _err(f"{mp}: cannot write film manifest: {x}")
        for m in missing:
            print("ERROR", m, file=sys.stderr)
        print(f"imported {len(want) - len(missing)} entries, {done} files copied")
        return 1 if missing else 0

def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    rest = a[2:]; ids = []
    if "--shots" in rest:
        k = rest.index("--shots")
        if k + 1 >= len(rest): sys.exit("ERROR --shots needs a file or directory path")
        try: ids = shot_ids(rest[k + 1])
        except (OSError, UnicodeDecodeError) as e: sys.exit(f"ERROR cannot read shots {rest[k + 1]}: {e}")
        del rest[k:k + 2]
    ids += [x for x in rest if not x.startswith("--")]
    sys.exit(import_art(a[0], a[1], ids, "--all" in rest, "--keep" in rest))
