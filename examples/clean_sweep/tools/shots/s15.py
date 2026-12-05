"""s15: the old gunbot melts in the heat (c16, the later half where the armour sags), slow push, embers."""
from _i_util import *
from s13 import embers
OFF = 44                                    # c16 frames 44..115: the sag and collapse
def frame(t, n):
    f = frames("art/c16.mp4")[min(n + OFF, 120)]
    dx, dy = shake(t, 2, 6, 15)
    img = view(f, 0.5, 0.5, 1.02 + 0.08 * ease(t / 3.0), dx=dx, dy=dy)
    img = embers(img, t + 7)
    return finish(img, n)
if __name__ == "__main__": render("s15", frame)
