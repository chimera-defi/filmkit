"""Generate every asset of the canvas demo into ./assets (PIL + ffmpeg lavfi, seeded, nothing committed)."""
import math, random, subprocess, pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = pathlib.Path(__file__).parent / "assets"
rng = random.Random(7)
lerp = lambda a, b, t: a + (b - a) * t
mixc = lambda c0, c1, t: tuple(round(lerp(a, b, t)) for a, b in zip(c0, c1))

def grain(w, h, blur=1.2, amp=0.10):
    """Soft seeded texture as an 'L' image centred on 128; amp = strength."""
    n = Image.frombytes("L", (w, h), rng.randbytes(w * h)).filter(ImageFilter.GaussianBlur(blur))
    return n.point(lambda v: 128 + (v - 128) * amp * 6)

def vgrad(w, h, stops):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / (h - 1); i = max(j for j, s in enumerate(stops[:-1]) if t >= s[0] or j == 0)
        (t0, c0), (t1, c1) = stops[i], stops[i + 1]
        d.line([(0, y), (w, y)], fill=mixc(c0, c1, min(1, max(0, (t - t0) / (t1 - t0)))))
    return im

def paint(im, amp=0.10, blur=1.2):
    """Multiply a brushy grain over an RGB image so it does not look flat vector."""
    g = grain(*im.size, blur, amp)
    return ImageChops.add(im, Image.merge("RGB", (g, g, g)), 1, -128)

def ss(w, h, fn, k=3):
    """Draw RGBA at k-times size with fn(draw, k) then downsample (soft, antialiased edges)."""
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), k)
    return im.resize((w, h), Image.LANCZOS)

