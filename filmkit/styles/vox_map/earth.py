"""Natural Earth land and featured countries -> story map.land (split out of build.py)."""
import difflib, json, pathlib

def earth(m):
    """map.natural_earth: true -> land = Natural Earth 1:110m coasts (approximate; public domain), copied every 360 deg
    so a voyage can run past the antimeridian; map.featured country names -> yellow regions (outline only, no coast).
    Rings are marked ne; edges lying on lon +-180 (the dataset's cut) are listed in `cut` so no coast is stroked there."""
    ne = json.loads((pathlib.Path(__file__).parent / "ne110.json").read_text()); lo0, la0, lo1, la1 = m["bounds"]
    on = lambda p: abs(abs(p[0]) - 180) < 1e-6
    def place(name, rings, **kw):
        seen = False                               # the first in-bounds copy of the biggest ring gets the plain name
        for k in sorted(range(-2, 2), key=abs):
            for i, r in enumerate(sorted(rings, key=len, reverse=True)):
                xs = [x + 360 * k for x, _ in r]
                if max(xs) > lo0 and min(xs) < lo1 and max(y for _, y in r) > la0 and min(y for _, y in r) < la1:
                    cut = [j for j in range(len(r)) if on(r[j]) and on(r[(j + 1) % len(r)])]
                    plain = not i and not seen; seen = seen or not i
                    m["land"].append({"name": name if plain else f"{name}#{k}.{i}", "ne": True, "cut": cut,
                                      "pts": [[x + 360 * k, y] for x, y in r], **kw})
    m.setdefault("land", [])
    if m.pop("natural_earth", False): place("land", ne["land"], featured=False)
    for n in m.pop("featured", []):
        if n not in ne["countries"]:
            raise ValueError(f"featured {n!r} not in Natural Earth; close: {difflib.get_close_matches(n, ne['countries'], 3) or 'none'}")
        place(n, ne["countries"][n], featured=True, region=True)
