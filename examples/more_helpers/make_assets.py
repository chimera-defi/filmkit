"""Procedural assets for the more_helpers example, written to ./assets (PIL only)."""
import pathlib
from PIL import Image, ImageDraw

OUT = pathlib.Path(__file__).parent / "assets"

def scene():
    im = Image.new("RGB", (1280, 720)); d = ImageDraw.Draw(im)
    for y in range(720):
        d.line([(0, y), (1280, y)], fill=(120, 160, 210) if y < 360 else (60 + y // 12, 110 + y // 14, 150))
    for x in range(0, 1280, 40): d.line([(x, 360), (x + 20, 720)], fill=(150, 190, 220), width=3)  # water streaks
    im.save(OUT / "scene.png")

def reed():
    im = Image.new("RGBA", (60, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([26, 20, 34, 240], fill=(70, 120, 60, 255)); d.ellipse([18, 0, 42, 60], fill=(120, 80, 50, 255)); im.save(OUT / "reed.png")

def bird():
    for i, wy in enumerate((-46, 0, 40)):
        im = Image.new("RGBA", (120, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(20, 60), (96, 42), (112, 50), (96, 62), (40, 74)], fill=(240, 244, 252, 255), outline=(68, 104, 159, 255))
        d.polygon([(46, 58), (84, 52), (66, 52 + wy)], fill=(116, 164, 228, 255), outline=(68, 104, 159, 255))
        d.polygon([(104, 46), (116, 50), (104, 54)], fill=(240, 170, 80, 255)); im.save(OUT / f"bird_{i}.png")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); scene(); reed(); bird(); print("assets ok")
