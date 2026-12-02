"""The opening: a metronome of circle-locked match cuts, a missed beat (the empty ring), the film's lantern igniting in that
circle, then its light opening onto the cold open. Uses skills/match-cut/scripts/matchcut.py (detect, align). Imported by assemble.py."""
import json, math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
import filmkit
sys.path.insert(0, str(pathlib.Path(filmkit.__file__).resolve().parent.parent / "skills" / "match-cut" / "scripts"))
import matchcut as mc
W, H, FPS = 1080, 1350, 24
CX, CY, TR = W / 2, H / 2, 0.40 * W                       # the locked circle: centre and radius (px)
CUT, RING, LIT, BLOOM = 15, 20, 12, 26                     # frames: one cut = one beat (0.625 s at 96 bpm), empty ring, ignition + flicker, fan-out
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); DIST = np.hypot(xx - CX, yy - CY)
GOLD = np.array([255, 214, 140], np.float32); DARK = np.array([12, 11, 18], np.float32)
def smooth(a): return np.clip(a, 0, 1)[..., None]

def breathe(a, f):                                         # slight constant scale breathing about the locked centre
    k = 1 + .03 * math.sin(2 * math.pi * f / 30)
    return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).transform((W, H), Image.AFFINE, (1 / k, 0, CX - CX / k, 0, 1 / k, CY - CY / k), Image.BICUBIC), np.float32)

def cuts(manifest):                                        # ([aligned frames], lantern): every circle on (CX, CY, TR)
    out, lantern = [], None
    for it in json.load(open(manifest)):
        for s in it.get("steps", [None]):
            im = mc.load(it["file"].format(s) if s is not None else it["file"]); c = mc.circle_for(it, im)
            a = np.asarray(mc.align(im, c, (W, H), CX, CY, TR), np.float32)
            if it.get("hold"): lantern = a
            else: out += [a] * it["frames"]
    return out, lantern

def caption(a, txt, font, alpha=1.0):                      # the film's caption strip
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); w = d.textlength(txt, font=font); k = int(255 * alpha)
    d.rounded_rectangle(((W - w) / 2 - 30, 1080, (W + w) / 2 + 30, 1170), 22, fill=(12, 10, 20, int(170 * alpha)))
    d.text((W / 2, 1125), txt, font=font, fill=(255, 248, 235, k), anchor="mm"); return np.asarray(im, np.float32)

def montage(frames, font, txt="Follow the light"):        # the four cuts
    for f, a in enumerate(frames): yield caption(breathe(a, f), txt, font)

def ring(f0, font, txt="Follow the light"):                # the missed beat: the circle holds empty, a faint ring of light on dark
    for i in range(RING):
        k = 1 + .03 * math.sin(2 * math.pi * (f0 + i) / 30); r = TR * k; fade = 1 - .35 * i / RING
        line = np.clip(1 - np.abs(DIST - r) / 7, 0, 1) ** 1.5; halo = np.clip(1 - np.abs(DIST - r) / 60, 0, 1) ** 2 * .35
        fr = DARK + (np.array([205, 210, 228], np.float32) - DARK) * smooth((line * .55 + halo * .5) * fade)
        yield caption(fr, txt, font)

def lit_frame(L, f, glow):                                 # the lantern lit in the circle; the world around it stays dark
    b = breathe(L, f); inside = smooth((TR * 1.03 - DIST) / 16); halo = smooth(1 - DIST / (TR * 1.35)) ** 1.8
    fr = b * (.22 + .78 * inside) * (1 + .22 * glow * inside) + GOLD * halo * 120 * glow / 255 * 1.0
    return fr

def flick(i): return 1 + .12 * math.sin(i * 2.1) + .08 * math.sin(i * 5.3 + 1)

def ignite(L, f0, font, txt="Follow the light"):           # ring -> the lantern ignites (flash, settle), then a flicker hold
    for i in range(LIT):
        g = [0.0, 2.2, 1.6, 1.25][i] if i < 4 else flick(i)
        yield caption(lit_frame(L, f0 + i, g), txt, font, max(0, 1 - i / (LIT - 1)))

def dots(a, S=16):                                         # the picture as a lattice of colour dots, as (x, y, r, colour)
    sm = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W // S, H // S), Image.BOX), np.float32); out = []
    for j in range(sm.shape[0]):
        for i in range(sm.shape[1]):
            c = sm[j, i]; r = S * .62 * (.25 + .9 * ((.3 * c[0] + .59 * c[1] + .11 * c[2]) / 255) ** .8); out.append((i * S + S / 2 + (S / 2 if j % 2 else 0), j * S + S / 2, r, c * 1.1))
    return out

def bloom(L, open0, f0, mode="light"):                     # the lantern's light opens onto the cold open
    D = dots(lit_frame(L, f0, 1.0)) if mode == "dots" else None; hold = 5
    for i in range(BLOOM):
        f = f0 + i; base = lit_frame(L, f, flick(LIT + i))
        if i < hold:                                       # light: the flame swells in the circle; dots: it turns to a dot lattice
            u = (i + 1) / hold
            fr = lit_frame(L, f, flick(LIT + i) + .5 * u) if mode == "light" else base * (1 - u) + _draw(D, 0, DARK) * u
            yield fr; continue
        u = (i - hold + 1) / (BLOOM - hold); e = u * u * (3 - 2 * u) if mode == "dots" else u; R = TR + (1250 - TR) * e
        rev = smooth((R - DIST) / 350)
        if mode == "light":
            ring_ = smooth(1 - np.abs(DIST - R) / 90)
            fr = base * (DIST >= R)[..., None] * (1 - rev) + GOLD * (DIST < R)[..., None] * (1 - rev) + open0 * rev + ring_ * GOLD * .55 * (1 - u * .6)
        else:
            front = smooth((R - DIST) / 200); fr = DARK * (1 - front) + open0 * front; dl = _draw(D, R, None); al = dl[..., 3:] / 255
            fr = fr * (1 - al) + dl[..., :3] * al
        yield fr

def _draw(D, R, bg):                                       # dot layer: dots drift outward and fade as the front passes them
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, r, c in D:
        dx, dy = x - CX, y - CY; dist = math.hypot(dx, dy) + 1e-6; p = max(0, R - dist) if bg is None else 0
        al = 255 * max(0, 1 - p / 260); push = p * .55
        if al < 4: continue
        x2, y2 = x + dx / dist * push, y + dy / dist * push
        d.ellipse((x2 - r, y2 - r, x2 + r, y2 + r), fill=tuple(int(min(255, v)) for v in c) + (int(al),))
    arr = np.asarray(lay, np.float32)
    if bg is not None: al = arr[..., 3:] / 255; return np.broadcast_to(bg, (H, W, 3)) * (1 - al) + arr[..., :3] * al
    return arr
