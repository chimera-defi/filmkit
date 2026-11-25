"""Model routing: pick the cheapest bench model that passes a quality floor."""
import json, pathlib
_DB = json.load(open(pathlib.Path(__file__).with_name("models.json")))

def _cost(m, seconds):
    return m["cost"] * (seconds if m.get("unit") == "per second" else 1)

def pick(kind, min_quality=4.0, seconds=8, allow=None):
    """kind 'image'|'video' -> cheapest model dict with quality >= min_quality (ties: faster)."""
    ok = [m for m in _DB[kind] if m["quality"] >= min_quality and (not allow or m["model"] in allow)]
    if not ok:
        raise LookupError(f"no {kind} model with quality >= {min_quality}")
    return min(ok, key=lambda m: (_cost(m, seconds), m["secs"]))

def fit_seconds(m, want):
    """The clip length to request from model m for a shot of `want` s: the shortest allowed length that covers it, else the longest.
    models.json `durations` lists the lengths a model accepts (veo3.1-fast: 8 only); without it any whole second 1..10 is taken."""
    ok = sorted(m.get("durations") or range(1, 11))
    return next((d for d in ok if d >= want - 1e-9), ok[-1])

def video_plan(want, min_quality=4.0):
    """(model dict, seconds, usd) for one clip covering `want` s: what s_clips sends and what estimate prices (one function, no drift)."""
    secs = max(1, round(want))
    for _ in range(4):                                  # the cheapest model depends on the length, the length on the model
        m = pick("video", min_quality, secs); fit = fit_seconds(m, want)
        if fit == secs: break
        secs = fit
    usd = m["cost_per_clip"] if m.get("cost_per_clip") and abs(secs - m["seconds"]) < .5 else _cost(m, secs)
    return m, secs, round(usd, 4)

def clip_plan(shot):
    """video_plan for a plan shot's clip: the clip's own `seconds` if set, else the shot's seconds."""
    return video_plan((shot.get("clip") or {}).get("seconds") or shot.get("seconds", 4))

def table(kind, seconds=8):
    return sorted(((m["model"], m["quality"], round(_cost(m, seconds), 3)) for m in _DB[kind]), key=lambda r: r[2])

if __name__ == "__main__":
    for k in ("image", "video"):
        print(k, "->", pick(k)["model"])
