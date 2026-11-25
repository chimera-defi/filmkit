"""What `make keys` and `make clips` will cost, before any paid call. Pure: never builds Gen or ApiMart, needs no key.
The table-before-spend and --shot pilot idea is from makevoid/claude-make-an-anime (MIT)."""
import json, pathlib
from . import stale
from .gen import route

def _make(): from . import make; return make        # make imports this module: resolve it late

def key_jobs(p, shots=None):
    """[(tag, prompt, size, keyed)] for plates, sprites, props and fg; only the shots in `shots` (a set of ids) when given."""
    pace, jobs = _make().PACE, []
    for s in p["shots"]:
        if shots and s["id"] not in shots: continue
        cast = (s.get("clip") or {}).get("cast")        # a cast clip starts from a keyframe WITH the character
        jobs.append((f"{s['id']}_{'cast' if cast else 'plate'}", s.get("plate", ""), "16:9", False))
        if s.get("subject") and s["subject"].get("motion") not in pace: jobs.append((f"{s['id']}_subj", s["subject"]["prompt"], "1:1", True))
        for x in s.get("props") or []: jobs.append((f"{s['id']}_{x['name']}", x["prompt"], "1:1", True))
        if s.get("fg"): jobs.append((f"{s['id']}_fg", s["fg"]["prompt"], "16:9", True))
    return jobs

def needs_char(p, shots=None):
    return bool(p.get("character")) and any(s.get("subject") or (s.get("clip") or {}).get("cast")
                                            for s in p["shots"] if not shots or s["id"] in shots)

def gait_jobs(p, m, shots=None):
    """One pose-sheet job per gait the kept shots use whose cycle frames are not in the manifest."""
    mk = _make()
    if not p.get("character"): return []
    gs = sorted({s["subject"]["motion"] for s in p["shots"] if s.get("subject") and (not shots or s["id"] in shots)} & set(mk.PACE))
    return [(f"gait_{g}_sheet", mk.gait_prompt(g, p), "16:9", False) for g in gs if g not in {k[5:] for k in (m or {}).get("cycles", {})}]

def input_key(f, p, job):
    """The stale-art key s_keys uses for one job (refs: char.png on a subject or cast tag)."""
    mk, (tag, prompt, size, keyed) = _make(), job; char = f / "art/char.png"
    refs = [char] if char.exists() and tag.endswith(("_subj", "_cast")) else []
    return stale.input_key(mk.SPRITE + prompt if keyed else prompt + ", " + p["style"], refs, size)

def pending(f, p, shots=None, redo=False):
    """{'images': [job], 'clips': [shot]}: jobs whose png is missing (or, with redo, stale), clips whose mp4 is missing."""
    art, mk = f / "art", _make(); jobs = key_jobs(p, shots)
    if needs_char(p, shots): jobs.insert(0, ("char", f"{p['character']}, full body, side view", "1:1", None))
    mpath = f / "manifest.json"; m = json.loads(mpath.read_text()) if mpath.exists() else {}
    jobs += gait_jobs(p, m, shots)
    def need(j):
        png = art / f"{j[0]}.png"
        if not png.exists(): return True
        if not redo: return False
        if j[0] != "char" and (j[0].startswith("gait_") or j[0].endswith(("_subj", "_cast"))) and not (art / "char.png").exists(): return False   # ref file missing: nothing to compare
        k = (stale.input_key(mk.SPRITE + j[1], [], "1:1") if j[0] == "char" else
             stale.input_key(j[1], [art / "char.png"], "16:9") if j[0].startswith("gait_") else input_key(f, p, j))
        return stale.state(png, k, adopt=False) == "stale"
    return {"images": [j for j in jobs if need(j)],
            "clips": [s for s in p["shots"] if s.get("clip") and (not shots or s["id"] in shots) and not (art / f"{s['id']}_clip.mp4").exists()]}

def table(f, p, shots=None, redo=False, clips_only=False, k=1):
    """`k`: candidates per judged keyframe, an int or a function shot id -> int (pick.shot_k)."""
    kf = k if callable(k) else (lambda sid: k)
    from .gen.gen import total_cost, video_cost
    pend, caps = pending(f, p, shots, redo), p["caps"]; log = f / "cost.log"
    pend["clips"] = [s for s in pend["clips"] if not (f / "art" / f"{s['id']}_clip.mp4.inflight").exists()]   # task id already paid: resumed, not bought again
    if clips_only: pend["images"] = []
    ip = route.pick("image", 4.5)["cost"]; judged = [j for j in pend["images"] if j[0] != "char" and not j[0].startswith("gait_")]
    def clip_usd(s):
        v = route.pick("video", 4.0, s["clip"].get("seconds", 4)); return v.get("cost_per_clip") or v["cost"] * s["clip"].get("seconds", 4)
    t = {"images": len(pend["images"]), "image_price": ip, "image_usd": len(pend["images"]) * ip,
         "keyed_retry_usd": sum(1 for j in pend["images"] if j[3]) * ip,
         "k": max([kf(j[0].split("_")[0]) for j in judged] or [1]),
         "pick_usd": sum(kf(j[0].split("_")[0]) - 1 for j in judged) * ip,   # best-of-k: k-1 extra images per judged job
         "pick_retry_usd": sum(kf(j[0].split("_")[0]) for j in judged) * ip,   # second round (k more), only when every candidate fails a hard question
         "clips": len(pend["clips"]), "clip_usd": sum(clip_usd(s) for s in pend["clips"]),
         "spent": total_cost(log) if log.exists() else 0.0, "spent_video": video_cost(log), "caps": caps}
    t["expected"] = t["spent"] + t["image_usd"] + t["pick_usd"] + t["clip_usd"]
    over_t, over_v = t["expected"] > caps["total"] + 1e-9, t["spent_video"] + t["clip_usd"] > caps["video"] + 1e-9
    t["over"] = over_t or over_v
    t["reason"] = ("expected spend passes caps.total" if over_t else "") + ("; " if over_t and over_v else "") + ("video spend passes caps.video" if over_v else "")
    return t

def render(t):
    c = t["caps"]; pk = f", + ${t['pick_usd']:.3f} for best-of-{t['k']} picks, up to ${t['pick_retry_usd']:.3f} more for a second round" if t["k"] > 1 else ""
    return (f"pending: {t['images']} images x ${t['image_price']:.4f} = ${t['image_usd']:.3f} (+ up to ${t['keyed_retry_usd']:.3f} keyed retries{pk}), "
            f"{t['clips']} clip{'' if t['clips'] == 1 else 's'} = ${t['clip_usd']:.3f}; spent ${t['spent']:.3f}; "
            f"expected ${t['expected']:.3f} of caps.total ${c['total']:.2f}, video ${t['spent_video'] + t['clip_usd']:.3f} of ${c['video']:.2f}")
