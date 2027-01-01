"""Gated review loop: plan -> keys (best-of-k + reader) -> clips -> render -> blind gate.
Usage: python3 -m filmkit loop FILM [--stage plan|keys|clips|render|gate] [--ref REF.mp4] [--dry]."""
import argparse, contextlib, copy, json, os, pathlib, re, shlex, subprocess, sys
from . import env, estimate, make, stale, tier, timeline
from .safeio import atomic_replace, append_text
from .gen import pick, route
from .lint import lint
from .review import blind, same

STAGES = ("plan", "keys", "clips", "render", "gate")
DEFAULT_JUDGE = f"{sys.executable} -m filmkit.judges.cli_judge"
DEFAULT_READER = "claude -p --model haiku --allowed-tools=Read"
GATE_CRIT = ("continuity", "motion", "fidelity", "polish")
TWIN_VF = "crop=iw*0.95:ih*0.95,scale={w}:{h}:flags=lanczos,eq=saturation=1.05:gamma_r=1.02:gamma_b=0.98"
GATE_RULE = (
    "# Blind Gate Pass Rule (fixed before judging)\n"
    "3 shuffled entries (candidate, ref, disguised twin); evidence: images only (strips, cut pairs, 30 fps motion sheets).\n"
    "Criteria (1-10): continuity, motion, fidelity, polish. Judge PASS: candidate strictly above ref and twin on >= 3/4.\n"
    "Noise (reported, not gating): sum |ref - twin| > 4. Abstaining judges fail. Panel PASS: every judge passes. One round only.\n"
)

@contextlib.contextmanager
def _with_judge():
    had, prev = "FILMKIT_JUDGE" in os.environ, os.environ.get("FILMKIT_JUDGE")
    if not (prev or "").strip(): os.environ["FILMKIT_JUDGE"] = DEFAULT_JUDGE
    try: yield
    finally:
        if had: os.environ["FILMKIT_JUDGE"] = prev
        else: os.environ.pop("FILMKIT_JUDGE", None)

def _default_k(plan):
    """k=2 in memory only when the plan sets no keys.k (non-hero shots without per-shot k inherit it); never written to plan.json."""
    if not isinstance(plan.get("keys"), dict): plan["keys"] = {}
    plan["keys"].setdefault("k", 2); return plan

def shot_checklist(plan, shot_ids=None):
    """Per-shot checklist from plan.json: beat, must_show, subject, scale, time of day, occluder, clip."""
    wanted, has_char, out = set(shot_ids) if shot_ids else None, bool(plan.get("character") or plan.get("characters")), {}
    for s in plan.get("shots") or []:
        sid = s["id"]
        if wanted is not None and sid not in wanted: continue
        items = [f"beat: {s['beat']}"] if s.get("beat") else []
        ms = estimate.must_list(s)
        if ms: items.append(f"must_show: {', '.join(ms)}")
        subj, clip = s.get("subject"), s.get("clip") or {}
        if subj:
            sc = f", scale {s['scale']}" if s.get("scale") is not None else (f", height {subj['h']}" if subj.get("h") is not None else "")
            items.append(f"subject: {subj.get('prompt', '')} (*_subj.png cutout on grey; motion: {subj.get('motion', 'still')}{sc})")
        elif clip.get("cast"):
            cd = (plan.get("characters") or {}).get((s.get("cast") or [None])[0]) or plan.get("character") or ""
            sc = f" (framing scale {s['scale']})" if s.get("scale") is not None else ""
            items.append(f"cast keyframe: {cd}{sc} (*_cast.png full-scene clip start frame WITH character, NOT a transparent cutout)")
        elif has_char: items.append("subject: none (*_plate.png empty background)")
        if s.get("scale") is not None and not subj and not clip.get("cast"): items.append(f"scale: {s['scale']}")
        for x in s.get("props") or []: items.append(f"prop {x['name']}: {x.get('prompt', '')} (*_{x['name']}.png cutout on grey)")   # other cast, drawn as prop sprites
        items.append(f"time of day: {s.get('lighting') or s.get('light') or 'day'}")
        if s.get("mid"): items.append(f"midground: {s['mid'].get('prompt', '')} (*_mid.png cutout on grey)")
        if s.get("fg"): items.append(f"occluder/fg: {s['fg'].get('prompt', '')} (*_fg.png cutout on grey)")
        if clip.get("cast"): items.append(f"clip (what the video will animate AFTER this keyframe; judge only that the start pose and setting are set up for it, never fail the keyframe because this action or its result is not yet visible): {clip.get('prompt', '')}")
        elif clip: items.append(f"clip: {clip.get('prompt', '')}")
        out[sid] = items
    return out

