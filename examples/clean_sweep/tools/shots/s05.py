"""s05: crane from sky to street over the tall key k05, out-of-focus neon sign in the foreground for parallax."""
from _i_util import *
from PIL import ImageFilter
K = None
def key():
    global K
    if K is None: K = (np.asarray(Image.open(ROOT / "art/k05.png").convert("RGB").resize((1536, 2304), Image.LANCZOS)))
    return K

def fg_layer():
    """A tall soft neon sign (magenta frame, cyan bars), drawn once, blurred hard: reads as close and out of focus."""
    im = Image.new("RGBA", (520, 2600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 40, 460, 2560), 40, outline=(255, 40, 200, 255), width=34)
    for i in range(9):
        y = 200 + i * 270; d.rounded_rectangle((140, y, 380, y + 150), 24, fill=(40, 230, 255, 200))
    im = im.filter(ImageFilter.GaussianBlur(28))
    return np.asarray(im).astype(np.float32) / 255.0
FG = None

def frame(t, n):
    global FG
    if FG is None: FG = fg_layer()
    T = 4.5; u = ease(t / 3.4)                       # tilt finishes at 3.4 s, push carries on to the end
    cy = lerp(0.14, 0.57, u); cx = lerp(0.5, 0.43, u)
    zoom = lerp(1.0, 1.02, u) + 0.05 * ease((t - 3.0) / 1.5)
    # motion blur mid-tilt: average sub-samples along the move
    speed = abs(ease((t + 0.02) / 3.4) - ease((t - 0.02) / 3.4))
    k = 3 if speed > 0.01 else 1
    acc = 0
    for j in range(k):
        tt = t + (j - (k - 1) / 2) * 0.012; uu = ease(tt / 3.4)
        acc = acc + view(key(), lerp(0.5, 0.43, uu), lerp(0.14, 0.57, uu), lerp(1.0, 1.02, uu) + 0.05 * ease((tt - 3.0) / 1.5))
    img = acc / k
    # foreground sign rises faster than the background (parallax), passes the left edge
    fy = int(lerp(-200, -2900, ease(t / 3.6))) + H
    img = over(img, FG, -150, fy, 0.95)
    img = over(img, FG[:, ::-1], W - 330, int(lerp(500, -2500, ease(t / 4.2))) + H, 0.8)
    img = grade(img, warm=0.03)
    return finish(img, n)

if __name__ == "__main__": render("s05", frame)
