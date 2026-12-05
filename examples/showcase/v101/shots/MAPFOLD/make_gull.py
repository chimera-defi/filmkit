# 4-frame paper gull flap sheet, derived in code from the paper-theatre gull() silhouette (arched-M wings, body wedge).
# usage: python3 make_gull.py OUTDIR   (no paid generation)
import sys, os
from PIL import Image, ImageDraw
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
SS, S, W, H, AX, AY = 3, 2.3, 420, 270, 210, 160
INK, BEAK = (29, 28, 32, 255), (237, 189, 46, 255)
def chaikin(p, n=3):
    for _ in range(n):
        o = [p[0]]
        for a, b in zip(p, p[1:] + [p[0]]):
            o += [(a[0]*.75+b[0]*.25, a[1]*.75+b[1]*.25), (a[0]*.25+b[0]*.75, a[1]*.25+b[1]*.75)]
        p = o[1:]
    return p
def sheet(d, pts, fill, w=3):
    p = chaikin([(AX*SS + x*S*SS, AY*SS + y*S*SS) for x, y in pts], 2)
    d.polygon(p, fill=fill); d.line(p + [p[0]], fill=INK, width=w*SS, joint="curve")
lerp = lambda a, b, t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
for i, flap in enumerate([-1.0, -0.15, 1.0, 0.15]):
    mid, tip = -20 + flap*9, -12 + flap*22
    im = Image.new("RGBA", (W*SS, H*SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))            # soft paper shadow under the cut
    rear = [(-4, 2), (-28, mid-4), (-70, tip+6), (-34, mid+9), (4, 7)]
    body = [(-22, 4), (-2, -3), (20, 0), (30, 5), (6, 10), (-16, 9)]
    near = [(-2, 3), (28, mid-6), (74, tip), (36, mid+10), (4, 8)]
    sheet(d, rear, (232, 222, 190, 255))
    sheet(d, body, (255, 253, 244, 255))
    d.polygon([(AX*SS + 20*S*SS, AY*SS + 3*S*SS), (AX*SS + 34*S*SS, AY*SS + 6*S*SS), (AX*SS + 20*S*SS, AY*SS + 8*S*SS)], fill=BEAK, outline=INK)
    sheet(d, near, (255, 255, 250, 255))
    a, t, b = (28, mid-6), (74, tip), (36, mid+10)          # ink wing tip
    tp = chaikin([(AX*SS + x*S*SS, AY*SS + y*S*SS) for x, y in [lerp(a, t, .6), t, lerp(b, t, .6)]], 1)
    d.polygon(tp, fill=INK)
    d.ellipse([AX*SS+15*S*SS, AY*SS-1*S*SS, AX*SS+18*S*SS, AY*SS+2*S*SS], fill=INK)  # eye
    im.resize((W, H), Image.LANCZOS).save(os.path.join(out, f"gull_{i}.png"))
