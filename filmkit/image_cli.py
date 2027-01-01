"""python3 -m filmkit image <cmd>: gen PROMPT OUT [--route chatgpt|gpt-image-2|flare] [--ref R]... | edit IN PROMPT OUT [--model M]
| key IN OUT [--key ff00ff] | finish IN OUT [--seed N] [--strength S] | paint-scene NAME OUT [--seed N] [--layers DIR]
| crop-review IN OUT [--n 3] [--size 600x450]
| repaint IN OUT [--labels LABELS.png] [--seed N]"""
import argparse, hashlib, pathlib, re, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
from .safeio import atomic_replace

ROUTES = {"gpt-image-2": "gpt-image-2", "flare": "gpt-image-2.6-flare"}   # names in gen/models.json

def _die(msg): print(f"filmkit image: error: {msg}", file=sys.stderr); sys.exit(2)
def _need(path):
    if not pathlib.Path(path).is_file(): _die(f"no such file: {path}")
def _symlink_dir(out):
    p = pathlib.Path(out).parent
    for q in (p, *p.parents):
        if q.is_symlink(): return q
    return None
def _check_dir(out):
    bad = _symlink_dir(out)
    if bad: _die(f"refusing a symlinked output dir: {bad}")
def _save(im, out):                                   # format follows the extension (a .jpg name never holds PNG bytes)
    out = pathlib.Path(out); jpg = out.suffix.lower() in (".jpg", ".jpeg")
    _check_dir(out)
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        with atomic_replace(out) as tmp:
            im.convert("RGB" if jpg and im.mode != "RGB" else im.mode).save(tmp, **({"quality": 92} if jpg else {}))
    except (OSError, ValueError, KeyError) as e: _die(f"cannot write {out}: {str(e).splitlines()[0] if str(e) else type(e).__name__}")
    return out
def _open(path):
    try: im = Image.open(path); im.load(); return im
    except (OSError, ValueError) as e: _die(f"not an image: {path} ({type(e).__name__})")
def _size(text):
    m = re.fullmatch(r"(\d+)[xX](\d+)", text)
    if not m or not int(m[1]) or not int(m[2]): _die(f"--size must look like 600x450, got {text!r}")
    return int(m[1]), int(m[2])

