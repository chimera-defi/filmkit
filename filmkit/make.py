"""make: brief.md -> plan.json -> art -> sheet -> film -> sound -> review -> REPORT.md (QUICKSTART.md section 3).
python -m filmkit new NAME --brief brief.md; python -m filmkit make FILM [--from S] [--until S] [--only S]
[--ref ref.mp4] [--force-render] [--dry]. Every stage skips work whose output exists and says what to look at next."""
import argparse, inspect, json, math, os, pathlib, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from . import blocking, env, estimate, stale, styles, timeline, tier
from .lint import lint
from .cut import loud
from .cut.key import feather, key, on_key
from .gen import pick, route
from .gen.gen import Gen, read_marker, total_cost, video_cost
from .review import continuity, pops
from .safeio import atomic_replace, append_text

P = pathlib.Path
STAGES = ["plan", "keys", "clips", "sheet", "render", "audio", "review", "report"]
MOVES = ["push", "pull", "pan-left", "pan-right", "rise", "drift", "track"]
CYCLE = ["push", "pan-right", "rise", "pull"]
MOTIONS = ["breathe", "bob", "drift-left", "drift-right", "still", "rise", "walk", "run", "ride", "hold", "wave", "look"]
VERBS = ("ride", "hold", "wave", "look")   # cell-free procedural motions (helpers/verbs.js)
FXS = ["mist", "motes", "petals", "shafts"]
STYLE, LOOK = styles.look()["style"], styles.look()["sprite"]   # the default look (filmkit/styles/looks.json)
SPRITE_HEAD = ("one cut-out sprite on a plain flat solid magenta #ff00ff background, nothing else in the image: no scenery, "
               "no ground, no base or platform under the feet, no shadow, no frame. ")
SPRITE = SPRITE_HEAD + LOOK + ". Subject: "   # the default look's sprite line; tests pin it so old films keep their stale-art keys
def look_of(p): return styles.look(p.get("look")) or styles.look()
def sprite(p): return SPRITE_HEAD + look_of(p)["sprite"] + ". Subject: "   # == SPRITE for the default look: old films keep their keys
FRAMING = re.compile(r"(?i)^(wide|long|establishing|medium|mid|close(?:-?up)?)(?: shot)?\s*[:,-]\s*")
CLIP = re.compile(r"(?i)\s*\((clip|veo|video|act)\s*:\s*([^)]+)\)")   # act = the character acts in the clip (cast)
RANGE = r"(\d+):(\d{2}(?:\.\d+)?)\s*[-\u2013]\s*(\d+):(\d{2}(?:\.\d+)?)"
def span_of(beat):
    """A beat's own time range: "(0:00-0:07)" anywhere outside a (clip: ...), or a bare range opening the beat (after Wide: etc.)."""
    c = CLIP.sub("", beat)
    return re.search(rf"\(\s*{RANGE}\s*\)[.,:]?", c) or re.match(rf"\s*{RANGE}\b[.,:]?", FRAMING.sub("", c))
WV, RV = r"walk\w*|stroll\w*|wander\w*|strides?", r"runs?|running|dash\w*|hurr\w*|races?|racing|chases?"
RIDE, HOLD = re.compile(r"(?i)\b(?:rides?|riding|pedal\w*|cycl\w*|bicycle|bike|bell)\b"), re.compile(r"(?i)\b(?:hold\w*|lifts?|lifting|raises?|raising)\b")
WAVE, LOOKV = re.compile(r"(?i)\bwav(?:es?|ing)\b"), re.compile(r"(?i)\b(?:looks?|looking|gazes?|glances?|stares?|watch\w*)\b")
WHEELS = [[.2, .86, .14], [.8, .86, .14]]   # ride: wheel centres and radii as fractions of the sprite (edit in plan.json to fit the art); no `wheels`, no spokes or bell
SCALE = {"tiny": .35, "small": .6, "full": 1.0}
WHO = re.compile(r"(?i)\s*\((who|scale)\s*:\s*([^)]+)\)")      # (who: boy, girl) / (who: none) / (scale: .5)
WALK, RUN = re.compile(rf"(?i)\b(?:{WV})\b"), re.compile(rf"(?i)\b(?:{RV})\b")
LEFT = re.compile(rf"(?i)\b(?:{WV}|{RV}|rides?|riding|pedal\w*)\s+(?:to the\s+)?left(?:ward)?\b")   # "walks left", "runs to the left"; not "walks past the left bank"
TIMES = {"dusk": "dusk: low violet and orange light", "sunset": "sunset: low orange light", "evening": "evening: low amber light",
         "twilight": "twilight: violet blue light", "night": "night: dark blue, moonlit", "dawn": "dawn: pale pink and gold first light",
         "sunrise": "sunrise: pale pink and gold first light"}
DAYW = re.compile(r"(?i)\b(?:day|daytime|daylight|morning|noon|midday|afternoon|sunny)\b")
ADJ = r"(?:(?:red|white|green|blue|yellow|black|grey|gray|brown|brass|stone|wooden|iron|dark|old|low|long|tall|big|small|golden|steel)\s+){0,2}"
SCENERY = ("tunnel|viaduct|bridge|causeway|lake|river|reeds?|hillside|hills?|mountains?|forest|village|station|platform|window|sill|desk|"
           "lighthouse|waterfall|harbou?r|beach|shore|cliff|meadow|field|path|road|tracks?|train(?!\\s+tickets?)|carriage|boat|ship|castle|tower|barn|cottage|"
           "fountain|garden|bench|water")
MUST = re.compile(rf"(?i)\b({ADJ}(?:{SCENERY}))\b")
def must_show(beat, held=""):
    """Scenery a plate must hold, from a beat's nouns: 'dark tunnel', 'red train', 'stone viaduct' ... (a small rule list, not NLP)."""
    out = []
    for m in MUST.finditer(beat):
        w = m[1].lower()
        if w not in out and not any(w != o and w in o for o in out): out.append(w)
    own = set(re.findall(r"[a-z]{3,}", held.lower()))   # what the characters wear or carry is theirs, not scenery
    return [o for o in out if not any(o != x and o in x for x in out) and o.split()[-1] not in own][:5]
BLD = "lighthouse|house|cottage|hut|cabin|mill|church|chapel|temple|shop|store|station|tower|barn|castle|palace|school|library|inn|tavern|cafe|theatre|museum|hall|room|kitchen|workshop|attic|cellar"
DET = r"(?:the|a|an|her|his|their)"
AFTER = (r"(?=\s*(?:[,.;:!?)\u2014-]|$)|\s+(?:the|a|an|she|he|they|it|and|as|while|where|with|at|by|to|for|from|holding|looking|when|then|until|beside|near|on|in|his|her|their|who|that|but|or|under|over|into|toward|towards|after|before|so)\b)")   # a building noun ends the phrase; "castle walls", "cabin cruiser" name outdoor things
INSIDE = re.compile(rf"(?i)\binside\s+(?P<a>{DET}\s+(?:[a-z]+\s+)?(?:{BLD}))\b{AFTER}|\b(?P<b>in\s+{DET}\s+(?:[a-z]+\s+)?(?:room|hall|kitchen|cabin|stairwell|corridor|attic|cellar|bedroom|library|workshop))\b{AFTER}|\bindoors\b")
INNER = re.compile(r"(?i)\b(?:(?:the|a|an)\s+)?(?:(?:spiral|winding|wooden|stone|narrow|steep|iron|old|dark|great|long|small|big|tall|lamp|grand|round)\s+)?(?:stairs|staircase|stairwell|steps|ladder|room|hall|kitchen|cabin|corridor|desk|window)\b")
def interior_of(b0, m):
    """A beat set inside a building: the plate paints that interior (its stairs, room), never the first shot's exterior."""
    place = re.sub(r"(?i)^in\s+", "", m["a"] or m["b"] or "the building"); inner = next((x[0] for x in INNER.finditer(b0) if x[0].lower() not in place.lower()), "")
    return f"the inside of {place}" + (f", {inner}" if inner else "") + ", indoors, no exterior view"
def lighting(beat):
    """The time-of-day clause a plate prompt needs ('At dusk ...' painted in noon light was a one-shot test failure), or ''."""
    m = re.search(r"(?i)\b(" + "|".join(TIMES) + r")\b", beat); return "lighting: " + TIMES[m[1].lower()] if m else ""
PACE = {"walk": .9, "run": 1.6}                    # gait cycles per second
def _in_pace(x):
    m = x.get("motion") if isinstance(x, dict) else None
    return isinstance(m, str) and m in PACE
CAST = ". Keep the character's face, clothes and colours exactly as in the first frame; natural small movement, hair and cloth move; camera still; no text."
GAIT = (". A character animation {g}-cycle sheet: the same {char}, side profile facing right, shown in 8 evenly spaced "
        "{g} poses in a grid of 4 columns by 2 rows, reading left to right then top to bottom, one full {what}, each pose "
        "fully inside its own cell with clear space between cells, same size, feet on one shared baseline, no ground line drawn, plain flat "
        "solid magenta #ff00ff background, no text, no numbers, no grid lines, no shadows")
WHAT = {"walk": "walking stride cycle (contact, down, passing, up, then the other legs)",
        "run": "running stride, both feet off the ground in the flight poses"}
SIZE = {"wide": (.28, .88), "close": (.62, .97)}   # framing -> subject height and foot line (fractions of H)
FG = ("leafy foreground branches", "tall reed blades and wild flowers", "out-of-focus leaves and twigs")
MID = ("mossy tree trunk and wild shrubs", "low stone wall and ferns", "wooden fence post and tall reeds")
MID_BY = ((r"river|lake|sea|harbou?r|beach|shore|water|pier|quay|bridge|boat", ("weathered wooden post and tall reeds", "mossy river boulders and ferns", "leaning willow branch and reeds")),
          (r"station|platform|train|tracks?|village|town|street|cottage|house|castle|tower|road|path", ("low stone wall and wooden signpost", "weathered fence post and shrubs", "stone bollard and ivy")),
          (r"forest|wood|tree|pine|hill|mountain|cliff|meadow|field|valley|garden", ("mossy tree trunk and wild shrubs", "weathered boulder and ferns", "wooden fence post and wild flowers")))

def mid_set(where, bref=""):
    """Mid-layer prompts for a shot: the setting named first in `where` (then the brief) wins, so a meadow above the
    sea gets meadow props, not river boulders (cold run 5)."""
    hit = lambda t: min(((m.start(), j) for j, (rx, _) in enumerate(MID_BY) for m in [re.search(rf"\b(?:{rx})s?\b", t, re.I)] if m), default=None)
    h = hit(where) or hit(bref)
    return MID_BY[h[1]][1] if h else MID
TRACK = {"medium": (.95, 1.27), "close": (1.2, 1.5)}   # tracked gaits, thighs-up, feet below the frame: no planted foot to slide (auto.js track)
MARK = "// made from plan.json by make: edit plan.json, or delete this line to keep hand edits (make then leaves the file alone)\n"
DOC = json.loads(P(__file__).with_name("plan_doc.json").read_text())

J = lambda p: json.loads(P(p).read_text())
def _write_text(path, text):
    with atomic_replace(P(path)) as tmp: tmp.write_text(text)
def _symlink_dir(f, *names):
    return next((f / n for n in names if (f / n).is_symlink()), None)
def W(p, o):  # only touch the file when the content changes: a re-run must not make the film look out of date
    t = json.dumps(o, indent=1) + "\n"
    p = P(p)
    if p.is_symlink() or not p.exists() or p.stat().st_nlink > 1 or p.read_text() != t: _write_text(p, t)
def run(cmd, f): return subprocess.run([str(c) for c in cmd], cwd=f, env=env.env(), capture_output=True, text=True)
def probe(path, what, *x):
    return run(["ffprobe", "-v", "error", *x, "-select_streams", "v:0", "-show_entries", what, "-of", "csv=p=0", path],
               ".").stdout.strip().rstrip(",")   # some ffprobe builds print a trailing comma

