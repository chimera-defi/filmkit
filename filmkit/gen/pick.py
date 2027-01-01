"""Reject and regenerate: k candidates per keyframe, a pluggable judge answers a fixed yes/no checklist, best one wins.
Idea from ViMax (HKUDS, MIT): generate k candidates and let a vision model pick one; code ours.
PhyDetEx's finding that targeted defect questions beat a free-form "is this good". No dependency: the judge is any
program named in env FILMKIT_JUDGE (docs/IMAGE_TOOLS.md). Without it this module is inert and k is 1."""
import hashlib, json, os, pathlib, re, shlex, shutil, subprocess
from .gen import CapRefused
from .collect import out_name
from .. import stale
from ..safeio import atomic_replace
from .. import env

HARD_W = 100   # a failed hard question outweighs any number of soft ones
MAX_TILES = 16 # a real pick has at most 6 candidates (k<=3, one retry); bound a corrupt record

# (text, wanted answer, hard)
PLATE = [("is the scene empty of characters and animals", True, True), ("is there readable text or a watermark", False, True),
         ("does the frame show a clear foreground, midground and background separation", True, False),
         ("is the camera level (no tilt)", True, False)]
SUBJECT = [("is the background flat magenta", True, True), ("is the subject complete, nothing cropped", True, True),
           ("are hands and feet correct", True, False)]
PROP = [("is there one object only", True, True), ("is it supported on a surface or track, not floating", True, False)]
FG = [("is the background flat magenta", True, True), ("is it a foreground framing element along one edge, not a full scene", True, True),
      ("are there people or animals in it", False, True), ("is the middle of the frame left clear", True, False)]

def questions_for(tag, shot=None, plan=None):
    """Checklist for one image tag, built from the kind of shot; adds must_show (plate/cast), costume-lock (when plan.characters or shot.cast is set),
    scale (when shot.scale is set), plus the shot's optional plan `check: [..]` (soft)."""
    base = tag[:-4] if tag.endswith("_raw") else tag
    kind = base.rsplit("_", 1)[-1]
    q = list(PLATE if kind == "plate" else PLATE[1:] if kind == "cast" else SUBJECT if kind == "subj" else FG if kind in ("fg", "mid") else PROP)
    sh = shot or {}
    chars = (plan or {}).get("characters") if isinstance((plan or {}).get("characters"), dict) else {}
    chk = sh.get("check") or []
    if kind in ("plate", "cast"):   # the beat's scenery is a hard yes/no: a plate with no tunnel is rejected when a judge exists
        ms = sh.get("must_show") or []; ms = [ms] if isinstance(ms, str) else ms
        q += [(f"does the image clearly show {m}", True, i < 2) for i, m in enumerate(ms)]   # the first two are hard; the rest count but cannot disqualify
    cast = sh.get("cast") or []
    if (chars or cast) and (kind in ("subj", "cast") or (chars and kind in chars)):
        if kind == "cast":
            who = [c for c in cast if not chars or c in chars] or (list(chars)[:1] if chars else [])
        elif kind == "subj":
            w = (sh.get("subject") or {}).get("char") or (cast[0] if cast else None)
            who = [w] if w else (list(chars)[:1] if chars else [])
        else:
            who = [kind]
        spec = "; ".join(f"{c}: {chars[c]}" for c in who if c in chars)
        if spec:
            q.append((f"does the character's costume and appearance match ({spec})", True, True))
        elif cast:
            q.append(("does the character's costume and appearance match the brief and reference sheet", True, True))
    sc = sh.get("scale")
    if isinstance(sc, (int, float)) and not isinstance(sc, bool) and sc > 0 and kind in ("plate", "cast", "subj"):
        q.append((f"does the subject and prop scale look proportional to the scene (shot scale {sc:g})", True, True))
    return q + [(c, True, False) for c in ([chk] if isinstance(chk, str) else chk)]

