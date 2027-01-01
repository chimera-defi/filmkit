"""What `make keys` and `make clips` will cost, before any paid call. Pure: never builds Gen or ApiMart, needs no key.
The table-before-spend and --shot pilot idea is from makevoid/claude-make-an-anime (MIT)."""
import json, pathlib, sys
from . import stale
from .gen import route
from .gen.gen import read_marker

def _make(): from . import make; return make        # make imports this module: resolve it late

def is_char_tag(tag): return tag == "char" or tag.startswith("char_")

def split_tag(p, tag):
    """(shot_id, layer) for a key job tag, matching the longest plan shot id prefix (ids may contain '_')."""
    for sid in sorted((str(s["id"]) for s in (p or {}).get("shots") or []), key=len, reverse=True):
        if tag.startswith(sid + "_"):
            return sid, tag[len(sid) + 1:]
    return None, tag.partition("_")[2] if "_" in tag else tag

def _refs(s):
    rs = (s or {}).get("refs") or []
    return [rs] if isinstance(rs, str) else list(rs)

def must_list(s):
    ms = s.get("must_show") or []; return [ms] if isinstance(ms, str) else [str(x) for x in ms]

def frame_prompt(s):
    """The plate or cast keyframe prompt: the shot's `plate` + its must_show scenery + its lighting (which beats any light the style names)."""
    ms, lt = must_list(s), s.get("lighting")
    return s.get("plate", "") + (f". Must show: {', '.join(ms)}" if ms else "") + \
        (f". Lighting, overriding any other light named in this prompt: {lt}" if lt else "") + \
        (f". Do not: {'; '.join(av)}" if (av := s.get("avoid")) else "")   # reader findings the loop fed back for this shot

def image_model(p, tag):
    """The image model the plan names for a job tag: keys.models[tag|shot id], else keys.model, else None (route default)."""
    k = p.get("keys") or {}; ms = k.get("models") or {}
    return ms.get(tag) or next((ms[k] for k in sorted(ms, key=len, reverse=True) if tag.startswith(k + "_")), None) or k.get("model") or None

def _dont(layer):
    """A cut-out layer's prompt plus its own reader findings (`avoid`, set by the loop) as a `Do not:` line."""
    return layer["prompt"] + (f". Do not: {'; '.join(av)}" if (av := layer.get("avoid")) else "")

def key_jobs(p, shots=None):
    """[(tag, prompt, size, keyed)] for plates, sprites, props, mid and fg; only the shots in `shots` (a set of ids) when given."""
    pace, jobs = _make().PACE, []
    for s in p["shots"]:
        if shots and s["id"] not in shots: continue
        cast = (s.get("clip") or {}).get("cast")        # a cast clip starts from a keyframe WITH the character
        jobs.append((f"{s['id']}_{'cast' if cast else 'plate'}", frame_prompt(s), "16:9", False))
        if s.get("subject") and s["subject"].get("motion") not in pace: jobs.append((f"{s['id']}_subj", _dont(s["subject"]), "1:1", True))
        for x in s.get("props") or []: jobs.append((f"{s['id']}_{x['name']}", _dont(x), "1:1", True))
        if s.get("mid"): jobs.append((f"{s['id']}_mid", _dont(s["mid"]), "16:9", True))
        if s.get("fg"): jobs.append((f"{s['id']}_fg", _dont(s["fg"]), "16:9", True))
    return jobs

def chars(p):
    """[(id, description, art tag)]: plan `characters` {id: description} (first = default, art/char.png), else the one `character`."""
    cs = p.get("characters") if isinstance(p.get("characters"), dict) and p["characters"] else ({"character": p["character"]} if p.get("character") else {})
    return [(k, v, "char" if i == 0 else f"char_{k}") for i, (k, v) in enumerate(cs.items())]

def char_tag(p, s, who=None):
    """The character art tag a shot's subject (or `who`: a prop name or character id) is drawn from; None when the plan has no character."""
    cs = chars(p)
    if not cs: return None
    who = who or (s.get("subject") or {}).get("char") or ((s.get("cast") or [None])[0] if (s.get("clip") or {}).get("cast") else None)
    return next((t for k, _, t in cs if k == who), cs[0][2])

def shot_refs(f, s):
    """External ref paths declared on shot `s` (`shot.refs`: str or [str]), resolved against film dir `f`."""
    out = [pathlib.Path(r) if pathlib.Path(r).is_absolute() else pathlib.Path(f) / r for r in _refs(s) if r]
    for q in out:
        if not q.exists(): print(f"warning: shot {(s or {}).get('id')} ref not found, dropped: {q}", file=sys.stderr)
    return [q for q in out if q.exists()]

def external_refs(f, p, shots=None):
    """[(shot_id, path_str)] for every kept shot declaring external `refs` (automatic External art disclosure)."""
    return [(s["id"], str(r)) for s in p.get("shots") or [] if not shots or s["id"] in shots for r in _refs(s) if r]

