"""filmkit blocking lint: staging rules checked on plan.json before any paid call. Offline, stdlib only.
Ideas from JBORRAi ai-filmmaking-pipeline (blocking first: z-order, path, continuity) and studio-motion-director-skill
(staging check, muted test); both credited in docs/PRIOR_ART.md, code is ours. Each rule cites what justifies it.
`lint(plan) -> (errors, warnings)`; a shot's `lint_ok: '<reason>'` clears every rule for it."""
import math, re

NEG = re.compile(r"(?i)\b(?:no|without|not)\s+(?:(?:a|an|the|any)\s+)?[a-z][\w'-]*")     # "no tunnel" asserts nothing; lint.py reuses this
OCCLUDER = r"tunnel|cave|door|doorway|gate|arch|archway|fence|tree|wall|bridge"
VERB = r"enters?|entering|into|through|behind|under|past|emerges?|emerging"
ROLLING = re.compile(r"(?i)\b(?:train|cart|car|boat|wagon|sled)s?\b")
GROUND = (.55, .95)                       # band of the frame height where a supported thing may sit
SUPPORT_MOTION = ("still", "drift-left", "drift-right")
SCENE_OVERLAP = .5                        # plates sharing this share of setting words are one scene
FOCAL_RATIO = 2.0
PLATE_BOILER = set("empty background plate view the setting only people animals or characters character added later "
                   "same place and light as wide medium close and of in with inside indoors no exterior view daylight through windows establishing shot".split())

def asserted(text): return NEG.sub("", text or "")

def _texts(s):
    """(label, text) for every place a shot names what is on screen."""
    subj = s.get("subject") or {}
    return [("beat", s.get("beat"))] + ([("subject", subj.get("prompt"))] if subj else []) \
        + [(f"prop {x.get('name', '?')}", x.get("prompt")) for x in s.get("props") or []]

GAP = 3                                   # words allowed between the verb and the occluder ("into the tunnel", "through a dark tunnel")

def _near(t):
    """(verb, occluder) when a verb is followed by an occluder within GAP words, else None."""
    ws = re.findall(r"[a-z]+", t.lower())
    for i, w in enumerate(ws):
        if re.fullmatch(VERB, w):
            for j in range(i + 1, min(i + GAP + 2, len(ws))):
                m = re.fullmatch(rf"({OCCLUDER})(?:s|es)?", ws[j])
                if m: return w, m[1]
    return None

def _moves(s):
    return (s.get("subject") or {}).get("motion") not in (None, "", "still", "breathe") or any(
        x.get("motion") not in (None, "", "still") for x in s.get("props") or [])

def occlusion(s):
    """[(level, msg)]. docs/CANVAS.md:119 'at a tunnel mouth clip the train, never draw through the stone'; a film once drew the train over
    the tunnel. Error when something moves; a warning when nothing does (the text may just describe the scene). An fg must name the occluder."""
    if s.get("clip"): return []
    for tag, t in _texts(s):
        hit = _near(asserted(t))
        if not hit: continue
        v, o = hit
        if s.get("fg"):
            if re.search(rf"(?i)\b{o}(?:s|es)?\b", asserted((s["fg"] or {}).get("prompt"))): continue
            return [("error", f"{s['id']}: {tag} {v} a {o} but the fg prompt does not name it; make the fg the {o} (docs/CANVAS.md:119)")]
        return [("error" if _moves(s) else "warn",
                 f"{s['id']}: {tag} {v} a {o} but nothing is drawn in front of it; add fg {{prompt, side}} "
                 f"(the occluder) or a clip, or lint_ok with a reason (docs/CANVAS.md:119)")]
    return []

def support(s):
    """A toy train once slid along the sky. Rolling things sit on the ground band and move only by drift."""
    out = []
    for x in s.get("props") or []:
        if not ROLLING.search(asserted(f"{x.get('name', '')} {x.get('prompt', '')}")): continue
        y = x.get("y")
        y_ok = y is None or (isinstance(y, (int, float)) and not isinstance(y, bool) and math.isfinite(y))
        if (x.get("motion") or "still") not in SUPPORT_MOTION or not y_ok or (y is not None and not GROUND[0] <= y <= GROUND[1]):
            out.append(f"{s['id']}: prop {x.get('name', '?')} floats off its track (needs motion in {list(SUPPORT_MOTION)} "
                       f"and y in {GROUND[0]}..{GROUND[1]})")
    return out

def dead(s):
    """Muted test (studio-motion-director-skill): with sound off something must still change on screen."""
    c, subj = s.get("camera") or {}, s.get("subject") or {}
    amt = c.get("amount"); amt = 1.0 if amt is None else amt
    moving = (c.get("move") and amt > 0) or (subj and (subj.get("motion") or "still") != "still") \
        or any((x.get("motion") or "still") != "still" for x in s.get("props") or []) or s.get("fx") or s.get("clip")
    return [] if moving else [f"{s['id']}: dead shot, nothing changes with the sound off (add a camera move, motion, fx or clip)"]

def _words(plate):
    t = re.sub(r";\s*\w+ ?light through the windows", "", plate or "")   # the interior's light tail is boilerplate; "dusk"/"day" in a real setting is not
    t = re.sub(r"\([^)]*\)", " ", t)
    return {w for w in re.findall(r"[a-z]{3,}", t.lower()) if w not in PLATE_BOILER}

def same_scene(a, b):
    wa, wb = _words(a.get("plate")), _words(b.get("plate"))
    return bool(wa and wb) and len(wa & wb) / min(len(wa), len(wb)) >= SCENE_OVERLAP

def _pan(s): return {"pan-left": -1, "pan-right": 1}.get((s.get("camera") or {}).get("move", ""), 0)

def continuity(shots):
    """Direction (180-degree rule; a film reversed pan between neighbours) and focal (JBORRAi one-camera rule) warnings."""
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
            x, y = (ca.get("amount") if ca.get("amount") is not None else 1.0), (cb.get("amount") if cb.get("amount") is not None else 1.0)
            if min(x, y) > 0 and max(x, y) / min(x, y) > FOCAL_RATIO:
                out.append(f"{b['id']}: {ca['move']} x{x:g} then {cb['move']} x{y:g} on the same subject (lens feel changes); "
                           f"match the amounts or lint_ok")
    return out

def lint(p):
    """(errors, warnings) over plan `p`."""
    err, warn, shots = [], [], p.get("shots") or []
    for s in shots:
        if s.get("lint_ok"): continue
        occ = occlusion(s); err += [m for l, m in occ if l == "error"]; warn += [m for l, m in occ if l == "warn"] + support(s) + dead(s)
    return err, warn + continuity(shots)

def main(plan):
    """Print one row per finding for `plan` (the caller loads it); return 1 when there is an error."""
    err, warn = lint(plan)
    for lvl, rows in (("ERROR", err), ("warn ", warn)):
        for r in rows: print(f"{lvl}  {r}")
    print(f"blocking: {len(err)} errors, {len(warn)} warnings")
    return 1 if err else 0
