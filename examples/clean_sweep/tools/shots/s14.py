"""s14: the old gunbot fires into the crowd (c15 with muzzle light and recoil), then the reverse: the orange crowd takes the hits (k14, code sparks and tracers)."""
from _i_util import *
MUZ = (0.17, 0.42)
CUT = 2.3
K14 = None
RNG = np.random.default_rng(14)
HITS = [(CUT + RNG.uniform(0, 1.6), RNG.uniform(.2, .95), RNG.uniform(.35, .8)) for _ in range(40)]
def gun(t, n):
    f = frames("art/c15.mp4")[min(n, 140)]
    burst = (int(t * 12) % 2 == 0) and (t % 1.0 < 0.65)
    dx, dy = shake(t, 7 if burst else 2, 23, 6)
    img = view(f, 0.5, 0.5, 1.04 + 0.04 * ease(t / CUT), dx=dx, dy=dy)
    if burst:
        yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        r = np.sqrt(((xx / W - MUZ[0]) * 1.78) ** 2 + (yy / H - MUZ[1]) ** 2)
        g = np.repeat(np.repeat(np.exp(-(r / 0.22) ** 2) * 0.55, 4, 0), 4, 1)[:H, :W, None]
        img = img + g * np.array([1.0, 0.75, 0.35], np.float32) + 0.04
    return img
def crowd(t, n):
    global K14
    if K14 is None: K14 = np.asarray(Image.open(ROOT / "art/k14.png").convert("RGB"))
    u = t - CUT
    dx, dy = shake(t, 10, 21, 3)
    img = view(K14, 0.64, 0.62, 1.55 + 0.12 * ease(u / 1.7), dx=dx, dy=dy)
    pil = Image.fromarray(to_u8(img)); d = ImageDraw.Draw(pil, "RGBA")
    for t0, hx, hy in HITS:
        a = u + CUT - t0
        if -0.12 < a < 0:                                   # tracer comes in from the left, from the gun
            k = 1 + a / 0.12; x1, y1 = hx * W, hy * H
            d.line((x1 - 420 * (1 - k) - 200, y1 - 60 * (1 - k) - 20, x1 - 420 * (1 - k), y1 - 60 * (1 - k)), fill=(255, 230, 160, 240), width=7)
        if 0 <= a < 0.25:                                    # impact: flash and sparks
            x, y = hx * W, hy * H; s = 1 - a / 0.25
            d.ellipse((x - 70 * s, y - 70 * s, x + 70 * s, y + 70 * s), fill=(255, 200, 120, int(120 * s))); d.ellipse((x - 32 * s, y - 32 * s, x + 32 * s, y + 32 * s), fill=(255, 245, 220, int(250 * s)))
            for j in range(9):
                ang = j * 0.7 + t0 * 13; L = 60 + 240 * (a / 0.25)
                d.line((x, y, x + math.cos(ang) * L, y + math.sin(ang) * L + 60 * (a / .25) ** 2), fill=(255, 190, 80, int(255 * s)), width=5)
    img = np.asarray(pil).astype(np.float32) / 255
    if int(t * 12) % 2 == 0: img = img * 1.08 + np.array([0.06, 0.03, 0], np.float32)
    return img
def frame(t, n):
    img = gun(t, n) if t < CUT else crowd(t, n)
    return finish(img, n)
if __name__ == "__main__": render("s14", frame)
