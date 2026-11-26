"""filmkit plan lint: cheap checks on plan.json before any paid call. Idea from makevoid/claude-make-an-anime (MIT); code is ours.
A rule exists only where a paid failure in this repo justifies it (cite the doc line)."""
import re
from . import blocking
from .gen import route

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
        occ = set() if s.get("clip") else {h[1] for h in (blocking._near(blocking.asserted(t)) for _, t in blocking._texts(s)) if h}
        keyed = ([("subject", subj["prompt"])] if subj and subj.get("motion") not in ("walk", "run") else []) \
            + [(f"prop {x['name']}", x["prompt"]) for x in s.get("props") or []] + ([("fg", s["fg"]["prompt"])] if s.get("fg") else [])
        for tag, pr in keyed:   # FRICTION_STATUS.md S2 (sprite came back a painted scene); coldstart run1_FRICTION.md row 5 (unkeyed sprite paid twice)
            for k in SETTING:
                if tag == "fg" and k in occ: continue
                if re.search(rf"(?i)\b{k}\b", asserted(pr)):
                    err.append(f"{i}: keyed {tag} prompt names a setting ({k}); keyed art must be the subject alone, put the setting in plate"); break
        cs = s.get("cast")   # per-shot characters (plan `characters`): a beat that names one the shot does not cast is a missing figure
        if cs is not None:
            for c in (p.get("characters") if isinstance(p.get("characters"), dict) else {}):
                if re.search(rf"(?i)\b{c}\b", (s.get("beat") or "")) and c not in cs and c not in (subj.get("char"),): warn.append(f"{i}: the beat names {c} but cast is {cs}; add it to cast or it is not drawn")
            warn += [f"{i}: cast names {c}, not in plan characters" for c in cs if c not in (p.get("characters") if isinstance(p.get("characters"), dict) else {})]
        if cs == [] and isinstance(p.get("characters"), dict) and re.search(r"(?i)\b(?:girl|boy|man|woman|child|kid|person|lady)\b", s.get("beat") or "") and not re.search(r"(?i)\b(?:%s)\b" % "|".join(map(re.escape, p["characters"])), s.get("beat") or ""):
            warn.append(f"{i}: the beat names a person but no declared character ({', '.join(p['characters'])}) and cast is empty; name one or set cast")
        if subj and not s.get("scale") and re.search(r"(?i)\b(desk|sill|table|counter|shelf)\b", (s.get("beat") or "")) and (subj.get("h") or 0) > .4:
            warn.append(f"{i}: a figure at h {subj['h']} next to {re.search(r'(?i)desk|sill|table|counter|shelf', (s.get('beat') or ''))[0]}: set shot `scale` (a doll-sized figure on a desk needs it declared) or drop the subject")
        if s.get("tier") == "still" and s.get("clip"): warn.append(f"{i}: paid clip on a still-tier shot; set tier hero or drop it")
        c = s.get("camera"); sec = s.get("seconds")
        if s.get("clip") and isinstance(sec, (int, float)) and not isinstance(sec, bool) and sec > 0:
            cm_, csecs, _ = route.clip_plan(s)
            if sec > csecs + 1e-6:
                warn.append(f"{i}: shot is {sec:g} s but {cm_['model']} clip is {csecs} s (last {sec - csecs:g} s will hold)")
        if not isinstance(c, dict) or "move" not in c or not w or not isinstance(sec, (int, float)) or sec <= 0: continue   # check_plan reports it
        a = c.get("amount"); a = 1.0 if a is None else a; v = ZOOM.get(c["move"], 0) * a if c["move"] in ZOOM else TRAVEL.get(c["move"], 0) * a / w
        if v / sec > LIMIT:   # docs/LESSONS-cut11-ab.md "background morphs"; warning only, drift on wides is deliberate
            warn.append(f"{i}: camera {c['move']} x{a:g} moves {v / sec:.2f}/s of the frame (over {LIMIT}/s); the plate may morph")
    be, bw = blocking.lint(p)   # staging rules: occlusion, support, direction, focal, muted test (blocking.py)
    return err + be, warn + bw
