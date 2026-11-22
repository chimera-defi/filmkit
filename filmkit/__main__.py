"""python -m filmkit new NAME [--seconds 2]: a ready film dir (timeline, one shot, art/, render, audio, review).
Files come from filmkit/template/; scripts in the film dir call this film-kit checkout by absolute path."""
import json, pathlib, sys

KIT = pathlib.Path(__file__).resolve().parents[1]
TEMPLATE = KIT / "filmkit" / "template"

def new(name, seconds=2.0):
    d = pathlib.Path(name)
    if d.exists() and any(d.iterdir()):
        sys.exit(f"{d} exists and is not empty")
    for src in sorted(TEMPLATE.rglob("*")):
        if src.is_dir():
            continue
        dst = d / src.relative_to(TEMPLATE); dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(src.read_text().replace("__KIT__", str(KIT)).replace("__SECONDS__", str(seconds)))
        if dst.suffix == ".sh":
            dst.chmod(0o755)
    (d / "out").mkdir(exist_ok=True)
    tl = {"fps": 30, "w": 1280, "h": 720, "duration": seconds, "cues": {"chime": round(seconds * 0.6, 2)},
          "shots": [{"id": "open", "start": 0, "end": seconds, "draw": "shots/open.js",
                     "in": {"type": "fade", "dur": 0.4}}],
          "end_fade": {"start": round(seconds - 0.4, 2), "dur": 0.4}}
    (d / "timeline.json").write_text(json.dumps(tl, indent=1) + "\n")
    print(f"{d}/ ready. Render: bash {d}/render.sh   Review: bash {d}/review/strip.sh   Sound: bash {d}/audio/make.sh")
    return d

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] != "new":
        sys.exit(__doc__)
    new(a[1], float(a[a.index("--seconds") + 1]) if "--seconds" in a else 2.0)