CLOTHES = {"dress", "boots", "jeans", "glasses", "pants", "shorts", "trousers", "socks", "shoes", "gloves", "pajamas", "clothes", "overalls", "slippers", "sandals", "leggings", "tights", "dungarees"}
def strip_dress(c, who):
    """"the boy in the red coat waves" -> "the boy waves": a character's "in the <clothes>" runs up to its verb (a word in -s/-ed/-ing) or a place preposition."""
    w = c.split(); out = []; i = 0
    while i < len(w):
        out.append(w[i])
        if re.sub(r"\W", "", w[i].lower()) in who and i + 2 < len(w) and w[i + 1].lower() == "in" and w[i + 2].lower() in ("the", "a", "an"):
            j = i + 3
            while j < len(w) and j < i + 6 and not (re.search(r"[a-z]{2,}(?:s|ed|ing)\W*$", w[j]) and re.sub(r"\W", "", w[j].lower()) not in CLOTHES) and not re.fullmatch(PLACE, w[j].strip(".,!?"), re.I): j += 1
            i = j; continue
        i += 1
    return " ".join(out)

PLACE = r"(?<!-)\b(?:up into|up|down|along|at|in|on|onto|over|across|into|through|beside|by|near|under|past|towards?|from|where)\b(?!-)"
OBJ_VERB = re.compile(r"(?i)\b(?:holds?|holding|lifts?|lifting|raises?|raising|flicks?|flicking|pedals?|pedalling|pedaling|rides?|riding|rings?|ringing|catches?|catching|cups?|cupping|carries?|carrying)\b")
IN_HAND = re.compile(r"(?i)\b(?:in|on)\s+(?:her|his|their|my)\s+(?:open\s+)?(?:hands?|palms?|fingers?|arms?)\b")
TIME_GROUPS = {
    "day": r"(?:all\s+)?(?:at\s+(?:noon|midday|daytime)|in\s+(?:daylight|the\s+(?:morning|afternoon)|(?:summer\s+)?noon\s+light)|(?:summer\s+)?noon\s+light)",
    "dusk": r"(?:at\s+(?:dusk|sunset|twilight|evening)|in\s+the\s+evening)",
    "night": r"(?:at\s+(?:night|midnight))",
    "dawn": r"(?:at\s+(?:dawn|sunrise))",
}
TIME_ANY = re.compile(r"(?i)\b(?:" + "|".join(TIME_GROUPS.values()) + r")\b")
_LT_GROUP = {"day": "day", "noon": "day", "midday": "day", "morning": "day", "afternoon": "day",
             "dusk": "dusk", "sunset": "dusk", "evening": "dusk", "twilight": "dusk",
             "night": "night", "midnight": "night", "dawn": "dawn", "sunrise": "dawn"}
def _time_group(lt):
    m = re.search(r"(?i)\b(" + "|".join(_LT_GROUP) + r")\b", lt or "")
    return _LT_GROUP[m[1].lower()] if m else None

def strip_time(text, lt=""):
    """Remove time-of-day clauses that conflict with `lt` (e.g. 'at noon' on a dusk shot)."""
    grp = _time_group(lt)
    if not grp or not text: return text
    rx = r"(?i)\b(?:" + "|".join(v for k, v in TIME_GROUPS.items() if k != grp) + r")\b"
    out = re.sub(rx, "", text)
    out = re.sub(r"\s+([,;:.!?])", r"\1", out)
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"(?:^[,;]\s*|\s*[,;]\s*$)", "", out)
    return out.strip()

def _mask_obj(c):
    """Protect phrasal 'holds up' and 'in her hand' from being split by PLACE (word-char joiner prevents \\b match)."""
    c = re.sub(r"(?i)\b(holds?|holding|lifts?|lifting|raises?|raising)\s+up\b", lambda m: m[1] + "__FK__up", c)
    return IN_HAND.sub(lambda m: m[0].replace(" ", "__FK__"), c)

_OBJ_STOP = {"the", "a", "an", "her", "his", "their", "my", "its", "this", "that", "up", "in", "on", "of", "with", "small", "tiny", "big", "large", "shiny", "old", "new", "white", "blue", "red", "brown", "brass", "paper", "origami", "rectangular", "whole", "hand"}
def _obj_nouns(c):
    """Head noun(s) of ridden/held direct objects in a character clause, so sibling clauses about those objects leave empty plates."""
    m = OBJ_VERB.search(c)
    if not m:
        m2 = re.search(r"(?i)\bon\s+(?:her|his|their)\s+([a-z][a-z-]+)", c)
        return {m2[1].lower()} if m2 else set()
    rest = _mask_obj(c[m.start():])[len(m[0]):]
    tail = re.split(PLACE, rest, maxsplit=1)[0]
    ws = [re.sub(r"[^a-z]", "", x.lower()) for x in tail.split() if "__FK__" not in x]
    ws = [w for w in ws if len(w) >= 3 and w not in _OBJ_STOP]
    return {ws[-1]} if ws else set()

PRON = {"he", "she", "they", "him", "her", "his", "hers", "their", "it", "its"}
FW = set("the a an and or of in on at by to with into across from as out his her their its near past over under along through beside while where who that then he she they it up down".split())
VERBS_BARE = set("stand stands sit sits walk walks run runs wave waves wait waits look looks watch watches hold holds carry carries mend mends fish fishes sail sails row rows climb climbs see sees stands lean leans".split())
PREP = set("in on at by near under over across along beside through into past from to of with behind above below inside outside around toward towards".split())
FRAME_W = set("close wide medium long view shot up establishing".split())
def scrub(text, chars):
    """Last resort for an empty plate: no character id (or head noun) survives, with its determiner or conjunction ("Tom's Landing Stage" -> "Landing Stage");
    '' when only a bare word is left, not a phrase like "a bay" (the caller falls back to the base place). A verb or "where" clause orphaned by the removal goes too."""
    cut = r"\b(?:about|of|made|who|in|with|holding|wearing|carrying)\b|,"
    ws = {c.lower() for c in chars} | {(re.findall(r"[a-z]{3,}", re.split(cut, d.lower())[0]) or [""])[-1] for d in chars.values()} - {"", "small", "little", "young", "old"}
    t = re.sub(rf"(?i)(?:\b(?:the|a|an|his|her|their)\s+)?\b(?:{'|'.join(map(re.escape, ws))})(['’]s)?\b", lambda m: " " if m[1] else " \x00 ", text)   # \x00 marks a removed subject; a possessive leaves no gap
    t = re.sub(r"(?i)\b(?:where|who|that)\s+\x00.*$", "", t)   # "the wall where Mira mends nets": the clause lost its subject, cut it
    w, o, i = t.split(), [], 0
    while i < len(w):
        if w[i] != "\x00": o.append(w[i]); i += 1; continue
        i += 1
        if i < len(w) and w[i].lower().strip(",;.:") not in FW and (w[i].lower().strip(",;.:") in VERBS_BARE or re.search(r"(?i)[a-z](?:s|ed|ing)$", w[i].strip(",;.:"))):   # a bare verb left behind the subject: drop it and its object up to the next preposition
            i += 1
            while i < len(w) and w[i].lower().strip(",;.:") not in PREP: i += 1
    w = o
    while w and w[0].lower().strip(",;.:") in {"and", "or", "who", "that", "while", "then", "of"}: w.pop(0)   # a leading conjunction is orphaned; "along the path" is not
    while w and (w[-1].lower().strip(",;.:") in FW or w[-1].endswith(":")): w.pop()
    t = re.sub(r"\s+([,;.])", r"\1", " ".join(w)); t = re.sub(r"(?i)\b(?:and|or)\s+(?=\b(?:and|or)\b)", "", t); t = re.sub(r"(?i)([,;])\s*(?:and|or)\b", r"\1", t).strip(" ,;:")
    n = sum(1 for x in re.findall(r"[A-Za-z]+", t) if len(x) >= 3 and x.lower() not in FW | FRAME_W)
    return t if n >= 2 or (n == 1 and t.split()[0].lower() in FW | PREP) else ""   # one bare word is a fragment ("runs"); "a bay", "by the lighthouse" are places
def setting_of(beat, char, lt="", names=()):
    """The beat without its character clauses, ridden/held object clauses, or conflicting time-of-day clauses."""
    head = re.split(r"\b(?:in|with|holding|wearing|carrying)\b|,", (char or "").lower())[0]   # "a small girl" of "a small girl in ..."
    held = " ".join((re.findall(r"[a-z]{3,}", x) or [""])[-1] for y in re.findall(r"\b(?:holding|carrying|with)\b([^,]+)", (char or "").lower()) for x in re.split(r"\band\b", y))   # what the character carries, by its noun: "white" of "a white beard" can be the setting
    hw = re.findall(r"[a-z]{3,}", head)   # only the head noun names the figure: "lighthouse" in "an old lighthouse keeper" is the setting
    who = PRON | set(hw[-1:] + re.findall(r"[a-z]{3,}", held)) - {"the", "and", "small", "little", "young", "old"} | {n.lower() for n in names}   # names: the ids of a several-character brief ("Mira walks...")
    def isw(x):  # Match the same words in clauses and individual tokens, including "girl's" and "she'll".
        return any(word in who for word in re.findall(r"[a-z]+", x.lower()))
    raw_chunks = [x.strip() for x in re.split(r",|;", beat) if x.strip()]
    obj_nouns = set()
    for ch in raw_chunks:
        for sub in re.split(r"\band\b", ch):
            if who & set(re.findall(r"[a-z]+", sub.lower())):
                obj_nouns |= _obj_nouns(strip_dress(sub, who))
    def clause(c):   # the character's clause keeps only its place ("the boy runs up the path" -> "up the path"): no orphaned verb
        if obj_nouns and not MUST.search(c):
            cwords = set(re.findall(r"[a-z]+", c.lower()))
            if obj_nouns & cwords and not (who & cwords): return ""
            if re.match(r"(?i)^\s*it\b", c): return ""   # "it folds into a tiny paper bird..." describes the held object
        if not (who - {"its"}) & set(re.findall(r"[a-z]+", c.lower())): return " ".join(w for w in c.split() if not isw(w) or w.lower().strip(".,!?") == "its")   # "a boat with its own lamp" is no character clause
        c = strip_dress(c, who)
        if (m := OBJ_VERB.search(c)):
            rest = _mask_obj(c[m.start():])[len(m[0]):]
            pm = re.search(PLACE, rest, re.I)
            if not pm: return ""
            c = rest[pm.start():].replace("__FK__", " ")
            return " ".join(w for w in c.split() if not isw(w))
        w = c.split(); k = max((i for i, x in enumerate(w) if isw(x)), default=None)
        if k is None: return ""
        c = " ".join(w[k + 2:]) if not re.match(PLACE, w[k + 1] if k + 1 < len(w) else "", re.I) else " ".join(w[k + 1:])   # drop "sniffs", keep what it acts on
        return " ".join(w for w in c.split() if not isw(w))
    cl = []
    for ch in raw_chunks:
        if obj_nouns and not MUST.search(ch) and (obj_nouns & set(re.findall(r"[a-z]+", ch.lower()))) and not (who & set(re.findall(r"[a-z]+", ch.lower()))):
            continue
        subs = re.split(r"\band\b", ch) if (who & set(re.findall(r"[a-z]+", ch.lower())) or re.search(r"\b(?:is|are|was|were|has|have|\w+(?:s|ed|ing))\b", ch.lower())) else [ch]
        for c in subs:
            if not re.match(r"\s*(?:holding|carrying|wearing)\b", c):
                res = strip_time(clause(c), lt) if lt else clause(c)
                if len(res.split()) >= 3: cl.append(res)
    return ", ".join(cl)   # a clause that was mostly the character goes

