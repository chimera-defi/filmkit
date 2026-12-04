# Free stand-in for the sharp anime lantern: cuts the lantern out of art/k1a2.png onto a dusk gradient.
# Output art/lantern.png (1080x1350). A new close-up keyframe replaces it by overwriting that one file.
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', '..', 'art', 'k1a2.png')
W, H, X0, Y0, X1, Y1, K = 1080, 1350, 380, 500, 620, 830, 3
im = Image.open(SRC).convert('RGB').crop((X0, Y0, X1, Y1)); im = im.resize((im.width*K, im.height*K), Image.LANCZOS)
import numpy as np
a = np.asarray(im).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
keep = ((r > b + 12) | (a.max(-1) < 70)).astype(np.uint8) * 255      # orange, brown or black ink; not blue sky or trees
m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
d.ellipse((20, 366, 670, 912), fill=255); d.rounded_rectangle((180, 300, 490, 400), 10, fill=255)
d.rounded_rectangle((198, 850, 494, 946), 22, fill=255)
m = ImageChops.multiply(m, Image.fromarray(keep)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3))
m = m.filter(ImageFilter.GaussianBlur(1.2)); sh = 2.9 / K   # final scale: crop px -> frame px
im = im.filter(ImageFilter.UnsharpMask(2, 90, 2))
d = ImageDraw.Draw(im)       # new handle (the fingers hid the original's top)
for w, c in ((34, (40, 22, 14)), (20, (140, 82, 40))):
    d.arc((205 - w // 2 + 4, 110, 485 + w // 2 - 4, 520), 180, 360, fill=c, width=w)
hm = Image.new('L', im.size, 0); ImageDraw.Draw(hm).arc((198, 110, 492, 520), 180, 360, fill=255, width=32)
m = ImageChops.lighter(m, hm)
sw, sh2 = int(im.width * sh), int(im.height * sh)
im = im.resize((sw, sh2), Image.LANCZOS); m = m.resize((sw, sh2), Image.LANCZOS)
bg = Image.new('RGB', (W, H)); px = bg.load()
top, mid, bot = (112, 86, 214), (206, 96, 150), (255, 150, 84)
for y in range(H):
    t = y / H; a, b, u = (top, mid, t / .55) if t < .55 else (mid, bot, (t - .55) / .45)
    for x in range(W):
        px[x, y] = tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse((90, 220, 990, 1120), fill=120)
glow = glow.filter(ImageFilter.GaussianBlur(160)); bg = Image.composite(Image.new('RGB', (W, H), (255, 190, 110)), bg, glow)
ox, oy = (W - sw) // 2, (H - sh2) // 2 + 20
bg.paste(im, (ox, oy), m); bg.save(os.path.join(HERE, 'art', 'lantern.png')); print('lantern', sw, sh2, ox, oy)