def clouds(im, n, y0, y1, col, a):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y, w = rng.randrange(-100, im.width), rng.randrange(y0, y1), rng.randrange(180, 460)
        for _ in range(5):
            dx, dy = rng.randrange(0, w), rng.randrange(-20, 20)
            d.ellipse([x + dx - w // 3, y + dy - w // 8, x + dx + w // 3, y + dy + w // 8], fill=col + (a,))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(22)))

def sky(name="sky.png", top=(120, 160, 210), mid=(236, 214, 196), low=(250, 226, 190)):
    im = paint(vgrad(1600, 900, [(0, top), (.45, mid), (.62, low), (1, low)]), .05, 2).convert("RGBA")
    clouds(im, 7, 80, 360, (255, 250, 244), 120)
    im.save(OUT / name)

def hills(name, w, h, y0, amp, col, haze, seed):
    """Ridge silhouette filled with a colour that melts into haze towards the bottom (alpha fades out)."""
    r = random.Random(seed); ph = [r.random() * 6 for _ in range(3)]
    ridge = [y0 + amp * (.55 * math.sin(x / w * 5 + ph[0]) + .3 * math.sin(x / w * 13 + ph[1])
                         + .15 * math.sin(x / w * 29 + ph[2]))
             for x in range(w)]
    base = vgrad(w, h, [(0, col), (1, haze)]); base = paint(base, .06, 1.5)
    mask = Image.new("L", (w, h), 0); d = ImageDraw.Draw(mask)
    for x, y in enumerate(ridge): d.line([(x, y), (x, h)], fill=255)
    fade = Image.linear_gradient("L").resize((w, h)).point(lambda v: 255 - max(0, v - 90) * 255 // 165)
    a = ImageChops.multiply(mask.filter(ImageFilter.GaussianBlur(1.4)), fade)
    base = base.convert("RGBA"); base.putalpha(a); base.save(OUT / name)

def ground():
    w, h = 1600, 900; top = 500
    im = paint(vgrad(w, h, [(0, (150, 176, 110)), (.55, (96, 140, 92)), (1, (52, 96, 80))]), .08, 1.8)
    d = ImageDraw.Draw(im)
    for _ in range(700):  # grass strokes
        x, y = rng.randrange(w), rng.randrange(top, h)
        d.line([(x, y), (x + rng.randrange(-4, 5), y - rng.randrange(8, 26))],
               fill=mixc((70, 130, 80), (190, 210, 130), rng.random()), width=2)
    pond = Image.new("L", (w, h), 0); pd = ImageDraw.Draw(pond)
    pd.ellipse([320, 640, 1290, 880], fill=255)
    water = vgrad(w, h, [(0, (150, 190, 210)), (.72, (110, 160, 190)), (1, (70, 110, 150))])
    wd = ImageDraw.Draw(water)
    for _ in range(160):  # sky-reflection streaks
        x, y, l = rng.randrange(340, 1250), rng.randrange(655, 870), rng.randrange(30, 140)
        wd.line([(x, y), (x + l, y)], fill=mixc((200, 225, 235), (250, 235, 215), rng.random()),
                width=rng.choice((1, 2, 3)))
    water = paint(water.filter(ImageFilter.GaussianBlur(.8)), .07, 1)
    im.paste(water, (0, 0), pond.filter(ImageFilter.GaussianBlur(3)))
    im = im.convert("RGBA")
    edge = Image.new("L", (w, h), 255); ImageDraw.Draw(edge).rectangle([0, 0, w, top], fill=0)
    im.putalpha(edge.filter(ImageFilter.GaussianBlur(26)))
    im.save(OUT / "ground.png")

def reed():
    def f(d, k):
        for i, (x0, lean, hgt) in enumerate(((34, -14, 280), (40, 10, 250), (28, -30, 200), (46, 28, 215))):
            pts = [(k * (x0 + lean * (t / 20) ** 2), k * (296 - hgt * t / 20)) for t in range(21)]
            d.line(pts, fill=(78 + 20 * i, 120 + 10 * i, 70, 255), width=k * (4 if i < 2 else 3), joint="curve")
        d.ellipse([k * 36, k * 40, k * 46, k * 82], fill=(120, 78, 54, 255))
    ss(80, 300, f).save(OUT / "reed.png")

def character():
    def body(d, k):
        d.polygon([(k * 62, k * 56), (k * 118, k * 56), (k * 150, k * 270), (k * 30, k * 270)],
                  fill=(222, 108, 96, 255))
        d.polygon([(k * 62, k * 56), (k * 118, k * 56), (k * 126, k * 120), (k * 54, k * 120)],
                  fill=(236, 134, 112, 255))
        d.rectangle([k * 82, k * 30, k * 98, k * 62], fill=(238, 196, 160, 255))
        for x in (50, 130): d.ellipse([k * (x - 11), k * 108, k * (x + 11), k * 190], fill=(238, 196, 160, 255))
        for x in (66, 100): d.ellipse([k * x, k * 262, k * (x + 24), k * 290], fill=(70, 52, 54, 255))
    ss(180, 296, body).save(OUT / "body.png")
    def head(d, k):
        d.ellipse([k * 20, k * 14, k * 120, k * 140], fill=(40, 30, 38, 255))
        d.ellipse([k * 26, k * 34, k * 114, k * 138], fill=(242, 202, 168, 255))
        d.pieslice([k * 20, k * 14, k * 120, k * 110], 180, 360, fill=(40, 30, 38, 255))
        for x in (50, 90):
            d.ellipse([k * (x - 8), k * 78, k * (x + 8), k * 98], fill=(40, 30, 38, 255))
            d.ellipse([k * (x - 1), k * 80, k * (x + 5), k * 86], fill=(255, 255, 255, 255))
            d.ellipse([k * (x - 17), k * 98, k * (x - 3), k * 108], fill=(240, 150, 140, 120))
        d.arc([k * 60, k * 100, k * 80, k * 118], 20, 160, fill=(150, 70, 70, 255), width=k * 2)
    ss(140, 150, head).save(OUT / "head.png")

def plate_b():
    sky_stops = [(0, (70, 62, 120)), (.45, (226, 120, 110)), (.62, (252, 196, 130)), (1, (60, 70, 120))]
    im = paint(vgrad(1600, 900, sky_stops), .04, 2)
    im = im.convert("RGBA"); sun = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sun).ellipse([650, 330, 950, 630], fill=(255, 236, 190, 255))
    im.alpha_composite(sun.filter(ImageFilter.GaussianBlur(22)))
    clouds(im, 6, 120, 420, (255, 190, 170), 110)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rectangle([0, 620, 1600, 900], fill=255)
    water = paint(vgrad(1600, 900, [(0, (92, 82, 130)), (1, (40, 50, 100))]), .1, 1).convert("RGBA")
    ImageDraw.Draw(water).ellipse([680, 640, 920, 700], fill=(255, 214, 160, 160))
    im.paste(water, (0, 0), m.filter(ImageFilter.GaussianBlur(4)))
    im.save(OUT / "plate_b.png")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    sky(); ground(); reed(); character(); plate_b()
    hills("hills_far.png", 1900, 300, 70, 46, (150, 168, 200), (232, 214, 204), 1)
    hills("hills_mid.png", 1900, 300, 60, 56, (98, 138, 120), (200, 208, 170), 2)
    hills("hills_near.png", 1900, 300, 50, 40, (52, 92, 82), (96, 132, 100), 3)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    "gradients=s=1280x720:d=3:rate=30:speed=0.04:nb_colors=4:seed=3"
                    ":c0=0xcfe0f2:c1=0xfff0e0:c2=0xb8d0ea:c3=0xffffff,gblur=sigma=18",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", str(OUT / "clouds.mp4")], check=True)
    print("assets ok")
