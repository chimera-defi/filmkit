"""s07: low angle, the robot drops its broom and looks up. c07s (seedance) from frame 6 at 1.25x: the broom lands at
clip frame ~46 (shot 1.3 s, on the 27.9 s clatter), the head rises by frame ~95; slow push."""
from _i_util import *
def frame(t, n):
    f = frames("art/c07s.mp4")[min(int(6 + n * 1.25), 120)]
    dx, dy = shake(t, 3, 7, 1)
    img = view(f, 0.5, 0.5, 1.0 + 0.06 * ease(t / 3.0), dx=dx, dy=dy)
    return finish(img, n)
if __name__ == "__main__": render("s07", frame)