NOT_ADV = {"lily", "belly", "family", "jelly", "holly", "bully", "rally", "ally", "butterfly", "july", "molly", "polly", "sally", "emily", "reply", "supply", "fly", "ugly"}
ADV = {"alone", "together", "there", "here", "just", "still", "again"}
def pose_of(beat, char, names=()):
    """What the character does, without where: a sprite prompt that names the place gets painted as a scene."""
    who = PRON | set(re.findall(r"[a-z]{3,}", re.split(r"\b(?:in|with|holding|wearing|carrying)\b|,", (char or "").lower())[0])) | {n.lower() for n in names}
    isw = lambda x: re.sub(r"['’]s$", "", x.lower().strip(".,!?")) in who
    cands = [c for c in re.split(r",|;|\band\b", beat) if who & set(re.findall(r"[a-z]+", c.lower()))]
    c = next((x for x in cands if OBJ_VERB.search(x)), cands[0] if cands else "")
    c = TIME_ANY.sub("", strip_dress(c, who)).strip()
    mc = _mask_obj(c) if OBJ_VERB.search(c) else IN_HAND.sub(lambda m: m[0].replace(" ", "__FK__"), c)
    parts = re.split(PLACE, mc, maxsplit=1)
    def clean(seg):
        out = []
        for w in seg.split():
            if "__FK__" in w: out.append(w.replace("__FK__", " "))
            elif not isw(w) and w.lower().strip(".,!?") not in {"a", "an", "the"}: out.append(w)
        act = " ".join(out)
        act = " ".join(w for w in act.split() if w.lower().strip(".,!?") not in ADV)   # "the boy alone on the hill" -> no verb
        return " ".join(w for w in act.split() if not (re.search(r"ly\W*$", w) and re.sub(r"\W", "", w.lower()) not in NOT_ADV)).strip()
    act = clean(parts[0])
    if not act and len(parts) > 1:
        m = re.search(r"\b([a-z]{2,}(?:s|ed|ing))\b", parts[1])
        if m and m[1].lower() not in CLOTHES | {"this", "his", "hers", "its", "as", "is", "was", "has"}:
            act = clean(re.split(PLACE, parts[1][m.start():], maxsplit=1)[0])
    return act or "standing"

def _clip_plan(s, p=None):
    return route.clip_plan(s, p) if p is not None and len(inspect.signature(route.clip_plan).parameters) >= 2 else route.clip_plan(s)

def _pick_questions(tag, shot, p=None):
    return pick.questions_for(tag, shot, p) if p is not None and len(inspect.signature(pick.questions_for).parameters) >= 3 else pick.questions_for(tag, shot)

def caps_of(line):
    """Header `caps: total 4, video 3, renders 3` over the defaults; a malformed pair is an error, not a silent default."""
    c = {"total": 2.0, "video": 1.8, "renders": 2}
    for part in filter(None, (x.strip() for x in (line or "").split(","))):
        m = re.fullmatch(r"(total|video|renders)\s*[:=]?\s*\$?(\d+(?:\.\d+)?)", part, re.I)
        if not m: raise ValueError(f"brief: caps `{part}` is not `total N`, `video N` or `renders N`")
        c[m[1].lower()] = int(m[2]) if m[1].lower() == "renders" else float(m[2])
    return c