def command_judge(timeout=30):
    """Judge from env FILMKIT_JUDGE: stdin {image, questions}, stdout {answers:[bool..]}. None when unset. Errors raise."""
    cmd = os.environ.get("FILMKIT_JUDGE", "").strip()
    if not cmd: return None
    argv = shlex.split(cmd)
    if argv and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", argv[0]):
        raise RuntimeError("FILMKIT_JUDGE must start with a program, not NAME=value (no env prefix; wrap it in a script)")
    def judge(image, questions):
        try: r = subprocess.run(argv, input=json.dumps({"image": str(image), "questions": list(questions)}),
                                capture_output=True, text=True, timeout=timeout, env=env.clean_env())
        except subprocess.TimeoutExpired: raise RuntimeError(f"judge timed out after {timeout} s")
        except OSError as e: raise RuntimeError(f"judge could not start ({type(e).__name__})")
        if r.returncode: raise RuntimeError(f"judge exited with code {r.returncode}")
        try: a = json.loads(r.stdout)["answers"]
        except (ValueError, KeyError, TypeError): raise RuntimeError("judge printed no {\"answers\": [...]} JSON")
        if not isinstance(a, list) or len(a) != len(questions) or not all(isinstance(x, bool) for x in a):
            raise RuntimeError(f"judge returned the wrong answers: want {len(questions)} booleans")
        return a
    return judge

def effective_k(k, judge=None):
    """1..3; forced to 1 when there is no judge (zero extra spend)."""
    judge = judge or command_judge()
    return max(1, min(3, int(k or 1))) if judge else 1

def shot_k(p, shot_id, override=None):
    """Candidates for one shot's keyframes: --pick wins, then the shot's own `k` (tier.py fills it), then plan keys.k; 1 with no judge."""
    s = next((x for x in p.get("shots") or [] if str(x.get("id")) == str(shot_id)), None) or {}
    return effective_k(override or s.get("k") or (p.get("keys") or {}).get("k"))

def score(answers, questions):
    """(hard_failed, points): points counts passes, each hard pass weighted."""
    ok = [a == want for a, (_, want, _) in zip(answers, questions)]
    hard = any(not o for o, (_, _, h) in zip(ok, questions) if h)
    return hard, sum((HARD_W if h else 1) for o, (_, _, h) in zip(ok, questions) if o)

def _pick(path):
    """Read a pick.json object, or None when it is unreadable or malformed (stale, not a crash)."""
    try: d = json.loads(pathlib.Path(path).read_text())
    except (OSError, UnicodeDecodeError, ValueError, RecursionError): return None
    return d if isinstance(d, dict) else None

def _inputs_key(prompt, refs, size, k, questions, model):
    parts = [prompt, size, k, [list(q) for q in questions]]
    extra = []
    if refs:
        try: extra.append([hashlib.sha256(pathlib.Path(r).read_bytes()).hexdigest() for r in refs])
        except OSError as e: raise RuntimeError(f"cannot read reference image: {e}")
    mdl = model.strip() or None if isinstance(model, str) else model
    if mdl: extra.append(mdl)
    return hashlib.sha256(json.dumps(parts + extra).encode()).hexdigest()

