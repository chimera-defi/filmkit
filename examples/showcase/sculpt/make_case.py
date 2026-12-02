"""Bake a clay paper-lantern case for `filmkit image sculpt-stills` (numpy only).
Usage: python3 make_case.py CASE_DIR
Mesh frame: camera at the origin looking along +Y, +Z up. The silhouette profile (height, half-width in pixels of the
film's 3b lantern frame, 1080x1350) was read off that frame; the axis is the lantern's centre line. 15 steps: the body
grows from the base up (0-9), vertical paper ribs rise (10-12), the handle is drawn (13-14)."""
import json, pathlib, sys
import numpy as np
PROFILE = [(360, 200), (440, 205), (470, 230), (520, 300), (600, 365), (700, 410), (800, 430), (920, 432), (1000, 410),
           (1100, 340), (1150, 260), (1165, 245), (1300, 245), (1330, 235)]      # (y px, half-width px)
S, D, NT, NR, TILT = 0.006, 7.0, 96, 48, np.radians(8)                      # world units per px, depth, ring points
YM = 845.0                                                                    # profile y that sits at the view centre

def rot(V):                                                                    # tilt about X so the base rim shows
    c, s = np.cos(TILT), np.sin(TILT); R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); return V @ R.T

def body(frac, rib):
    ys, rs = np.array(PROFILE, float).T
    y = np.linspace(ys[-1], ys[-1] - (ys[-1] - ys[0]) * frac, NR); r = np.interp(y, ys, rs)    # base up
    th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    g = np.maximum(0, np.cos(12 * th)) ** 8                                    # 12 vertical paper ribs
    R = r[:, None] * (1 + rib * 0.045 * g[None, :] * ((y > 400) & (y < 1160))[:, None])
    V = np.stack([R * np.cos(th), np.zeros_like(R) + 0, -(y[:, None] - YM) * np.ones(NT)], -1) * S
    V[..., 1] = R * np.sin(th) * S
    V = V[..., [0, 1, 2]]
    ring = lambda i, j: i * NT + j % NT
    F = [(ring(i, j), ring(i, j + 1), ring(i + 1, j)) for i in range(NR - 1) for j in range(NT)]
    F += [(ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j)) for i in range(NR - 1) for j in range(NT)]
    Vf = V.reshape(-1, 3); n0 = len(Vf)
    cb = np.array([[0, 0, V[0, 0, 2]], [0, 0, V[-1, 0, 2]]])                    # base and top centre points
    Vf = np.vstack([Vf, cb])
    F += [(ring(0, j + 1), ring(0, j), n0) for j in range(NT)] + [(ring(NR - 1, j), ring(NR - 1, j + 1), n0 + 1) for j in range(NT)]
    return Vf, np.array(F)

def handle(amt):
    n, m, tube = 40, 10, 14 * S                                                # arc samples, tube points, tube radius
    t = np.linspace(np.pi, np.pi - np.pi * amt, n) if amt < 1 else np.linspace(np.pi, 0, n)
    c = np.stack([190 * np.cos(t) * S, np.zeros(n), (-(360 - YM) + 165 * np.sin(t)) * S], -1)
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]            # tube cross-section is perpendicular to the path
    N = np.cross(T, [0, 1, 0]); Y = np.array([0, 1, 0])
    V = np.concatenate([c[i] + tube * (np.cos(a)[:, None] * N[i] + np.sin(a)[:, None] * Y) for i in range(n)])
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
    F += [(i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
    return V, np.array(F)

def main(case):
    case = pathlib.Path(case); steps = case / "build" / "steps"; steps.mkdir(parents=True, exist_ok=True)
    for k in range(15):
        V, F = body(min(1, (k + 1) / 10), max(0, min(1, (k - 9) / 3)))
        if k >= 13:
            Vh, Fh = handle(0.5 if k == 13 else 1.0); F = np.vstack([F, Fh[:, ::-1] + len(V)]); V = np.vstack([V, Vh])
        np.savez_compressed(steps / f"step_{k:04d}.npz", verts=rot(V) + [0, D, 0], faces=F.astype(np.int32))
    json.dump({"work": {"size": [1080, 1350]}, "front": {"K": [1000, 1000, 540, 675], "center": [0, D, 0]}}, open(case / "case.json", "w"))

if __name__ == "__main__": main(sys.argv[1])
