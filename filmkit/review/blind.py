"""Blind strip packs: per reviewer, cuts under shuffled labels A, B, C..., tiles of beats, cut pairs, reference.
Usage: python3 -m filmkit.review.blind spec.json --out dir --reviewers fable,opus,haiku [--seed 11]
spec: {"cuts": {name: {"video","beats": {beat:[t0,t1]},"cuts":[t,...]}}, "tiles": {beat or "_film": {"fps","cols","w"}},
 "reference": {"video","fps"}}. Writes dir/<reviewer>/<label>_<beat>.jpg, _film.jpg, _cuts.jpg, ref.jpg, README.txt; the
label->cut mapping goes only to dir/KEY.json. No times are drawn on tiles. Jpgs are written with metadata stripped."""
import sys, json, argparse, os, random, shutil, subprocess, tempfile, math
from fractions import Fraction
import numpy as np
from PIL import Image
from filmkit.review.same import probe, frame
from .. import env
from ..safeio import atomic_replace

ff = env.ff   # the one ffmpeg runner: filmkit/env.py

def _tile_cfg(cfg, where):
    """Validated tile config: numeric fps/w/cols only, so no value can inject ffmpeg filter syntax."""
    if not isinstance(cfg, dict):
        raise ValueError(f"{where}: tile config must be an object")
    def num(v, name):
        try: ok = isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0
        except OverflowError: ok = False
        if not ok: raise ValueError(f"{where}: {name} must be a positive finite number")
        return v
    fps = num(cfg.get("fps"), "fps")
    w = num(cfg.get("w"), "w")
    cols = num(cfg.get("cols"), "cols")
    if not (float(w).is_integer() and float(cols).is_integer()):
        raise ValueError(f"{where}: w and cols must be positive integers")
    return {"fps": fps, "w": int(w), "cols": int(cols)}

def tile(video, t0, t1, cfg, out):
    cfg = _tile_cfg(cfg, "tile")
    n = max(1, math.ceil((t1 - t0) * cfg["fps"])); rows = math.ceil(n / cfg["cols"])
    with atomic_replace(out) as tmp:
        ff("-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", video, "-vf",
           f"fps={cfg['fps']},scale={cfg['w']}:-2,tile={cfg['cols']}x{rows}",
           "-frames:v", "1", "-map_metadata", "-1", str(tmp))

def pairs(video, times, w, out):
    fps = float(Fraction(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                              "stream=r_frame_rate", "-of", "csv=p=0", video],
                                             env=env.clean_env()).decode().strip().rstrip(",")))
    p = 1 / fps
    # ffmpeg -ss gives the first frame at or after the time asked: t - 1.5 p is the last frame of the old shot,
    # t - p / 2
    # the first of the new one (an earlier round asked for t -+ p / 2 and showed two frames of the new shot)
    rows = [np.hstack([frame(video, max(0, t - 1.5 * p), w), frame(video, max(0, t - p / 2), w)]) for t in times]
    with tempfile.TemporaryDirectory() as d:
        Image.fromarray(np.vstack(rows)).save(os.path.join(d, "x.png"))
        with atomic_replace(out) as tmp: ff("-i", os.path.join(d, "x.png"), "-map_metadata", "-1", str(tmp))

