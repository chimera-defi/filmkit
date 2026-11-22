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

def table(kind, seconds=8):
    return sorted(((m["model"], m["quality"], round(_cost(m, seconds), 3)) for m in _DB[kind]), key=lambda r: r[2])

if __name__ == "__main__":
    for k in ("image", "video"):
        print(k, "->", pick(k)["model"])
