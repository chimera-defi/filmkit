# key every mug still off its magenta background -> premultiplied-safe RGBA 1280x720 (art/k/NN_slug.png)
import sys, os, glob, numpy as np
from PIL import Image
from scipy import ndimage as ndi
W, H = 1280, 720
os.makedirs("art/k", exist_ok=True)
def key(path, out):
    im = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    core = (R > 200) & (B > 200) & (G < 80)
    loose = (np.minimum(R, B) - G) > 70
    lab, n = ndi.label(loose)
    lc, nc = ndi.label(core)
    keep = np.zeros(n + 1, bool)
    sizes = ndi.sum(core, lc, range(1, nc + 1))
    for i, s in enumerate(sizes, 1):
        if s > 1500:
            keep[np.unique(lab[lc == i])] = True
    keep[0] = False
    bg = keep[lab]
    bg = ndi.binary_dilation(bg, iterations=1) & loose | bg
    al = 1 - ndi.gaussian_filter(bg.astype(np.float32), 0.9)
    al = np.clip((al - 0.1) / 0.8, 0, 1)
    # despill: clamp magenta cast on edge pixels
    edge = (al < 0.999)
    m = np.maximum(np.minimum(R, B) - G, 0)
    sp = np.where(edge, np.minimum(m, m) * 0.9, 0)
    a[..., 0] -= sp; a[..., 2] -= sp
    a = np.clip(a, 0, 255)
    rgba = np.dstack([a, al * 255]).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(out)
    return float(al.mean())
if __name__ == "__main__":
  for p in sorted(glob.glob("art/st_*.png")) + ["art/mug_1.png"]:
    out = "art/k/" + os.path.basename(p).replace("st_", "").replace("mug_1", "00_base")
    print(p, round(key(p, out), 3))
