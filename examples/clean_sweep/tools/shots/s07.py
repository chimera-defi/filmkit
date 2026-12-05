"""s07: low angle, the robot drops its broom and looks up (c07 frames 48-119: the broom falls at ~1.3 s, then it straightens and looks up), slow push."""
from _i_util import *
def frame(t, n):
    f = frames("art/c07.mp4")[min(n + 48, 120)]
    dx, dy = shake(t, 3, 7, 1)
    img = view(f, 0.5, 0.5, 1.0 + 0.06 * ease(t / 3.0), dx=dx, dy=dy)
    return finish(img, n)
if __name__ == "__main__": render("s07", frame)