def external_art_lines(f, p, shots=None):
    """Markdown section lines for REPORT.md when any shot uses external `refs`, else []."""
    ext = external_refs(f, p, shots)
    return ["", "## External art", *[f"- {sid}: {r}" for sid, r in ext]] if ext else []

def char_ref(f, p, tag):
    """Reference PNG paths for a job tag: character sheet(s) (ALL `cast` sheets for cast clips; one sheet for subj/char prop)
    plus any external `shot.refs` on plate/cast keyframes."""
    sid, kind = split_tag(p, tag); s = next((x for x in p["shots"] if str(x["id"]) == sid), None)
    if s is None: return []
    refs = []
    char_ids = {k for k, _, _ in chars(p)}
    if kind == "cast":
        cast = s.get("cast") or []
        tags = [char_tag(p, s, who) for who in cast] if cast else [char_tag(p, s)]
        for ct in dict.fromkeys(t for t in tags if t):
            path = f / "art" / f"{ct}.png"
            if path.exists(): refs.append(path)
    elif kind == "subj" or kind in char_ids:
        ct = char_tag(p, s, kind if kind != "subj" else None)
        if ct:
            path = f / "art" / f"{ct}.png"
            if path.exists(): refs.append(path)
    if kind in ("plate", "cast"):
        for r in shot_refs(f, s):
            if r not in refs: refs.append(r)
    return refs

def needs_chars(p, shots=None):
    """Character art tags the kept shots draw from (a shot's subject, a character prop, all cast members of a cast clip)."""
    out, ids = [], {k for k, _, _ in chars(p)}
    for s in p["shots"]:
        if shots and s["id"] not in shots: continue
        if s.get("subject"): out.append(char_tag(p, s))
        if (s.get("clip") or {}).get("cast"):
            cast = s.get("cast") or []
            out += [char_tag(p, s, who) for who in cast] if cast else [char_tag(p, s)]
        out += [char_tag(p, s, x["name"]) for x in s.get("props") or [] if x["name"] in ids]
    return sorted(set(x for x in out if x), key=lambda t: (t != "char", t))

def needs_char(p, shots=None): return bool(needs_chars(p, shots))

def gait_jobs(p, m, shots=None):
    """One pose-sheet job per gait the kept shots use whose cycle frames are not in the manifest."""
    mk = _make()
    if not p.get("character"): return []
    gs = sorted({s["subject"]["motion"] for s in p["shots"] if s.get("subject") and (not shots or s["id"] in shots)} & set(mk.PACE))
    cycles = (m or {}).get("cycles") if isinstance(m, dict) else None
    done = {k[5:] for k, v in (cycles if isinstance(cycles, dict) else {}).items()
            if isinstance(k, str) and k.startswith("gait_") and isinstance(v, dict) and isinstance(v.get("frames"), list) and v["frames"]}
    return [(f"gait_{g}_sheet", mk.gait_prompt(g, p), "16:9", False) for g in gs if g not in done]

def input_key(f, p, job):
    """The stale-art key s_keys uses for one job (refs: char.png on a subject or cast tag)."""
    mk, (tag, prompt, size, keyed) = _make(), job; refs = char_ref(f, p, tag)
    return stale.input_key(mk.sprite(p) + prompt if keyed else prompt + ", " + p["style"], refs, size, image_model(p, tag))

def pending(f, p, shots=None, redo=False):
    """{'images': [job], 'clips': [shot]}: jobs whose png is missing (or, with redo, stale), clips whose mp4 is missing."""
    art, mk = f / "art", _make(); jobs = key_jobs(p, shots)
    d = {t: v for _, v, t in chars(p)}
    jobs[:0] = [(t, f"{d[t]}, full body, side view", "1:1", None) for t in needs_chars(p, shots)]
    mpath = f / "manifest.json"
    if mpath.exists():
        try: m = json.loads(mpath.read_text())
        except (OSError, UnicodeDecodeError, ValueError, RecursionError) as e: raise RuntimeError(f"{mpath}: cannot read manifest: {e}")
        if not isinstance(m, dict): raise RuntimeError(f"{mpath}: manifest must be a JSON object")
    else: m = {}
    if "cycles" in m and not isinstance(m["cycles"], dict): raise RuntimeError(f"{mpath}: manifest cycles must be a JSON object")
    cycle_tags = {f"gait_{k[5:]}_sheet" for k, v in (m.get("cycles") or {}).items()
                  if isinstance(k, str) and k.startswith("gait_") and isinstance(v, dict)
                  and isinstance(v.get("frames"), list) and v["frames"]
                  and all(isinstance(x, str) and x and (f / x).exists() for x in v["frames"])}
    jobs += gait_jobs(p, {}, shots)
    def keys(j):
        tag = j[0]; mdl = image_model(p, tag)
        if is_char_tag(tag):
            s = mk.sprite(p) + j[1]; return stale.input_key(s, [], "1:1", mdl), stale.input_key(s, [], "1:1")
        if tag.startswith("gait_"):
            r = [art / "char.png"]; return stale.input_key(j[1], r, "16:9", mdl), stale.input_key(j[1], r, "16:9")
        return input_key(f, p, j), None
    def need(j):
        tag, png = j[0], art / f"{j[0]}.png"
        if not png.exists(): return not tag.startswith("gait_") or tag not in cycle_tags   # a complete cycle already exists: make skips its sheet
        if not redo: return False
        if not is_char_tag(tag) and (tag.startswith("gait_") or tag.endswith(("_subj", "_cast"))):
            refs = [art / "char.png"] if tag.startswith("gait_") else char_ref(f, p, tag)
            if chars(p) and (not refs or not all(r.exists() for r in refs)): return False   # no reference sheet to compare against
        k, lg = keys(j)
        return stale.state(png, k, adopt=False, legacy=lg, model=image_model(p, tag)) == "stale"
    return {"images": [j for j in jobs if need(j)],
            "clips": [s for s in p["shots"] if s.get("clip") and (not shots or s["id"] in shots) and not (art / f"{s['id']}_clip.mp4").exists()]}

