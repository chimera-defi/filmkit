"""Review sampled float paths and particle bounds in frame coordinates."""
import argparse
import json
import math
import sys


def _finite(values, what):
    try:
        ok = isinstance(values, (list, tuple)) and all(
            isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in values)
    except OverflowError:
        ok = False
    if not ok:
        raise ValueError(f"{what}: expected finite numbers, got {values!r}")
    return values


def _bounds(sample):
    if not isinstance(sample, (list, tuple)) or len(sample) not in (2, 4):
        raise ValueError("expected [x, y] or [left, top, right, bottom] in canvas coordinates")
    if len(sample) == 2:
        x, y = _finite(sample, "point")
        return x, y, x, y
    left, top, right, bottom = _finite(sample, "band")
    if left > right or top > bottom:
        raise ValueError("expected [left, top, right, bottom] in canvas coordinates")
    return left, top, right, bottom


def _band(sample):
    if not isinstance(sample, (list, tuple)) or len(sample) != 4:
        raise ValueError("expected [left, top, right, bottom] in canvas coordinates")
    return _bounds(sample)


def _contains(band, bounds):
    left, top, right, bottom = band
    x0, y0, x1, y1 = bounds
    return left <= x0 and top <= y0 and x1 <= right and y1 <= bottom


def check_float_path(frames):
    """Report each frame whose contact point misses all its water rectangles."""
    flags = []
    for frame in frames:
        point = _bounds(frame["point"])
        if len(frame["point"]) != 2: raise ValueError("expected [x, y] in canvas coordinates")
        x, y = frame["point"]
        bands = [_band(band) for band in frame["water"]]
        if not any(_contains(band, point) for band in bands):
            flags.append(dict(frame=frame["frame"], point=[x, y]))
    return flags


def check_particle_clip(frames):
    """Report the zero-based index and geometry of each particle outside its band."""
    flags = []
    for frame in frames:
        surface = _band(frame["surface"])
        for index, particle in enumerate(frame["particles"]):
            if not _contains(surface, _bounds(particle)):
                flags.append(dict(frame=frame["frame"], index=index, particle=particle))
    return flags


def main(argv=None):
    checks = {"float-path": check_float_path, "particle-clip": check_particle_clip}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=checks)
    parser.add_argument("samples", help="JSON array of sampled frames")
    args = parser.parse_args(argv)
    try:
        with open(args.samples, encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, list): raise ValueError("samples must be a JSON array")
        flags = checks[args.check](data)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError) as e:
        print(f"surfaces: {e}", file=sys.stderr); return 2
    print(json.dumps(flags, indent=2))
    return int(bool(flags))


if __name__ == "__main__":
    raise SystemExit(main())
