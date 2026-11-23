"""Colour continuity: per-shot Lab stats, group spread, and crop-set delta E (CIE76) with contact strips.
Usage: python3 -m filmkit.review.continuity film.mp4 timeline.json boxes.json --out dir
boxes.json: {"groups": {"noon": ["reed","ride"]}, "crops": {"cap_red": [{"shot":"boy","t":1.2,"box":[x,y,w,h]}]},
 "limits": {"L": 12, "ab": 10, "dE": 15}}; crop t is shot-local seconds. Writes dir/continuity.json, dir/<crop>.jpg. Exit 1 on any FAIL."""
import sys, json, argparse, os
import numpy as np
from PIL import Image, ImageDraw
from filmkit.review.same import frame

def lab(rgb):
    """sRGB uint8 (...,3) -> CIE Lab, D65."""
    c = rgb.astype(np.float64) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = (c @ m.T) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def shot_stats(video, s):
    a, b = s["start"], s.get("end", s["start"] + s.get("dur", 0)); px = []
    for q in (.25, .5, .75): px.append(frame(video, a + q * (b - a), 320).reshape(-1, 3))
    px = np.concatenate(px); L = lab(px); mx, mn = px.max(1).astype(float), px.min(1).astype(float)
    return {"L": L[:, 0].mean(), "a": L[:, 1].mean(), "b": L[:, 2].mean(), "sat": float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0).mean()),
            "L5": np.percentile(L[:, 0], 5), "L95": np.percentile(L[:, 0], 95)}

def main(argv=None):
    p = argparse.ArgumentParser(prog="continuity", description=__doc__.split("\n")[0])
    p.add_argument("video"); p.add_argument("timeline"); p.add_argument("boxes"); p.add_argument("--out", required=True)
    o = p.parse_args(argv); os.makedirs(o.out, exist_ok=True)
    shots = {s["id"]: s for s in json.load(open(o.timeline))["shots"]}; bx = json.load(open(o.boxes))
    lim = {"L": 12, "ab": 10, "dE": 15, **bx.get("limits", {})}; res = {"shots": {}, "groups": {}, "crops": {}}; ok = True
    for g, ids in bx.get("groups", {}).items():
        st = {i: res["shots"].get(i) or res["shots"].setdefault(i, shot_stats(o.video, shots[i])) for i in ids}
        med = {k: float(np.median([v[k] for v in st.values()])) for k in "Lab"}; rows = {}
        for i, v in st.items():
            dL, dab = abs(v["L"] - med["L"]), float(np.hypot(v["a"] - med["a"], v["b"] - med["b"]))
            rows[i] = {"dL": round(dL, 2), "dab": round(dab, 2), "pass": dL <= lim["L"] and dab <= lim["ab"]}
        res["groups"][g] = {"median": med, "shots": rows}; ok &= all(r["pass"] for r in rows.values())
    for name, items in bx.get("crops", {}).items():
        ims, labs = [], []
        for it in items:
            x, y, w, h = it["box"]; ims.append(frame(o.video, shots[it["shot"]]["start"] + it["t"], None, (x, y, w, h))); labs.append(it["shot"])
        cl = [np.median(lab(im.reshape(-1, 3)), axis=0) for im in ims]; med = np.median(cl, axis=0)
        rows = [{"shot": s, "lab": [round(float(v), 1) for v in c], "dE": round(float(np.linalg.norm(c - med)), 2)} for s, c in zip(labs, cl)]
        for r in rows: r["pass"] = r["dE"] <= lim["dE"]
        res["crops"][name] = rows; ok &= all(r["pass"] for r in rows)
        H = 160; tiles = [Image.fromarray(im).resize((max(1, round(im.shape[1] * H / im.shape[0])), H)) for im in ims]
        strip = Image.new("RGB", (sum(t.width for t in tiles) + 4 * len(tiles), H), (30, 30, 30)); x0 = 0
        for t, s in zip(tiles, labs):
            strip.paste(t, (x0, 0)); ImageDraw.Draw(strip).text((x0 + 3, 3), s, fill=(255, 255, 0)); x0 += t.width + 4
        strip.save(os.path.join(o.out, f"{name}.jpg"), quality=90)
    print("SHOT      L     a     b    sat   L5   L95")
    for i, v in res["shots"].items(): print(f"{i:8s} {v['L']:5.1f} {v['a']:5.1f} {v['b']:5.1f} {v['sat']:5.2f} {v['L5']:5.1f} {v['L95']:5.1f}")
    for g, v in res["groups"].items():
        for i, r in v["shots"].items(): print(f"group {g:8s} {i:8s} dL {r['dL']:5.1f} dab {r['dab']:5.1f}  {'PASS' if r['pass'] else 'FAIL'}")
    for n, rows in res["crops"].items():
        for r in rows: print(f"crop  {n:8s} {r['shot']:8s} Lab {r['lab']} dE {r['dE']:5.1f}  {'PASS' if r['pass'] else 'FAIL'}")
    res["pass"] = bool(ok); print("OK" if ok else "FAIL"); json.dump(res, open(os.path.join(o.out, "continuity.json"), "w"), indent=1, default=float)
    return 0 if ok else 1

if __name__ == "__main__": sys.exit(main())
