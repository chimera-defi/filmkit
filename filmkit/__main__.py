"""python -m filmkit new NAME [--seconds 2] [--size 1920x1080] [--fps 30] [--kit PATH]: a ready film dir.
python -m filmkit repoint FILM [--kit PATH]: rewrite the baked kit path in FILM's scripts.
python -m filmkit import SRC_MANIFEST FILM_DIR [ids ...] [--all]: copy art from another film (filmkit/importart.py).
Files come from filmkit/template/; scripts in the film dir call this film-kit checkout by absolute path."""
import argparse, json, pathlib, re, sys

KIT = pathlib.Path(__file__).resolve().parents[1]
TEMPLATE = KIT / "filmkit" / "template"

def new(name, seconds=2.0, size=(1280, 720), fps=30, kit=KIT):
    d = pathlib.Path(name)
    if d.exists() and any(d.iterdir()):
        sys.exit(f"{d} exists and is not empty")
    for src in sorted(TEMPLATE.rglob("*")):
        if src.is_dir():
            continue
        dst = d / src.relative_to(TEMPLATE); dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(src.read_text().replace("__KIT__", str(kit)).replace("__SECONDS__", str(seconds)))
        if dst.suffix == ".sh":
            dst.chmod(0o755)
    (d / "out").mkdir(exist_ok=True)
    tl = {"fps": fps, "w": size[0], "h": size[1], "duration": seconds, "cues": {"chime": round(seconds * 0.6, 2)},
          "shots": [{"id": "open", "start": 0, "end": seconds, "draw": "shots/open.js",
                     "in": {"type": "fade", "dur": 0.4}}],
          "end_fade": {"start": round(seconds - 0.4, 2), "dur": 0.4}}
    (d / "timeline.json").write_text(json.dumps(tl, indent=1) + "\n")
    print(f"{d}/ ready. Render: bash {d}/render.sh   Review: bash {d}/review/strip.sh   Sound: bash {d}/audio/make.sh")
    return d

def repoint(film, kit=KIT):
    pats = [(r'"[^"\n]*?(/filmkit/)', f'"{kit}\\1'), (r'(?<=mux with )\S*?(?=/filmkit/)', str(kit)),
            (r'PYTHONPATH="[^"]*"', f'PYTHONPATH="{kit}"')]
    for f in ("render.sh", "review/strip.sh", "audio/make.sh"):
        p = pathlib.Path(film) / f
        t = p.read_text()
        for a, b in pats:
            t = re.sub(a, b, t)
        p.write_text(t)
    print(f"{film}: scripts point at {kit}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["import"]:
        from .importart import main
        main(a[1:])
    ap = argparse.ArgumentParser(prog="filmkit", description=__doc__)
    ap.add_argument("cmd", choices=["new", "repoint"]); ap.add_argument("name")
    ap.add_argument("--seconds", type=float, default=2.0); ap.add_argument("--size", default="1280x720")
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--kit", type=pathlib.Path, default=KIT)
    o = ap.parse_args(a)
    kit = o.kit.resolve()
    if o.cmd == "repoint":
        repoint(o.name, kit)
    else:
        new(o.name, o.seconds, tuple(int(x) for x in o.size.lower().split("x")), o.fps, kit)
