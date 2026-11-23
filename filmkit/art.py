"""python3 -m filmkit.art OLD_MANIFEST [MORE ...] --into FILM [--ids a,b | --shots DIR] [--dry]
Bring art from an older film into a filmkit film: copies each file under FILM/art/ and merges FILM/manifest.json.
Pixel anchors (ax, ay) also become fractions (fx, fy, what FK.sprite reads); cycle data (fps, faces, wheels) and blur
copies ({"8": "x_b8.jpg"}) are kept. --shots DIR takes the ids from the `assets: [...]` lists of the shot files there.
An id found in no manifest, or a file that would overwrite a different one, is an error (nothing is half-written)."""
import filecmp, json, pathlib, re, shutil, sys

def shot_ids(d):
    ids = set()
    for f in sorted(pathlib.Path(d).glob("*.js")):
        for m in re.finditer(r"assets:\s*\[([^\]]*)\]", f.read_text()):
            ids.update(re.findall(r"['\"]([\w-]+)['\"]", m.group(1)))
    return ids

def convert(e):
    """Old entry -> filmkit entry (paths still relative to the old manifest)."""
    e = {k: v for k, v in e.items() if k != "note"}
    if "ax" in e and e.get("w"):
        e["fx"], e["fy"] = round(e["ax"] / e["w"], 6), round(e["ay"] / e["h"], 6)
    return e

def plan(manifests, ids=None):
    """-> (entries {kind: {id: entry}}, copies [(src, rel)]); later manifests win on a repeated id."""
    out, copies = {"images": {}, "cycles": {}}, {}
    for mf in map(pathlib.Path, manifests):
        j = json.loads(mf.read_text())
        for kind in out:
            for i, e in (j.get(kind) or {}).items():
                if ids is not None and i not in ids:
                    continue
                e = convert(e)
                blur = e["blur"] if isinstance(e.get("blur"), dict) else {}
                for f in e.get("frames", []) + [e[k] for k in ("file",) if k in e] + list(blur.values()):
                    copies["art/" + f] = mf.parent / f
                if "file" in e: e["file"] = "art/" + e["file"]
                if "frames" in e: e["frames"] = ["art/" + f for f in e["frames"]]
                if blur: e["blur"] = {k: "art/" + f for k, f in blur.items()}
                out[kind][i] = e
    return out, copies

def run(manifests, into, ids=None, dry=False):
    into = pathlib.Path(into); out, copies = plan(manifests, ids)
    have = set(out["images"]) | set(out["cycles"])
    if ids is not None and set(ids) - have:
        sys.exit("not in any manifest: " + ", ".join(sorted(set(ids) - have)))
    for rel, src in copies.items():
        dst = into / rel
        if not src.is_file(): sys.exit(f"missing file {src}")
        if dst.exists() and not filecmp.cmp(src, dst, shallow=False): sys.exit(f"{dst} exists and differs from {src}")
    mp = into / "manifest.json"; man = json.loads(mp.read_text()) if mp.exists() else {}
    for kind, es in out.items():
        man.setdefault(kind, {}).update(es)
    if not dry:
        for rel, src in copies.items():
            dst = into / rel; dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists(): shutil.copy2(src, dst)
        mp.write_text(json.dumps(man, indent=1) + "\n")
    print(f"{len(out['images'])} images, {len(out['cycles'])} cycles, {len(copies)} files"
          f" ({sum(s.stat().st_size for s in copies.values()) / 1e6:.1f} MB) -> {into}" + (" (dry run)" if dry else ""))
    return man

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--into" not in a:
        sys.exit(__doc__)
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    skip = {i for k in ("--into", "--ids", "--shots") if k in a for i in (a.index(k), a.index(k) + 1)}
    mans = [x for n, x in enumerate(a) if n not in skip and not x.startswith("--")]
    ids = set(opt("--ids").split(",")) if opt("--ids") else shot_ids(opt("--shots")) if opt("--shots") else None
    run(mans, opt("--into"), ids, "--dry" in a)