def reader_prompt(stage, images, checklist, extra=""):
    imgs = "\n".join(f"- {p}" for p in images) or "- (none)"
    shots = "\n".join(f"{sid}:\n" + "\n".join(f"  - {it}" for it in items) for sid, items in checklist.items())
    note = f"\nMechanical checks:\n{extra}\n" if extra else ""
    legend = (
        "\nAsset types (judge each file strictly by its role):\n"
        "- *_plate.png: full-scene background plate with NO characters and without the shot's cut-out subject; its must_show items belong in it.\n"
        "- *_cast.png: full-scene opaque clip keyframe WITH the character in the scene (NEVER expect a transparent cutout for *_cast.png).\n"
        "- *_subj.png / *_mid.png / *_fg.png / prop cutouts (*_<name>.png named in a shot's `prop` line): keyed cutouts (subject sprite, mid-ground or foreground framing element, or other character), shown on flat grey: the grey is the transparent area, so never flag the grey or transparency.\n"
    ) if stage == "keys" else ""
    return (f"Review stage '{stage}'. Inspect every image below using Read.\nImages:\n{imgs}\n{legend}{note}\nPer-shot checklist:\n{shots}\n\n"
            "Check beat, must_show, subject/costume, scale, time of day, occluder. Do not flag *_cast.png for having a background or not being a transparent cutout, nor for not yet showing its clip's action or outcome (a start frame). Set fixable=false only for kit limits. List only faults in issues, never what is right; name the file (e.g. s1_fg) in each issue.\n"
            'Reply with JSON only: {"findings": {"<shot_id>": {"pass": true/false, "issues": ["..."], "fixable": true/false}}}')

NOTE = re.compile(r"\((?:pass|ok|correct|fine)\)\s*\.?\s*$", re.I)   # a reader note on what is right, not a fault

def parse_findings(text, valid_ids):
    """Extract the last usable findings JSON object from text and normalize per valid shot id."""
    cleaned, dec, valid, found = re.sub(r"```(?:json)?|```", "", text or ""), json.JSONDecoder(), set(valid_ids), None
    for i in range(len(cleaned) - 1, -1, -1):
        if cleaned[i] != "{": continue
        try: obj, _ = dec.raw_decode(cleaned, i)
        except ValueError: continue
        if isinstance(obj, dict) and (isinstance(obj.get("findings"), dict) or ({str(k) for k in obj} & {str(x) for x in valid})):
            found = {str(k): v for k, v in (obj["findings"] if isinstance(obj.get("findings"), dict) else obj).items()}; break
    if found is None: raise RuntimeError("reader returned no usable findings JSON")
    out = {}
    for sid in valid_ids:   # a shot the reader skipped or answered in an unreadable shape FAILS (not redone: nothing says what to fix)
        v = found.get(str(sid))
        if isinstance(v, dict) and type(v.get("pass")) is bool and isinstance(v.get("issues", []), (list, str, type(None))):
            iss = v.get("issues") or []; iss = [iss] if isinstance(iss, str) else [str(x) for x in iss]
            faults = [x for x in iss if not NOTE.search(x)]   # "... (pass)" notes say what is right; they are not faults
            if not v["pass"] and iss and not faults: faults = ["reader failed it but named only what is right"]; v = {**v, "fixable": False}
            out[sid] = {"pass": v["pass"], "issues": faults, "fixable": v.get("fixable", True) is True}
        elif isinstance(v, list): iss = [str(x) for x in v]; out[sid] = {"pass": not iss, "issues": iss, "fixable": True}   # short form: the issues
        else: out[sid] = {"pass": False, "issues": [f"reader gave no readable verdict ({type(v).__name__})"], "fixable": False}
    return out

def _agy_reader_cmd(argv, images, prompt):
    """Rewrite an `agy ...` reader argv to pass `-p <prompt>` and `--add-dir` for each image directory."""
    rest, skip = [], False
    for i, tok in enumerate(argv[1:]):
        if skip: skip = False; continue
        if tok in ("-p", "--print", "--prompt"):
            nxt = argv[i + 2] if i + 2 < len(argv) else ""
            if nxt and not nxt.startswith("-"): skip = True
            continue
        rest.append(tok)
    existing = {rest[i + 1] for i, t in enumerate(rest) if t == "--add-dir" and i + 1 < len(rest)}
    dirs = []
    for p in images or ():
        if not p: continue
        d = str(pathlib.Path(p).resolve().parent)
        if d not in dirs: dirs.append(d)
    add = [x for d in dirs if d not in existing for x in ("--add-dir", d)]
    cwd = next((d for d in dirs if pathlib.Path(d).is_dir()), None)
    return [argv[0], "-p", prompt, *rest, *add], cwd

