"""s13: the burning warehouse and the robot army; slow push, embers drift."""
from _i_util import *
RNG = np.random.default_rng(13)
E = RNG.random((140, 4)).astype(np.float32)  # x, y, speed, size
def embers(img, t):
    pil = Image.fromarray(to_u8(img)); d = ImageDraw.Draw(pil, "RGBA")
    for x, y, s, z in E:
        px = (x * W + math.sin(t * (1 + s) + x * 9) * 30) % W
        py = (y * H - t * (60 + 160 * s)) % H
        r = 1.5 + z * 3
        d.ellipse((px - r, py - r, px + r, py + r), fill=(255, int(140 + 90 * z), 60, int(120 + 120 * s)))
    return np.asarray(pil).astype(np.float32) / 255.0
def frame(t, n):
    f = frames("art/c14.mp4")[min(n + 10, 140)]
    img = view(f, 0.5, 0.55, 1.0 + 0.1 * ease(t / 4.5))
    img = embers(img, t)
    return finish(img, n)
if __name__ == "__main__": render("s13", frame)
