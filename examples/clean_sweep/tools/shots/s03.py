"""s03: the drone's eye. The street below as a bright ASCII raster that descends; the cells shrink until the photo shows through."""
import functools
from _a_util import *
photo = Image.open(ROOT / 'art/k04.png').convert('RGB')
RAMP = ' .,:;-=+*x#%@'
@functools.lru_cache(maxsize=8)
def atlas(cw, chh):
    f = font(FONT_MONO, int(chh * 0.95)); tiles = []
    for g in RAMP:
        im = Image.new('L', (cw, chh)); ImageDraw.Draw(im).text((cw / 2, chh / 2), g, font=f, fill=255, anchor='mm'); tiles.append(np.asarray(im))
    return np.asarray(tiles).astype(np.float32) / 255
def ascii_img(p, cw):
    chh = int(cw * 1.6); gw, gh = W // cw, H // chh + 1
    a = np.asarray(p.resize((gw, gh), Image.Resampling.BOX)).astype(np.float32) / 255
    lum = a @ np.array([.2126, .7152, .0722], np.float32)
    lo, hi = np.percentile(lum, 3), np.percentile(lum, 97); lum = np.clip((lum - lo) / (hi - lo + 1e-6), 0, 1) ** 1.5
    idx = np.minimum(len(RAMP) - 1, (lum * len(RAMP)).astype(int))
    mask = atlas(cw, chh)[idx].transpose(0, 2, 1, 3).reshape(gh * chh, gw * cw)[:H, :W]
    g = a.mean(axis=2, keepdims=True); col = np.clip(g + (a - g) * 1.8, 0, 1) * 0.9 + np.array([.1, .35, .33]) * 0.3
    col = np.repeat(np.repeat(col, chh, 0), cw, 1)[:H, :W]
    out = np.zeros((H, W, 3), np.float32); out[:mask.shape[0], :mask.shape[1]] = col[:mask.shape[0], :mask.shape[1]] * mask[..., None] * 1.25
    return out + np.array([.01, .03, .035], np.float32)
def hud(img, t):
    pil = Image.fromarray(to_u8(img)); d = ImageDraw.Draw(pil); c = (170, 245, 235)
    yy = int((t * 300) % H); d.rectangle((0, yy, W, yy + 4), fill=(60, 160, 160))
    d.rectangle((38, 34, 290, 122), fill=(4, 14, 16))
    d.text((48, 40), f'ALT {int(212 - 60 * ease(t / 3.4))} M', font=font(FONT_MONO, 30), fill=c)
    d.text((48, 80), 'SCAN MODE', font=font(FONT_MONO, 30), fill=c)
    for x, y, sx, sy in [(30, 30, 1, 1), (W - 30, 30, -1, 1), (30, H - 30, 1, -1), (W - 30, H - 30, -1, -1)]:
        d.line((x, y, x + sx * 60, y), fill=c, width=3); d.line((x, y, x, y + sy * 60), fill=c, width=3)
    return np.asarray(pil).astype(np.float32) / 255
def frame(t, n):
    p = crop(photo, .62 + .06 * ease(t / 3.5), .40, 1 + .3 * ease(t / 3.5), size=(W, H))
    ph = np.asarray(p).astype(np.float32) / 255
    res = ease((t - 1.5) / 1.6)                       # 0 = coarse ASCII, 1 = photo
    cw = int(round(lerp(20, 6, ease((t - 1.0) / 1.4))))
    img = ascii_img(p, cw)
    img = img * (1 - res) + ph * res
    img = hud(img, t) if res < 0.98 else img
    if t < .2: img = img * ease(t / .2) + np.array([.86, 1, 1], np.float32) * (1 - ease(t / .2))
    return grain(img, n, 0.02)
if __name__ == '__main__': render('s03', frame)
