"""s11: the explosion. c11 first 3.5 s, white flash on the hit, decaying shake, slight push."""
from _i_util import *
def frame(t, n):
    f = frames("art/c11.mp4")[min(n, 140)]
    amp = 26 * math.exp(-t * 1.6) + 2
    dx, dy = shake(t, amp, 19, 4)
    img = view(f, 0.5, 0.5, 1.06 + 0.05 * ease(t / 3.5), rot=0.25 * dx / max(amp, 1), dx=dx, dy=dy)
    fl = max(0.0, 1 - t / 0.25) ** 2 * 0.85
    img = img * (1 - fl) + np.array([1, 0.93, 0.8], np.float32) * fl
    img = grade(img, lift=0.12 * math.exp(-t * 2.5))
    return finish(img, n)
if __name__ == "__main__": render("s11", frame)
