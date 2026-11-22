"""Deterministic camera moves over a still: smoothstep zoom/pan compiled to an ffmpeg zoompan filter."""
def zoompan(move, n, w, h, fps):
    """move=(z0,z1,cx0,cy0,cx1,cy1): zoom and centre (fractions of the image); n frames -> ffmpeg -vf string."""
    z0, z1, x0, y0, x1, y1 = move
    u = f"(on/{n})"; ez = f"({u}*{u}*(3-2*{u}))"       # smoothstep
    z = f"{z0}+({z1}-{z0})*{ez}"
    cx = f"({x0}+({x1}-{x0})*{ez})"; cy = f"({y0}+({y1}-{y0})*{ez})"
    return (f"scale=3840:-2:flags=lanczos,zoompan=z='{z}':x='iw*{cx}-iw/zoom/2':y='ih*{cy}-ih/zoom/2'"
            f":d={n}:s={w}x{h}:fps={fps},format=yuv420p")

def parallax(depths=(1, 2, 4), speed=0.06):
    """Layer speeds for a 3-plane multiplane move (far:mid:near = 1:2:4); returns fractions of width per second."""
    return [d * speed / depths[0] for d in depths]
