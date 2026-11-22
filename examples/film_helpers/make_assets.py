"""Procedural assets for the film_helpers example, written to ./assets (PIL only, seeded, nothing committed)."""
import math, random, pathlib
from PIL import Image, ImageDraw, ImageFilter

OUT = pathlib.Path(__file__).parent / "assets"
rng = random.Random(5)
lerp = lambda a, b, t: a + (b - a) * t

def ss(w, h, fn, k=3):
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), k)
    return im.resize((w, h), Image.LANCZOS)

def scene():
    """1600x900 plate: dusk sky, far hills, a rock face with a tunnel mouth on the right, a rail bed, grass."""
    w, h = 1600, 900; im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(round(lerp(a, b, min(1, t / .55))) for a, b in zip((96, 128, 190), (250, 214, 170))))
    for k, (col, base, amp) in enumerate([((150, 160, 200), 500, 50), ((104, 130, 140), 530, 40)]):
        pts = [(x, base + amp * math.sin(x / 190 + k * 2) + 18 * math.sin(x / 61 + k)) for x in range(0, w + 8, 8)]
        d.polygon(pts + [(w, h), (0, h)], fill=col)
    d.rectangle([0, 600, w, h], fill=(86, 128, 84))
    for _ in range(900):  # grass flecks
        x, y = rng.randrange(w), rng.randrange(600, h)
        d.line([(x, y), (x + rng.randrange(-3, 4), y - rng.randrange(6, 20))], fill=(rng.randrange(80, 150), rng.randrange(130, 190), 80), width=2)
    d.polygon([(1180, 700), (1180, 380), (1300, 300), (1600, 280), (1600, 700)], fill=(70, 66, 80))   # rock face
    for _ in range(60):
        x, y = rng.randrange(1190, 1600), rng.randrange(320, 700)
        d.line([(x, y), (x + rng.randrange(-20, 20), y + rng.randrange(10, 40))], fill=(58, 54, 68), width=3)
    d.rectangle([1180, 540, 1260, 706], fill=(10, 10, 16)); d.pieslice([1180, 480, 1340, 600], 180, 360, fill=(10, 10, 16))
    d.polygon([(1180, 540), (1180, 704), (1340, 704), (1340, 540), (1260, 480)], fill=(10, 10, 16))  # the mouth (arch)
    d.polygon([(-10, 706), (1600, 696), (1600, 740), (-10, 750)], fill=(112, 96, 88))               # ballast
    d.line([(-10, 716), (1600, 706)], fill=(60, 56, 60), width=5); d.line([(-10, 734), (1600, 726)], fill=(60, 56, 60), width=5)
    im.filter(ImageFilter.GaussianBlur(.7)).save(OUT / "scene.png")

def kid():
    def f(d, k):
        S = lambda *a: [v * k for v in a]
        d.polygon([(k * 52, k * 100), (k * 88, k * 100), (k * 112, k * 240), (k * 28, k * 240)], fill=(226, 110, 96, 255))
        d.rectangle(S(58, 236, 70, 296), fill=(238, 196, 160, 255)); d.rectangle(S(72, 236, 84, 296), fill=(238, 196, 160, 255))
        d.ellipse(S(44, 296, 70, 308), fill=(60, 44, 46, 255)); d.ellipse(S(70, 296, 96, 308), fill=(60, 44, 46, 255))
        d.rectangle(S(34, 108, 48, 190), fill=(238, 196, 160, 255)); d.rectangle(S(92, 108, 106, 190), fill=(238, 196, 160, 255))
        d.rectangle(S(64, 84, 76, 104), fill=(238, 196, 160, 255))
        d.ellipse(S(32, 6, 108, 96), fill=(44, 32, 40, 255)); d.ellipse(S(38, 22, 102, 96), fill=(242, 202, 168, 255))
        d.pieslice(S(32, 6, 108, 70), 180, 360, fill=(44, 32, 40, 255))
        for x in (56, 84): d.ellipse(S(x - 4, 52, x + 4, 62), fill=(40, 30, 38, 255))
        d.arc(S(58, 64, 82, 80), 20, 160, fill=(150, 70, 70, 255), width=k * 2)
    ss(140, 310, f).save(OUT / "kid.png")

def card():
    def f(d, k):
        d.rounded_rectangle([k * 4, k * 4, k * 196, k * 136], radius=k * 6, fill=(116, 164, 228, 255), outline=(68, 104, 159, 255), width=k * 3)
        d.line([(k * 100, k * 10), (k * 100, k * 130)], fill=(92, 134, 196, 255), width=k * 2)
        for y in (40, 70, 100): d.line([(k * 24, k * y), (k * 84, k * y)], fill=(210, 228, 250, 255), width=k * 3)
    ss(200, 140, f).save(OUT / "card.png")

def bird():
    for i, wy in enumerate((-46, 0, 40)):  # wing up, mid, down; faces right, feet bottom centre
        def f(d, k, wy=wy):
            S = lambda pts: [(k * x, k * y) for x, y in pts]
            d.polygon(S([(20, 60), (96, 42), (112, 50), (96, 62), (40, 74)]), fill=(240, 244, 252, 255), outline=(68, 104, 159, 255))
            d.polygon(S([(46, 58), (84, 52), (66, 52 + wy)]), fill=(116, 164, 228, 255), outline=(68, 104, 159, 255))
            d.polygon(S([(104, 46), (116, 50), (104, 54)]), fill=(240, 170, 80, 255))
            d.line(S([(60, 70), (60, 88)]), fill=(120, 90, 60, 255), width=k * 2)
        ss(120, 90, f).save(OUT / f"bird_{i}.png")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    scene(); kid(); card(); bird()
    print("assets ok")
