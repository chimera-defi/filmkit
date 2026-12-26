"""python -m filmkit new NAME [--style vox-map [--script s.txt]] [--brief brief.md] [--seconds 2] [--size 1920x1080] [--fps 30]: a ready film dir.
python -m filmkit make FILM [--from S] [--until S] [--only S] [--ref ref.mp4] [--force-render] [--pick K] [--dry]: brief to film.
python -m filmkit loop FILM [--stage plan|keys|clips|render|gate] [--ref REF.mp4] [--dry]: gated review loop.
python -m filmkit render FILM [--preset draft|final] [--where host|sandbox] [--res 960x540|1080p]: render draft or final.
python -m filmkit blocking FILM: staging lint of plan.json (exit 1 on errors).
python -m filmkit sheet FILM.mp4 [--out DIR] [--w 390]: cut Catchy Pass phone-width sheets (first3.png, all.png).
python -m filmkit frames FILM.mp4 T1 T2 ... [--w 390] [--cols 4] [-o out.jpg]: one contact sheet of frames at those seconds, labelled with their times.
python -m filmkit facts FILM.mp4: one line: duration, WxH, fps, frames, MB, LUFS/true peak (or no audio).
python -m filmkit scan FILM.mp4 [--still 2.5]: first-second motion, flashes, still stretches (exit 1 on a flash or still).
python -m filmkit ratchet OLD.mp4 NEW.mp4 OUT.png [--old t,t,..] [--new t,t,..] [--w 320]: side-by-side recut sheet.
python -m filmkit tier FILM [--escalate SHOT]: show or raise per-shot tiers (hero|simple|still).
python -m filmkit doctor | pw: what this machine has | the playwright path.
python -m filmkit import SRC_MANIFEST FILM_DIR [ids ...] [--all] [--shots PATH] [--keep]: art from another film.
python -m filmkit image fetch|dots|sculpt-stills|gen|edit|key|finish|paint-scene|crop-review ... (see `image -h`).
python -m filmkit glsl fetch|list|add FILM STUDY: shader studies from glsl-studies (docs/GLSL_STUDIES.md).
python -m filmkit shader fetch|search|bundle: shader-skills functions (docs/SHADER_SKILLS.md).
python -m filmkit repoint FILM: no-op (film scripts find the kit at run time).
Files come from filmkit/template/; scripts in the film dir find this checkout via $FILMKIT_HOME or `import filmkit`."""
import argparse, json, math, pathlib, shutil, sys
from .safeio import atomic_replace

KIT = pathlib.Path(__file__).resolve().parents[1]
TEMPLATE = KIT / "filmkit" / "template"
MAX_DIM = 65535
MAX_FPS = 100_000
MAX_FRAMES = 10_000_000

def _finite(x):
    if not isinstance(x, (int, float)) or isinstance(x, bool):
        return False
    try:
        return math.isfinite(x)
    except OverflowError:
        return False

