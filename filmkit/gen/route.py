"""Model routing: pick the cheapest bench model that passes a quality floor."""
import json, os, pathlib, re
_DB = json.loads(pathlib.Path(__file__).with_name("models.json").read_text())

def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)

def _durations(m):
    return sorted(m.get("durations") or range(1, 11))

def _priced(m, secs):
    if _num(m.get("cost_per_clip")) and _num(m.get("seconds")) and abs(secs - m["seconds"]) < .5:
        return True
    return _num(m.get("cost"))

def _cost(m, seconds):
    return m["cost"] * (seconds if m.get("unit") == "per second" else 1)

def _motion(m):
    d = m.get("detail")
    return d.get("motion") if isinstance(d, dict) else None

def _provider_default_image():
    """The `default_image` the selected provider would use when Gen.image gets no model, without building it."""
    raw = (os.environ.get("GEN_PROVIDER") or "apimart").strip()
    if ":" in raw:
        mod, cls = raw.split(":", 1)
        try:
            import importlib
            return getattr(getattr(importlib.import_module(mod), cls), "default_image", None) or None
        except (ImportError, AttributeError):
            return None
    return "gemini-3.1-flash-image" if raw.lower() == "gemini" else None

def image_price(model=None, min_quality=4.5):
    """Per-image USD cost of `model` from models.json; with no model, the provider's default image model or the routed default.
    An unknown named model raises LookupError instead of being priced as a cheaper model."""
    model = model or _provider_default_image()
    if not model: return pick("image", min_quality)["cost"]
    m = next((x for x in _DB["image"] if x["model"] == model), None)
    if not (m and _num(m.get("cost"))): raise LookupError(f"no price for image model: {model}")
    return m["cost"]

def pick(kind, min_quality=4.0, seconds=8, allow=None):
    """kind 'image'|'video' -> cheapest model dict with quality >= min_quality (ties: faster)."""
    ok = [m for m in _DB[kind] if m.get("quality") is not None and m["quality"] >= min_quality and (allow is None or m["model"] in allow)
          and _priced(m, fit_seconds(m, seconds) if kind == "video" else 1)]
    if not ok:
        raise LookupError(f"no {kind} model with quality >= {min_quality}")
    if kind == "video":
        exact = [m for m in ok if any(abs(d - seconds) < 1e-9 for d in _durations(m))]
        if exact:
            ok = exact
        else:
            cover = [m for m in ok if fit_seconds(m, seconds) >= seconds - 1e-9]
            if cover:
                ok = cover
            else:
                best = max(fit_seconds(m, seconds) for m in ok)
                ok = [m for m in ok if fit_seconds(m, seconds) == best]
    return min(ok, key=lambda m: (_price(m, fit_seconds(m, seconds)) if kind == "video" else _cost(m, seconds), m["secs"]))

def fit_seconds(m, want):
    """The clip length to request from model m for a shot of `want` s: the shortest allowed length that covers it, else the longest.
    models.json `durations` lists the lengths a model accepts (veo3.1-fast: 8 only); without it any whole second 1..10 is taken."""
    ok = _durations(m)
    return next((d for d in ok if d >= want - 1e-9), ok[-1])

def _price(m, secs):
    return m["cost_per_clip"] if m.get("cost_per_clip") is not None and m.get("seconds") is not None and abs(secs - m["seconds"]) < .5 else _cost(m, secs)

def video_plan(want, min_quality=4.0, allow=None, min_motion=None):
    """(model dict, seconds, usd) for one clip covering `want` s: each model priced at the length it would actually be asked for
    (fit_seconds), cheapest wins (ties: faster). Optional `min_motion` (e.g. 3.5) excludes low-motion models on action clips.
    What s_clips sends and what estimate prices (one function, no drift)."""
    want = want if isinstance(want, (int, float)) and not isinstance(want, bool) and want > 0 else 4
    ok = [m for m in _DB["video"] if m.get("quality") is not None and m["quality"] >= min_quality and (allow is None or m["model"] in allow)
          and (min_motion is None or (_num(_motion(m)) and _motion(m) >= min_motion))
          and _priced(m, fit_seconds(m, want))]
    if not ok:
        extra = f" and motion >= {min_motion}" if min_motion is not None else ""
        raise LookupError(f"no video model with quality >= {min_quality}{extra}")
    pool = [m for m in ok if fit_seconds(m, want) >= want - 1e-9]
    if not pool:
        best = max(fit_seconds(m, want) for m in ok)
        pool = [m for m in ok if fit_seconds(m, want) == best]
    m = min(pool, key=lambda m: (_price(m, fit_seconds(m, want)), m["secs"])); secs = fit_seconds(m, want)
    return m, secs, round(_price(m, secs), 4)

def next_image(old, min_quality=3.5):
    """The image model after `old` in route order that is rated (quality not None) >= min_quality and priced; wraps; never `old`."""
    ok = [m["model"] for m in _DB["image"] if m.get("quality") is not None and m["quality"] >= min_quality and _num(m.get("cost"))]
    ok = [x for x in ok if x != old]
    if not ok: raise LookupError(f"no image model other than {old} with quality >= {min_quality}")
    names = [m["model"] for m in _DB["image"]]
    i = names.index(old) if old in names else -1
    after = names[i + 1:] + names[:i + 1]
    return next(x for x in after if x in ok)

def clip_plan(shot, plan=None, min_motion=None):
    """video_plan for a plan shot's clip: honors shot.clip.model > plan.clips.model pinning, optional min_motion
    (arg > shot.clip.min_motion > plan.clips.min_motion), and clip.seconds > shot.seconds."""
    n = lambda x: x if isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0 else None
    clip = shot.get("clip") or {}
    cfg = (plan or {}).get("clips") or {}
    want = n(clip.get("seconds")) or n(shot.get("seconds")) or 4
    pinned = clip.get("model") or cfg.get("model")
    if pinned:
        if not isinstance(pinned, str): raise ValueError(f"clip model must be a string: {pinned!r}")
        base, sep, res = pinned.partition("@")
        if sep and not re.fullmatch(r"[A-Za-z0-9._-]+", res):
            raise ValueError(f"invalid video model resolution pin: {pinned!r}")
        if not any(m["model"] == base for m in _DB["video"]):
            raise LookupError(f"unknown video model: {pinned}")
        m, secs, usd = video_plan(want, min_quality=0.0, allow={base})
        return ({**m, "model": pinned} if sep else m), secs, usd
    mm = min_motion if min_motion is not None else (clip.get("min_motion") if clip.get("min_motion") is not None else cfg.get("min_motion"))
    return video_plan(want, min_motion=mm)

def table(kind, seconds=8):
    return sorted(((m["model"], m["quality"], round(_cost(m, seconds), 3)) for m in _DB[kind]), key=lambda r: r[2])

if __name__ == "__main__":
    for k in ("image", "video"):
        print(k, "->", pick(k)["model"])
