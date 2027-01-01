"""Per-shot tier: how much spend and motion each shot gets, decided by rules so a short brief needs no per-shot tuning.
hero = real motion worth a paid clip or a best-of-k key; simple = code-animated subject or props over a plate;
still = a painted plate the camera must move. Pure and deterministic; a human-set field is never overwritten.
Ideas (not code) from Mochizuki, CATImage and short-video-production, see docs/PRIOR_ART.md."""
import inspect, json, pathlib, re, sys
from .safeio import append_text, atomic_replace
from .lint import ZOOM, TRAVEL, speed, width

TIERS = ["still", "simple", "hero"]
FLOOR = {"still": .04, "simple": .02, "hero": .03}            # least camera travel, fraction of the frame per second
KEYS = {"still": 1, "simple": 1, "hero": 2}                    # key candidates (best-of-k feeds on k when a judge exists)
CUE = re.compile(r"(?i)\b(act|acts|transform\w*|turns? into|enters?|entrance|appears?|arrives?|bursts?|reveals?)\b")
IDLE = (None, "", "still", "breathe")                          # subject motions that do not move across the frame
FIELDS = ("tier", "tier_why", "k", "camera", "fx")

def _moves(s):
    subj = s.get("subject") or {}
    return subj.get("motion") not in IDLE or any(x.get("motion") not in (None, "", "still") for x in s.get("props") or [])

def pick(p, i):
    """The tier the rules give shot i, ignoring any stored tier."""
    s, last = p["shots"][i], len(p["shots"]) - 1
    if s.get("clip") or (CUE.search(s.get("beat") or "") and i in (0, last)): return "hero"
    return "simple" if _moves(s) else "still"

def _fill(p, s):
    """Fill only what the shot left out. Returns True if anything changed."""
    t, w, was = s["tier"], width(p), json.dumps(s, sort_keys=True)
    if KEYS[t] > 1: s.setdefault("k", KEYS[t])
    if t == "still": s.setdefault("fx", ["motes"])
    c = s.get("camera"); sec = s.get("seconds") or 0
    if c is None and t == "still": s["camera"] = c = {"move": "push"}
    if isinstance(c, dict) and c.get("amount") is None:        # an explicit amount is never touched: the floor sizes only a missing one
        c["amount"] = 1.0
        if c.get("move") in {**ZOOM, **TRAVEL} and sec and (w or c["move"] in ZOOM):
            v = speed(c, w, sec)
            if 0 < v < FLOOR[t] - 1e-12: c["amount"] = round(FLOOR[t] / v + 5e-4, 3)   # just past the floor, same move
    return was != json.dumps(s, sort_keys=True)

def assign(p):
    """Set tier on every shot (explicit wins) and fill missing fields. In place; returns True if the plan changed."""
    ch = False
    for i, s in enumerate(p["shots"]):
        if s.get("tier") not in TIERS:
            s["tier"] = pick(p, i); ch = True
        ch = _fill(p, s) or ch
    return ch

def escalate(p, shot_id, why="review failed"):
    """Bump one shot a tier (still -> simple -> hero) and say why in tier_why. Returns the new tier; hero stays hero."""
    s = next((x for x in p["shots"] if x["id"] == shot_id), None)
    if s is None: sys.exit(f"tier: unknown shot id {shot_id}; valid ids: {', '.join(x['id'] for x in p['shots'])}")
    if s.get("tier") not in TIERS: s["tier"] = pick(p, p["shots"].index(s))
    t = s["tier"]
    if t == "hero": return t
    s["tier"] = TIERS[TIERS.index(t) + 1]; s["tier_why"] = f"{t} -> {s['tier']}: {why}"
    if KEYS[s["tier"]] > 1: s["k"] = KEYS[s["tier"]]
    _fill(p, s)
    return s["tier"]

def _usd(p, shot):
    """Estimated keyframe and clip spend of one shot, at estimate.py's prices."""
    from . import estimate
    from .gen import route
    ip = lambda tag: route.image_price(estimate.image_model(p, tag))
    usd = sum(ip(j[0]) for j in estimate.key_jobs(p, {shot["id"]}))
    if shot.get("clip"):
        usd += (route.clip_plan(shot, p) if len(inspect.signature(route.clip_plan).parameters) >= 2 else route.clip_plan(shot))[2]
    return usd

def cost_table(p):
    """{'tiers': {tier: {'shots': n, 'usd': x}}, 'shared': usd, 'total': usd, 'rows': [(shot, tier, usd)]}; shared = character and gait sheets."""
    from . import estimate
    from .gen import route
    rows = [(s["id"], s.get("tier") or "still", _usd(p, s)) for s in p["shots"]]
    tiers = {t: {"shots": sum(r[1] == t for r in rows), "usd": sum(r[2] for r in rows if r[1] == t)} for t in reversed(TIERS)}
    shared = sum(route.image_price(estimate.image_model(p, tag))
                 for tag in estimate.needs_chars(p) + [j[0] for j in estimate.gait_jobs(p, {})])
    return {"tiers": tiers, "shared": shared, "total": sum(r[2] for r in rows) + shared, "rows": rows}

def summary(ct):
    t = ct["tiers"]
    return f"tiers: {t['hero']['shots']} hero, {t['simple']['shots']} simple, {t['still']['shots']} still, est ${ct['total']:.2f}"

def _log_cell(v):
    s = str(v)
    if not s or s.splitlines() != [s] or any(ord(c) < 32 or ord(c) == 127 for c in s):
        raise ValueError(f"tier: unsafe tier_curve field {v!r}")
    return s

def log_curve(f, p, verdict="-", append=True):
    """One tier_curve.tsv row per shot: shot, tier, est spend, review verdict. Data for a future learned router."""
    path, rows = pathlib.Path(f) / "tier_curve.tsv", cost_table(p)["rows"]
    if not append and path.exists(): return
    body = "".join(f"{_log_cell(i)}\t{_log_cell(t)}\t{u:.4f}\t{_log_cell(verdict)}\n" for i, t, u in rows)
    append_text(path, body)

def persist(f, p, fields=FIELDS):
    """Write the tier fields (and any extra shot fields) back into plan.json (keeps _doc and every other key); byte-identical when nothing changed."""
    f = pathlib.Path(f); path = f / "plan.json"
    if not path.exists(): return
    raw = json.loads(path.read_text()) if not path.is_symlink() and path.is_file() else json.loads(json.dumps(p))
    for r, s in zip(raw["shots"], p["shots"]): r.update({k: s[k] for k in fields if k in s})
    t = json.dumps(raw, indent=1) + "\n"
    if path.is_symlink() or not path.is_file() or path.read_text() != t:
        with atomic_replace(path) as tmp: tmp.write_text(t)
