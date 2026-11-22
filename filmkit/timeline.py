"""timeline.json: the single source of truth for picture and sound. Schema + validator + cue lookup.

{ "fps":30, "w":1280, "h":720, "duration":10.0, "audio":"track.wav",
  "shots":[{"id":"a","start":0,"end":4,"src":"keys/a.png","move":[z0,z1,cx0,cy0,cx1,cy1],
            "clip":null, "draw":null, "in":{"type":"cut"|"fade"|"dissolve","dur":0.5}}],
  "end_fade":{"start":9,"dur":1},  "cues":{"hit":3.2} }
src = still image (camera move applied by code); clip = optional video clip used instead (video model);
draw = a canvas shot script (shots/<id>.js, see filmkit/canvas) rendered by the JS compositor. The same file drives
both renderers: filmkit.cut.render (ffmpeg; src/clip shots) and filmkit/canvas/render.sh (every kind).
"""
import json, sys, pathlib

def load(path):
    with open(path) as f: return json.load(f)

def validate(t, base="."):
    """Return a list of error strings (empty = valid)."""
    e = []; base = pathlib.Path(base)
    for k in ("fps", "w", "h", "shots"):
        if k not in t: e.append(f"missing '{k}'")
    if e: return e
    prev = 0.0; seen = set()
    for i, s in enumerate(t["shots"]):
        p = f"shots[{i}]({s.get('id')})"
        if not s.get("id") or s["id"] in seen: e.append(f"{p}: id missing or duplicate")
        seen.add(s.get("id"))
        if not (0 <= s.get("start", -1) < s.get("end", -1)): e.append(f"{p}: need 0 <= start < end")
        if abs(s.get("start", 0) - prev) > 1e-6: e.append(f"{p}: start {s.get('start')} != previous end {prev} (gap/overlap)")
        prev = s.get("end", prev)
        if not (s.get("src") or s.get("clip") or s.get("draw")): e.append(f"{p}: needs src, clip or draw")
        for f in (s.get("src"), s.get("clip"), s.get("draw")):
            if f and not (base / f).exists(): e.append(f"{p}: file not found: {f}")
        m = s.get("move")
        if m is not None and (len(m) != 6 or not all(isinstance(x, (int, float)) for x in m)): e.append(f"{p}: move needs 6 numbers")
        if s.get("in", {}).get("type", "cut") not in ("cut", "fade", "dissolve"): e.append(f"{p}: bad transition type")
    d = t.get("duration", prev)
    if abs(d - prev) > 0.05: e.append(f"duration {d} != last shot end {prev}")
    ef = t.get("end_fade")
    if ef and ef["start"] + ef["dur"] > d + 1e-6: e.append("end_fade runs past duration")
    for n, c in t.get("cues", {}).items():
        if not (0 <= c <= d): e.append(f"cue '{n}' at {c} outside 0..{d}")
    return e

def cue(t, name, shot_id=None):
    """Absolute cue time; with shot_id, shot-local seconds (what a shot's code wants)."""
    c = t["cues"][name]
    if shot_id is None: return c
    return c - next(s["start"] for s in t["shots"] if s["id"] == shot_id)

if __name__ == "__main__":
    p = sys.argv[1]; errs = validate(load(p), pathlib.Path(p).parent)
    print("\n".join(errs) or "timeline ok"); sys.exit(1 if errs else 0)
