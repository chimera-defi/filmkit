"""s14: the old gunbot fires into the crowd (c15 with muzzle light and recoil), then the reverse: the robot crowd takes the hits (k15r, code sparks and tracers)."""
from _i_util import *
from PIL import ImageFilter
MUZ = (0.17, 0.42)
CUT = 2.3
K14 = None
RNG = np.random.default_rng(14)
HITS = [(CUT + RNG.uniform(0, 1.6), RNG.uniform(.2, .95), RNG.uniform(.35, .8)) for _ in range(40)]
def gun(t, n):
    f = frames("art/c15.mp4")[min(n + 40, 120)]      # c15 fires from frame ~60: its own muzzle flashes
    burst = False; fire = t > 0.85
    dx, dy = shake(t, 6 if fire else 2, 23, 6)
    img = view(f, 0.5, 0.5, 1.04 + 0.04 * ease(t / CUT), dx=dx, dy=dy)
    if burst:
        yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        r = np.sqrt(((xx / W - MUZ[0]) * 1.78) ** 2 + (yy / H - MUZ[1]) ** 2)
        g = np.repeat(np.repeat(np.exp(-(r / 0.22) ** 2) * 0.55, 4, 0), 4, 1)[:H, :W, None]
        img = img + g * np.array([1.0, 0.75, 0.35], np.float32) + 0.04
    return img
def crowd(t, n):
    global K14
    if K14 is None: K14 = np.asarray(Image.open(ROOT / "art/k15r.png").convert("RGB"))
    u = t - CUT
    dx, dy = shake(t, 10, 21, 3)
    img = view(K14, 0.52, 0.58, 1.25 + 0.12 * ease(u / 1.7), dx=dx, dy=dy)
    lay = Image.new("RGB", (W, H)); d = ImageDraw.Draw(lay)          # additive light layer: tracers, hits, sparks
    for t0, hx, hy in HITS:
        a = u + CUT - t0
        if -0.06 < a < 0:                                   # tracer streaks in from behind camera-left
            k = 1 + a / 0.06; x1, y1 = hx * W, hy * H
            d.line((x1 - 300 * (1 - k) - 90, y1 + 120 * (1 - k) + 30, x1 - 300 * (1 - k), y1 + 120 * (1 - k)), fill=(255, 210, 150), width=3)
        if 0 <= a < 0.18:                                    # impact: a hot point and a few thin sparks falling
            x, y = hx * W, hy * H; s = 1 - a / 0.18
            d.ellipse((x - 9 * s, y - 9 * s, x + 9 * s, y + 9 * s), fill=(255, 240, 210))
            for j in range(6):
                ang = j * 1.9 + t0 * 13; L = 10 + 70 * (a / 0.18); g = 40 * (a / .18) ** 2
                x0, y0 = x + math.cos(ang) * L * .4, y + math.sin(ang) * L * .4 + g * .4
                d.line((x0, y0, x + math.cos(ang) * L, y + math.sin(ang) * L + g), fill=(int(255 * s), int(170 * s), int(70 * s)), width=2)
    glow = np.asarray(lay.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
    img = img + np.asarray(lay).astype(np.float32) / 255 * 0.9 + glow * 1.6
    pil = Image.fromarray(to_u8(img))
    img = np.asarray(pil).astype(np.float32) / 255
    if int(t * 12) % 2 == 0: img = img * 1.08 + np.array([0.06, 0.03, 0], np.float32)
    return img
def frame(t, n):
    img = gun(t, n) if t < CUT else crowd(t, n)
    return finish(img, n)
if __name__ == "__main__": render("s14", frame)
