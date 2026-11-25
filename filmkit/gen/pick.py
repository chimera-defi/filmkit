"""Reject and regenerate: k candidates per keyframe, a pluggable judge answers a fixed yes/no checklist, best one wins.
Idea (ours, written from scratch): ViMax (HKUDS, MIT) generates k candidates and lets a vision model pick one;
PhyDetEx's finding that targeted defect questions beat a free-form "is this good". No dependency: the judge is any
program named in env FILMKIT_JUDGE (docs/IMAGE_TOOLS.md). Without it this module is inert and k is 1."""
import hashlib, json, os, pathlib, shlex, shutil, subprocess

HARD_W = 100   # a failed hard question outweighs any number of soft ones

# (text, wanted answer, hard)
PLATE = [("is the scene empty of characters and animals", True, True), ("is there readable text or a watermark", False, True),
         ("does the frame show a clear foreground, midground and background separation", True, False),
         ("is the camera level (no tilt)", True, False)]
SUBJECT = [("is the background flat magenta", True, True), ("is the subject complete, nothing cropped", True, True),
           ("are hands and feet correct", True, False)]
PROP = [("is there one object only", True, True), ("is it supported on a surface or track, not floating", True, False)]

def questions_for(tag, shot=None):
    """Checklist for one image tag, built from the kind of shot; plus the shot's optional plan `check: [..]` (soft)."""
    base = tag[:-4] if tag.endswith("_raw") else tag
    kind = base.rsplit("_", 1)[-1]
    q = list(PLATE if kind == "plate" else PLATE[1:] if kind == "cast" else SUBJECT if kind == "subj" else PROP)
    return q + [(c, True, False) for c in (shot or {}).get("check") or []]

def command_judge(timeout=30):
    """Judge from env FILMKIT_JUDGE: stdin {image, questions}, stdout {answers:[bool..]}. None when unset. Errors raise."""
    cmd = os.environ.get("FILMKIT_JUDGE", "").strip()
    if not cmd: return None
    def judge(image, questions):
        try: r = subprocess.run(shlex.split(cmd), input=json.dumps({"image": str(image), "questions": list(questions)}),
                                capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired: raise RuntimeError(f"judge timed out after {timeout} s")
        except OSError as e: raise RuntimeError(f"judge could not start: {e}")
        if r.returncode: raise RuntimeError(f"judge exit {r.returncode}: {(r.stderr or '').strip()[-200:]}")
        try: a = json.loads(r.stdout)["answers"]
        except (ValueError, KeyError, TypeError): raise RuntimeError("judge printed no {\"answers\": [...]} JSON")
        if not isinstance(a, list) or len(a) != len(questions) or not all(isinstance(x, bool) for x in a):
            raise RuntimeError(f"judge returned {len(questions)} questions' worth of answers wrongly: {str(a)[:80]}")
        return a
    return judge

def effective_k(k, judge=None):
    """1..3; forced to 1 when there is no judge (zero extra spend)."""
    judge = judge or command_judge()
    return max(1, min(3, int(k or 1))) if judge else 1

def score(answers, questions):
    """(hard_failed, points): points counts passes, each hard pass weighted."""
    ok = [a == want for a, (_, want, _) in zip(answers, questions)]
    hard = any(not o for o, (_, _, h) in zip(ok, questions) if h)
    return hard, sum((HARD_W if h else 1) for o, (_, _, h) in zip(ok, questions) if o)

def best_of(gen, tag, prompt, k, questions, judge=None, refs=(), size="16:9", log=print):
    """Generate up to k candidates `<tag>_c1..ck` via gen.image, judge each, copy the winner to `<tag>.png`, write
    `<tag>.pick.json`. One regeneration round (k more) if every candidate fails a hard question. A cap refusal stops
    the round with what exists. Returns the winner path; the json has `unresolved` true when a hard question still fails."""
    judge = judge or command_judge(); out = pathlib.Path(gen.out); dest = out / f"{tag}.png"; pj = out / f"{tag}.pick.json"
    if not judge or k <= 1: return gen.image(tag, prompt, refs=refs, size=size)
    key = hashlib.sha256(json.dumps([prompt, size, k, [list(q) for q in questions]]).encode()).hexdigest()
    if dest.exists() and pj.exists() and json.loads(pj.read_text()).get("key") == key: return dest   # judged already
    rows, capped = [], False
    def run(lo, hi):
        nonlocal capped
        for i in range(lo, hi + 1):
            try: path = gen.image(f"{tag}_c{i}", prompt, refs=refs, size=size)
            except RuntimeError as e:
                if "cap" not in str(e): raise
                capped = True; log(f"  [pick] {tag}_c{i}: {e}"); return
            ans = judge(path, [q[0] for q in questions]); hard, pts = score(ans, questions)
            rows.append({"candidate": f"{tag}_c{i}", "answers": ans, "hard_fail": hard, "score": pts})
    def best():
        return min(rows, key=lambda r: (r["hard_fail"], -r["score"], int(r["candidate"].rsplit("_c", 1)[1])))
    run(1, k)
    if rows and best()["hard_fail"] and not capped: run(k + 1, 2 * k)
    if not rows: raise RuntimeError(f"{tag}: no candidate could be generated")
    w = best(); shutil.copyfile(out / f"{w['candidate']}.png", dest)
    bad = [q[0] for a, q in zip(w["answers"], questions) if a != q[1]]
    reason = (f"{w['candidate']} kept; failed: {'; '.join(bad)}" if bad else f"{w['candidate']} passed every question") + ("; spend cap stopped the candidates" if capped else "")
    pj.write_text(json.dumps({"key": key, "questions": [q[0] for q in questions], "candidates": [r["candidate"] for r in rows],
                              "answers": rows, "winner": w["candidate"], "reason": reason, "unresolved": w["hard_fail"]}, indent=1))
    return dest

def unresolved(art):
    """[(tag, reason)] for picks that still fail a hard question: the REPORT.md 'needs your eyes' list."""
    r = []
    for f in sorted(pathlib.Path(art).glob("*.pick.json")):
        d = json.loads(f.read_text())
        if d.get("unresolved"): r.append((f.name[:-len(".pick.json")], d["reason"]))
    return r

def contact_sheet(art, dest):
    """review/picks.jpg: one row per judged tag, its candidates side by side, the winner outlined green (red if unresolved)."""
    from PIL import Image, ImageDraw
    art = pathlib.Path(art); picks = sorted(art.glob("*.pick.json"))
    if not picks: return None
    c = (240, 135); n = max(len(json.loads(p.read_text())["candidates"]) for p in picks)
    sheet = Image.new("RGB", (n * c[0], len(picks) * c[1]), (110,) * 3)
    for r, p in enumerate(picks):
        d = json.loads(p.read_text())
        for i, name in enumerate(d["candidates"]):
            im = Image.open(art / f"{name}.png").convert("RGB"); im.thumbnail(c); tile = Image.new("RGB", c, (110,) * 3)
            tile.paste(im, ((c[0] - im.width) // 2, (c[1] - im.height) // 2)); dr = ImageDraw.Draw(tile)
            dr.text((4, 4), name, fill=(255, 255, 0))
            if name == d["winner"]: dr.rectangle([0, 0, c[0] - 1, c[1] - 1], outline=(220, 40, 40) if d["unresolved"] else (40, 220, 60), width=4)
            sheet.paste(tile, (i * c[0], r * c[1]))
    pathlib.Path(dest).parent.mkdir(exist_ok=True); sheet.save(dest, quality=88); return dest
