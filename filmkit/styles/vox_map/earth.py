"""Natural Earth land and featured countries -> story map.land (split out of build.py)."""
import difflib, json, math, numbers, pathlib

def earth(m):
    """map.natural_earth: true -> land = Natural Earth 1:110m coasts (approximate; public domain), copied every 360 deg
    so a voyage can run past the antimeridian; map.featured country names -> yellow regions (outline only, no coast).
    Rings are marked ne; edges lying on lon +-180 (the dataset's cut) are listed in `cut` so no coast is stroked there."""
    if not isinstance(m, dict): raise ValueError("map must be an object")
    b = m.get("bounds")
    if not isinstance(b, (list, tuple)) or len(b) != 4 or any(isinstance(v, bool) or not isinstance(v, numbers.Real) or not math.isfinite(v) for v in b):
        raise ValueError("map bounds must be 4 finite numbers (lo0, la0, lo1, la1)")
    lo0, la0, lo1, la1 = (float(v) for v in b)
    if lo0 >= lo1 or la0 >= la1: raise ValueError("map bounds must satisfy lo0 < lo1 and la0 < la1")
    land = m.get("land", [])
    if not isinstance(land, list): raise ValueError('map field "land" must be a list')
    for n, l in enumerate(land):
        pts = l.get("pts") if isinstance(l, dict) else None
        if (not isinstance(l, dict) or not isinstance(l.get("name"), str) or not isinstance(pts, list) or not pts
                or any(not isinstance(p, (list, tuple)) or len(p) != 2 or any(isinstance(v, bool) or not isinstance(v, numbers.Real) or not math.isfinite(v) for v in p) for p in pts)):
            raise ValueError(f'map land[{n}] must be an object with a string name and finite [lon, lat] pts')
    featured = m.get("featured", [])
    if not isinstance(featured, list) or any(not isinstance(n, str) for n in featured):
        raise ValueError('map field "featured" must be a list of country names')
    natural_earth = m.get("natural_earth", False)
    if not isinstance(natural_earth, bool):
        raise ValueError('map field "natural_earth" must be true or false')
    ne = json.loads((pathlib.Path(__file__).parent / "ne110.json").read_text())
    for n in featured:
        if n not in ne["countries"]:
            raise ValueError(f"featured {n!r} not in Natural Earth; close: {difflib.get_close_matches(n, ne['countries'], 3) or 'none'}")
    on = lambda p: abs(abs(p[0]) - 180) < 1e-6
    def place(name, rings, **kw):
        seen = False                               # the first in-bounds copy gets the plain name
        boxes = [(r, min(x for x, _ in r), max(x for x, _ in r), min(y for _, y in r), max(y for _, y in r))
                 for r in sorted(rings, key=len, reverse=True)]
        for k in sorted(range(-2, 2), key=abs):
            for i, (r, x0, x1, y0, y1) in enumerate(boxes):
                if x1 + 360 * k > lo0 and x0 + 360 * k < lo1 and y1 > la0 and y0 < la1:
                    cut = [j for j in range(len(r)) if on(r[j]) and on(r[(j + 1) % len(r)])]
                    m["land"].append({"name": name if not seen else f"{name}#{k}.{i}", "ne": True, "cut": cut,
                                      "pts": [[x + 360 * k, y] for x, y in r], **kw})
                    seen = True
    m.pop("featured", None); m.pop("natural_earth", None)
    m.setdefault("land", [])
    if natural_earth: place("land", ne["land"], featured=False)
    for n in featured:
        place(n, ne["countries"][n], featured=True, region=True)