def best_of(gen, tag, prompt, k, questions, judge=None, refs=(), size="16:9", log=print, model=None):
    """Generate up to k candidates `<tag>_c1..ck` via gen.image, judge each, copy the winner to `<tag>.png`, write
    `<tag>.pick.json`. One regeneration round (k more) if every candidate fails a hard question. A cap refusal stops
    the round with what exists; a candidate whose task fails is skipped (none generated -> error). Returns the winner path; the json has `unresolved` true when a hard question still fails."""
    out_name(tag); kw = {"model": model} if model else {}
    judge = judge or command_judge(); out = pathlib.Path(gen.out); dest = out / f"{tag}.png"; pj = out / f"{tag}.pick.json"
    if not judge or k <= 1: return gen.image(tag, prompt, refs=refs, size=size, **kw)
    key = _inputs_key(prompt, refs, size, k, questions, model)
    saved = _pick(pj) if pj.exists() else None
    if dest.exists() and saved and saved.get("key") == key: return dest   # judged already
    old = sorted(out.glob(f"{tag}_c[0-9]*.png")) + ([pj] if pj.exists() else [])   # other inputs or a missing winner: old candidates are stale
    if old and (not dest.exists() or (pj.exists() and (saved or {}).get("key") != key)): stale.archive(old[0], "pick inputs changed or winner missing", extra=old[1:])
    rows, capped, skipped = [], False, []
    def run(lo, hi):
        nonlocal capped
        for i in range(lo, hi + 1):
            try: path = gen.image(f"{tag}_c{i}", prompt, refs=refs, size=size, **kw)
            except CapRefused as e:
                capped = True; log(f"  [pick] {tag}_c{i}: {e}"); return
            except RuntimeError as e:   # one failed task (provider "failed", timeout) costs that candidate, not the shot
                log(f"  [pick] {tag}_c{i}: {e}; skipped"); skipped.append(f"{tag}_c{i}"); continue
            ans = judge(path, [q[0] for q in questions]); hard, pts = score(ans, questions)
            rows.append({"candidate": f"{tag}_c{i}", "answers": ans, "hard_fail": hard, "score": pts})
    def best():
        return min(rows, key=lambda r: (r["hard_fail"], -r["score"], int(r["candidate"].rsplit("_c", 1)[1])))
    run(1, k)
    if rows and best()["hard_fail"] and not capped: run(k + 1, 2 * k)
    if not rows: raise RuntimeError(f"{tag}: no candidate could be generated")
    w = best()
    with atomic_replace(dest) as tmp:
        shutil.copyfile(out / f"{w['candidate']}.png", tmp)
    bad = [q[0] for a, q in zip(w["answers"], questions) if a != q[1]]
    reason = (f"{w['candidate']} kept; failed: {'; '.join(bad)}" if bad else f"{w['candidate']} passed every question") + ("; spend cap stopped the candidates" if capped else "")
    with atomic_replace(pj) as tmp:
        tmp.write_text(json.dumps({"key": key, "questions": [q[0] for q in questions], "candidates": [r["candidate"] for r in rows],
                                   "answers": rows, "skipped": skipped, "winner": w["candidate"], "reason": reason, "unresolved": w["hard_fail"]}, indent=1))
    return dest

def unresolved(art):
    """[(tag, reason)] for picks that still fail a hard question: the REPORT.md 'needs your eyes' list."""
    r = []
    for f in sorted(pathlib.Path(art).glob("*.pick.json")):
        d = _pick(f)
        if d and d.get("unresolved"): r.append((f.name[:-len(".pick.json")], d.get("reason", "")))
    return r

def contact_sheet(art, dest):
    """review/picks.jpg: one row per judged tag, its candidates side by side, the winner outlined green (red if unresolved)."""
    from PIL import Image, ImageDraw
    art = pathlib.Path(art); rows = [(p, _pick(p)) for p in sorted(art.glob("*.pick.json"))]
    rows = [(p, d) for p, d in rows if d and isinstance(d.get("candidates"), list)]
    if not rows: return None
    c = (240, 135); n = min(MAX_TILES, max(len(d["candidates"]) for _, d in rows)); root = art.resolve()
    if n <= 0: return None
    sheet = Image.new("RGB", (n * c[0], len(rows) * c[1]), (110,) * 3)
    for r, (p, d) in enumerate(rows):
        for i, name in enumerate(d["candidates"][:n]):
            if not isinstance(name, str) or not name or name in (".", "..") or any(x in name for x in "/\\\0"): continue
            fp = art / f"{name}.png"
            try:
                if fp.resolve().parent != root or not fp.exists(): continue
            except (OSError, RuntimeError): continue
            try:
                with Image.open(fp) as im0: im = im0.convert("RGB")
            except (OSError, ValueError): continue
            im.thumbnail(c); tile = Image.new("RGB", c, (110,) * 3)
            tile.paste(im, ((c[0] - im.width) // 2, (c[1] - im.height) // 2)); dr = ImageDraw.Draw(tile)
            dr.text((4, 4), name, fill=(255, 255, 0))
            if name == d.get("winner"): dr.rectangle([0, 0, c[0] - 1, c[1] - 1], outline=(220, 40, 40) if d.get("unresolved") else (40, 220, 60), width=4)
            sheet.paste(tile, (i * c[0], r * c[1]))
    dest = pathlib.Path(dest); dest.parent.mkdir(exist_ok=True)
    with atomic_replace(dest) as tmp:
        sheet.save(tmp, format="JPEG", quality=88)
    return dest
