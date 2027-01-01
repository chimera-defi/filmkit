"""timeline.json: the single source of truth for picture and sound. Schema + validator + cue lookup.

{ "fps":30, "w":1280, "h":720, "duration":10.0, "audio":"track.wav",
  "shots":[{"id":"a","start":0,"end":4,"src":"keys/a.png","move":[z0,z1,cx0,cy0,cx1,cy1],
            "clip":null, "draw":null, "in":{"type":"cut"|"fade"|"dissolve","dur":0.5}}],
  "end_fade":{"start":9,"dur":1},  "cues":{"hit":3.2} }
src = still image (camera move applied by code); clip = optional video clip used instead (video model);
draw = a canvas shot script (shots/<id>.js, see filmkit/canvas) rendered by the JS compositor. The same file drives
both renderers: filmkit.cut.render (ffmpeg; src/clip shots) and filmkit/canvas/render.sh (every kind).
"""
import json, math, sys, pathlib

def load(path):
    with open(path) as f: return json.load(f)

def is_num(x):
    if not isinstance(x, (int, float)) or isinstance(x, bool): return False
    try: return math.isfinite(x)
    except OverflowError: return False

def validate(t, base=".", allow_missing_audio=False):
    """Return a list of error strings (empty = valid). Malformed structures are reported, never raised."""
    e = []; base = pathlib.Path(base); base_root = base.resolve()
    if not isinstance(t, dict): return ["timeline must be a JSON object"]
    num = is_num
    for k in ("fps", "w", "h", "shots"):
        if k not in t: e.append(f"missing '{k}'")
    if e: return e
    for k, want_int in (("fps", False), ("w", True), ("h", True)):
        v = t[k]
        if not num(v) or v <= 0 or (want_int and not float(v).is_integer()):
            e.append(f"'{k}' must be a positive {'integer' if want_int else 'number'}")
    if e: return e
    shots = t["shots"]
    if not isinstance(shots, list): return ["'shots' must be a list"]
    prev = 0.0; seen = set()
    for i, s in enumerate(shots):
        if not isinstance(s, dict): e.append(f"shots[{i}]: must be an object"); continue
        p = f"shots[{i}]({s.get('id')})"
        if not s.get("id") or not isinstance(s["id"], str) or s["id"] in seen: e.append(f"{p}: id missing or duplicate")
        if isinstance(s.get("id"), str): seen.add(s["id"])
        start, end = s.get("start"), s.get("end")
        if not (num(start) and num(end) and 0 <= start < end):
            e.append(f"{p}: need 0 <= start < end")
        else:
            if abs(start - prev) > 1e-6: e.append(f"{p}: start {start} != previous end {prev} (gap/overlap)")
            prev = end
        if not (s.get("src") or s.get("clip") or s.get("draw")): e.append(f"{p}: needs src, clip or draw")
        for field in ("src", "clip", "draw"):
            f = s.get(field)
            if not f: continue
            q = pathlib.PurePosixPath(f) if isinstance(f, str) else None
            if not q or q.is_absolute() or ".." in q.parts or "\\" in f:
                e.append(f"{p}: path must be inside the film: {f}")
            else:
                try:
                    target = base / f
                    exists, regular = target.exists(), field not in ("src", "clip") or target.is_file()
                except OSError: exists = regular = False
                if not exists: e.append(f"{p}: file not found: {f}")
                elif not regular: e.append(f"{p}: not a regular file: {f}")
                else:
                    try: rp = (base / f).resolve()
                    except (OSError, RuntimeError): rp = None
                    if rp is None or (rp != base_root and base_root not in rp.parents): e.append(f"{p}: path must be inside the film: {f}")
        m = s.get("move")
        if m is not None and (not isinstance(m, (list, tuple)) or len(m) != 6 or not all(num(x) for x in m)): e.append(f"{p}: move needs 6 numbers")
        tr = s.get("in", {})
        if tr is not None:
            if not isinstance(tr, dict) or tr.get("type", "cut") not in ("cut", "fade", "dissolve"): e.append(f"{p}: bad transition type")
            elif "dur" in tr and not (num(tr["dur"]) and tr["dur"] >= 0): e.append(f"{p}: transition dur must be a non-negative number")
    d = t.get("duration")
    if d is None: d = prev
    if not num(d): e.append("duration must be a number"); d = None
    elif d is not None and start_ok(shots) and abs(d - prev) > 0.05: e.append(f"duration {d} != last shot end {prev}")
    aud = t.get("audio")
    if aud is not None:
        q = pathlib.PurePosixPath(aud) if isinstance(aud, str) else None
        if not q or q.is_absolute() or ".." in q.parts or "\\" in aud:
            e.append(f"path must be inside the film: {aud}")
        else:
            try:
                exists = (base / aud).is_file()
                present = (base / aud).exists()
            except OSError:
                exists = present = False
            try: rp = (base / aud).resolve(strict=True)
            except FileNotFoundError:
                try: rp = (base / aud).resolve()
                except (OSError, RuntimeError, ValueError): rp = None
            except (OSError, RuntimeError, ValueError): rp = None
            if not exists and not (allow_missing_audio and not present):
                e.append(f"file not found: {aud}")
            if rp is None or rp == base_root or base_root not in rp.parents:
                e.append(f"path must be inside the film: {aud}")
    ef = t.get("end_fade")
    if ef is not None and ef != {}:
        if not isinstance(ef, dict) or not num(ef.get("dur")) or ef.get("dur") <= 0 or (ef.get("start") is not None and not num(ef.get("start"))):
            e.append("end_fade needs a positive numeric dur (and numeric start, if given)")
        elif ef.get("start") is not None and d is not None and ef["start"] + ef["dur"] > d + 1e-6: e.append("end_fade runs past duration")
    cues = t.get("cues", {})
    if cues is None: cues = {}
    if not isinstance(cues, dict):
        e.append("cues must be an object")
    else:
        for n, c in cues.items():
            if not num(c): e.append(f"cue '{n}' is not a number")
            elif d is not None and not (0 <= c <= d): e.append(f"cue '{n}' at {c} outside 0..{d}")
    return e

def start_ok(shots):
    return all(isinstance(s, dict) and isinstance(s.get("start"), (int, float)) and not isinstance(s.get("start"), bool)
                               and isinstance(s.get("end"), (int, float)) and not isinstance(s.get("end"), bool) for s in shots)

def cue(t, name, shot_id=None):
    """Absolute cue time; with shot_id, shot-local seconds (what a shot's code wants)."""
    c = t["cues"][name]
    if shot_id is None: return c
    return c - next(s["start"] for s in t["shots"] if s["id"] == shot_id)

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit("usage: python -m filmkit.timeline TIMELINE.json")
    p = sys.argv[1]
    try: t = load(p)
    except OSError as e: sys.exit(f"timeline: cannot read {p}: {e.strerror or e}")
    except (ValueError, RecursionError) as e:
        sys.exit(f"timeline: invalid JSON in {p}: {e}")
    errs = validate(t, pathlib.Path(p).parent)
    print("\n".join(errs) or "timeline ok"); sys.exit(1 if errs else 0)
