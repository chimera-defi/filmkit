# Real Deep Dream: GoogLeNet (torchvision weights), gradient ascent on an eye-heavy middle layer + 'red fox' logit (class 277).
# usage: dream.py IN.png OUTDIR [stills=5]   Feedback chain: each still = dream of previous still's 2x centre crop (endless zoom).
import sys, time, json, pathlib, os, numpy as np
try:
    from ..safeio import atomic_replace
except ImportError:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
    from filmkit.safeio import atomic_replace
from PIL import Image
SC = float(os.environ.get('SC', 1)); W, H, FOX = int(540 * SC), int(675 * SC), 277
LRM = float(os.environ.get('LRM', 1))
def check_out(out, create=True):
    p = pathlib.Path(out)
    for q in (p, *p.parents):
        if q.is_symlink():
            raise SystemExit(f'dream: refusing a symlinked output dir: {q}')
    if p.resolve() != pathlib.Path(os.path.normpath(os.path.abspath(p))):
        raise SystemExit(f'dream: refusing a symlinked output dir: {p}')
    if p.exists() and not p.is_dir():
        raise SystemExit(f'dream: output is not a directory: {p}')
    if create: p.mkdir(parents=True, exist_ok=True)
    return p
def setup():
    global torch, F, net, acts, MEAN, STD
    import torch, torch.nn.functional as F, torchvision
    torch.set_num_threads(12)
    net = torchvision.models.googlenet(weights='DEFAULT').eval()
    for p in net.parameters(): p.requires_grad_(False)
    acts = {}
    net.inception4c.register_forward_hook(lambda m, i, o: acts.__setitem__('mid', o))
    net.inception4d.register_forward_hook(lambda m, i, o: acts.__setitem__('mid2', o))
    MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1); STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
def blur(g, s):  # smooth gradient: kills the grain, keeps blob/eye-scale structure
    k = int(s * 3) * 2 + 1; ax = torch.arange(k) - k // 2; w = torch.exp(-ax.float() ** 2 / (2 * s * s)); w /= w.sum()
    g = F.conv2d(F.pad(g, (k // 2, k // 2, 0, 0), mode='reflect'), w.view(1, 1, 1, k).repeat(3, 1, 1, 1), groups=3)
    return F.conv2d(F.pad(g, (0, 0, k // 2, k // 2), mode='reflect'), w.view(1, 1, k, 1).repeat(3, 1, 1, 1), groups=3)
def loss_fn(x, fox_w):
    out = net((x - MEAN) / STD)   # forward pass fills acts; net.aux disabled in eval mode
    mid = acts['mid'].pow(2).mean() + acts['mid2'].pow(2).mean()
    return mid / (mid.detach() + 1e-8) + fox_w * out[0, FOX] / 10
def ascend(x, steps, lr, fox_w):
    x = x.clone().requires_grad_(True)
    for _ in range(steps):
        l = loss_fn(x, fox_w); g, = torch.autograd.grad(l, x)
        # jitter + normalised step (classic Deep Dream)
        sx, sy = np.random.randint(-8, 9, 2); g = blur(g, 1.5) + blur(g, 4.0); g = torch.roll(g, (int(sx), int(sy)), (2, 3))
        x = (x + lr * g / (g.abs().mean() + 1e-8) * 0.01 * LRM).clamp(0, 1).detach().requires_grad_(True)
    return x.detach()
def dream(img, strength):  # strength 1..5: more steps, more fox weight, more octaves of detail
    steps, fox_w, octs = 8 + 3 * strength, 0.4 * strength, 3
    base = img
    shapes = [(int(H / 1.4 ** i), int(W / 1.4 ** i)) for i in range(octs)][::-1]
    x = F.interpolate(base, size=shapes[0], mode='bilinear', align_corners=False)
    for i, s in enumerate(shapes):
        if i: x = F.interpolate(x, size=s, mode='bilinear', align_corners=False)
        orig = F.interpolate(base, size=s, mode='bilinear', align_corners=False)
        x = ascend(x, steps, 1.0 + 0.3 * strength, fox_w)
        # keep a trace of the source so the storm stays readable underneath
        x = (0.85 * x + 0.15 * orig).clamp(0, 1) if i < len(shapes) - 1 else x
    return x
def load(p): return torch.from_numpy(np.asarray(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS))).permute(2, 0, 1)[None].float() / 255
def save(x, p):
    with atomic_replace(p) as tmp: Image.fromarray((x[0].permute(1, 2, 0).numpy() * 255).astype(np.uint8)).save(tmp)
def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) < 2: raise SystemExit('usage: dream.py IN.png OUTDIR [stills=5]')
    src = a[0]
    if len(a) > 2:
        try:
            n = int(a[2])
        except ValueError:
            raise SystemExit(f'dream: stills must be a positive integer, got {a[2]!r}')
    else:
        n = 5
    if n < 1:
        raise SystemExit(f'dream: stills must be a positive integer, got {n}')
    out = check_out(a[1], create=False)
    if not pathlib.Path(src).is_file():
        raise SystemExit(f'dream: input image not found: {src}')
    out = check_out(a[1])
    setup()
    torch.manual_seed(1); np.random.seed(1)
    cur, log = load(src), []
    cur = (cur ** 2.4 * torch.tensor([0.7, 0.9, 1.3]).view(1, 3, 1, 1) * 1.1).clamp(0, 1)  # the stain: dark, blue storm (starts dark so the dream has room to glow)
    dark = cur.clone()
    for k in range(n):
        if k:  # endless zoom feedback: centre 2x crop of the previous dream, back up to full size
            cur = F.interpolate(cur[:, :, H // 4:3 * H // 4, W // 4:3 * W // 4], size=(H, W), mode='bicubic', align_corners=False).clamp(0, 1)
            cur = (0.3 * cur ** 1.3 + 0.7 * dark).clamp(0, 1)  # darken + re-seed from the storm so the zoom keeps structure
        t = time.time(); cur = dream(cur, k + 1); dt = time.time() - t
        save(cur, out / f'dream_{k}.png'); log.append({'still': k, 'strength': k + 1, 'seconds': round(dt, 1)}); print(log[-1], flush=True)
    with atomic_replace(out / 'times.json') as tmp: tmp.write_text(json.dumps(log))
if __name__ == '__main__':
    main()
