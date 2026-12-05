"""s12: street chaos, people run at camera while robots walk into the smoke. c12 with handheld shake."""
from _i_util import *
def frame(t, n):
    f = frames("art/c12b.mp4")[min(n, 140)]
    dx, dy = shake(t, 9, 9, 2)
    img = view(f, 0.5, 0.5, 1.07 + 0.03 * ease(t / 4.5), rot=0.15 * math.sin(t * 3.1), dx=dx, dy=dy)
    return finish(img, n)
if __name__ == "__main__": render("s12", frame)