def parse_brief(text):
    kv, beats, rest, cl = {}, [], [], []
    for ln in (x.strip() for x in text.splitlines()):
        m = re.match(r"(?i)(title|seconds|duration|style|look|character|size|fps|sound|palette|avoid|caps)\s*:\s*(.+)", ln)
        b = re.match(r"(?:[-*]|\d+\.)\s+(.+)", ln)
        if m and m[1].lower() == "character": cl.append(m[2].strip())   # repeatable: `character: boy = a boy in a red cap`
        if m: kv[m[1].lower()] = kv["character"] if m[1].lower() == "character" and "character" in kv else m[2].strip()
        elif b: beats.append(b[1].strip())
        elif ln and not ln.startswith("#"): rest.append(ln)
    title = kv.get("title", "Untitled")
    beats = beats or [x for x in re.split(r"(?<=[.!?])\s+", " ".join(rest)) if x][:4] or [title]
    n = len(beats); raw_sec = kv.get("seconds") or kv.get("duration") or "24"
    sm = re.match(r"\s*~?((?:\d+(?:\.\d+)?|\.\d+))(?![\d.])(?!\s*m(?:in|ins|inutes?)?\b)", str(raw_sec))      # leading number as before ('24 seconds', '22s total'); minutes are refused
    try: sec = float(sm[1]) if sm else 0.0
    except (ValueError, OverflowError): sec = float("nan")
    if not sm or not math.isfinite(sec) or sec <= 0: raise ValueError(f"brief: seconds `{raw_sec}` is not a positive number of seconds")
    raw_size = kv.get("size", "1920x1080")
    sm_sz = re.fullmatch(r"(\d+)[xX](\d+)", raw_size) if isinstance(raw_size, str) else None
    try: ok_sz = bool(sm_sz) and int(sm_sz[1]) > 0 and int(sm_sz[2]) > 0
    except ValueError: ok_sz = False
    if not ok_sz: raise ValueError(f"brief: plan size `{raw_size}` must look like WIDTHxHEIGHT with positive integers")
    raw_fps = kv.get("fps", 30)
    try: fps = int(raw_fps)
    except (ValueError, OverflowError): raise ValueError(f"brief: plan fps `{raw_fps}` must be a positive integer")
    if fps <= 0: raise ValueError(f"brief: plan fps `{raw_fps}` must be a positive integer")
    span = [span_of(b) for b in beats]; beats = [re.sub(r"\s+", " ", b.replace(m[0], " ", 1)).strip() if m else b for b, m in zip(beats, span)]
    if any(m and not FRAMING.sub("", CLIP.sub("", b)).strip() for b, m in zip(beats, span)): raise ValueError("brief: a beat has a time range but no text")
    if any(span):   # timed beats keep their own length; untimed ones share what is left of `seconds`; all timed: they set it
        try: dur = [round(int(m[3]) * 60 + float(m[4]) - int(m[1]) * 60 - float(m[2]), 2) if m else None for m in span]
        except (ValueError, OverflowError): raise ValueError("brief: a beat's time range is too large")
        if any(d is not None and not math.isfinite(d) for d in dur): raise ValueError("brief: a beat's time range is too large")
        if any(d is not None and d <= 0 for d in dur): raise ValueError("brief: a beat's time range ends before it starts")
        left, free = sec - sum(d for d in dur if d), dur.count(None)
        if free and left <= 0: raise ValueError(f"brief: timed beats fill {sec - left:g} s, nothing left of seconds: {sec:g} for untimed beats")
        secs = [d if d is not None else round(left / free, 2) for d in dur]; sec = round(sum(secs), 2) if not free else sec
        if free: j = max(i for i, d in enumerate(dur) if d is None); secs[j] = round(sec - sum(secs) + secs[j], 2)   # remainder on an untimed beat
    else:
        each = round(sec / n, 1)
        if sec - each * (n - 1) < each / 2: each = math.floor(round(sec / n * 100, 6)) / 100   # 11 beats in 5 s round up to 0.5 each and leave the last shot 0 s: round down instead
        if each <= 0: raise ValueError(f"brief: {n} beats do not fit in seconds: {sec:g} (each shot needs at least 0.01 s)")
        secs = [each] * (n - 1) + [round(sec - each * (n - 1), 2)]   # the last shot takes the exact remainder: 12.75 s must not become 12.8
    chars = {}   # id -> description; a single unnamed character keeps the legacy plan (no `characters`, every shot has it)
    for c in cl:
        m = re.match(r"([a-z][a-z0-9]*)\s*=\s*(.+)", c); head = re.split(r"\b(?:in|with|holding|wearing|carrying)\b|,", c.lower())[0]
        cid, desc = (m[1], m[2].strip()) if m else ((re.findall(r"[a-z]+", head) or ["c"])[-1], c)
        chars.setdefault(cid, desc)
    if chars: kv["character"] = next(iter(chars.values()))
    hn = next(iter(chars), None)        # the lone character's id (its head noun): once any beat names it, a beat naming neither it nor a pronoun has no figure
    named_somewhere = bool(hn) and len(chars) == 1 and any(re.search(rf"(?i)\b{hn}\b", b) for b in beats)
    PEOPLE = r"(girl|boy|man|woman|child|kid|person|lady|princess|prince|knight|farmer|sailor|traveller|traveler|baby|grandmother|grandfather|mother|father|teacher|monk|witch|wizard)"
    ROLE = {"keeper", "captain", "fisherman", "fisher", "baker", "painter", "soldier", "student", "doctor", "nurse", "cook", "chef",
            "king", "queen", "hunter", "shepherd", "gardener", "musician", "artist", "pilot", "driver", "guard", "merchant", "uncle", "aunt"}
    heads = [(re.findall(r"[a-z]+", re.split(r"\b(?:in|with|holding|wearing|carrying)\b|,", d.lower())[0]) or [""])[-1] for d in (list(chars.values()) or [kv.get("character") or ""])]
    human = bool(re.search(rf"(?i)\b{PEOPLE}\b", " ".join(chars.values()) or kv.get("character", ""))) or bool(ROLE & set(heads))   # a role counts as the head noun only: "keeper" of "lighthouse keeper", not "king" of "king penguin"
    lk = styles.look(kv["look"]) if kv.get("look") else None   # a named look; any other look: text is a style line (older briefs)
    style = kv.get("style") or (lk["style"] if lk else kv.get("look")) or STYLE
    char, snd, fx0 = kv.get("character"), kv.get("sound", "wind").lower(), (lk or styles.look())["fx"]
    style += "".join(f"; {k}: {kv[k]}" for k in ("palette", "avoid") if kv.get(k))   # every image prompt carries the colour script and the don'ts
    shots, base, prev = [], "", []
    for i, (beat, s) in enumerate(zip(beats, secs)):
        wm = {m[1].lower(): m[2].strip() for m in WHO.finditer(beat)}; beat = WHO.sub("", beat).strip()
        side, fm, cm = "left" if i == 0 else "right", FRAMING.match(beat), CLIP.search(beat)
        b0 = CLIP.sub("", FRAMING.sub("", beat)).strip().rstrip(".!?")   # "Close: x (clip: y)" -> x; framing and clip kept apart
        if len(chars) > 1:   # per-shot cast: `who:` names it, else the characters the beat names (in order); none named = nobody on screen
            named = [c for c in chars if re.search(rf"(?i)\b{c}\b", b0)]; named.sort(key=lambda c: re.search(rf"(?i)\b{c}\b", b0).start())
            cast = [c.strip().lower() for c in wm["who"].split(",") if c.strip().lower() in chars] if "who" in wm else named
        else: cast = []
        if len(chars) > 1 and not cast and "who" not in wm and prev and re.search(r"(?i)\b(?:he|she|they|his|her|him)\b", b0) and not re.search(rf"(?i)\b{PEOPLE}\b", b0):
            cast = [prev[0]]      # "She smiles": the figure of the shot before (a synonym like "the child" stays uncast; lint warns)
        prev = cast or prev
        cdesc = chars[cast[0]] if cast else char
        fr = (fm[1].lower() if fm else "medium"); fr = "close" if fr.startswith("close") else "wide" if fr in ("wide", "long", "establishing") else "medium"
        ids = "|".join(map(re.escape, chars)) if len(chars) > 1 else ""
        no_ids = lambda text: re.sub(rf"(?i)\b(?:{ids})\b", " ", text) if ids else text   # a character id "Dawn" is no time word
        bt = no_ids(beat)
        h, y = SIZE.get(fr, (.4, .9)); lt = lighting(no_ids(b0)); where = setting_of(b0, cdesc, lt, chars); inn = INSIDE.search(b0); pose = pose_of(b0, cdesc, ((cast[0] if cast else hn),) if (cast or hn) else ())
        for c in (chars if len(chars) > 1 else ()):   # every character, cast or only named ("who:" subset, a name in the setting), leaves the empty plate
            if c != (cast or [None])[0]: where = setting_of(where, chars[c], lt, chars) or where
        cid = cast[0] if cast else hn
        act = bool(cm and char and (cm[1].lower() == "act" or (cid and re.search(rf"(?i)\b{cid}\b", b0) and re.search(rf"(?i)\b{cid}\b|\b(?:he|she|they|his|her)\b", cm[2]))))   # she must be the beat's actor   # a clip that shows the character is a cast clip: keyframe with her, no sprite
        who = bool(char) and (not act) and ((len(chars) > 1 and bool(cast)) or (len(chars) <= 1 and (not named_somewhere or bool(re.search(rf"(?i)\b{hn}\b", b0)) or (bool(re.search(rf"(?i)\b(?:{'|'.join(PRON - {'its'} - ({'it'} if human else set()))})\b", b0)) and not re.search(rf"(?i)\b{PEOPLE}\b", b0)))))   # several characters: a shot naming none has no figure; "its own lamp" is the boat's: "its" never casts the figure, "it" only a non-human one
        if len(chars) > 1 and not act: where = scrub(where, chars)   # an act keyframe holds the character: nothing to scrub
        if inn: where = interior_of(b0, inn)   # after the character clauses are gone
        lead = not cast or cast[0] == next(iter(chars), None)   # gait cycle sheets exist for the default character only
        verb = next((v for v, rx in (("ride", RIDE), ("run", RUN), ("walk", WALK), ("wave", WAVE), ("hold", HOLD), ("look", LOOKV)) if rx.search(pose)), None)
        gait = verb if who and verb in PACE and lead else None
        mot = gait or (verb if who and human and verb in VERBS else None)
        d = -1 if mot and (gait or verb == "ride") and LEFT.search(b0) else 1
        if gait and fr != "wide": h, y = TRACK[fr]                # tracked walk: thighs-up, the feet below the frame edge
        sc = float(wm["scale"]) if "scale" in wm and re.fullmatch(r"\d*\.?\d+", wm["scale"]) else SCALE.get(wm.get("scale", ""))
        light = ("dusk" if re.search("dusk|sunset|evening|twilight|night", bt, re.I) else "dawn" if re.search(r"\b(?:dawn|sunrise)\b", bt, re.I)   # the beat beats the style line
                 else "dusk" if re.search("dusk|sunset|evening|twilight|night", kv.get("style") or kv.get("look") or "", re.I)
                 else shots[-1]["light"] if shots and not lt and not DAYW.search(beat) else "day")   # no time word: the plate is "same place and light as" the shot before
        if not inn: base = base or where or (scrub(b0, chars) if len(chars) > 1 else b0) or "the setting of the story"   # the first beat's setting anchors every plate (never an interior): one place, one light
        bref = (strip_time(base, lt) if lt else base) or ""   # drop conflicting time-of-day (e.g. "at noon") from base on a dusk shot
        lw = lt[10:].split(":")[0] if lt else light   # the interior's light, named: "dusk light through the windows"
        tail = f"; same place{'' if lt else ' and light'} as: {bref}" if not inn else f"; {'daylight' if lw == 'day' else lw + ' light'} through the windows"   # an interior never claims the exterior's place
        ms = must_show(b0, " ".join(chars.values()) or char or "")
        if inn: ms = [x for x in ms if not re.search(rf"\b(?:{BLD})\b", x)]   # the building is the setting, not scenery to add
        plate = (f"empty background plate, {fr} view, the setting only (no people, animals or characters; added later): "
                 + (f"{where}{tail}" if where and where != bref else bref)
)   # must_show and lighting join the prompt in estimate.key_jobs
        cw = "" if len(set(where.lower().split()) & set(pose.lower().split())) > len(where.split()) / 2 else where   # where = the action, not a place
        if act: plate = f"{fr} view: {cw or bref}; {cdesc}, {pose}{tail}"   # a keyframe WITH the character
        elif cm: plate = plate.replace("no people, animals or characters", "no people or main character") + \
            f". The clip starts from this frame, so paint its subject in place: {cm[2].strip()}"
        occ = None if cm else blocking._near(blocking.asserted(b0))
        fg_what = (f"foreground {occ[1]} mouth" if occ[1] in ("tunnel", "cave") else f"foreground {occ[1]}") if occ else FG[i % 3]
        mid_side = "right" if side == "left" else "left"
        mid_opts = mid_set(where, bref)
        fg_obj = ({"prompt": f"{fg_what} framing the {side} edge, soft, no characters", "side": side,
                   **({"overlap": 0.12} if who and fr in ("medium", "wide") else {})}
                  if ((fr != "close" and not act) and not inn) or occ else None)   # an interior has no outdoor foreground; occluder beats name the occluder
        mid_obj = ({"prompt": f"{mid_opts[i % len(mid_opts)]}, isolated on a plain background, no characters", "side": mid_side}
                   if fr != "close" and not act and not inn else None)
        cam_move = (("track" if fr != "wide" else "drift") if gait else
                    ("drift" if i % 3 == 1 else ("pan-right" if side == "left" else "pan-left")) if (fg_obj or mid_obj) else CYCLE[i % 4])
        if shots and {cam_move, shots[-1]["camera"]["move"]} == {"pan-left", "pan-right"}: cam_move = "drift"   # never reverse pan across consecutive shots
        shots.append({"id": f"s{i + 1}", "seconds": s, "beat": beat, "in": "fade" if i == 0 else "cut",   # dissolves between different scenes read as double exposures (cold-start judges)
            "plate": plate,
            **({"cast": cast} if len(chars) > 1 else {}), **({"scale": sc} if sc else {}), **({"must_show": ms} if ms else {}), **({"lighting": lt[10:]} if lt else {}),
            "subject": None if not who else {"prompt": f"{cdesc}, full body, " + ("side profile facing right, the whole bicycle in frame with both wheels, " if mot == "ride" else "") + f"pose: {pose}", "h": h, "y": y,
                "x": round(.5 - d * (.2 if fr == "wide" else .12), 2) if gait else .5, "motion": mot or ("look" if fr == "close" else "breathe"),   # x: room ahead of the walker
                **({"char": cast[0]} if cast else {}),
                **({"dir": d, "pace": PACE[gait]} if gait else {"dir": d, "wheels": WHEELS} if mot == "ride" else {})},
            "props": [{"name": c, "prompt": f"{chars[c]}, full body, pose: {pose_of(b0, chars[c], (c,))}", "x": round(.5 + .24 * (j % 2 * 2 - 1) * (1 + j // 2 * .3), 2),
                       "y": y, "h": round(h * .9, 2), "motion": "breathe"} for j, c in enumerate(cast[1:], 1) if not act],   # a cast clip animates the keyframe: no sprites on top
            "fg": fg_obj, "mid": mid_obj,
            "camera": {"move": cam_move, "amount": .5 if gait and fr == "wide" else 1.0},  # wide gait: near-still; layered shots pan away from fg for parallax
            "fx": list(fx0) + (["petals"] if re.search(r"petal|blossom", beat, re.I) else []),
            "light": light,   # the beat or style line, not the palette: it names dusk for the end only
            "clip": {"prompt": cm[2].strip(), "seconds": route.video_plan(s)[1], **({"cast": True} if act else {})} if cm else None})
    bed = "river" if "river" in snd else "none" if re.search("none|silent", snd) else "wind"
    return {"title": title, "seconds": sec, "size": raw_size, "fps": fps,
            "style": style, **({"look": kv["look"].strip().lower()} if lk else {}), **({"character": char} if char else {}), **({"characters": chars} if len(chars) > 1 else {}),
            "caps": caps_of(kv.get("caps")), "sound": {"bed": bed, "cues": []}, "shots": shots}

def init_from_brief(film, brief, text=None):
    if text is None:
        try: t = P(brief).read_text()
        except (OSError, UnicodeError) as e: sys.exit(f"{brief}: cannot read brief: {e}")
    else: t = text
    _write_text(film / "brief.md", t)
    try: plan = parse_brief(t)
    except ValueError as e: sys.exit(str(e))
    W(film / "plan.json", {"_doc": DOC, **plan})
    ok, message = s_plan(film, load_plan(film), None)
    if not ok:
        import shlex
        sys.exit(f"{message} Edit {film / 'plan.json'}, then run `filmkit make {shlex.quote(str(film))} --only plan` (bin/filmkit in the kit) to finish here.")
    print(message)

num = timeline.is_num

def load_plan(film):
    path = P(film) / "plan.json"
    try: raw = J(path)
    except OSError as e: sys.exit(f"{path} unreadable: {e.strerror or e}")
    except UnicodeDecodeError as e: sys.exit(f"{path} is not valid UTF-8: {e}")
    except json.JSONDecodeError as e: sys.exit(f"{path} invalid JSON: {e.msg} (line {e.lineno} column {e.colno})")
    except (ValueError, RecursionError) as e: sys.exit(f"{path} invalid JSON: {e}")
    return validate_plan(raw, path)

def validate_plan(raw, path):
    if not isinstance(raw, dict): sys.exit(f"{path}: plan must be a JSON object")
    if not isinstance(raw.get("shots"), list) or not all(isinstance(x, dict) and "id" in x for x in raw["shots"]):
        sys.exit(f"{path}: plan shots must be a list of objects with an id")
    for x in raw["shots"]:
        if x["id"] is None or isinstance(x["id"], (bool, dict, list, tuple, set)):
            sys.exit(f"{path}: plan shot id must be a string or number")
    for k in ("caps", "sound", "clips"):
        if k in raw and not isinstance(raw[k], dict): sys.exit(f"{path}: plan {k} must be an object")
    def bad(msg): sys.exit(f"{path}: {msg}")
    if "title" in raw and not isinstance(raw["title"], str): bad("plan title must be a string")
    if "seconds" in raw and not (num(raw["seconds"]) and raw["seconds"] > 0): bad("plan seconds must be a finite number > 0")
    if "size" in raw:
        sm_sz = re.fullmatch(r"(\d+)[xX](\d+)", raw["size"]) if isinstance(raw["size"], str) else None
        try: ok_sz = bool(sm_sz) and int(sm_sz[1]) > 0 and int(sm_sz[2]) > 0
        except ValueError: ok_sz = False
        if not ok_sz: bad("plan size must look like WIDTHxHEIGHT with positive integers")
    if "fps" in raw and not (isinstance(raw["fps"], int) and not isinstance(raw["fps"], bool) and raw["fps"] > 0): bad("plan fps must be a positive integer")
    caps = raw.get("caps") or {}
    for k in ("total", "video"):
        if k in caps and not (num(caps[k]) and caps[k] >= 0): bad(f"plan caps.{k} must be a finite non-negative number")
    if "renders" in caps and not (isinstance(caps["renders"], int) and not isinstance(caps["renders"], bool) and caps["renders"] >= 0):
        bad("plan caps.renders must be a non-negative integer")
    if "sound" in raw:
        snd = raw["sound"]
        if not isinstance(snd.get("bed"), str): bad("plan sound.bed must be a string")
        if not (isinstance(snd.get("cues"), list) and all(isinstance(c, dict) and num(c.get("t")) and isinstance(c.get("kind"), str) for c in snd["cues"])):
            bad("plan sound.cues must be a list of {t, kind} objects")
    for k in ("style", "look", "character"):
        if raw.get(k) is not None and not isinstance(raw[k], str): bad(f"plan {k} must be a string")
    if raw.get("keys") is not None and not isinstance(raw["keys"], dict): bad("plan keys must be an object")
    video_models = {m["model"] for m in route._DB["video"]}
    def clip_fields(c, where):
        if c.get("model") is not None:
            if not isinstance(c["model"], str): bad(f"{where}: clip.model must be a string")
            if c["model"] and c["model"].partition("@")[0] not in video_models: bad(f"{where}: unknown video model: {c['model']}")
        if c.get("min_motion") is not None and not num(c["min_motion"]): bad(f"{where}: clip.min_motion must be a finite number")
        if c.get("cast") is not None and not isinstance(c["cast"], bool): bad(f"{where}: clip.cast must be true or false")
    if "clips" in raw: clip_fields(raw["clips"], "plan clips")
    for idx, x in enumerate(raw["shots"]):
        sid = x.get("id")
        if "seconds" in x and not (num(x["seconds"]) and x["seconds"] > 0): bad(f"plan shot {sid}: seconds must be a finite number > 0")
        cam = x.get("camera")
        if cam is not None:
            if not isinstance(cam, dict) or not isinstance(cam.get("move"), str): bad(f"plan shot {sid}: camera must be an object with a move string")
            if cam.get("amount") is not None and not num(cam["amount"]): bad(f"plan shot {sid}: camera.amount must be a finite number")
        if "in" in x and not isinstance(x["in"], str): bad(f"plan shot {sid}: in must be a string")
        for k in ("plate", "lighting", "light", "beat"):
            if x.get(k) is not None and not isinstance(x[k], str): bad(f"plan shot {sid}: {k} must be a string")
        if x.get("scale") is not None and not num(x["scale"]): bad(f"plan shot {sid}: scale must be a finite number")
        if x.get("must_show") is not None and not isinstance(x["must_show"], (list, str)): bad(f"plan shot {sid}: must_show must be a list of words")
        if x.get("avoid") is not None and not (isinstance(x["avoid"], list) and all(isinstance(a, str) for a in x["avoid"])): bad(f"plan shot {sid}: avoid must be a list of strings")
        if x.get("refs") is not None and not (isinstance(x["refs"], str) or (isinstance(x["refs"], list) and all(isinstance(r, str) for r in x["refs"]))): bad(f"plan shot {sid}: refs must be a path or list of paths")
        if x.get("cast") is not None and not (isinstance(x["cast"], list) and all(isinstance(c, str) for c in x["cast"])): bad(f"plan shot {sid}: cast must be a list of character ids")
        if x.get("fx") is not None and not isinstance(x["fx"], list): bad(f"plan shot {sid}: fx must be a list")
        for k in ("subject", "fg", "mid"):
            v = x.get(k)
            if v is not None and (not isinstance(v, dict) or (v and not isinstance(v.get("prompt"), str))): bad(f"plan shot {sid}: {k} must be an object with a prompt string")
        props = x.get("props")
        if props is not None and (not isinstance(props, list) or not all(isinstance(pr, dict) and isinstance(pr.get("name"), str) and isinstance(pr.get("prompt"), str) for pr in props)):
            bad(f"plan shot {sid}: props must be a list of objects with name and prompt strings")
        clip = x.get("clip")
        if clip is not None:
            if not isinstance(clip, dict): bad(f"plan shot {sid}: clip must be an object or null")
            if clip.get("seconds") is not None and not num(clip["seconds"]): bad(f"plan shot {sid}: clip.seconds must be a finite number")
            if clip.get("prompt") is not None and not isinstance(clip["prompt"], str): bad(f"plan shot {sid}: clip.prompt must be a string")
            clip_fields(clip, f"plan shot {sid}")
    shots = [{**x, "id": str(x["id"])} for x in raw["shots"]]
    return {**{k: v for k, v in raw.items() if k != "_doc"}, "shots": shots}
LAYER_NAMES = ("subj", "fg", "mid", "plate", "cast", "clip")   # art file suffixes; a prop or character id must not take one

def check_plan(p):
    if not isinstance(p, dict): return ["plan must be a JSON object"]
    sh = p.get("shots") or []
    if not isinstance(sh, list) or not all(isinstance(s, dict) for s in sh): return ["plan shots must be a list of objects"]
    e = []
    if len({str(s.get("id")) for s in sh}) != len(sh): e.append("shot ids are not unique")
    if not isinstance(p.get("title"), str): e.append("plan title must be a string")
    if not isinstance(p.get("style"), str): e.append("plan style must be a string")
    sz = p.get("size"); sm = re.fullmatch(r"(\d+)[xX](\d+)", sz) if isinstance(sz, str) else None
    try: ok_sz = bool(sm) and int(sm[1]) > 0 and int(sm[2]) > 0
    except ValueError: ok_sz = False
    if not ok_sz: e.append("plan size must look like WIDTHxHEIGHT with positive integers")
    fps0 = p.get("fps")
    if not (isinstance(fps0, int) and not isinstance(fps0, bool) and fps0 > 0 and num(fps0)): e.append("plan fps must be a positive integer")
    if not (num(p.get("seconds")) and p["seconds"] > 0): e.append("plan seconds must be a positive number")
    caps = p.get("caps")
    if not isinstance(caps, dict):
        e.append("plan caps must be an object"); caps = {}
    else:
        for k in ("total", "video"):
            if not (num(caps.get(k)) and caps[k] >= 0): e.append(f"plan caps.{k} must be a finite number and non-negative")
        if not (isinstance(caps.get("renders"), int) and not isinstance(caps.get("renders"), bool) and caps["renders"] >= 0):
            e.append("plan caps.renders must be a non-negative integer")
    snd = p.get("sound")
    if not isinstance(snd, dict): e.append("plan sound must be an object")
    else:
        if not isinstance(snd.get("bed"), str): e.append("plan sound.bed must be a string")
        if not (isinstance(snd.get("cues"), list) and all(isinstance(c, dict) and num(c.get("t")) and isinstance(c.get("kind"), str) for c in snd["cues"])):
            e.append("plan sound.cues must be a list of {t, kind} objects")
    if p.get("character") is not None and not isinstance(p["character"], str): e.append("plan character must be a string")
    if p.get("characters") is not None and not (isinstance(p["characters"], dict) and all(isinstance(v, str) for v in p["characters"].values())):
        e.append("plan characters must be an object {id: description}"); p = {**p, "characters": None}
    def safe_id(v):
        if v is None or isinstance(v, (bool, dict, list, tuple, set)): return False
        text = str(v)
        if not text or text.startswith(".") or any(c in text for c in "/\\\0*?[]"): return False   # no path separators, glob characters or leading dot; spaces, unicode and numbers stay legal
        return text.splitlines() == [text] and not any(ord(c) < 32 or ord(c) == 127 for c in text)   # one line, no control characters in file names or logs
    bad_chars = [c for c in (p.get("characters") or {}) if not safe_id(c)]
    if bad_chars: e.append(f"character id {bad_chars[0]!r} must not be empty, start with '.', contain '/', '\\', '*', '?', '[', ']' or control characters")
    if set(p.get("characters") or {}) & set(LAYER_NAMES): e.append("a character id cannot be named subj, fg, mid, plate, cast or clip: its art would share a layer's file name")
    for s in sh:
        if not safe_id(s.get("id")):
            e.append(f"{s.get('id')!r}: shot id must not be empty, start with '.', contain '/', '\\', '*', '?', '[', ']' or control characters")
        if str(s.get("id")).startswith("char"): e.append(f"{s.get('id')}: shot ids starting with `char` are reserved for character art (art/char*.png)")
        if not num(s.get("seconds")): e.append(f"{s.get('id')}: seconds must be a number")
        elif s["seconds"] <= 0: e.append(f"{s.get('id')}: seconds must be > 0")   # load_plan refuses a 0 s shot, so the check must too
        clip0 = s.get("clip")
        if clip0 is not None and not isinstance(clip0, dict): e.append(f"{s.get('id')}: clip must be an object or null")
        elif isinstance(clip0, dict) and clip0.get("seconds") is not None and not num(clip0["seconds"]): e.append(f"{s.get('id')}: clip.seconds must be a number")
        if s.get("must_show") is not None and not isinstance(s["must_show"], (list, str)): e.append(f"{s.get('id')}: must_show must be a list of words")
        for k in ("plate", "lighting", "light", "beat"):
            if k in s and not isinstance(s[k], str): e.append(f"{s.get('id')}: {k} must be a string")
    if e and any("must be a number" in x for x in e): return e
    if num(p.get("seconds")) and abs(sum(s["seconds"] for s in sh) - p["seconds"]) > 0.05: e.append("shot seconds do not add up to plan seconds")
    for s in sh:
        i = s.get("id")
        cam = s.get("camera")
        if not isinstance(cam, dict) or not isinstance(cam.get("move"), str): e.append(f"{i}: camera must be an object with a move")
        elif cam["move"] not in MOVES: e.append(f"{i}: camera.move not in {MOVES}")
        subject = s.get("subject")
        if subject is not None and not isinstance(subject, dict):
            e.append(f"{i}: subject must be an object with a prompt"); subject = None
        props = s.get("props")
        if props is None: props = []
        elif not isinstance(props, list) or not all(isinstance(x, dict) for x in props):
            e.append(f"{i}: props must be a list of objects with name and prompt strings")
            props = [x for x in props if isinstance(x, dict)] if isinstance(props, list) else []
        clip = s.get("clip") if isinstance(s.get("clip"), dict) else {}
        fg = s.get("fg")
        if fg is not None and not isinstance(fg, dict):
            e.append(f"{i}: fg must be an object with a prompt"); fg = None
        for x in [subject] + props:
            if x and not (isinstance(x.get("motion", "still"), str) and x.get("motion", "still") in MOTIONS): e.append(f"{i}: motion {x.get('motion')} not in {MOTIONS}")
        if subject and subject.get("char"):
            ch = subject["char"]
            if not isinstance(ch, str): e.append(f"{i}: subject char must be a character id string")
            elif p.get("characters") and ch not in p["characters"]: e.append(f"{i}: subject char {ch} is not in plan characters")
            elif _in_pace(subject) and ch != next(iter(p.get("characters") or [ch])):
                e.append(f"{i}: walk or run cycles are drawn for the first (default) character only; use ride, wave, hold, look or breathe for {ch}")
        if any(x.get("motion") in VERBS for x in props): e.append(f"{i}: ride, hold, wave and look are for the subject only, not props")
        if s.get("scale") is not None and not (num(s["scale"]) and 0 < s["scale"] <= 2): e.append(f"{i}: scale must be a number in (0, 2]")
        if any(_in_pace(x) for x in props): e.append(f"{i}: motion walk or run is for the subject only, not props")
        if not p.get("character") and (_in_pace(subject) or clip.get("cast")):
            e.append(f"{i}: a walk or run subject, or a cast clip, needs plan `character` (the sheet and keyframe are drawn from it)")
        if subject and subject.get("motion") in ("walk", "run") and not (num(subject.get("pace", 0)) and subject.get("pace", 0) > 0):
            e.append(f"{i}: a walk or run subject needs pace > 0 (cycles per second)")
        if any(not isinstance(x.get("name"), str) or not re.fullmatch(r"[a-z0-9]+", x.get("name", "")) for x in props):
            e.append(f"{i}: every prop needs a name of lowercase letters or digits")
        if any(x.get("name") in LAYER_NAMES for x in props):
            e.append(f"{i}: a prop cannot be named subj, fg, mid, plate, cast or clip: its art would share a layer's file name")
        if fg and fg.get("overlap") is not None and not (num(fg["overlap"]) and 0 <= fg["overlap"] <= 0.5):
            e.append(f"{i}: fg.overlap must be a number in [0, 0.5]")
        if s.get("mid") is not None and not isinstance(s["mid"], dict):
            e.append(f"{i}: mid must be an object {{prompt, side}}")
        fx = s.get("fx", [])
        if not isinstance(fx, list) or any(x not in FXS for x in fx): e.append(f"{i}: fx not in {FXS}")
        if s.get("in") not in ("cut", "dissolve", "fade"): e.append(f"{i}: in must be cut, dissolve or fade")
    if not num(caps.get("video")):
        if not any(x.startswith("plan caps.video ") for x in e):
            e.append("plan caps.video must be a finite number")
    elif caps["video"] >= 0:
        cost = 0.0
        for s in sh:
            clip = s.get("clip")
            if isinstance(clip, dict):
                try: cost += _clip_plan(s, p)[2]
                except (LookupError, TypeError, ValueError, KeyError, AttributeError) as x: e.append(f"{s.get('id')}: clip routing: {x}")
        if cost > caps["video"] + 1e-9: e.append(f"clips cost ${cost:.2f}, more than caps.video ${caps['video']:.2f}: set `caps:` in the brief header (or caps in plan.json) to the task's budget, or drop a clip")
    return e

def build_timeline(p):
    w, h = (int(x) for x in p["size"].lower().split("x")); t, shots, cues = 0.0, [], {"start": 0.0}
    for i, s in enumerate(p["shots"]):
        a, b = round(t, 3), round(t + s["seconds"], 3)
        if i == len(p["shots"]) - 1: b = p["seconds"]
        shots.append({"id": str(s["id"]), "start": a, "end": b, "draw": f"shots/{s['id']}.js",
                      "in": {"type": s["in"], "dur": 0.6} if s["in"] != "cut" else {"type": "cut"}})
        if i and s["in"] == "dissolve": cues[f"d{i}"] = a
        t = b
    cues.update({f"c{i}": c["t"] for i, c in enumerate(p["sound"]["cues"])})
    return {"fps": p["fps"], "w": w, "h": h, "duration": p["seconds"], "cues": cues, "shots": shots,
            "end_fade": {"start": round(p["seconds"] - 0.8, 3), "dur": 0.8}}

def snap_clips(p):
    """Snap each shot's clip.seconds to an allowed duration for its routed video model and reconcile any stale trim. Returns True if any shot changed."""
    ch = False
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    for idx, s in enumerate(p["shots"]):
        c = s.get("clip")
        if not c or not isinstance(c, dict): continue
        if c.get("seconds") is not None and not num(c["seconds"]):
            continue
        _, secs, _ = _clip_plan(s, p)
        if c.get("seconds") != secs: c["seconds"] = secs; ch = True
        if c.get("trim") is not None:
            tr = c["trim"]
            to = tr.get("to") if isinstance(tr, dict) else tr
            frm = tr.get("from", 0) if isinstance(tr, dict) else 0
            if (not num(to)) or to > secs - 1e-6 or (num(frm) and frm >= to):
                cut = clip_trim(p["shots"], idx, secs)
                if cut is None:
                    c.pop("trim", None)
                else:
                    c["trim"] = cut if isinstance(tr, dict) else cut["to"]
                ch = True
    return ch

def clip_trim(shots, idx, clip_secs):
    """Manifest trim {'from': 0, 'to': cut_to} when the shot's cut length is shorter than the clip, else None.
    Keeps +0.6 s when the next shot dissolves in (build_timeline dissolve dur, docs/CANVAS.md:46)."""
    sec = shots[idx].get("seconds")
    if not (isinstance(sec, (int, float)) and not isinstance(sec, bool) and sec > 0): return None
    tail = 0.6 if idx + 1 < len(shots) and shots[idx + 1].get("in") == "dissolve" else 0.0
    to = round(sec + tail, 3)
    return {"from": 0, "to": to} if to < clip_secs - 1e-6 else None

def s_plan(f, p, o):
    changed = tier.assign(p)                               # a tier is a rule, not a choice: filled once, then plan.json wins
    chk = check_plan(p); errs, warns = lint(p); err = chk + errs
    clip_ch = snap_clips(p) if not chk else False
    if not chk and (changed or clip_ch): tier.persist(f, p, tier.FIELDS + (("clip",) if clip_ch else ()))
    if chk: print("[plan] plan.json has errors: tiers not written")
    if not chk:
        try: ct = tier.cost_table(p)
        except (LookupError, ValueError, TypeError, KeyError, AttributeError): ct = None
        if ct: print(f"[plan] {tier.summary(ct)}"); tier.log_curve(f, p, "-", append=False)
    for x in warns: print(f"[plan] warn: {x}")
    for s in p["shots"]:
        if s.get("lint_ok"): print(f"[plan] lint override {s['id']}: {s['lint_ok']}")
    if err: return False, "plan.json: " + "; ".join(err) + ". Fix plan.json and re-run."
    tl = build_timeline(p); W(f / "timeline.json", tl)
    m = J(f / "manifest.json") if (f / "manifest.json").exists() else {}
    m["helpers"] = list(dict.fromkeys(m.get("helpers", []) + ["particles", "look", "auto", "verbs"]))
    for k in ("images", "cycles", "clips"): m.setdefault(k, {})
    for idx, s in enumerate(p["shots"]):
        tag = f"{s['id']}_clip"
        if not s.get("clip") or tag not in m["clips"] or not isinstance(m["clips"][tag], dict): continue
        entry = m["clips"][tag]
        _, secs, _ = _clip_plan(s, p)
        to = entry.get("to")
        num_to = isinstance(to, (int, float)) and not isinstance(to, bool)
        if (num_to and to > secs - 1e-6) or (entry.get("from") == 0 and num_to):
            cut = clip_trim(p["shots"], idx, secs)
            if cut is None:
                entry.pop("to", None)
                if entry.get("from") == 0: entry.pop("from", None)
            else:
                entry.update(cut)
    W(f / "manifest.json", m)
    if (f / "shots").is_symlink(): return False, f"refusing a symlinked shots dir: {f / 'shots'}"
    (f / "shots").mkdir(exist_ok=True)
    for s in p["shots"]:
        sf = f / "shots" / f"{s['id']}.js"
        body = MARK + f"FK.auto({json.dumps({**s, 'id': str(s['id'])}, indent=1)});\n"   # a file that still starts with MARK follows plan.json
        if sf.is_symlink() or not sf.exists() or (sf.read_text().startswith(MARK) and sf.read_text() != body): _write_text(sf, body)
    bad = timeline.validate(tl, f)
    return not bad, "; ".join(bad) or f"{len(p['shots'])} shots, {p['seconds']} s, timeline and manifest written"

def gait_prompt(g, p, retry=False):
    char_ = re.sub(r"(?i)^(?:a|an|the)\s+", "", p["character"])
    return look_of(p)["sprite"] + GAIT.format(g=g, char=char_, what=WHAT[g]) + (
        ". Each pose fully inside its own cell: leave wide empty magenta margins, no figure touching a cell edge" if retry else "")

def gait_cycle(gen, f, g, p):
    """One pose sheet per gait -> 8 aligned cells (recipes/walk-cycle.md). The grid is checked (a figure cut by a cell edge makes
    half-frames); one retry with the margin stressed, then an error naming the problem."""
    from .cut import cells
    art, char = f / "art", f / "art/char.png"
    msgs = []
    for tag in (f"gait_{g}_sheet", f"gait_{g}_sheet2"):
        sh = art / f"{tag}.png"
        if not sh.exists():
            pr = gait_prompt(g, p, tag.endswith("2")); rf = [char] if char.exists() else []
            mdl = estimate.image_model(p, tag); kw = {"model": mdl} if mdl else {}
            gen.image(tag, pr, refs=rf, size="16:9", **kw); stale.stamp(sh, stale.input_key(pr, rf, "16:9", mdl), mdl)
        bad = ([] if on_key(sh) >= .4 else ["not on magenta"]) + cells.grid_ok(sh, 4, 2)
        if not bad: break
        msgs.append(f"{sh.name}: " + ", ".join(bad))
    if bad: raise RuntimeError(f"{g} sheets failed ({'; '.join(msgs)}); delete them and re-run `make --only keys`")
    r = cells.build(sh, art / f"gait_{g}", g, 4, 2)      # frames relative to the film dir, as the manifest wants them
    return {"frames": [str(P(x).relative_to(f)) for x in r["frames"]], "fx": r["fx"], "fy": r["fy"], "stride": r["stride"], "n": len(r["frames"])}

def s_keys(f, p, o):
    shots = getattr(o, "shots", None); ov = getattr(o, "pick", None)
    Kf = lambda sid: pick.shot_k(p, sid, ov)               # per-shot k: --pick, else the shot's k, else plan keys.k; 1 without FILMKIT_JUDGE
    t = estimate.table(f, p, shots, getattr(o, "redo", False), k=Kf); print(estimate.render(t), flush=True)
    if t["over"]: return False, estimate.render(t) + "; raise caps in plan.json"
    art = f / "art"
    bad = _symlink_dir(f, "art", "review")
    if bad: return False, f"refusing a symlinked {bad.name} dir: {bad}"
    art.mkdir(exist_ok=True); caps, style = p["caps"], p["style"]
    gen = Gen(out=art, cap=caps["total"], cap_video=caps["video"]); m = J(f / "manifest.json"); char = art / "char.png"
    redo = getattr(o, "redo", False)
    STALE = "{}: prompt or reference changed since this art was made; stale art kept. `make --only keys --redo` archives it to art/rejected/ and pays again, or delete it"
    cdesc = {t: v for _, v, t in estimate.chars(p)}
    for ct in estimate.needs_chars(p, shots):   # one sheet per character the kept shots draw: art/char.png (default), art/char_<id>.png
        cpng = art / f"{ct}.png"; cp = sprite(p) + f"{cdesc[ct]}, full body, side view"; mdl = estimate.image_model(p, ct); kw = {"model": mdl} if mdl else {}
        ck = stale.input_key(cp, [], "1:1", mdl); st = stale.state(cpng, ck, legacy=stale.input_key(cp, [], "1:1"), model=mdl)
        if st == "stale" and not redo: return False, STALE.format(ct)
        if st == "stale": stale.archive(cpng, "inputs changed")
        if st != "fresh": gen.image(ct, cp, size="1:1", **kw); stale.stamp(cpng, ck, mdl)
    gerrs = []   # a failed gait sheet is reported; the plates, sprites and fg still run
    for g in sorted({s["subject"]["motion"] for s in p["shots"] if s.get("subject") and (not shots or s["id"] in shots)} & set(PACE)) if p.get("character") else []:
        gtag = f"gait_{g}_sheet"; sh = art / f"{gtag}.png"; gm = estimate.image_model(p, gtag); gk = stale.input_key(gait_prompt(g, p), [char], "16:9", gm)
        if stale.state(sh, gk, legacy=stale.input_key(gait_prompt(g, p), [char], "16:9"), model=gm) == "stale":
            if not redo: gerrs.append(STALE.format(sh.stem)); continue
            stale.archive(sh, "inputs changed", extra=[art / "gait_{}_sheet2.png".format(g)]); m["cycles"].pop(f"gait_{g}", None)
        fr = m["cycles"].get(f"gait_{g}", {}).get("frames")
        if not (fr and all((f / x).exists() for x in fr)):
            try: m["cycles"][f"gait_{g}"] = gait_cycle(gen, f, g, p)
            except Exception as x: gerrs.append(str(x))
    def plan_of(tag, prompt, size, keyed):
        refs = estimate.char_ref(f, p, tag)
        fp = sprite(p) + prompt if keyed else prompt + ", " + style
        return refs, fp, stale.input_key(fp, refs, size, estimate.image_model(p, tag))
    def one(tag, prompt, size, keyed=False):
        png = art / f"{tag}.png"; refs, fp, k = plan_of(tag, prompt, size, keyed); mdl = estimate.image_model(p, tag); kw = {"model": mdl} if mdl else {}; st = stale.state(png, k)
        if st == "fresh": return
        raws = [art / f"{tag}_raw{x}.png" for x in ("", "2")]
        if st == "stale":
            if not redo: raise RuntimeError(STALE.format(tag))
            cands = [c for g in (f"{tag}_c[0-9]*.png", f"{tag}_raw_c[0-9]*.png", f"{tag}.pick.json", f"{tag}_raw.pick.json") for c in sorted(art.glob(g))]
            stale.archive(png, "inputs changed", extra=raws + cands)
        if keyed: [x.unlink(missing_ok=True) for x in raws]       # a deleted keyed png means: generate it again
        sid, layer = estimate.split_tag(p, tag); shot = next((s for s in p["shots"] if str(s["id"]) == sid), None); K = Kf(sid); judged = K > 1 and not estimate.is_char_tag(tag) and not tag.startswith("gait_")
        if not keyed:
            if judged: pick.best_of(gen, tag, fp, K, _pick_questions(tag, shot, p), refs=refs, size=size, **kw)
            else: gen.image(tag, fp, refs=refs, size=size, **kw)
            stale.stamp(png, k, mdl); return print(f"  [keys] {tag} done", flush=True)
        raw = pick.best_of(gen, tag + "_raw", fp, K, _pick_questions(tag, shot, p), refs=refs, size=size, **kw) if judged else gen.image(tag + "_raw", fp, refs=refs, size=size, **kw)
        if on_key(raw) < .55:   # the model painted a scene, not a sprite on magenta: one retry, no ref, then report
            raw = gen.image(tag + "_raw2", fp + ". The background MUST be flat magenta.", size=size, **kw)
            if on_key(raw) < .55: raise RuntimeError(f"{tag}: not on magenta twice; edit its prompt in plan.json")
        with atomic_replace(png) as tmp:   # the png appears only finished: a half-made one would be adopted as fresh
            key(raw, tmp)
            if re.search(r"_(fg|mid)$", tag):   # an edge layer: its off-screen sides may stay cut, the others fade out
                sd = ((shot or {}).get(layer) or {}).get("side", "left"); feather(tmp, tmp, keep=("bottom", sd))
        stale.stamp(png, k, mdl); print(f"  [keys] {tag} done", flush=True)
    jobs = estimate.key_jobs(p, shots)   # a gait subject has no sprite job: its frames are the cycle
    todo = sum(stale.state(art / f"{j[0]}.png", plan_of(*j)[2], adopt=False) != "fresh" for j in jobs)
    k4 = min(4, os.cpu_count() or 1)
    print(f"  [keys] {todo} of {len(jobs)} images to make, {k4} at a time, about 30 s each", flush=True)
    with ThreadPoolExecutor(k4) as ex: futs = [ex.submit(one, *j) for j in jobs]
    errs = gerrs + [str(x.exception()) for x in futs if x.exception()]
    for tag, *_ in jobs:
        if (art / f"{tag}.png").exists():
            sub = estimate.split_tag(p, tag)[1] in {"subj"} | {k for k, _, _ in estimate.chars(p)}   # a character prop stands on its foot line
            prop = not sub and not re.search(r"_(plate|cast|fg|mid)$", tag)
            m["images"][tag] = {"file": f"art/{tag}.png", **({"fx": 0.5, "fy": 1} if sub else {"fx": .5, "fy": .5} if prop else {})}
    jt, cover = {j[0] for j in jobs}, set(shots or (s["id"] for s in p["shots"]))
    for t in [t for t in m["images"] if estimate.split_tag(p, t)[0] in cover and estimate.split_tag(p, t)[1] in ("plate", "cast", "subj", "fg", "mid") and t not in jt]:
        del m["images"][t]   # a re-plan drops a kit layer: the render must not load it (other names, e.g. s1_sky, stay)
    W(f / "manifest.json", m); sheet_keys(f); pick.contact_sheet(art, f / "review/picks.jpg")
    if errs: return False, "; ".join(errs) + ". Re-run `make --only keys` (finished art is kept)."
    return True, f"{len(m['images'])} images; look at review/keys.jpg; delete a bad png and re-run `make --only keys`"

def sheet_keys(f):
    from PIL import Image, ImageDraw
    fs = sorted(x for x in (f / "art").glob("*.png") if not re.search(r"_raw2?$|_c\d$", x.stem)); c = (320, 180)
    out = Image.new("RGB", (4 * c[0], (-(-len(fs) // 4) or 1) * c[1]), (110,) * 3); (f / "review").mkdir(exist_ok=True)
    for i, x in enumerate(fs):
        im = Image.open(x).convert("RGBA"); im.thumbnail(c); tile = Image.new("RGBA", c, (110, 110, 110, 255))
        tile.alpha_composite(im, ((c[0] - im.width) // 2, (c[1] - im.height) // 2))
        ImageDraw.Draw(tile).text((4, 4), x.name, fill=(255, 255, 0))
        out.paste(tile.convert("RGB"), (i % 4 * c[0], i // 4 * c[1]))
    target = f / "review" / "keys.jpg"
    with atomic_replace(target) as tmp: out.save(tmp, format="JPEG", quality=88)

def s_clips(f, p, o):
    bad = _symlink_dir(f, "art")
    if bad: return False, f"refusing a symlinked art dir: {bad}"
    t = estimate.table(f, p, getattr(o, "shots", None), clips_only=True)
    if t["clips"] and t["over"]: return False, "clip spend refused: " + estimate.render(t) + "; raise caps in plan.json"
    gen = Gen(out=f / "art", cap=p["caps"]["total"], cap_video=p["caps"]["video"]); m = J(f / "manifest.json"); n = 0
    shots = getattr(o, "shots", None)
    todo = [s for s in p["shots"] if s.get("clip") and (not shots or s["id"] in shots) and not (f / "art" / f"{s['id']}_clip.mp4").exists()]
    if todo: print(estimate.render(estimate.table(f, p, shots)), flush=True)
    if todo: print(f"clips: {len(todo)} paid video clip(s), about {3 * len(todo)} min or more; run make in the background "
                   "(nohup ... > make.log &) and tail the log: a killed run resumes from the task id in art/*.inflight", flush=True)
    for idx, s in enumerate(p["shots"]):
        if not (s.get("clip") and (not shots or s["id"] in shots)): continue
        tag, plate = f"{s['id']}_clip", f / "art" / f"{s['id']}_{'cast' if s['clip'].get('cast') else 'plate'}.png"; dest = f / "art" / f"{tag}.mp4"
        model, secs, usd = _clip_plan(s, p)      # the model's allowed length covering the shot, priced by the same call as `--dry`
        if not dest.exists():
            if not plate.exists(): return False, f"{s['id']}: no {plate.stem.split('_')[1]} image yet; run `make --only keys` first"
            mk = dest.with_name(dest.name + ".inflight")      # a marker holding a task id is paid: resume it, no cap gate
            paid = bool(read_marker(mk).split())
            if not paid and video_cost(f / "cost.log") + usd > p["caps"]["video"] + 1e-9:
                return False, f"{s['id']}: refused, video spend would pass caps.video; raise it in plan.json"
            gen.video(tag, s["clip"]["prompt"] + (CAST if s["clip"].get("cast") else ""), image=plate, model=model["model"], seconds=secs, est=usd); n += 1
        entry = {"file": f"art/{tag}.mp4", "fps": round(pops.probe(str(dest))[2], 3)}
        cut = clip_trim(p["shots"], idx, secs)
        if cut is not None: entry.update(cut)
        m["clips"][tag] = entry
    W(f / "manifest.json", m); return True, f"{n} new clips"

def s_sheet(f, p, o):
    bad = _symlink_dir(f, "review")
    if bad: return False, f"refusing a symlinked review dir: {bad}"
    sh = timeline.load(f / "timeline.json")["shots"]
    ts = [round(x, 2) for s in sh for x in (s["start"] + .15, (s["start"] + s["end"]) / 2, s["end"] - .15)]
    r = run(["node", env.kit() / "filmkit/canvas/render.js", "--project", f, "--sheet", f / "review/sheet.jpg",
             "--times", ",".join(map(str, ts)), "--cols", 3, "--scale", 0.5], f)
    if r.returncode: return False, r.stderr[-400:]
    return True, "look at review/sheet.jpg (free; edit plan.json or shots/*.js, re-run `make --only sheet`)"

def newest(f, names):
    fs = [x for n in names for x in ([f / n] if (f / n).is_file() else (f / n).rglob("*")) if x.is_file()]
    return max((x.stat().st_mtime for x in fs), default=0)

def nframes(p): return round(p["seconds"] * p["fps"])
def s_render(f, p, o):
    bad = _symlink_dir(f, "out")
    if bad: return False, f"refusing a symlinked out dir: {bad}"
    mp4, log = f / "out/film.mp4", f / "out/renders.log"; (f / "out").mkdir(exist_ok=True)
    if mp4.is_symlink(): return False, "refusing a symlinked out/film.mp4"
    if log.is_symlink(): return False, "refusing a symlinked out/renders.log"
    if mp4.exists() and mp4.stat().st_nlink == 1 and mp4.stat().st_mtime >= newest(f, ["shots", "lib", "art", "timeline.json", "manifest.json"]):
        return True, "out/film.mp4 is newer than its sources; skipped"
    used = len(log.read_text().splitlines()) if log.exists() else 0
    if used >= p["caps"]["renders"] and not o.force_render:
        return False, f"{used} renders used, caps.renders {p['caps']['renders']}; raise it or pass --force-render"
    rs = [f / "render.sh"] if (f / "render.sh").is_file() else [env.kit() / "filmkit/canvas/render.sh", f]
    rj = min(3, max(1, os.cpu_count() or 1))   # render jobs capped at the CPU count, never more than the old 3
    t0 = time.time(); r = run(["bash", *rs, mp4, rj], f)
    if r.returncode: return False, (r.stdout + r.stderr)[-500:]
    dt = time.time() - t0
    append_text(log, f"{time.strftime('%F %T')}\t{dt:.0f}s\t{nframes(p)} frames\n")
    return True, f"rendered in {dt:.0f} s"

def s_audio(f, p, o):
    bad = _symlink_dir(f, "audio", "out")
    if bad: return False, f"refusing a symlinked {bad.name} dir: {bad}"
    fin = f / "out/final.mp4"
    if fin.exists() and not fin.is_symlink() and fin.stat().st_nlink == 1 and fin.stat().st_mtime >= newest(f, ["out/film.mp4", "plan.json"]):
        return True, "out/final.mp4 is up to date; skipped"
    cues, snd = timeline.load(f / "timeline.json")["cues"], p["sound"]
    ev = [{"cue": "start", "kind": snd["bed"], "dur": p["seconds"], "gain": 0.5}] if snd["bed"] != "none" else []
    ev += [{"cue": f"c{i}", "kind": c["kind"], "gain": 0.3} for i, c in enumerate(snd["cues"])]
    if not snd["cues"]: ev += [{"cue": c, "kind": "chime", "gain": 0.2} for c in cues if re.fullmatch(r"d\d+", c)]
    (f / "audio").mkdir(exist_ok=True); W(f / "audio/events.json", ev)
    ff = ["ffmpeg", "-y", "-loglevel", "error"]
    r = run(["python3", "-m", "filmkit.cut.audio", "timeline.json", "audio/events.json", "out/track.wav"], f)
    if r.returncode: return False, f"python3 out/track.wav: {r.stderr[-300:]}"
    loud.normalise(f / "out/track.wav")   # -16 LUFS; a silent track is left alone
    steps = (
        (f / "out/final.mp4", ["bash", env.kit() / "filmkit/cut/finish.sh", "out/film.mp4", "out/track.wav", None, look_of(p)["grade"]]),
        (f / "out/final_720p.mp4", ff + ["-i", "out/final.mp4", "-vf", "scale=-2:720", "-c:v", "libx264", "-crf", 22, "-c:a", "copy", None]),
        (f / "out/poster.jpg", ff + ["-ss", p["seconds"] * 0.4, "-i", "out/final.mp4", "-frames:v", "1", "-q:v", 2, None]),
    )
    try:
        for dest, c in steps:
            with atomic_replace(dest) as tmp:
                r = run([str(tmp) if x is None else x for x in c], f)
                if r.returncode: raise RuntimeError(f"{c[0]} {dest.name}: {r.stderr[-300:]}")
    except RuntimeError as e:
        return False, str(e)
    return True, "out/final.mp4, final_720p.mp4, poster.jpg written"

def spend(f):
    log = f / "cost.log"; vid = video_cost(log)
    return round((total_cost(log) if log.exists() else 0.0) - vid, 4), round(vid, 4)

def s_review(f, p, o):
    bad = _symlink_dir(f, "review")
    if bad: return False, f"refusing a symlinked review dir: {bad}"
    film, fin = f / "out/film.mp4", f / "out/final.mp4"; v = fin if fin.exists() else film
    fps, sec = p["fps"], p["seconds"]
    for name in ("review/strip.jpg", "review/compare.jpg"):
        q = f / name
        if q.is_symlink() or (q.exists() and q.stat().st_nlink > 1): q.unlink(missing_ok=True)
    r = run(["bash", f / "review/strip.sh", v] + ([P(o.ref).resolve()] if o.ref else []), f)
    if r.returncode: return False, r.stderr[-300:]
    tl = timeline.load(f / "timeline.json"); n = probe(film, "stream=nb_read_frames", "-count_frames")
    chk = [("frames", n == str(nframes(p)), f"{n} of {nframes(p)}")]
    d = float(probe(v, "stream=duration") or 0)
    chk.append(("duration", abs(d - sec) <= 1 / fps + 1e-3, f"{d:.3f} s of {sec} s"))
    bd = run(["ffmpeg", "-i", film, "-vf", "blackdetect=d=0.2", "-an", "-f", "null", "-"], f).stderr
    blk = [float(x) for x in re.findall(r"black_start:([\d.]+)", bd) if 0.5 < float(x) < sec - 0.9]
    chk.append(("black frames", not blk, f"{len(blk)} outside the planned fades" + (f" at {blk}" if blk else "")))
    clip = {str(s["id"]) for s in p["shots"] if s.get("clip") or _in_pace(s.get("subject"))}   # gait frames are planned change too
    lit = {str(s["id"]): s.get("light") for s in p["shots"]}; ids = [str(s["id"]) for s in p["shots"]]
    tr = {s["id"]: (s["start"], s["start"] + s["in"].get("dur", 0) + .2)
          for s in tl["shots"] if s["in"]["type"] != "cut"}   # clip motion and transitions are planned change, not pops
    fl = pops.analyse(str(film), str(f / "timeline.json"))["flags"]
    t0 = {s["id"]: s["start"] for s in tl["shots"]}   # the cut step itself is pops' cut check; after it a video clip's motion is its own
    late = {str(s["id"]): (.5 / fps if s.get("clip") else .25) for s in p["shots"]}   # (cold run 5: frames 2-3 after two cuts); a gait shot gets .25 s
    ok = [x for x in fl if not (x["shot"] in clip and x["t"] > t0[x["shot"]] + late[x["shot"]]) and not (x["shot"] in tr and tr[x["shot"]][0] <= x["t"] <= tr[x["shot"]][1])]
    chk.append(("pops", not ok, f"{len(ok)} flagged" + (f" at {[x['t'] for x in ok][:8]}; for code-drawn shots, ease the pose switch over a few frames" if ok else "")
                + (f"; {len(fl) - len(ok)} in planned clip or gait motion or transitions" if len(fl) > len(ok) else "")))
    st = continuity.seg_stats_many(str(film), [
        (s["start"], s["end"], *(() if (m := continuity.shot_margins(tl, s)) == (0.0, 0.0) else (6, 0.25, *m)))
        for s in tl["shots"]])
    L = continuity.LIM
    jumps = [tl["shots"][i] for i in range(1, len(st)) if any(abs(st[i][k] - st[i - 1][k]) > L[k] for k in L)]
    def bad(s):   # a planned light change (e.g. day<->dusk) excuses palette/highlight shifts when luma does not move the wrong way
        i = tl["shots"].index(s)
        return not continuity.planned_light(st, i, lit.get(ids[ids.index(s["id"]) - 1]), lit.get(s["id"]), L)
    hard = [s["id"] for s in jumps if s["in"]["type"] == "cut" and bad(s)]
    soft = [s["id"] for s in jumps if s["in"]["type"] != "cut"]
    chk.append(("continuity", not hard, f"{len(hard)} hard cuts with a palette jump" + (f": {hard}" if hard else "")
                + (f"; {soft} change palette across a dissolve (planned scene change: check the strip)" if soft else "")))
    img, vid = spend(f); c = p["caps"]
    chk.append(("spend", img + vid <= c["total"] and vid <= c["video"],
                f"${img + vid:.3f} of ${c['total']}, video ${vid:.3f} of ${c['video']}"))
    try: m = loud.measure(v)                   # after the AAC mux
    except RuntimeError as e: m = False; chk.append(("loudness", False, str(e)))
    if m is False: pass
    elif m is None: chk.append(("loudness", None, "silent track"))
    else: chk.append(
               ("loudness", abs(m[0] + 16) <= 2 and m[1] <= -1.0, f"{m[0]:.1f} LUFS, true peak {m[1]:.1f} dBFS"))
    try:                                       # one mid-film frame + crop-review: 1:1 crops of the busiest, brightest and darkest regions
        fr = f / "review/mid.png"; fr.unlink(missing_ok=True); (f / "review/crops.jpg").unlink(missing_ok=True)   # never reuse a stale frame
        with atomic_replace(fr) as tmp:
            r = run(["ffmpeg", "-y", "-ss", str(sec / 2), "-i", v, "-frames:v", "1", tmp], f)
            if r.returncode or not tmp.exists() or tmp.stat().st_size == 0:
                raise RuntimeError(f"ffmpeg exit {r.returncode}: {(r.stderr or '').strip()[-120:]}")
        from .image_cli import crop_review; crop_review(fr, f / "review/crops.jpg")
        chk.append(("crop-review", True, "review/crops.jpg"))
    except Exception as e:                     # a review extra, never a failure: the reason lands in checks.json
        chk.append(("crop-review", None, f"skipped: {type(e).__name__}: {e}"[:200]))
    W(f / "review/checks.json", chk)
    return True, "; ".join(f"{n} {'INFO' if ok is None else 'PASS' if ok else 'FAIL'} ({x})" for n, ok, x in chk) + "; look at review/strip.jpg"

def s_report(f, p, o):
    bad = _symlink_dir(f, "review")
    if bad: return False, f"refusing a symlinked review dir: {bad}"
    chk = J(f / "review/checks.json") if (f / "review/checks.json").exists() else []; img, vid = spend(f)
    log = f / "out/renders.log"; used = len(log.read_text().splitlines()) if log.exists() and not log.is_symlink() else 0
    L = [f"# {p['title']}", "", f"{p['seconds']} s, {nframes(p)} frames at {p['fps']} fps, {p['size']}", "",
         f"- renders: {used} of {p['caps']['renders']}",
         f"- spend: images ${img:.3f}, video ${vid:.3f}, total ${img + vid:.3f}", "", "## Checks"]
    L += [f"- {'INFO' if ok is None else 'PASS' if ok else 'FAIL'} {n}: {x}" for n, ok, x in chk]
    un = pick.unresolved(f / "art")
    if un: L += ["", "## Needs your eyes", *[f"- {t}: {r} (review/picks.jpg)" for t, r in un]]
    ext = estimate.external_refs(f, p) if hasattr(estimate, "external_refs") else []
    if ext: L += ["", "## External art", *[f"- {sid}: {path}" for sid, path in ext]]
    L += ["", "## Files", "- out/final.mp4, out/final_720p.mp4, out/poster.jpg",
          "- review/strip.jpg, review/sheet.jpg, review/keys.jpg", "", "## Open questions"]
    L += [f"- {n}: {x}. Look at review/strip.jpg around it." for n, ok, x in chk if ok is False]
    if all(ok is not False for _, ok, _ in chk): L.append("- none flagged; still read review/strip.jpg yourself")
    tier.log_curve(f, p, "fail" if any(c[1] is False for c in chk) else "pass" if chk else "-")
    L += ["", "## Tiers"] + [f"- {i}: {t}" + (f" ({w})" if w else "") for (i, t, _), w in zip(tier.cost_table(p)["rows"], (s.get("tier_why") for s in p["shots"]))]
    _write_text(f / "REPORT.md", "\n".join(L) + "\n"); return True, "REPORT.md written"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit make"); ap.add_argument("film")
    ap.add_argument("--from", dest="a", choices=STAGES, default="plan")
    ap.add_argument("--until", choices=STAGES, default="report"); ap.add_argument("--only", choices=STAGES)
    ap.add_argument("--ref"); ap.add_argument("--force-render", action="store_true")
    ap.add_argument("--redo", action="store_true"); ap.add_argument("--shot", action="append", help="shot id(s), comma list or repeated: pilot a few shots")
    ap.add_argument("--pick", type=int, metavar="K", help="candidates per keyframe, 1-3; needs env FILMKIT_JUDGE")
    ap.add_argument("--dry", action="store_true"); o = ap.parse_args(argv); f = P(o.film).resolve()
    o.shots = {x for a in o.shot or [] for x in a.split(",") if x} or None
    if STAGES.index(o.a) > STAGES.index(o.until): sys.exit(f"make: --from {o.a} is after --until {o.until}")
    stages = [o.only] if o.only else STAGES[STAGES.index(o.a):STAGES.index(o.until) + 1]
    if o.until == "sheet" and not o.only and o.a != "clips" and "clips" in stages:   # the sheet is the free look: no paid clips
        stages.remove("clips"); print("make: --until sheet skips clips (paid); clip shots show their plate", flush=True)
    if not o.dry and "plan" not in stages and {"keys", "clips", "sheet", "render"} & set(stages):
        stages.insert(0, "plan"); print("make: running plan first (free) so plan.json edits and lint errors count", flush=True)
    if not (f / "plan.json").exists(): sys.exit(f"{f}/plan.json missing: python3 -m filmkit new NAME --brief brief.md")
    p = load_plan(f)
    bad = sorted(o.shots - {str(s["id"]) for s in p["shots"]}) if o.shots else []
    if bad: sys.exit(f"make: unknown --shot id {', '.join(bad)}; valid ids: {', '.join(str(s['id']) for s in p['shots'])}")
    if not o.dry:
        need = ["PIL", "requests", "numpy"] + (["node", "playwright"] if {"sheet", "render"} & set(stages) else [])
        need += ["ffmpeg", "ffprobe"] if {"render", "audio", "review"} & set(stages) else []
        miss = [n for n, ok, d in env.doctor() if n in need and not ok]
        if miss: sys.exit(f"missing: {', '.join(miss)} (python3 -m filmkit doctor)")
    if o.dry:
        errs = check_plan(p)
        if errs:
            print(f"[plan] FAIL: plan.json: {'; '.join(errs)}. Fix plan.json and re-run.")
            return 1
    if not o.dry and "keys" in stages: print("make: keys and render take minutes; on a 2-minute tool timeout run it in the background", flush=True)
    for st in stages:
        if o.dry: print(f"[{st}] would run"); continue
        try: ok, msg = globals()["s_" + st](f, p, o)
        except Exception as e: ok, msg = False, f"{type(e).__name__}: {e}"
        print(f"[{st}] {'ok' if ok else 'FAIL'}: {msg}")
        if not ok: return 1
    if o.dry and {"keys", "clips"} & set(stages):
        try: print(estimate.render(estimate.table(f, p, o.shots, o.redo, k=lambda sid: pick.shot_k(p, sid, o.pick))))
        except Exception as e: print(f"[dry] FAIL: {type(e).__name__}: {e}"); return 1
    return int("review" in stages and not o.dry and any(c[1] is False for c in J(f / "review/checks.json")))