def crop_review(src, dst, n=3, size=(600, 450)):
    """Sheet: the full frame scaled, then up to n (1..3) 1:1 crops at the most detailed, brightest and darkest regions (deterministic;
    crops come from a half-overlapping grid, and a region is never shown twice, so small frames give fewer crops)."""
    im = _open(src).convert("RGB"); a = np.asarray(im, np.float32).mean(-1); cw, ch = min(size[0], im.width), min(size[1], im.height)
    ax = lambda full, c: sorted({*range(0, full - c + 1, max(1, c // 2)), full - c})
    pos = [(x, y) for y in ax(im.height, ch) for x in ax(im.width, cw)]; cells = [a[y:y + ch, x:x + cw] for x, y in pos]
    score = {"detail": [(float(np.abs(np.diff(c, axis=1)).mean()) if c.shape[1] > 1 else 0.0) + (float(np.abs(np.diff(c, axis=0)).mean()) if c.shape[0] > 1 else 0.0) for c in cells], "brightest": [c.mean() for c in cells], "darkest": [-c.mean() for c in cells]}
    picks, used = [], []
    for name in list(score)[:min(3, max(1, n))]:
        i = next((i for i in np.argsort(score[name], kind="stable")[::-1] if all(abs(pos[i][0] - u[0]) >= cw or abs(pos[i][1] - u[1]) >= ch for u in used)), None)
        if i is not None: used.append(pos[i]); picks.append((name, pos[i]))
    full = im.copy(); full.thumbnail((cw * len(picks), ch * 2)); sheet = Image.new("RGB", (cw * len(picks), full.height + ch + 40), (20, 20, 20)); sheet.paste(full, (0, 0))
    d = ImageDraw.Draw(sheet); d.text((6, 4), f"full frame {im.width}x{im.height}", fill=(255, 255, 0))
    for k, (name, (x, y)) in enumerate(picks):
        sheet.paste(im.crop((x, y, x + cw, y + ch)), (k * cw, full.height + 20)); d.text((k * cw + 6, full.height + 4), f"{name} 1:1 @ {x},{y}", fill=(255, 255, 0))
        d.rectangle([x * full.width / im.width, y * full.height / im.height, (x + cw) * full.width / im.width, (y + ch) * full.height / im.height], outline=(255, 255, 0))
    _save(sheet, dst); return sheet.size

def _chatgpt(o, d):                                   # the chatgpt route drives your signed-in Chrome via gen/chatgpt.py (one request, refs attached); d = scratch dir
    from .gen import chatgpt
    name = "img"; prompt = " ".join(o.prompt.replace("[attach", "(attach").split())
    resolved = [str(pathlib.Path(r).resolve()) for r in o.ref]
    if any(re.search(r"\s", r) for r in resolved): _die("--ref paths with spaces are not supported on the chatgpt route")
    refs = f" [attach {' '.join(resolved)}]" if resolved else ""
    req = pathlib.Path(d, "req.txt"); req.write_text(f"Generate one image.\n{name}: {prompt}{refs}\n"); chatgpt.main([str(req), "--out", str(d)])
    got = pathlib.Path(d) / f"{name}.png"
    if not got.is_file(): _die(f"chatgpt route produced no {got.name} (see messages above)")
    return got

def main(a=None):
    ap = argparse.ArgumentParser(prog="filmkit image", description=__doc__); sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("gen"); g.add_argument("prompt"); g.add_argument("out"); g.add_argument("--route", default="gpt-image-2", choices=["chatgpt", *ROUTES]); g.add_argument("--ref", action="append", default=[])
    e = sp.add_parser("edit"); e.add_argument("src"); e.add_argument("prompt"); e.add_argument("out"); e.add_argument("--model", default="gpt-image-2"); e.add_argument("--size", default="16:9", help="output aspect; match the input to keep its composition")
    k = sp.add_parser("key"); k.add_argument("src"); k.add_argument("out"); k.add_argument("--key", default="ff00ff")
    f = sp.add_parser("finish"); f.add_argument("src"); f.add_argument("out"); f.add_argument("--seed", type=int, default=0); f.add_argument("--strength", type=float, default=1.0)
    p = sp.add_parser("paint-scene"); p.add_argument("name"); p.add_argument("out"); p.add_argument("--seed", type=int, default=1); p.add_argument("--layers")
    c = sp.add_parser("crop-review"); c.add_argument("src"); c.add_argument("out"); c.add_argument("--n", type=int, default=3, choices=[1, 2, 3]); c.add_argument("--size", default="600x450")
    r_ = sp.add_parser("repaint"); r_.add_argument("src"); r_.add_argument("out"); r_.add_argument("--labels"); r_.add_argument("--seed", type=int, default=0)
    o = ap.parse_args(a)
    _check_dir(o.out)
    if o.cmd == "paint-scene" and o.layers: _check_dir(pathlib.Path(o.layers) / "layer.png")
    if o.cmd in ("edit", "key", "finish", "crop-review", "repaint"): _need(o.src)
    if o.cmd == "repaint" and o.labels: _need(o.labels)
    for r in getattr(o, "ref", []): _need(r)
    if o.cmd == "crop-review": size = _size(o.size)
    if o.cmd == "gen" or o.cmd == "edit":
        from .gen.gen import Gen
        out = pathlib.Path(o.out)
        try:
            if o.cmd == "edit":
                src = pathlib.Path(o.src).resolve()
                if out.parent.resolve() == src.parent and out.stem == src.stem: _die("output must not share the input's folder and name (edit would overwrite or reuse it)")
            if o.cmd == "gen" and o.route == "chatgpt":
                with tempfile.TemporaryDirectory() as t: im = _open(_chatgpt(o, t)); im.load(); _save(im, out)   # free route: nothing to resume
            else:   # paid: cache + in-flight marker + cost.log persist beside OUT, keyed by the request, so a rerun resumes or reuses, never pays twice
                model = ROUTES.get(o.route) if o.cmd == "gen" else o.model; refs = o.ref if o.cmd == "gen" else [o.src]   # edit = image with the input as reference
                h = hashlib.sha256(repr((o.cmd, model, o.prompt, *([o.size] if o.cmd == "edit" and o.size != "16:9" else []), [(str(pathlib.Path(r).resolve()), pathlib.Path(r).stat().st_mtime_ns) for r in refs])).encode()).hexdigest()[:12]
                p = Gen(out=out.parent / ".filmkit-image", log=out.parent / "cost.log").image(f"{out.stem}-{h}", o.prompt, refs=refs, model=model, **({"size": o.size} if o.cmd == "edit" else {}))
                im = _open(p); im.load(); _save(im, out)
        except (OSError, ValueError, RuntimeError, TypeError, KeyError) as e:
            _die(f"{o.cmd} failed: {str(e).splitlines()[0] if str(e) else type(e).__name__}")
        print(out)
    elif o.cmd == "key":
        from .cut.key import key
        try: print(key(o.src, o.out, key=o.key))
        except (OSError, ValueError) as e: _die(f"key failed: {str(e).splitlines()[0]}")
    elif o.cmd == "finish":
        from .paint.finish import finish
        try: im = finish(_open(o.src), o.seed, o.strength)
        except (OSError, ValueError, TypeError, OverflowError) as e: _die(f"finish failed: {e}")
        _save(im, o.out); print(o.out)
    elif o.cmd == "paint-scene":
        from .paint.scene import paint_scene, SCENES
        if o.name not in SCENES: _die(f"unknown scene {o.name!r}; have {sorted(SCENES)}")
        try: r = paint_scene(o.name, seed=o.seed)
        except (OSError, ValueError, TypeError, OverflowError) as e: _die(f"paint-scene failed: {e}")
        _save(r.image, o.out); print(f"{o.name} -> {o.out} in {r.seconds:.1f} s")
        if o.layers:
            d = pathlib.Path(o.layers)
            try:
                d.mkdir(parents=True, exist_ok=True)
                for n, l in r.layers.items():
                    with atomic_replace(d / f"{n}.png") as tmp:
                        Image.fromarray(np.round(np.clip(l, 0, 1) * 255).astype(np.uint8), "RGBA").save(tmp, format="PNG")
            except (OSError, ValueError) as e: _die(f"cannot write layers to {d}: {e}")
    elif o.cmd == "repaint":
        from .paint.strokes import repaint
        im = _open(o.src).convert("RGB"); lab = None
        if o.labels:
            L = np.asarray(_open(o.labels).convert("RGB").resize(im.size, Image.NEAREST)).astype(np.int64); lab = np.unique((L[..., 0] << 16) | (L[..., 1] << 8) | L[..., 2], return_inverse=True)[1].reshape(L.shape[:2])
        try: arr = repaint(im, lab, seed=o.seed)
        except (OSError, ValueError, TypeError, OverflowError) as e: _die(f"repaint failed: {e}")
        _save(Image.fromarray(np.round(arr * 255).astype(np.uint8)), o.out); print(o.out)
    else:
        print(crop_review(o.src, o.out, o.n, size))
    return 0
