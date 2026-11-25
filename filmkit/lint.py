"""filmkit plan lint: cheap checks on plan.json before any paid call. Idea from makevoid/claude-make-an-anime (MIT); code is ours.
A rule exists only where a paid failure in this repo justifies it (cite the doc line)."""
import re
from . import blocking

SETTING = "scene landscape background ground floor grass river bridge sky room shadow".split()
NEG = re.compile(r"(?i)\b(?:no|without|not)\b[^,.]*")
ZOOM, TRAVEL = {"push": .12, "pull": .12}, {"pan-left": 320, "pan-right": 320, "rise": 120, "drift": 80}   # helpers/auto.js MOVES
LIMIT = .08   # per second

def asserted(text): return NEG.sub("", text or "")

def lint(p):
    """(errors, warnings). A `lint_ok: '<reason>'` on a shot clears both rules for it."""
    err, warn = [], []
    try: w = int(str(p["size"]).lower().split("x")[0])
    except (KeyError, ValueError, TypeError): w = 0      # no usable size: skip the camera check, check_plan reports it
    for s in p["shots"]:
        if s.get("lint_ok"): continue
        i, subj = s["id"], s.get("subject") or {}
        keyed = ([("subject", subj["prompt"])] if subj and subj.get("motion") not in ("walk", "run") else []) \
            + [(f"prop {x['name']}", x["prompt"]) for x in s.get("props") or []] + ([("fg", s["fg"]["prompt"])] if s.get("fg") else [])
        for tag, pr in keyed:   # FRICTION_STATUS.md S2 (sprite came back a painted scene); coldstart run1_FRICTION.md row 5 (unkeyed sprite paid twice)
            for k in SETTING:
                if re.search(rf"(?i)\b{k}\b", asserted(pr)):
                    err.append(f"{i}: keyed {tag} prompt names a setting ({k}); keyed art must be the subject alone, put the setting in plate"); break
        if s.get("tier") == "still" and s.get("clip"): warn.append(f"{i}: paid clip on a still-tier shot; set tier hero or drop it")
        c = s.get("camera"); sec = s.get("seconds")
        if not isinstance(c, dict) or "move" not in c or not w or not isinstance(sec, (int, float)) or sec <= 0: continue   # check_plan reports it
        a = c.get("amount"); a = 1.0 if a is None else a; v = ZOOM.get(c["move"], 0) * a if c["move"] in ZOOM else TRAVEL.get(c["move"], 0) * a / w
        if v / sec > LIMIT:   # docs/LESSONS-cut11-ab.md "background morphs"; warning only, drift on wides is deliberate
            warn.append(f"{i}: camera {c['move']} x{a:g} moves {v / sec:.2f}/s of the frame (over {LIMIT}/s); the plate may morph")
    be, bw = blocking.lint(p)   # staging rules: occlusion, support, direction, focal, muted test (blocking.py)
    return err + be, warn + bw
