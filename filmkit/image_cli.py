"""python3 -m filmkit image <cmd>: gen PROMPT OUT [--route chatgpt|gpt-image-2|flare] [--ref R]... | edit IN PROMPT OUT [--model M]
| key IN OUT [--key ff00ff] | finish IN OUT [--seed N] [--strength S] | paint-scene NAME OUT [--seed N] [--layers DIR]
| crop-review IN OUT [--n 3] [--size 600x450]"""
import argparse, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw

ROUTES = {"gpt-image-2": "gpt-image-2", "flare": "gpt-image-2.6-flare"}   # names in gen/models.json

def crop_review(src, dst, n=3, size=(600, 450)):
    """Sheet: the full frame scaled, then n 1:1 crops at the most detailed, brightest and darkest regions (deterministic)."""
    im = Image.open(src).convert("RGB"); a = np.asarray(im, np.float32).mean(-1); cw, ch = min(size[0], im.width), min(size[1], im.height)
    gx, gy = max(1, im.width // cw), max(1, im.height // ch)
    cells = [(a[j * ch:(j + 1) * ch, i * cw:(i + 1) * cw]) for j in range(gy) for i in range(gx)]; pos = [(i * cw, j * ch) for j in range(gy) for i in range(gx)]
    score = {"detail": [np.abs(np.diff(c, axis=1)).mean() + np.abs(np.diff(c, axis=0)).mean() for c in cells], "brightest": [c.mean() for c in cells], "darkest": [-c.mean() for c in cells]}
    picks, used = [], set()
    for name in list(score)[:max(1, n)]:
        i = next(i for i in np.argsort(score[name])[::-1] if i not in used); used.add(i); picks.append((name, pos[i]))
    full = im.copy(); full.thumbnail((cw * len(picks), ch * 2)); sheet = Image.new("RGB", (cw * len(picks), full.height + ch + 40), (20, 20, 20)); sheet.paste(full, (0, 0))
    d = ImageDraw.Draw(sheet); d.text((6, 4), f"full frame {im.width}x{im.height}", fill=(255, 255, 0))
    for k, (name, (x, y)) in enumerate(picks):
        sheet.paste(im.crop((x, y, x + cw, y + ch)), (k * cw, full.height + 20)); d.text((k * cw + 6, full.height + 4), f"{name} 1:1 @ {x},{y}", fill=(255, 255, 0))
        d.rectangle([x * full.width / im.width, y * full.height / im.height, (x + cw) * full.width / im.width, (y + ch) * full.height / im.height], outline=(255, 255, 0))
    sheet.save(dst, quality=90); return sheet.size

def main(a=None):
    ap = argparse.ArgumentParser(prog="filmkit image", description=__doc__); sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("gen"); g.add_argument("prompt"); g.add_argument("out"); g.add_argument("--route", default="gpt-image-2", choices=["chatgpt", *ROUTES]); g.add_argument("--ref", action="append", default=[])
    e = sp.add_parser("edit"); e.add_argument("src"); e.add_argument("prompt"); e.add_argument("out"); e.add_argument("--model", default="gpt-image-2")
    k = sp.add_parser("key"); k.add_argument("src"); k.add_argument("out"); k.add_argument("--key", default="ff00ff")
    f = sp.add_parser("finish"); f.add_argument("src"); f.add_argument("out"); f.add_argument("--seed", type=int, default=0); f.add_argument("--strength", type=float, default=1.0)
    p = sp.add_parser("paint-scene"); p.add_argument("name"); p.add_argument("out"); p.add_argument("--seed", type=int, default=1); p.add_argument("--layers")
    c = sp.add_parser("crop-review"); c.add_argument("src"); c.add_argument("out"); c.add_argument("--n", type=int, default=3); c.add_argument("--size", default="600x450")
    o = ap.parse_args(a)
    if o.cmd in ("gen", "edit"):
        from .gen.gen import Gen
        out = pathlib.Path(o.out)
        if o.cmd == "gen" and o.route == "chatgpt":
            sys.exit("chatgpt route: write a REQUESTS file and run `python3 -m filmkit.gen.chatgpt REQUESTS --out DIR` (it drives the operator's Chrome)")
        model = ROUTES.get(o.route) if o.cmd == "gen" else o.model; refs = o.ref if o.cmd == "gen" else [o.src]   # edit = image with the input as reference (no separate edit endpoint in gen.py)
        p = Gen(out=out.parent).image(out.stem, o.prompt, refs=refs, model=model); p.replace(out) if p != out else None; print(out)
    elif o.cmd == "key":
        from .cut.key import key; print(key(o.src, o.out, key=o.key))
    elif o.cmd == "finish":
        from .paint.finish import finish; finish(Image.open(o.src).convert("RGB"), o.seed, o.strength).save(o.out); print(o.out)
    elif o.cmd == "paint-scene":
        from .paint.scene import paint_scene
        r = paint_scene(o.name, seed=o.seed); r.image.save(o.out); print(f"{o.name} -> {o.out} in {r.seconds:.1f} s")
        if o.layers:
            d = pathlib.Path(o.layers); d.mkdir(parents=True, exist_ok=True)
            for n, l in r.layers.items(): Image.fromarray(np.round(np.clip(l, 0, 1) * 255).astype(np.uint8), "RGBA").save(d / f"{n}.png")
    else:
        print(crop_review(o.src, o.out, o.n, tuple(int(x) for x in o.size.lower().split("x"))))
    return 0
