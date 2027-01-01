import json, math
# drop landings on the paper: (dx, dy, phase-2 frame) relative to the flame at the frame centre (540,675); sim = 1/4 scale, GL y up
D = [(-250,-240,0),(230,-290,0),(-300,60,1),(290,120,2),(-170,270,3),(180,300,3),(30,-340,4),(-60,350,5),(310,-100,6),(-320,-130,7)]
SIMH = 338
def sim(d): return [round((540+d[0])/4,1), round(SIMH-1-(675+d[1])/4,1), d[2]]
SEEDS = [sim(d) for d in D]
def _num(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a positive finite number")
    try:
        ok = math.isfinite(value) and value > 0
    except OverflowError:
        ok = False
    if not ok:
        raise ValueError(f"{name} must be a positive finite number")
    return value
def _int(name, value):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    try:
        ok = math.isfinite(value)
    except OverflowError:
        ok = False
    if not ok:
        raise ValueError(f"{name} must be a positive integer")
    return value
def query(f=0.039, k=0.0585, spf=190, nf=30):
    f, k, spf, nf = _num("f", f), _num("k", k), _int("spf", spf), _int("nf", nf)
    return f"f={f}&k={k}&spf={spf}&nf={nf}&seeds=" + json.dumps(SEEDS, separators=(',', ':'))
if __name__ == "__main__": print(query())