def new(name, seconds=2.0, size=(1280, 720), fps=30, brief=None, style=None, script=None):
    if name is None or not str(name).strip():
        sys.exit("film name must not be empty")
    d = pathlib.Path(name)
    if d.is_symlink(): sys.exit(f"{d} must not be a symlink")
    if d.exists():
        if not d.is_dir(): sys.exit(f"{d} exists and is not a directory")
        if any(d.iterdir()): sys.exit(f"{d} exists and is not empty")
    if not (_finite(seconds) and seconds > 0):
        sys.exit(f"{name}: seconds must be a finite number > 0")
    if not (isinstance(fps, int) and not isinstance(fps, bool) and 0 < fps <= MAX_FPS and _finite(fps)):
        sys.exit(f"{name}: fps must be a positive integer up to {MAX_FPS}")
    if not (isinstance(size, (tuple, list)) and len(size) == 2 and all(isinstance(x, int) and not isinstance(x, bool) and 0 < x <= MAX_DIM and _finite(x) for x in size)):
        sys.exit(f"{name}: size must look like WIDTHxHEIGHT with positive integers up to {MAX_DIM}")
    try:
        frame_count = seconds * fps
        if not _finite(frame_count) or frame_count > MAX_FRAMES:
            raise OverflowError
    except OverflowError:
        sys.exit(f"{name}: seconds and fps give too many frames (max {MAX_FRAMES})")
    script_text = None
    if style and script:
        try: script_text = pathlib.Path(script).read_text()
        except (OSError, UnicodeError) as e: sys.exit(f"{name}: cannot read script {script}: {e}")
    brief_text = None
    if brief:
        bp = pathlib.Path(brief)
        if not bp.exists(): sys.exit(f"{name}: brief not found: {brief}")      # exists, not is_file: a pipe (process substitution) is a valid brief and must not be read twice
        try: brief_text = bp.read_text()
        except (OSError, UnicodeError) as e: sys.exit(f"{name}: cannot read brief {brief}: {e}")
        from . import make as _make
        try:
            plan = _make.parse_brief(brief_text)
            _make.validate_plan(plan, f"{name}/plan.json")
        except ValueError as e: sys.exit(str(e))
        errs = _make.check_plan(plan)
        if errs: sys.exit("brief: " + "; ".join(errs))
    created = not d.exists()
    try:
        d.mkdir(parents=True, exist_ok=True)
        for src in sorted(TEMPLATE.rglob("*")):
            if src.is_dir() or ((brief or style) and src.name == "open.js"):
                continue
            dst = d / src.relative_to(TEMPLATE); dst.parent.mkdir(parents=True, exist_ok=True)
            with atomic_replace(dst) as tmp:
                tmp.write_text(src.read_text().replace("__SECONDS__", str(seconds)))
            if dst.suffix == ".sh":
                dst.chmod(0o755)
        (d / "out").mkdir(exist_ok=True)
    except OSError as e:
        if created and d.is_dir() and not d.is_symlink():
            shutil.rmtree(d, ignore_errors=True)
        sys.exit(f"{name}: cannot create film directory: {e}")
    if style:
        from .styles import vox_map
        vox_map.scaffold(d, script, size, fps, script_text=script_text)
        print(f"{d}/ ready (vox-map): see {d}/README.txt; first `PYTHONPATH={KIT} python3 -m filmkit.styles.vox_map.build {d}`")
        return d
    if brief:
        from . import make
        make.init_from_brief(d, pathlib.Path(brief), brief_text)
        from . import env
        print(f"{d}/ ready: edit {d}/plan.json, then `{env.kit() / 'bin/filmkit'} make {d} --until keys`")
        return d
    tl = {"fps": fps, "w": size[0], "h": size[1], "duration": seconds, "cues": {"chime": round(seconds * 0.6, 2)},
          "shots": [{"id": "open", "start": 0, "end": seconds, "draw": "shots/open.js",
                     "in": {"type": "fade", "dur": 0.4}}],
          "end_fade": {"start": round(seconds - 0.4, 2), "dur": 0.4},
          "endcard": {"seconds": 3.5, "lines": []}}
    with atomic_replace(d / "timeline.json") as tmp:
        tmp.write_text(json.dumps(tl, indent=1) + "\n")
    k = f"FILMKIT_HOME={KIT} "                          # film scripts find the kit through it unless filmkit is pip-installed
    print(f"{d}/ ready. Render: {k}bash {d}/render.sh   Review: {k}bash {d}/review/strip.sh   Sound: bash {d}/audio/make.sh")
    return d

