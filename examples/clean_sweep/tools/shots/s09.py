"""s09: wide, every orange robot stops and looks up; slow push; card at the end."""
from _i_util import *
def frame(t, n):
    f = frames("art/c09.mp4")[min(n + 6, 140)]
    img = view(f, 0.5, 0.48, 1.0 + 0.09 * ease(t / 4.5))
    img = finish(img, n)
    return caption(img, "THEY KEEP OUR CITY CLEAN.", t, 2.7, 4.5)
if __name__ == "__main__": render("s09", frame)
