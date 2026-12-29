"""filmkit plan lint: cheap checks on plan.json before any paid call. Idea from makevoid/claude-make-an-anime (MIT); code is ours.
A rule exists only where a paid failure in this repo justifies it (cite the doc line)."""
import re
from . import blocking
from .gen import route

SETTING = "scene landscape background ground floor grass river bridge sky room shadow".split()
ZOOM, TRAVEL = {"push": .12, "pull": .12}, {"pan-left": 320, "pan-right": 320, "rise": 120, "drift": 80}   # helpers/auto.js MOVES
LIMIT = .08   # per second
asserted = blocking.asserted

def width(p):
    try: return int(str(p["size"]).lower().split("x")[0])
    except (KeyError, ValueError, TypeError): return 0      # no usable size: skip the camera check, check_plan reports it

def speed(c, w, sec):
    """Camera travel as a fraction of the frame per second (lint and tier share one formula)."""
    if not isinstance(c, dict) or not sec: return 0.0
    a = c.get("amount"); a = 1.0 if a is None else a; m = c.get("move")
    v = ZOOM[m] * a if m in ZOOM else (TRAVEL.get(m, 0) * a / w if w else 0)
    return v / sec

def lint(p):
    """(errors, warnings). A `lint_ok: '<reason>'` on a shot clears both rules for it."""
    err, warn = [], []
    w = width(p)
    for s in p["shots"]:
        if s.get("lint_ok"): continue
        i, subj = s["id"], s.get("subject") or {}
        occ = set() if s.get("clip") else {h[1] for h in (blocking._near(blocking.asserted(t)) for _, t in blocking._texts(s)) if h}
        keyed = ([("subject", subj["prompt"])] if subj and subj.get("motion") not in ("walk", "run") else []) \
            + [(f"prop {x['name']}", x["prompt"]) for x in s.get("props") or []] + ([("fg", s["fg"]["prompt"])] if s.get("fg") else [])
        for tag, pr in keyed:   # a keyed prompt that names a setting comes back as a painted scene that will not key, and is paid twice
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
            try: cm_, csecs, _ = route.clip_plan(s, p)
            except (LookupError, ValueError, TypeError, KeyError, AttributeError): pass   # a bad clip pin is reported by check_plan
            else:
                if sec > csecs + 1e-6:
                    warn.append(f"{i}: shot is {sec:g} s but {cm_['model']} clip is {csecs} s (last {sec - csecs:g} s will hold)")
        if not isinstance(c, dict) or "move" not in c or not w or not isinstance(sec, (int, float)) or sec <= 0: continue   # check_plan reports it
        a = c.get("amount"); a = 1.0 if a is None else a; v = speed(c, w, sec)
        if v > LIMIT:   # fast camera travel makes video models morph the background; warning only, drift on wides is deliberate
            warn.append(f"{i}: camera {c['move']} x{a:g} moves {v:.2f}/s of the frame (over {LIMIT}/s); the plate may morph")
    warn += payoff(p) + permanence(p) + reaction(p) + framing(p)
    be, bw = blocking.lint(p)   # staging rules: occlusion, support, direction, focal, muted test (blocking.py)
    return err + be, warn + bw


