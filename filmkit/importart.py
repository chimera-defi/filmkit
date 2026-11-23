"""python -m filmkit import SRC_MANIFEST FILM_DIR [ids ...] [--all]: copy images, cycles and clips into FILM_DIR/art/
and merge them into FILM_DIR/manifest.json. An id may be SRC=DST to take another film's entry under this film's name
(e.g. clip_boy_close=boy_close swaps in its take; the DST entry is replaced).
Source: engine style (ax, ay px; "groups"; blur {"8": file}) or film-kit
(fx, fy). Paths in the source are relative to its manifest. Re-running changes nothing; missing files exit non-zero."""
import json, pathlib, shutil, sys

def _rel(p):
    q = pathlib.PurePosixPath(p)
    if q.is_absolute() or ".." in q.parts:
        raise ValueError(f"path escapes the art dir: {p}")
    return q

def _conv(e):
    e = dict(e)
    if "ax" in e and "w" in e:
        e["fx"] = e.pop("ax") / e["w"]; e["fy"] = e.pop("ay") / e["h"]
    if isinstance(e.get("blur"), dict):      # engine copies b8/b24 -> film-kit builds them: keep the sigmas only
        e["blur"] = sorted(int(k) for k in e["blur"])
    return e

def import_art(src, film, ids=(), all_=False):
    src = pathlib.Path(src).resolve(); sd = src.parent; film = pathlib.Path(film)
    sm = json.loads(src.read_text()); mp = film / "manifest.json"
    dm = json.loads(mp.read_text()) if mp.exists() else {}
    groups = sm.get("groups", {})
    want = [i for k in ("images", "cycles") for i in sm.get(k, {})] if all_ else []
    ren = dict(i.split("=", 1) for i in ids if "=" in i)
    for i in ids:
        i = i.split("=", 1)[0]
        want += groups[i]["members"] if i in groups else [i]
    missing, done = [], 0
    for i in dict.fromkeys(want):
        kind = next((k for k in ("images", "cycles", "clips") if i in sm.get(k, {})), None)
        if not kind:
            missing.append(f"{i}: not in manifest"); continue
        e = _conv(sm[kind][i]); files = e["frames"] if kind == "cycles" else [e["file"]]
        try:
            rel = [_rel(f) for f in files]
        except ValueError as x:
            missing.append(f"{i}: {x}"); continue
        gone = [f for f in rel if not (sd / f).is_file()]
        if gone:
            missing += [f"{i}: missing {sd / f}" for f in gone]; continue
        for f in rel:
            dst = film / "art" / f
            if not dst.exists() or dst.read_bytes() != (sd / f).read_bytes():
                dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(sd / f, dst); done += 1
        if kind == "cycles":
            e["frames"] = [f"art/{f}" for f in rel]
        else:
            e["file"] = f"art/{rel[0]}"
        dm.setdefault(kind, {})[ren.get(i, i)] = e
    for n, gr in groups.items():
        if any(m in dm.get("images", {}) or m in dm.get("cycles", {}) for m in gr["members"]):
            dm.setdefault("groups", {})[n] = gr
    film.mkdir(parents=True, exist_ok=True)
    new = json.dumps(dm, indent=1) + "\n"
    if not mp.exists() or mp.read_text() != new:
        mp.write_text(new)
    for m in missing:
        print("ERROR", m, file=sys.stderr)
    print(f"imported {len(want) - len(missing)} entries, {done} files copied")
    return 1 if missing else 0

def main(a):
    if len(a) < 2:
        sys.exit(__doc__)
    sys.exit(import_art(a[0], a[1], [x for x in a[2:] if x != "--all"], "--all" in a))
