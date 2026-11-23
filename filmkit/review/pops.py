"""Pop detector: mean abs diff of consecutive sampled frames; cuts must spike, nothing else may.
Usage: python3 -m filmkit.review.pops film.mp4 --timeline timeline.json [--fps 5] [--dense "13.8-16.8@30,36.8-39.6@30"]
  [--crop x,y,w,h] [--rule spike|p99x2] [--k 3.0] [--floor 1.5] [--near 0] [--out pops.json] [--sheet dir]
spike: d > max(floor, k*median of 8 samples each side, cuts excluded). p99x2: d > 2*p99 of the shot's own series
(cuts excluded, the sample itself included). Both ratios are always in the JSON. Exit 1 on a POP or a cut without a spike.
Pose swaps and takes that move "on threes" under a moving camera only double the difference: scan them with
--fps 30 --k 1.7 --floor 3 (cut 10 control: flags 15.80 and 38.03-38.10). --near S lists a flagged sample within S seconds
of a timeline cue as an EVENT (a hit, a landing: meant to jump) instead of a POP; read the EVENT list, do not trust it."""
import sys, json, argparse, subprocess, os
import numpy as np
from PIL import Image
from filmkit.review.same import probe, frame

TW = 320

def series(video, a, b, fps, crop, w, h):
    """[(t, d)]: d = mean abs grey diff between sample i-1 and i, sampled at fps over [a, b)."""
    ch = max(2, 2 * round(TW * (crop[3] / crop[2] if crop else h / w) / 2))
    vf = (f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," if crop else "") + f"fps={fps},scale={TW}:{ch},format=gray"
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", f"{a}", "-t", f"{b - a}"] if a or b else []) + \
          ["-i", video, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    raw = np.frombuffer(subprocess.check_output(cmd), np.uint8)
    f = raw[: raw.size // (TW * ch) * TW * ch].reshape(-1, ch, TW).astype(np.float32)
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    return [(a + (i + 1) / fps, float(x)) for i, x in enumerate(d)]

def analyse(ser, shots, cuts, ramps, k, floor):
    """Per sample: d, spike thr/ratio, p99x2 thr/ratio, flags. cuts = {time: type}."""
    t = np.array([s[0] for s in ser]); d = np.array([s[1] for s in ser]); n = len(d)
    step = 1 / max(1e-9, np.median(np.diff(t))) if n > 1 else 1
    iscut = np.zeros(n, bool); cutidx = {}
    for c in cuts:
        if n and t[0] - 0.5 / step <= c <= t[-1] + 0.5 / step:
            i = int(np.argmin(np.abs(t - c))); iscut[i] = True; cutidx[c] = i
    shot_of = np.array([next((j for j, s in enumerate(shots) if s["start"] - 1e-6 <= x < s["end"] - 1e-6), -1) for x in t])
    out = []
    for i in range(n):
        nb = [j for j in list(range(max(0, i - 8), i)) + list(range(i + 1, min(n, i + 9))) if not iscut[j]]
        med = float(np.median(d[nb])) if nb else 0.0
        own = d[(shot_of == shot_of[i]) & ~iscut]
        p99 = float(np.percentile(own, 99)) if own.size else 0.0
        tspike, tp99 = max(floor, k * med), 2 * p99
        out.append({"t": round(float(t[i]), 3), "d": round(float(d[i]), 3), "median": round(med, 3), "p99": round(p99, 3),
                    "ratio_spike": round(float(d[i]) / max(med, 1e-3), 2), "ratio_p99": round(float(d[i]) / max(p99, 1e-3), 2),
                    "spike": bool(d[i] > tspike), "p99x2": bool(d[i] > tp99), "is_cut": bool(iscut[i]),
                    "ramp": any(a <= t[i] <= b for a, b in ramps)})
    return out, cutidx

def main(argv=None):
    p = argparse.ArgumentParser(prog="pops", description=__doc__.split("\n")[0])
    p.add_argument("video"); p.add_argument("--timeline", required=True); p.add_argument("--fps", type=float, default=5)
    p.add_argument("--dense", default=""); p.add_argument("--crop"); p.add_argument("--rule", default="spike", choices=["spike", "p99x2"])
    p.add_argument("--k", type=float, default=3.0); p.add_argument("--floor", type=float, default=1.5)
    p.add_argument("--near", type=float, default=0); p.add_argument("--out"); p.add_argument("--sheet")
    o = p.parse_args(argv)
    tl = json.load(open(o.timeline)); shots = tl["shots"]
    for s in shots: s.setdefault("end", s["start"] + s.get("dur", 0))
    w, h, dur = probe(o.video); crop = tuple(map(int, o.crop.split(","))) if o.crop else None
    cuts, ramps = {}, []
    for s in shots[1:]:
        ty = s.get("in", {}).get("type", "cut"); cuts[s["start"]] = ty
        if ty in ("dissolve", "fade"): ramps.append((s["start"], s["start"] + s["in"].get("dur", 0)))
    if tl.get("end_fade"): ramps.append((tl["end_fade"]["start"], tl["end_fade"]["start"] + tl["end_fade"]["dur"]))
    dense = []
    for r in filter(None, o.dense.split(",")):
        rng, f = r.split("@"); a, b = map(float, rng.split("-")); dense.append((a, b, float(f)))
    runs = [(0.0, dur, o.fps, False)] + [(a, b, f, True) for a, b, f in dense]
    cutlist, pops, events, rule = [], [], [], o.rule
    covered = lambda t: any(a <= t <= b for a, b, _ in dense)
    for a, b, f, isd in runs:
        ser = series(o.video, max(0, a - 1 / f), b + 1 / f, f, crop, w, h) if isd else series(o.video, 0, 0, f, crop, w, h)
        res, cidx = analyse(ser, shots, [c for c in cuts if a - 1e-6 <= c <= b], ramps, o.k, o.floor)
        for c, i in cidx.items():
            if not isd and covered(c): continue
            r = res[i]; hit = r[rule]; want = cuts[c] == "cut"
            cutlist.append({"cut": c, "type": cuts[c], "fps": f, **r, "pass": hit == want})
        for r in res:
            if isd and not a - 1e-6 <= r["t"] <= b + 1e-6: continue
            if r["is_cut"] or r["ramp"] or (not isd and covered(r["t"])): continue
            cue = min(tl.get("cues", {}).items(), key=lambda c: abs(c[1] - r["t"]), default=None)
            if r[rule]: (events if cue and abs(cue[1] - r["t"]) <= o.near else pops).append({**r, "fps": f, "cue": cue and cue[0]})
    cutlist.sort(key=lambda r: r["cut"]); pops.sort(key=lambda r: r["t"])
    print("CUTS   t       type      d   ratio_spike ratio_p99  result")
    for c in cutlist: print(f"  {c['cut']:7.2f} {c['type']:9s} {c['d']:6.2f} {c['ratio_spike']:9.1f} {c['ratio_p99']:9.1f}  {'PASS' if c['pass'] else 'FAIL'}")
    print(f"POPS ({rule}): {len(pops)}")
    for r in pops: print(f"  t {r['t']:7.2f}  d {r['d']:6.2f}  ratio_spike {r['ratio_spike']:6.1f}  ratio_p99 {r['ratio_p99']:5.2f}  fps {r['fps']:g}")
    if events: print("EVENTS (near a cue, not counted): " + " ".join(f"{r['t']:.2f}:{r['cue']}" for r in events))
    if o.sheet and pops:
        os.makedirs(o.sheet, exist_ok=True)
        for r in pops:
            st = 1 / r["fps"]; ims = [frame(o.video, max(0, r["t"] + dt * st), 480, crop) for dt in (-1, 0, 1)]
            Image.fromarray(np.hstack(ims)).save(os.path.join(o.sheet, f"pop_{r['t']:.2f}.jpg"), quality=88)
    ok = not pops and all(c["pass"] for c in cutlist); print("OK" if ok else "FAIL")
    if o.out: json.dump({"rule": rule, "k": o.k, "floor": o.floor, "crop": crop, "cuts": cutlist, "pops": pops, "events": events, "pass": ok}, open(o.out, "w"), indent=1)
    return 0 if ok else 1

if __name__ == "__main__": sys.exit(main())