def command_reader(timeout=120):
    """Build reader callable from FILMKIT_READER (default `claude -p --model haiku --allowed-tools=Read`; supports `agy` Gemini/Claude 5.5 too)."""
    argv = shlex.split(os.environ.get("FILMKIT_READER", "").strip() or DEFAULT_READER)
    if argv and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", argv[0]): raise RuntimeError("FILMKIT_READER must start with a program, not NAME=value")
    is_agy = bool(argv) and pathlib.Path(argv[0]).name == "agy"
    def _run(stage, images, checklist, prompt):
        if is_agy:
            cmd, cwd = _agy_reader_cmd(argv, images, prompt)
            kw = {"stdin": subprocess.DEVNULL, **({"cwd": cwd} if cwd else {})}
        else:
            dirs = list(dict.fromkeys(str(pathlib.Path(p).resolve().parent) for p in images or () if p))
            cmd = argv + [x for d in dirs for x in ("--add-dir", d)] if pathlib.Path(argv[0]).name == "claude" else argv   # Read outside cwd
            kw = {"input": prompt}
        try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env.clean_env(), **kw)
        except subprocess.TimeoutExpired: raise RuntimeError(f"reader timed out after {timeout} s")
        except OSError as e: raise RuntimeError(f"reader could not start ({type(e).__name__})")
        if r.returncode: raise RuntimeError(f"reader exited with code {r.returncode}")
        return r.stdout
    return _run

def read_review(stage, images, checklist, reader=None, extra=""):
    if not images: raise RuntimeError(f"{stage}: no images to review")   # a reader shown nothing must not pass anything
    raw = (reader or command_reader())(stage, [str(p) for p in images], checklist, reader_prompt(stage, images, checklist, extra))
    return parse_findings(json.dumps(raw) if isinstance(raw, dict) else str(raw), list(checklist))

def append_faults(film, stage, rows):
    rows = list(rows)
    if not rows: return
    path = film / "KIT_FAULTS.md"
    fresh = not (path.exists() and not path.is_symlink())
    text = ("# Kit faults\n\nIssues the kit could not fix automatically (never hand-patched).\n\n" if fresh else "")
    text += "".join(f"- [{stage}] {sid}: {'; '.join(issues) if issues else 'failed'} ({reason})\n" for sid, issues, reason in rows)
    append_text(path, text)
def log_ledger(film, stage, spend_usd, passes, verdict):
    append_text(film / "loop.log", f"{stage}\t{spend_usd:.4f}\t{passes}\t{verdict}\n")
def _delta_spend(film, s0): return max(0.0, round(sum(make.spend(film)) - s0, 4))

def _clear_tag_art(film, tag):
    art = film / "art"; png = art / f"{tag}.png"
    pats = (f"{tag}_raw.png", f"{tag}_raw2.png", f"{tag}_c[0-9]*.png", f"{tag}_raw_c[0-9]*.png", f"{tag}.pick.json", f"{tag}_raw.pick.json")
    ex = [p for pat in pats for p in sorted(art.glob(pat))]
    if png.exists(): stale.archive(png, "loop redo", extra=ex)
    elif ex: stale.archive(ex[0], "loop redo", extra=ex[1:])

def _clear_shot_art(film, plan, shot_id, stage):
    art = film / "art"
    if stage == "keys":
        for tag, *_ in estimate.key_jobs(plan, {shot_id}): _clear_tag_art(film, tag)
    elif stage == "clips" and (art / f"{shot_id}_clip.mp4").exists(): stale.archive(art / f"{shot_id}_clip.mp4", "loop redo")

