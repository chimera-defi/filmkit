"""Procedural assets for the port_helpers example, written to ./assets (PIL + ffmpeg, seeded, nothing committed)."""
import math, random, pathlib, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter

OUT = pathlib.Path(__file__).parent / "assets"
rng = random.Random(7)
VP = (900, 300)  # the track's vanishing point = the tunnel mouth, in the 1280x720 plate

def scene():
    im = Image.new("RGB", (1280, 720)); d = ImageDraw.Draw(im)
    for y in range(720):
        t = min(1, y / 300)
        d.line([(0, y), (1280, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((110, 150, 210), (250, 222, 180))))
    d.rectangle([0, 300, 1280, 720], fill=(92, 134, 90))
    d.polygon([(700, 340), (730, 200), (800, 170), (930, 170), (990, 210), (1010, 340)], fill=(72, 68, 84))   # rock face
    d.polygon([(820, 340), (820, 272), (834, 262), (862, 262), (876, 272), (876, 340)], fill=(8, 8, 14))     # tunnel mouth
    d.polygon([(740, 300), (1010, 300), (1280, 470), (1280, 720), (560, 720)], fill=(70, 120, 150))          # pond to the right
    d.polygon([(VP[0] - 30, 336), (VP[0] + 30, 336), (640, 720), (260, 720)], fill=(120, 104, 94))           # ballast to the vp
    for x0 in (351, 549):  # rails: through the vanishing point and (x0, 620)
        k = (720 - VP[1]) / (620 - VP[1]); d.line([(VP[0], VP[1]), (VP[0] + (x0 - VP[0]) * k, 720)], fill=(50, 46, 52), width=4)
    for _ in range(400):
        x, y = rng.randrange(1280), rng.randrange(360, 720)
        if im.getpixel((x, y))[1] > 120 and im.getpixel((x, y))[0] < 110:
            d.line([(x, y), (x + rng.randrange(-3, 4), y - rng.randrange(6, 16))], fill=(110, 170, 90), width=2)
    im.filter(ImageFilter.GaussianBlur(.6)).save(OUT / "scene.png")

def train():
    """640x300 3/4-front sprite: front face columns 20..140, car 1 140..460, middle segment 460..640; belt row 110, body bottom 210, rail 290."""
    im = Image.new("RGBA", (640, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([20, 40, 140, 210], fill=(214, 90, 74, 255)); d.rectangle([20, 100, 140, 120], fill=(250, 232, 190, 255))
    d.rectangle([40, 56, 120, 96], fill=(70, 100, 140, 255))
    for x in (46, 114): d.ellipse([x - 9, 150, x + 9, 168], fill=(255, 244, 190, 255))
    d.rectangle([140, 40, 640, 210], fill=(196, 74, 60, 255)); d.rectangle([140, 100, 640, 120], fill=(250, 232, 190, 255))
    for x in range(170, 640, 60): d.rectangle([x, 56, x + 36, 92], fill=(70, 100, 140, 255))
    for x in range(140, 640, 160): d.line([(x, 40), (x, 210)], fill=(120, 40, 36, 255), width=3)
    d.rectangle([20, 210, 640, 290], fill=(52, 48, 56, 255))
    for x in range(40, 640, 70): d.ellipse([x, 240, x + 40, 290], fill=(24, 22, 28, 255))
    im.save(OUT / "train.png")

def bike():
    for i in range(2):  # two frames: crank and rider pose differ
        im = Image.new("RGBA", (220, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for cx in (50, 170): d.ellipse([cx - 34, 86, cx + 34, 154], outline=(30, 30, 40, 255), width=5)
        d.line([(50, 120), (100, 120), (170, 120)], fill=(200, 60, 60, 255), width=6)
        d.line([(100, 120), (92, 60)], fill=(200, 60, 60, 255), width=6)
        d.ellipse([74, 8 + 5 * i, 112, 46 + 5 * i], fill=(240, 200, 160, 255)); d.rectangle([76, 46, 108, 100], fill=(70, 120, 200, 255))
        d.line([(100, 96), (112 + 10 * i, 128 - 8 * i)], fill=(60, 60, 90, 255), width=7)
        im.save(OUT / f"bike_{i}.png")

def bird():
    for i, wy in enumerate((-40, 0, 36)):
        im = Image.new("RGBA", (120, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(20, 60), (96, 42), (112, 50), (96, 62), (40, 74)], fill=(250, 250, 255, 255), outline=(60, 80, 120, 255))
        d.polygon([(46, 58), (84, 52), (66, 52 + wy)], fill=(120, 160, 230, 255), outline=(60, 80, 120, 255))
        d.polygon([(104, 46), (116, 50), (104, 54)], fill=(240, 170, 80, 255))
        im.save(OUT / f"bird_{i}.png")

def reed():
    im = Image.new("RGBA", (70, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x, h in ((20, 200), (36, 220), (52, 180)): d.line([(x, 220), (x + 3, 220 - h)], fill=(70, 130, 60, 255), width=5)
    d.ellipse([30, 0, 44, 30], fill=(150, 100, 60, 255)); im.save(OUT / "reed.png")

def take():
    """640x360 24 fps, 3 s: a sleeping animal (box 180,200,460,320) and a yellow ball rolling left to right along y = 120."""
    with tempfile.TemporaryDirectory() as tmp:
        for n in range(72):
            im = Image.new("RGB", (640, 360)); d = ImageDraw.Draw(im)
            for y in range(360): d.line([(0, y), (640, y)], fill=(round(120 + y / 4), round(150 + y / 5), 190 - y // 6))
            d.rectangle([0, 320, 640, 360], fill=(96, 120, 84))
            d.ellipse([180, 200, 460, 330], fill=(150, 112, 80)); d.ellipse([420, 214, 480, 270], fill=(168, 128, 92))
            d.polygon([(436, 218), (446, 190), (458, 218)], fill=(150, 112, 80)); d.ellipse([452, 236, 462, 244], fill=(30, 20, 20))
            bx = 40 + n * 8; d.ellipse([bx - 14, 106, bx + 14, 134], fill=(252, 220, 60))
            im.save(f"{tmp}/{n:03d}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", f"{tmp}/%03d.png", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "14", str(OUT / "take.mp4")], check=True)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    scene(); train(); bike(); bird(); reed(); take()
    print("assets ok")