def main(a=None):
    a = sys.argv[1:] if a is None else list(a)
    if a[:1] == ["import"]:
        from .importart import main as imp
        return imp(a[1:])
    if a[:1] == ["image"]:
        from .image import main as img
        return img(a[1:])
    if a[:1] == ["make"]:
        from . import make
        return make.main(a[1:])
    if a[:1] == ["render"]:
        from . import render
        return render.main(a[1:])
    if a[:1] == ["loop"]:
        from . import loop
        return loop.main(a[1:])
    if a[:1] == ["blocking"]:
        if len(a) != 2: sys.exit("usage: filmkit blocking FILM")
        from . import blocking, make
        return blocking.main(make.load_plan(pathlib.Path(a[1])))
    if a[:1] == ["sheet"]:
        from .review import sheets
        return sheets.main_sheet(a[1:])
    if a[:1] == ["frames"]:
        from .review import sheets
        return sheets.main_frames(a[1:])
    if a[:1] == ["facts"]:
        from . import check
        return check.main_facts(a[1:])
    if a[:1] == ["scan"]:
        from .review import scan
        return scan.main_scan(a[1:])
    if a[:1] == ["ratchet"]:
        from .review import sheets
        return sheets.main_ratchet(a[1:])
    if a[:1] == ["tier"]:
        from . import make, tier
        ap = argparse.ArgumentParser(prog="filmkit tier"); ap.add_argument("film"); ap.add_argument("--escalate", metavar="SHOT")
        o = ap.parse_args(a[1:]); f = pathlib.Path(o.film).resolve(); p = make.load_plan(f); tier.assign(p)
        if o.escalate: print(f"{o.escalate}: -> {tier.escalate(p, o.escalate, 'escalated by hand')}")
        if o.escalate: tier.persist(f, p)
        ct = tier.cost_table(p)
        for i, t, u in ct["rows"]: print(f"{i}\t{t}\t${u:.3f}")
        print(tier.summary(ct)); return 0
    if a[:1] == ["doctor"]:
        if len(a) != 1: sys.exit("usage: filmkit doctor")
        from . import env
        rows = env.doctor()
        for n, ok, det in rows: print(f"{'ok  ' if ok else 'MISS'} {n:11s} {det}")
        return 0 if all(ok for _, ok, _ in rows) else 1
    if a[:1] == ["shader"]:
        from . import shader_skills
        return shader_skills.main(a[1:])
    if a[:1] == ["glsl"]:
        from . import glsl_studies
        return glsl_studies.main(a[1:])
    if a[:1] == ["pw"]:
        if len(a) != 1: sys.exit("usage: filmkit pw")
        from . import env
        p = env.playwright(); print(p or ""); return 0 if p else 1
    if a[:1] == ["clean"]:
        from . import clean
        return clean.main(a[1:])
    ap = argparse.ArgumentParser(prog="filmkit", description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("cmd", choices=["new", "repoint"]); ap.add_argument("name")
    ap.add_argument("--seconds", type=float, default=2.0); ap.add_argument("--size", default=None)
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--kit", type=pathlib.Path, help="ignored")
    ap.add_argument("--style", choices=["vox-map"], help="vox-map: an engraved-map explainer (default size 1920x1080)")
    ap.add_argument("--script", help="with --style: narration text, one sentence per beat")
    ap.add_argument("--brief", help="brief.md: also write plan.json, timeline, manifest and a shot file per beat")
    o = ap.parse_args(a)
    if o.cmd == "repoint":
        d = pathlib.Path(o.name)
        if not d.is_dir():
            sys.exit(f"repoint: film not found: {o.name}")
        if not any(d.iterdir()):
            sys.exit(f"repoint: empty film directory: {o.name}")
        print(f"{o.name}: nothing to do, film scripts find the kit at run time ($FILMKIT_HOME or `import filmkit`)")
    else:
        if o.script and not o.style: sys.exit("--script needs --style vox-map")
        sz = o.size or ("1920x1080" if o.style else "1280x720")
        try:
            dims = tuple(int(x) for x in sz.lower().split("x"))
            if len(dims) != 2: raise ValueError
        except ValueError:
            sys.exit(f"bad --size {sz!r}: need WIDTHxHEIGHT, e.g. 1280x720")
        new(o.name, o.seconds, dims, o.fps, o.brief, o.style, o.script)
    return 0

if __name__ == "__main__":
    sys.exit(main())