# Setup and payoff (docs/DIRECTOR_BRIEF.md "Cause and effect"): an object that is introduced comes back, and keeps its state. Warnings only.
_HELD = re.compile(r"(?i)\b(?:holds?|holding|carr(?:ies|y|ying)|rides?|riding|clutch(?:es|ing)?|grips?|gripping)\s+((?:[a-z-]+\s+){0,2}?)([a-z]+)(?=\s*(?:[,.;:()]|$|\b(?:in|on|at|over|across|toward|towards|into|from|to|and|as|while|with|above|beside|near|under|by|high|up|tight)\b))")
_DET = set("a an the her his their its my this that small tiny big large old new glowing little".split())
_NOT = set("hand hands arm arms head hair face eyes eye up it them him her breath still steady tight close back silent gaze pose position on".split())
_GONE = re.compile(r"(?i)\b(?:fl(?:y|ies|ew|ying)|float(?:s|ed|ing)?|drift(?:s|ed|ing)?|blow(?:s|n|ing)?)\s+(?:away|off)\b|\b(?:(?:is|are|gets?|got)\s+(?:lost|eaten|gone)|breaks?|broke|burns?|burned|burnt|sinks?|sank)\b")
_BACK = re.compile(r"(?i)\b(?:returns?|returned|comes?\s+back|came\s+back|found|lands?|landed|caught|eaten|rebuilt|rebuilds?|mended|repaired|pieces|ashes|wreck(?:age)?|remains)\b")
def _word(n): return rf"(?i)\b{re.escape(n)}(?:s|es)?\b"
def _stext(s):
    c = s.get("clip"); c = c if isinstance(c, str) else " ".join(str(v) for v in c.values()) if isinstance(c, dict) else ""
    return asserted(" ".join([s.get("beat") or ""] + [f"{x.get('name', '')} {x.get('prompt', '')}" for x in s.get("props") or []] + [c]))
def _drawn(s):
    return _stext(s) + " " + asserted(str((s.get("subject") or {}).get("prompt") or ""))
def payoff(p):
    """Warnings: an object planted and never mentioned again; an object that leaves or ends and then returns unchanged."""
    ch = set(p["characters"]) if isinstance(p.get("characters"), dict) else set()
    ch |= {(s.get("subject") or {}).get("char") for s in p["shots"]}
    ch = {str(c).lower() for c in ch if c}
    ss = [s for s in p["shots"] if isinstance(s, dict)]
    objs = {}   # head noun -> first shot index that names it as a prop or a held object
    for k, s in enumerate(ss):
        if s.get("lint_ok"): continue
        names = [str(x.get("name") or "").split()[-1:] for x in s.get("props") or []]
        names = [n[0] for n in names if n]
        for m in _HELD.finditer(asserted(s.get("beat"))):
            if m[2].lower() not in _DET: names.append(m[2])
        for n in names:
            n = n.lower(); n = n[:-1] if n.endswith("s") and not n.endswith("ss") and len(n) > 4 else n
            if len(n) >= 3 and n not in _NOT and n not in _DET and n not in ch: objs.setdefault(n, k)
    out = []
    for n, k in objs.items():
        later = [j for j in range(k + 1, len(ss)) if re.search(_word(n), _drawn(ss[j]))]
        if k < len(ss) - 1 and not later:
            out.append(f'{ss[k]["id"]}: plants "{n}"; no later shot brings it back (pay it off, show its new state, or cut it)')
        gone = next((j for j in range(k, len(ss)) if not ss[j].get("lint_ok") and re.search(_word(n) + r"[^.;]{0,40}?(?:" + _GONE.pattern[4:] + ")", asserted(ss[j].get("beat")))), None)
        if gone is None: continue
        for j in later:
            if j <= gone or ss[j].get("lint_ok"): continue
            if _BACK.search(_drawn(ss[j])): break                    # it came back: later shots may show it again
            if not _GONE.search(_drawn(ss[j])):
                out.append(f'{ss[j]["id"]}: "{n}" is back unchanged after {ss[gone]["id"]} ended it (show it returning, found, eaten or in pieces, or cut it)'); break
    return out

