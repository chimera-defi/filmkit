"""s13: the burning warehouse and the robot army; slow push, embers drift."""
from _i_util import *
from PIL import ImageFilter
RNG = np.random.default_rng(13)
E = RNG.random((140, 4)).astype(np.float32)  # x, y, speed, size
def embers(img, t):
    """Additive ember layer: few, small, short upward streaks (motion blur), near ones bigger and softer."""
    lay = Image.new("RGB", (W // 2, H // 2)); d = ImageDraw.Draw(lay)
    for x, y, s, z in E[:60]:
        v = 30 + 80 * s; px = (x * W + math.sin(t * (1 + s) + x * 9) * 30) % W / 2; py = (y * H - t * v) % H / 2
        b = 0.35 + 0.65 * s; c = (int(255 * b), int((110 + 80 * z) * b), int(40 * b))
        d.line((px, py, px + math.sin(t + x) * 1.5, py + v / 24 / 2 * 1.6), fill=c, width=1 + int(z > .8))
    lay = lay.resize((W, H), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(1.6))
    return img + np.asarray(lay).astype(np.float32) / 255.0 * 0.9
def frame(t, n):
    f = frames("art/c14.mp4")[min(n + 10, 140)]
    img = view(f, 0.5, 0.55, 1.0 + 0.1 * ease(t / 4.5))
    img = embers(img, t)
    return finish(img, n)
if __name__ == "__main__": render("s13", frame)