def _clips_sheet(film, clip_shots, out_jpg):
    from PIL import Image, ImageDraw
    rows, cw, ch = [], 320, 180
    for s in clip_shots:
        mp4 = film / "art" / f"{s['id']}_clip.mp4"
        if mp4.is_symlink(): raise ValueError(f"refusing symlinked clip: {mp4}")
        if not mp4.exists(): continue
        dur, tiles = same.probe(str(mp4))[2], []
        for idx, x in enumerate((0.1, 0.35, 0.65, 0.9)):
            t = min(max(0.0, dur * x), max(0.0, dur - 0.05))
            im = Image.fromarray(same.frame(str(mp4), t, w=cw)); im.thumbnail((cw, ch))
            tile = Image.new("RGB", (cw, ch), (110, 110, 110)); tile.paste(im, ((cw - im.width) // 2, (ch - im.height) // 2))
            ImageDraw.Draw(tile).text((4, 4), f"{s['id']} {t:.2f}s" if idx == 0 else f"{t:.2f}s", fill=(255, 255, 0)); tiles.append(tile)
        rows.append(tiles)
    if not rows: return None
    out_jpg.parent.mkdir(parents=True, exist_ok=True); sheet = Image.new("RGB", (4 * cw, len(rows) * ch), (110, 110, 110))
    for r, tiles in enumerate(rows):
        for c, tile in enumerate(tiles): sheet.paste(tile, (c * cw, r * ch))
    with atomic_replace(out_jpg) as tmp: sheet.save(tmp, format="JPEG", quality=88)
    return out_jpg

def _model_of(film, tag):
    """The image model that made art/<tag>.png: the sidecar's, else the last cost.log row for the tag, else the route default."""
    m = stale.model_of(film / "art" / f"{tag}.png")
    log = film / "cost.log"
    if not m and log.exists():
        rows = [r.split("\t") for r in log.read_text().splitlines() if r.startswith(tag)]
        m = rows[-1][1] if rows and len(rows[-1]) > 1 else None
    return m or route.pick("image", 4.5)["model"]

def _tag_issues(plan, sid, issues):
    """{tag: [issues]}: an issue naming a key job tag goes to that tag, any other to the shot's frame (plate or cast).
    Notes on what is right ("... (pass)") are dropped: fed back as `Do not:` they would forbid the right thing."""
    jobs, out = estimate.key_jobs(plan, {sid}), {}
    for x in (str(i) for i in issues or []):
        if NOTE.search(x): continue
        hit = [t for t, *_ in jobs if re.search(rf"(?<![\w]){re.escape(t)}(?![\w])", x)]
        hit = [t for t in hit if not any(u != t and u.startswith(t + "_") for u in hit)]   # s1_lamp_shade, not also s1_lamp
        for t in hit or [jobs[0][0]]: out.setdefault(t, []).append(x)
    return out

def _redo_tags(film, plan, sid, issues):
    """Before a keys redo: for each tag the reader faulted, add its issues to that layer's `avoid` (a `Do not:` line in its prompt).
    The frame (plate/cast) also moves to the next image model; keyed cut-outs keep theirs (another model may not key cleanly).
    Saved in plan.json (keys.models[tag], avoid) so make sees the same inputs. Returns the tags to remake."""
    ti, disk = _tag_issues(plan, sid, issues), make.J(film / "plan.json")
    keyed = {t: k for t, _, _, k in estimate.key_jobs(plan, {sid})}
    for tag, iss in ti.items():
        if not keyed[tag]:
            old = _model_of(film, tag); new = route.next_image(old)
            append_text(film / "loop.log", f"model\t{tag}\t{old} -> {new}\n")
        for pl in (disk, plan):
            sh = next(s for s in pl["shots"] if str(s["id"]) == str(sid)); part = tag[len(sid) + 1:]
            if not keyed[tag]:
                if not isinstance(pl.get("keys"), dict): pl["keys"] = {}
                pl["keys"].setdefault("models", {})[tag] = new; layer = sh
            else: layer = sh["subject"] if part == "subj" else sh["fg"] if part == "fg" else sh["mid"] if part == "mid" else next(x for x in sh.get("props") or [] if x["name"] == part)
            layer["avoid"] = list(dict.fromkeys(list(layer.get("avoid") or []) + iss))
    make.W(film / "plan.json", disk); return list(ti)

def _review_and_redo(film, plan, stage, shot_ids, get_images, redo_fn, reader, extra=""):
    cl = shot_checklist(plan, shot_ids); f1 = read_review(stage, get_images(), cl, reader, extra)
    unfix = [(sid, v["issues"], "unfixable by kit") for sid, v in f1.items() if not v["pass"] and not v["fixable"]]
    redo_ids = [sid for sid, v in f1.items() if not v["pass"] and v["fixable"]]
    if redo_fn is None: unfix += [(sid, f1[sid]["issues"], "render finding") for sid in redo_ids]; redo_ids = []
    if unfix: append_faults(film, stage, unfix)
    if not redo_ids: bad = [x[0] for x in unfix]; return not bad, 1, "pass" if not bad else f"fail: {','.join(bad)}"
    ok2, msg2 = redo_fn(redo_ids, {sid: f1[sid]["issues"] for sid in redo_ids})
    if not ok2: append_faults(film, stage, [(sid, f1[sid]["issues"], f"redo failed: {msg2}") for sid in redo_ids]); return False, 2, f"fail: {msg2}"
    f2 = read_review(stage, get_images(), cl, reader, extra); seen = {x[0] for x in unfix}
    still = [(sid, f2[sid]["issues"], "persisted after 1 redo round") for sid in f2 if not f2[sid]["pass"] and sid not in seen]
    if still: append_faults(film, stage, still)
    bad = [x[0] for x in unfix] + [x[0] for x in still]
    return not bad, 2, "pass" if not bad else f"fail: {','.join(bad)}"

def _stage_plan(film, plan):
    with _with_judge():
        ok, msg = make.s_plan(film, plan, None)
        if ok: plan = _default_k(make.load_plan(film))
        t = estimate.table(film, plan, k=lambda sid: pick.shot_k(plan, sid)) if ok else None
        if t: print(f"[plan] {estimate.render(t)}", flush=True)
    if not ok or t["over"]: log_ledger(film, "plan", 0.0, 1, f"fail: {msg if not ok else t['reason']}"); return False, plan
    log_ledger(film, "plan", 0.0, 1, "pass"); return True, plan

def _flat(film, p):
    """A cut-out as the reader sees it: on grey. Image readers drop alpha, so a keyed PNG shows its magenta and gets failed."""
    from PIL import Image
    if p.is_symlink(): raise ValueError(f"refusing symlinked image: {p}")
    im = Image.open(p)
    if im.mode in ("P", "LA"): im = im.convert("RGBA")
    if im.mode != "RGBA": return p
    out_dir = film / "review" / "reader"
    if (film / "review").is_symlink() or out_dir.is_symlink():
        raise ValueError(f"refusing symlinked review dir: {out_dir}")
    out = out_dir / p.name; out.parent.mkdir(parents=True, exist_ok=True)
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
    with atomic_replace(out) as tmp: bg.convert("RGB").save(tmp, format="PNG")
    return out

def _stage_keys(film, plan, reader):
    s0, ids = sum(make.spend(film)), [s["id"] for s in plan["shots"]]
    with _with_judge():
        ok, msg = make.s_keys(film, plan, argparse.Namespace(shots=None, redo=False, pick=None))
        if not ok: log_ledger(film, "keys", _delta_spend(film, s0), 1, f"fail: {msg}"); return False
        uses = {s["id"]: {"cast", "plate"} | {k for k, f in (("subj", "subject"), ("mid", "mid"), ("fg", "fg")) if s.get(f)} for s in plan["shots"]}
        for s in plan["shots"]: uses[s["id"]] |= {x["name"] for x in s.get("props") or []}   # prop cutouts are layers too
        imgs = lambda: [_flat(film, p) for sid in ids for sfx in ("cast", "plate", "subj", "mid", "fg", *sorted(uses[sid] - {"cast", "plate", "subj", "mid", "fg"})) if sfx in uses[sid]
                        for p in [film / "art" / f"{sid}_{sfx}.png"] if p.exists()]   # only layers the plan uses: a re-plan leaves old sprites on disk
        def redo(rids, issues=None):
            for sid in rids:
                for tag in _redo_tags(film, plan, sid, (issues or {}).get(sid)): _clear_tag_art(film, tag)   # only the faulted layers
            return make.s_keys(film, plan, argparse.Namespace(shots=set(rids), redo=False, pick=None))
        ok, passes, verdict = _review_and_redo(film, plan, "keys", ids, imgs, redo, reader)
    log_ledger(film, "keys", _delta_spend(film, s0), passes, verdict); return ok

def _stage_clips(film, plan, reader):
    cshots = [s for s in plan["shots"] if s.get("clip")]
    if not cshots: log_ledger(film, "clips", 0.0, 0, "skip"); return True
    for s in cshots:
        mp4 = film / "art" / f"{s['id']}_clip.mp4"
        if mp4.is_symlink(): raise ValueError(f"refusing symlinked clip: {mp4}")
    s0, cids = sum(make.spend(film)), [s["id"] for s in cshots]
    ok, msg = make.s_clips(film, plan, argparse.Namespace(shots=None))
    if not ok: log_ledger(film, "clips", _delta_spend(film, s0), 1, f"fail: {msg}"); return False
    imgs = lambda: [p for p in [_clips_sheet(film, cshots, film / "review/clips.jpg")] if p]
    def redo(rids, issues=None):
        keep = {sid: (film / "art" / f"{sid}_clip.mp4").read_bytes() for sid in rids if (film / "art" / f"{sid}_clip.mp4").exists()}
        for sid in rids: _clear_shot_art(film, plan, sid, "clips")
        ok, msg = make.s_clips(film, plan, argparse.Namespace(shots=set(rids)))
        for sid, b in keep.items():   # a refused redo (e.g. caps.video) must not delete the clip already paid for
            target = film / "art" / f"{sid}_clip.mp4"
            if not target.exists() or target.is_symlink():
                with atomic_replace(target) as tmp: tmp.write_bytes(b)
        return ok, msg
    ok, passes, verdict = _review_and_redo(film, plan, "clips", cids, imgs, redo, reader)
    log_ledger(film, "clips", _delta_spend(film, s0), passes, verdict); return ok

def _stage_render(film, plan, ref, reader):
    s0, ns = sum(make.spend(film)), argparse.Namespace(ref=ref, force_render=False)
    def run_pipe():
        for name, fn in (("sheet", make.s_sheet), ("render", make.s_render), ("audio", make.s_audio), ("review", make.s_review), ("report", make.s_report)):
            ok, msg = fn(film, plan, ns)
            if not ok: return False, f"{name}: {msg}"
        return True, "ok"
    ok, msg = run_pipe()
    if not ok: log_ledger(film, "render", _delta_spend(film, s0), 1, f"fail: {msg}"); return False
    def checks():
        cp = film / "review/checks.json"; rows = json.loads(cp.read_text()) if cp.exists() else []
        return rows, "\n".join(f"{n}: {'PASS' if v else 'INFO' if v is None else 'FAIL'} ({x})" for n, v, x in rows)
    for need in ("review/strip.jpg", "review/checks.json"):   # the review stage's own outputs; without them nothing was checked
        if not (film / need).exists(): log_ledger(film, "render", _delta_spend(film, s0), 1, f"fail: {need} missing"); return False
    imgs = lambda: [p for p in (film / "review/strip.jpg", film / "review/sheet.jpg", film / "review/crops.jpg") if p.exists()]
    ok, passes, verdict = _review_and_redo(film, plan, "render", [s["id"] for s in plan["shots"]], imgs, None, reader, checks()[1])
    if ok and any(v is False for _, v, _ in checks()[0]): ok, verdict = False, "fail: checks"
    log_ledger(film, "render", _delta_spend(film, s0), passes, verdict); return ok

def _make_twin(ref, twin):
    w, h, _ = same.probe(str(ref))
    with atomic_replace(twin) as tmp:
        env.ff("-i", ref, "-vf", TWIN_VF.format(w=w, h=h), "-c:v", "libx264", "-crf", 19, "-pix_fmt", "yuv420p", "-an", tmp)

def parse_gate_scores(text):
    sec, out = text.split("SCORES", 1)[1] if "SCORES" in text else "", {}
    for c in GATE_CRIT:
        m = re.search(rf"{c}\s*:\s*(\d+)\s+(\d+)\s+(\d+)", sec)
        if not m: return None
        out[c] = [int(x) for x in m.groups()]
    return out

def score_gate(gate_dir, key_path):
    key, judges, passed = json.loads(pathlib.Path(key_path).read_text()), {}, 0
    for rv, labels in key.items():
        pos = {name: "ABC".index(lb) for lb, name in labels.items()}
        ans = pathlib.Path(gate_dir) / rv / "ans.txt"
        txt = ans.read_text() if ans.exists() else ""; sc = parse_gate_scores(txt)
        if sc is None: judges[rv] = {"judge_pass": False, "note": "no score sheet (abstained)"}; continue
        g = lambda n: {c: sc[c][pos[n]] for c in GATE_CRIT}
        cand, rf, tw = g("candidate"), g("ref"), g("twin")
        above, noise = sum(cand[c] > max(rf[c], tw[c]) for c in GATE_CRIT), sum(abs(rf[c] - tw[c]) for c in GATE_CRIT)
        ok = above >= 3
        spotted = bool(re.search(r"(?i)\b(same film|identical|duplicate|same footage|re-?encode|same as [ABC])\b", txt))
        vm = re.search(r"VERDICT:\s*([ABC])", txt)
        judges[rv] = {"candidate": cand, "ref": rf, "twin": tw, "above": above, "noise": noise, "noisy": noise > 4, "judge_pass": ok, "twin_spotted": spotted, "verdict": labels.get(vm[1], vm[1]) if vm else None}
        passed += int(ok)
    total = len(key)
    res = {"PANEL": "PASS" if total and passed == total else "FAIL", "passed": passed, "total": total, "judges": judges}
    with atomic_replace(pathlib.Path(gate_dir) / "result.json") as tmp: tmp.write_text(json.dumps(res, indent=1) + "\n")
    return res

def _gate_judge_spec(rv):
    """Resolve a FILMKIT_GATE_REVIEWERS entry to (cli, model, effort).
    Supports Claude CLI (`opus`, `sonnet`, `haiku`, `claude:<model>`), `agy` Gemini (`gemini-*`, `agy:gemini-*[@effort]`),
    and `agy` Claude 5.5 (`agy:claude-opus-5-5-medium`, `agy:claude-sonnet-5-5`, or bare names when `FILMKIT_GATE_CLI=agy`)."""
    spec, effort = rv.strip(), None
    if "@" in spec:
        spec, effort = spec.rsplit("@", 1)
        effort = effort.strip() or None
    if ":" in spec:
        cli, model = (x.strip() for x in spec.split(":", 1))
    elif spec.startswith("gemini-"):
        cli, model = "agy", spec
    else:
        cli = os.environ.get("FILMKIT_GATE_CLI", "claude").strip() or "claude"
        model = spec
    if cli not in ("claude", "agy") or not model:
        raise RuntimeError(f"invalid gate judge spec {rv!r}: expected claude or agy model")
    if cli == "agy" and effort is None and model.startswith("gemini-") and "orchestrator" not in model:
        m = re.search(r"-(low|medium|high|xhigh|max)$", model)
        effort = m[1] if m else "medium"
    return cli, model, effort

def _default_gate_judge(rv, rvd, prompt):
    cli, model, effort = _gate_judge_spec(rv)
    if cli == "agy":
        cmd = ["agy", "-p", prompt, "--model", model] + (["--effort", effort] if effort else []) + ["--add-dir", str(rvd)]
        kw = {"stdin": subprocess.DEVNULL, "cwd": str(rvd)}
    else:
        cmd = ["claude", "-p", "--model", model, "--allowed-tools=Read", "--add-dir", str(rvd)]
        kw = {"input": prompt}
    try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env.clean_env(), **kw)
    except subprocess.TimeoutExpired: raise RuntimeError(f"gate judge {rv} timed out after 600 s")
    except OSError as e: raise RuntimeError(f"gate judge {rv} could not start ({type(e).__name__})")
    if r.returncode: raise RuntimeError(f"gate judge {rv} exited with code {r.returncode}")
    return r.stdout

def _gate_spec(film, cmap, durs):
    """Same beats, cuts and motion window for all three cuts (candidate timeline times), so the README leaks nothing."""
    tl_p, shots = film / "timeline.json", []
    if tl_p.exists(): shots = timeline.load(tl_p)["shots"]
    tiles, cuts = {"_film": {"fps": 2, "cols": 8, "w": 240}, "m_mid": {"fps": 30, "cols": 10, "w": 192}}, {}
    for s in shots: tiles[s["id"]] = {"fps": 3, "cols": 6, "w": 320}
    for k, v in cmap.items():
        d, c = durs[k], {"video": str(v)}
        beats = {s["id"]: [s["start"], min(s["end"], d)] for s in shots if s["start"] < d - 0.1}
        if beats: c["beats"] = beats
        if shots: c["cuts"] = [s["start"] for s in shots[1:] if 0.1 < s["start"] < d - 0.1]
        m0 = max(0.0, d / 2 - 0.5 + (0.25 if k == "twin" else 0.0)); c["beats"] = {**c.get("beats", {}), "m_mid": [m0, min(d, m0 + 1.0)]}
        cuts[k] = c
    return {"cuts": cuts, "tiles": tiles}

def _stage_gate(film, plan, ref, gate_judge=None):
    cand = film / "out/final.mp4" if (film / "out/final.mp4").exists() else film / "out/film.mp4"
    if not ref or not pathlib.Path(ref).exists() or not cand.exists():
        log_ledger(film, "gate", 0.0, 0, f"fail: {'missing --ref' if not ref or not pathlib.Path(ref).exists() else 'missing rendered video'}"); return False
    gdir = film / "review/gate"
    if (film / "review").is_symlink() or gdir.is_symlink():
        raise ValueError(f"refusing symlinked review dir: {gdir}")
    gdir.mkdir(parents=True, exist_ok=True)
    with atomic_replace(gdir / "rule.txt") as tmp: tmp.write_text(GATE_RULE)
    twin = gdir / "ref_twin.mp4"
    if not twin.exists() or twin.is_symlink(): _make_twin(ref, twin)
    cmap = {"candidate": cand, "ref": pathlib.Path(ref), "twin": twin}; durs = {k: same.probe(str(v))[2] for k, v in cmap.items()}
    with atomic_replace(gdir / "spec.json") as tmp: tmp.write_text(json.dumps(_gate_spec(film, cmap, durs), indent=1) + "\n")
    revs = [x.strip() for x in os.environ.get("FILMKIT_GATE_REVIEWERS", "opus,sonnet,haiku").split(",") if x.strip()]
    if blind.main([str(gdir / "spec.json"), "--out", str(gdir), "--reviewers", ",".join(revs), "--seed", "11"]):
        raise RuntimeError("blind pack build failed; gate not judged")
    key, jfn = json.loads((gdir / "KEY.json").read_text()), gate_judge or _default_gate_judge
    for rv in key:
        rvd = gdir / rv
        if not isinstance(rv, str) or not rv or rv in (".", "..") or rv.startswith(".") or any(c in rv for c in "/\\\0"):
            raise ValueError(f"refusing unsafe reviewer dir name: {rv!r}")
        if rvd.is_symlink(): raise ValueError(f"refusing symlinked review dir: {rvd}")
        ev = "\n".join(str(p) for p in sorted(rvd.iterdir()) if p.name != "ans.txt")
        for p in rvd.iterdir():
            if p.is_symlink(): raise ValueError(f"refusing symlinked review file: {p}")
        prompt = ("Independent film reviewer (Read-only; images only, motion sheets are 30 fps image tiles). Score A, B, C (1-10) on continuity, motion, fidelity, polish.\n"
                  f"Files:\n{ev}\n\nReply:\nSCORES (criterion: A B C):\ncontinuity: n n n\nmotion: n n n\nfidelity: n n n\npolish: n n n\nREASONS: up to 6 short lines.\nVERDICT: <A|B|C>")
        with atomic_replace(rvd / "ans.txt") as tmp: tmp.write_text(str(jfn(rv, rvd, prompt)))
    res = score_gate(gdir, gdir / "KEY.json"); summary = f"{res['PANEL']} ({res['passed']}/{res['total']})"
    print(f"[gate] {summary}", flush=True); log_ledger(film, "gate", 0.0, 1, summary); return res["PANEL"] == "PASS"

def run_loop(film, stage=None, ref=None, dry=False, reader=None, gate_judge=None):
    film = pathlib.Path(film).resolve()
    if not (film / "plan.json").exists(): sys.exit(f"{film}/plan.json missing")
    for name in ("art", "shots", "review", "audio", "out"):
        if (film / name).is_symlink(): sys.exit(f"loop: refusing a symlinked film dir: {film / name}")
    plan, stages = _default_k(make.load_plan(film)), ([stage] if stage else list(STAGES))
    if dry:
        pc = copy.deepcopy(plan); tier.assign(pc); le, warns = lint(pc); errs = make.check_plan(pc) + le; over = False
        for x in warns: print(f"[plan] warn: {x}")
        for x in errs: print(f"[plan] error: {x}")
        if not errs:
            try:
                with _with_judge(): t = estimate.table(film, pc, k=lambda sid: pick.shot_k(pc, sid)); over = t["over"]; print(f"[dry] {estimate.render(t)}")
            except Exception as e:
                print(f"[dry] error: {type(e).__name__}: {e}"); return 1
        for st in stages: print(f"[{st}] would run")
        return 1 if errs or over else 0
    if stage is not None and stage != "plan":
        errs = make.check_plan(plan)
        if errs:
            msg = "plan.json: " + "; ".join(errs) + ". Fix plan.json and re-run."
            print(f"[plan] FAIL: {msg}", flush=True)
            log_ledger(film, "plan", 0.0, 1, f"fail: {msg}")
            return 1
    for st in stages:
        try:
            if st == "plan": ok, plan = _stage_plan(film, plan)
            elif st == "keys": ok = _stage_keys(film, plan, reader)
            elif st == "clips": ok = _stage_clips(film, plan, reader)
            elif st == "render": ok = _stage_render(film, plan, ref, reader)
            elif not ref and stage is None: log_ledger(film, "gate", 0.0, 0, "skip"); ok = True
            else: ok = _stage_gate(film, plan, ref, gate_judge)
        except Exception as e:
            log_ledger(film, st, 0.0, 1, f"fail: {type(e).__name__}: {' '.join(str(e).split())[:200]}"); ok = False
        print(f"[{st}] {'ok' if ok else 'FAIL'}", flush=True)
        if not ok: return 1
    return 0

def main(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit loop", description=__doc__.split("\n")[0])
    ap.add_argument("film"); ap.add_argument("--stage", choices=STAGES); ap.add_argument("--ref"); ap.add_argument("--dry", action="store_true")
    o = ap.parse_args(argv); return run_loop(o.film, stage=o.stage, ref=o.ref, dry=o.dry)