# Permanence: each shot's cut-out is drawn from its own beat, so an object a character holds that the next beat of the same
# character does not name drops out of the keyframe. Warn unless a beat puts it down, gives it away or loses it.
_PUT = re.compile(r"(?i)\b(?:puts?|sets?|lays?|placed?s?)\s+(?:\w+\s+){0,3}?down\b|\b(?:drops?|dropped|gives?|gave|hands?\s+over|lets?\s+go|leaves?|left|pockets?|hangs?|throws?|threw|tosses?|loses?|lost)\b")
def permanence(p):
    """Warnings: a held object missing from the next shot of the same character, with no beat that puts it away."""
    ss, out = [s for s in p["shots"] if isinstance(s, dict)], []
    who = lambda x: x["subject"].get("char") or "the character"
    for i, a in enumerate(ss):
        if not a.get("subject"): continue
        ca = who(a); k = next((k for k in range(i + 1, len(ss)) if ss[k].get("subject") and who(ss[k]) == ca), None)
        if k is None: continue
        b, between = ss[k], " ".join(_stext(x) for x in ss[i + 1:k])
        if a.get("lint_ok") or b.get("lint_ok") or _PUT.search(asserted(a.get("beat"))) or _PUT.search(_stext(b)): continue
        drawn = _drawn(b)   # the next cut-out is drawn from these words
        for m in _HELD.finditer(asserted(a.get("beat"))):
            n = m[2].lower()
            if len(n) >= 3 and n not in _DET and n not in _NOT and not re.search(_word(n), drawn) and not re.search(_word(n), between):
                out.append(f'{b["id"]}: {ca} held "{n}" in {a["id"]} and this beat does not name it (name it so the keyframe keeps it, or show it put down)')
    return out

# Cause and effect with feeling: an event needs a character reaction in the same shot or the next.
_EVENT = re.compile(r"(?i)\b(?:breaks?|shatters?|(?<!night )(?<!rain )(?<!snow )(?<!dusk )(?<!darkness )(?:falls?|fell)\s+(?:off|down|into|over|from|out)|(?:is|gets?|got)\s+(?:lost|eaten|found)|burns?|storm|gift|catches|wins?|saves?|rescues?)\b")
_REACT = re.compile(r"(?i)\b(?:gasps?|cr(?:y|ies|ying)|laugh(?:s|ing)?|smil(?:es?|ing)|startl(?:es?|ed)|flinch(?:es)?|cheers?|frowns?|looks?\s+up|reach(?:es)?|runs?\s+to|hugs?|sighs?|grins?|stares?|freezes?|jumps?|shouts?|claps?|squints?|winces?|trembles?|turns?\s+(?:to|toward|towards)|delight|joy|fear|worr(?:y|ied)|relie(?:f|ved)|surpris(?:e|ed))\b")
def framing(p):
    """Warnings: the same camera framing held more than 12 s (24 Dec review: it reads machine-made). Consecutive shots
    with the same camera move and amount are one framing across cuts; one long shot is one too."""
    ss = [s for s in p.get("shots") or [] if isinstance(s, dict)]
    out, run, tot, key = [], [], 0.0, object()
    def flush():
        nonlocal run, tot, key
        if run and tot > 12:
            out.append(f"{', '.join(run)}: the same camera framing held {tot:g} s across {len(run)} shot(s) (>12 s); cut or re-frame")
        run, tot, key = [], 0.0, object()
    for s in ss:
        c, sec = s.get("camera"), s.get("seconds")
        k = None
        if isinstance(c, dict):
            a = c.get("amount"); a = 1.0 if a is None else a
            try: a = float(a)
            except (TypeError, ValueError): a = None
            k = (c.get("move"), a)
        ok = isinstance(sec, (int, float)) and not isinstance(sec, bool) and sec > 0 and k is not None and not s.get("lint_ok")
        if ok and k == key: run.append(s["id"]); tot += float(sec)
        else:
            flush()
            if ok: run, tot, key = [s["id"]], float(sec), k
    flush()
    return out

def reaction(p):
    """Warnings: an event in a beat with no character reaction in the same shot or the next. Skipped when no characters are declared."""
    if not (isinstance(p.get("characters"), dict) and p["characters"]): return []
    ss, out = [s for s in p["shots"] if isinstance(s, dict)], []
    for k, s in enumerate(ss):
        m = None if s.get("lint_ok") else _EVENT.search(asserted(s.get("beat")))
        if not m: continue
        near = ss[k:k + 2]
        if not any(_REACT.search(_stext(x)) for x in near):
            a = " ".join(asserted(s["beat"])[:m.end()].split()[-3:])
            out.append(f'{s["id"]}: "{a}" and no one reacts in {near[0]["id"]}-{near[-1]["id"]} (give a character a reaction)')
    return out