def main(argv=None):
    p = argparse.ArgumentParser(prog="blind", description=__doc__.split("\n")[0])
    p.add_argument("spec"); p.add_argument("--out", required=True)
    p.add_argument("--reviewers", required=True); p.add_argument("--seed", type=int, default=11)
    o = p.parse_args(argv)
    cache, rendered = tempfile.mkdtemp(), {}
    def cached(k, dst, make):   # each cut's tiles render once; every reviewer gets a copy under its blind label
        if k not in rendered: rendered[k] = os.path.join(cache, f"{len(rendered)}.jpg"); make(rendered[k])
        with atomic_replace(dst) as tmp: shutil.copyfile(rendered[k], tmp)
    try:
        if os.path.islink(o.out): raise ValueError(f"refusing a symlinked out dir: {o.out}")
        with open(o.spec, encoding="utf-8") as fh: spec = json.load(fh)
        if not isinstance(spec, dict) or not isinstance(spec.get("cuts"), dict):
            raise ValueError("spec must be a JSON object with a cuts object")
        names = list(spec["cuts"]); tiles = spec.get("tiles", {})
        if not isinstance(tiles, dict): raise ValueError("spec tiles must be an object")
        dflt = _tile_cfg({"fps": 4, "cols": 8, "w": 320}, "default")
        tiles = {k: _tile_cfg(v, f"tile {k!r}") for k, v in tiles.items()}
        ref = spec.get("reference")
        if ref is not None:
            if not isinstance(ref, dict): raise ValueError("spec reference must be an object")
            _tile_cfg({"fps": ref.get("fps"), "cols": 1, "w": 1}, "reference")
        key, used = {}, set()
        def safe_name(n):
            return isinstance(n, str) and bool(n) and n not in (".", "..") and not n.startswith(".") and not any(c in n for c in "/\\\0")
        for n in names:
            if not isinstance(spec["cuts"][n], dict): raise ValueError(f"cut {n!r} must be an object")
            beats = spec["cuts"][n].get("beats", {})
            if not isinstance(beats, dict): raise ValueError(f"cut {n!r} beats must be an object")
            for beat in beats:
                if not safe_name(beat): raise SystemExit(f"blind: bad beat name {beat!r}")
        for rv in o.reviewers.split(","):
            if not safe_name(rv): raise SystemExit(f"blind: bad reviewer name {rv!r}")
            rng = random.Random(f"{o.seed}:{rv}"); perm = names[:]
            for _ in range(200):
                rng.shuffle(perm)
                if tuple(perm) not in used or len(used) >= math.factorial(len(names)): break
            used.add(tuple(perm)); labels = {chr(65 + i): n for i, n in enumerate(perm)}; key[rv] = labels
            d = os.path.join(o.out, rv)
            if os.path.islink(d): raise ValueError(f"refusing a symlinked reviewer dir: {d}")
            os.makedirs(d, exist_ok=True); files = []
            for lb, n in labels.items():
                c = spec["cuts"][n]; v = c["video"]; dur = probe(v)[2]
                for beat, (t0, t1) in c.get("beats", {}).items():
                    name = f"{lb}_{beat}.jpg"
                    if (beat == "film" and "_film" in tiles) or (beat == "cuts" and c.get("cuts")):
                        name = f"{lb}_.{beat}.jpg"
                    cached(("beat", n, beat), os.path.join(d, name), lambda o_: tile(v, t0, t1, tiles.get(beat, dflt), o_))
                    files.append(f"{name}: {lb}, beat {beat}")
                if "_film" in tiles: cached(("film", n), os.path.join(d, f"{lb}_film.jpg"), lambda o_: tile(v, 0, dur, tiles["_film"], o_)); \
                    files.append(f"{lb}_film.jpg: {lb}, whole film")
                if c.get("cuts"):
                    cached(("cuts", n), os.path.join(d, f"{lb}_cuts.jpg"), lambda o_: pairs(v, c["cuts"], tiles.get("_film", dflt)["w"], o_))
                    files.append(f"{lb}_cuts.jpg: {lb}, one row per cut: last frame before | first frame after")
            r = spec.get("reference")
            if r: cached(("ref",), os.path.join(d, "ref.jpg"), lambda o_: tile(r["video"], 0, probe(r["video"])[2], {"fps": r["fps"], "cols": tiles.get("_film", dflt)["cols"],
                                                          "w": tiles.get("_film", dflt)["w"]}, o_)); files.append("ref.jpg: the reference film, whole duration")
            with atomic_replace(os.path.join(d, "README.txt")) as tmp:
                tmp.write_text(f"Reviewer {rv}. Candidates are labelled {', '.join(labels)}.\n" + "\n".join(files) + "\n")
            print(rv, "->", len(files), "files")
        with atomic_replace(os.path.join(o.out, "KEY.json")) as tmp: tmp.write_text(json.dumps(key, indent=1))
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, ZeroDivisionError, subprocess.CalledProcessError) as e:
        print(f"blind: {e}", file=sys.stderr); return 2
    finally: shutil.rmtree(cache, ignore_errors=True)
    return 0

if __name__ == "__main__": sys.exit(main())