def table(f, p, shots=None, redo=False, clips_only=False, k=1):
    """`k`: candidates per judged keyframe, an int or a function shot id -> int (pick.shot_k)."""
    kf = k if callable(k) else (lambda sid: k)
    from .gen.gen import total_cost, video_cost
    pend, caps = pending(f, p, shots, redo), p["caps"]; log = f / "cost.log"
    def paid(mark):   # only a marker holding a task id is an already-paid resume; an empty/unreadable marker is not
        return bool(read_marker(mark).split())
    pend["clips"] = [s for s in pend["clips"] if not paid(f / "art" / f"{s['id']}_clip.mp4.inflight")]
    if clips_only: pend["images"] = []
    ip_of = lambda tag: route.image_price(image_model(p, tag))
    prices = [ip_of(j[0]) for j in pend["images"]]
    ip = (sum(prices) / len(prices)) if prices else route.image_price((p.get("keys") or {}).get("model"))
    judged = [j for j in pend["images"] if not is_char_tag(j[0]) and not j[0].startswith("gait_")]
    plans = [(s["id"], *route.clip_plan(s, p)) for s in pend["clips"]]   # the same call s_clips sends: model, length and price
    t = {"images": len(pend["images"]), "image_price": ip, "image_usd": sum(prices),
         "keyed_retry_usd": sum(ip_of(j[0]) for j in pend["images"] if j[3]),
         "k": max([kf(split_tag(p, j[0])[0]) for j in judged] or [1]),
         "pick_usd": sum((kf(split_tag(p, j[0])[0]) - 1) * ip_of(j[0]) for j in judged),   # best-of-k: k-1 extra images per judged job
         "pick_retry_usd": sum(kf(split_tag(p, j[0])[0]) * ip_of(j[0]) for j in judged),   # second round (k more), only when every candidate fails a hard question
         "clips": len(pend["clips"]), "clip_usd": sum(u for _, _, _, u in plans),
         "clip_plans": [(sid, m["model"], secs, u) for sid, m, secs, u in plans],
         "external_refs": external_refs(f, p, shots),
         "spent": total_cost(log) if log.exists() else 0.0, "spent_video": video_cost(log), "caps": caps}
    t["expected"] = t["spent"] + t["image_usd"] + t["pick_usd"] + t["clip_usd"]
    over_t, over_v = t["expected"] > caps["total"] + 1e-9, t["spent_video"] + t["clip_usd"] > caps["video"] + 1e-9
    t["over"] = over_t or over_v
    t["reason"] = ("expected spend passes caps.total" if over_t else "") + ("; " if over_t and over_v else "") + ("video spend passes caps.video" if over_v else "")
    return t

def render(t):
    c = t["caps"]; pk = f", + ${t['pick_usd']:.3f} for best-of-{t['k']} picks, up to ${t['pick_retry_usd']:.3f} more for a second round" if t["k"] > 1 else ""
    cp = t.get("clip_plans") or []
    if not cp: cd = ""
    elif len({(m, s) for _, m, s, _ in cp}) == 1: cd = f" ({cp[0][2]} s {cp[0][1]})"
    else: cd = f" ({', '.join(f'{i} {s}s {m}' for i, m, s, _ in cp)})"
    ext = t.get("external_refs") or []
    ext_line = ("\nExternal art: " + ", ".join(f"{sid}={r}" for sid, r in ext)) if ext else ""
    return (f"pending: {t['images']} images x ${t['image_price']:.4f} = ${t['image_usd']:.3f} (+ up to ${t['keyed_retry_usd']:.3f} keyed retries{pk}), "
            f"{t['clips']} clip{'' if t['clips'] == 1 else 's'}{cd} = ${t['clip_usd']:.3f}; spent ${t['spent']:.3f}; "
            f"expected ${t['expected']:.3f} of caps.total ${c['total']:.2f}, video ${t['spent_video'] + t['clip_usd']:.3f} of ${c['video']:.2f}" + ext_line)
