"""Deterministic camera moves over a still: smoothstep zoom/pan compiled to an ffmpeg zoompan filter."""
import math

def _num(v, name):
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        raise ValueError(f"camera: {name} must be a finite number")
    try: ok = math.isfinite(v)
    except OverflowError: ok = False
    if not ok: raise ValueError(f"camera: {name} must be a finite number")
    return int(v) if isinstance(v, int) else float(v)

def zoompan(move, n, w, h, fps):
    """move=(z0,z1,cx0,cy0,cx1,cy1): zoom and centre (fractions of the image); n frames -> ffmpeg -vf string."""
    if not isinstance(move, (list, tuple)) or len(move) != 6:
        raise ValueError("camera: move needs 6 numbers")
    z0, z1, x0, y0, x1, y1 = (_num(v, "move") for v in move)
    if z0 <= 0 or z1 <= 0:
        raise ValueError("camera: zoom must be positive")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("camera: frame count must be a positive integer")
    n = int(n)
    for name, v in (("w", w), ("h", h)):
        if not isinstance(v, int) or isinstance(v, bool) or v < 1:
            raise ValueError(f"camera: {name} must be a positive integer")
    w, h = int(w), int(h)
    fps = _num(fps, "fps")
    if fps <= 0:
        raise ValueError("camera: fps must be positive")
    u = f"(on/{n})"; ez = f"({u}*{u}*(3-2*{u}))"       # smoothstep
    z = f"{z0}+({z1}-{z0})*{ez}"
    cx = f"({x0}+({x1}-{x0})*{ez})"; cy = f"({y0}+({y1}-{y0})*{ez})"
    if w >= h: sw, sh = 3840, max(2, round(3840 * h / w))
    else: sw, sh = max(2, round(3840 * w / h)), 3840
    sw += sw % 2; sh += sh % 2
    return (f"scale={sw}:{sh}:force_original_aspect_ratio=increase:flags=lanczos,crop={sw}:{sh},"
            f"zoompan=z='{z}':x='iw*{cx}-iw/zoom/2':y='ih*{cy}-ih/zoom/2'"
            f":d={n}:s={w}x{h}:fps={fps},format=yuv420p")

def parallax(depths=(1, 2, 4), speed=0.06):
    """Layer speeds for a 3-plane multiplane move (far:mid:near = 1:2:4); returns fractions of width per second."""
    if not isinstance(depths, (list, tuple)) or not depths:
        raise ValueError("camera: depths must be a non-empty sequence")
    depths = [_num(d, "depth") for d in depths]
    if any(d <= 0 for d in depths):
        raise ValueError("camera: depths must be positive")
    speed = _num(speed, "speed")
    return [d * speed / depths[0] for d in depths]
