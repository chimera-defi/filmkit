"""filmkit blocking lint: staging rules checked on plan.json before any paid call. Offline, stdlib only.
Ideas from JBORRAi ai-filmmaking-pipeline (blocking first: z-order, path, continuity) and studio-motion-director-skill
(staging check, muted test); both credited in docs/PRIOR_ART.md, code is ours. Each rule cites what justifies it.
`lint(plan) -> (errors, warnings)`; a shot's `lint_ok: '<reason>'` clears every rule for it."""
import re

NEG = re.compile(r"(?i)\b(?:no|without|not)\b[^,.]*")     # same negation as lint.py: "no tunnel" asserts nothing
OCCLUDER = r"tunnel|cave|door|doorway|gate|arch|archway|fence|tree|wall|bridge"
VERB = r"enters?|entering|into|through|behind|under|past|emerges?|emerging"
ROLLING = re.compile(r"(?i)\b(?:train|cart|car|boat|wagon|sled)s?\b")
GROUND = (.55, .95)                       # band of the frame height where a supported thing may sit
SUPPORT_MOTION = ("still", "drift-left", "drift-right")
SCENE_OVERLAP = .5                        # plates sharing this share of setting words are one scene
FOCAL_RATIO = 2.0
PLATE_BOILER = set("empty background plate view the setting only people animals or characters character added later "
                   "same place and light as wide medium close and of in with".split())

def asserted(text): return NEG.sub("", text or "")

def _texts(s):
    """(label, text) for every place a shot names what is on screen."""
    subj = s.get("subject") or {}
    return [("beat", s.get("beat"))] + ([("subject", subj.get("prompt"))] if subj else []) \
        + [(f"prop {x.get('name', '?')}", x.get("prompt")) for x in s.get("props") or []]

def occlusion(s):
    """docs/CANVAS.md:119 'at a tunnel mouth clip the train, never draw through the stone'; cut 14 drew the train over the tunnel."""
    if s.get("fg") or s.get("clip"): return []
    for tag, t in _texts(s):
        t = asserted(t)
        o, v = re.search(rf"(?i)\b({OCCLUDER})s?\b", t), re.search(rf"(?i)\b({VERB})\b", t)
        if o and v:
            return [f"{s['id']}: {tag} {v[1].lower()} a {o[1].lower()} but nothing is drawn in front of it; add fg {{prompt, side}} "
                    f"(the occluder) or a clip, or lint_ok with a reason (docs/CANVAS.md:119, cut 14)"]
    return []

def support(s):
    """Cut 14: a toy train slid along the sky. Rolling things sit on the ground band and move only by drift."""
    out = []
    for x in s.get("props") or []:
        if not ROLLING.search(asserted(f"{x.get('name', '')} {x.get('prompt', '')}")): continue
        if x.get("motion", "still") not in SUPPORT_MOTION or ("y" in x and not GROUND[0] <= x["y"] <= GROUND[1]):
            out.append(f"{s['id']}: prop {x.get('name', '?')} floats off its track (needs motion in {list(SUPPORT_MOTION)} "
                       f"and y in {GROUND[0]}..{GROUND[1]})")
    return out

def dead(s):
    """Muted test (studio-motion-director-skill): with sound off something must still change on screen."""
    c, subj = s.get("camera") or {}, s.get("subject") or {}
    moving = (c.get("move") and c.get("amount", 1.0) > 0) or (subj and subj.get("motion", "still") != "still") \
        or any(x.get("motion", "still") != "still" for x in s.get("props") or []) or s.get("fx") or s.get("clip")
    return [] if moving else [f"{s['id']}: dead shot, nothing changes with the sound off (add a camera move, motion, fx or clip)"]

def _words(plate):
    t = re.sub(r"\([^)]*\)", " ", plate or "")
    return {w for w in re.findall(r"[a-z]{3,}", t.lower()) if w not in PLATE_BOILER}

def same_scene(a, b):
    wa, wb = _words(a.get("plate")), _words(b.get("plate"))
    return bool(wa and wb) and len(wa & wb) / min(len(wa), len(wb)) >= SCENE_OVERLAP

def _pan(s): return {"pan-left": -1, "pan-right": 1}.get((s.get("camera") or {}).get("move", ""), 0)

def continuity(shots):
    """Direction (180-degree rule; cut 14 reversed pan between neighbours) and focal (JBORRAi one-camera rule) warnings."""
    out = []
    for a, b in zip(shots, shots[1:]):
        if a.get("lint_ok") or b.get("lint_ok") or not same_scene(a, b): continue
        if not b.get("cutaway"):
            if _pan(a) and _pan(b) and _pan(a) != _pan(b):
                out.append(f"{b['id']}: camera pans the opposite way to {a['id']} in the same scene (screen direction reversed); "
                           f"add cutaway or lint_ok")
            da, db = (a.get("subject") or {}).get("dir"), (b.get("subject") or {}).get("dir")
            if da and db and da != db:
                out.append(f"{b['id']}: subject walks the opposite way to {a['id']} in the same scene (180-degree rule); "
                           f"add cutaway or lint_ok")
        ca, cb = a.get("camera") or {}, b.get("camera") or {}
        sa, sb = (a.get("subject") or {}).get("prompt"), (b.get("subject") or {}).get("prompt")
        if sa and sa == sb and {ca.get("move"), cb.get("move")} == {"push", "pull"}:
            x, y = ca.get("amount", 1.0), cb.get("amount", 1.0)
            if min(x, y) > 0 and max(x, y) / min(x, y) > FOCAL_RATIO:
                out.append(f"{b['id']}: {ca['move']} x{x:g} then {cb['move']} x{y:g} on the same subject (lens feel changes); "
                           f"match the amounts or lint_ok")
    return out

def lint(p):
    """(errors, warnings) over plan `p`."""
    err, warn, shots = [], [], p.get("shots") or []
    for s in shots:
        if s.get("lint_ok"): continue
        err += occlusion(s); warn += support(s) + dead(s)
    return err, warn + continuity(shots)

def main(film):
    """Print one row per finding; return 1 when there is an error."""
    from . import make
    err, warn = lint(make.load_plan(film))
    for lvl, rows in (("ERROR", err), ("warn ", warn)):
        for r in rows: print(f"{lvl}  {r}")
    print(f"blocking: {len(err)} errors, {len(warn)} warnings")
    return 1 if err else 0
