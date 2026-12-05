"""s16: janitor robots walk into the fire with brooms; many fall. c17, slow push, embers."""
from _i_util import *
from s13 import embers
def frame(t, n):
    f = frames("art/c17.mp4")[min(n + 4, 140)]
    dx, dy = shake(t, 3, 5, 8)
    img = view(f, 0.5, 0.5, 1.0 + 0.08 * ease(t / 4.5), dx=dx, dy=dy)
    img = embers(img, t + 3)
    return finish(img, n)
if __name__ == "__main__": render("s16", frame)
