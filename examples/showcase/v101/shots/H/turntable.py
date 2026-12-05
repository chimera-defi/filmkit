"""Route 1: model3d.turntable of the make_case.py lantern profile (Blender Workbench, cel flat). Run in .venv (py3.11)."""
import sys, math, pathlib
import numpy as np
sys.path.insert(0, "../../../film-kit-live")
from filmkit import model3d
import bpy
PROFILE = [(360, 200), (440, 205), (470, 230), (520, 300), (600, 365), (700, 410), (800, 430), (920, 432), (1000, 410),
           (1100, 340), (1150, 260), (1165, 245), (1300, 245), (1330, 235)]   # same as code/sculpt/make_case.py
S, NT, NR = 0.006, 96, 90
YM = 845.0
SRGB = {"paper": (255, 160, 45), "rib": (190, 70, 15), "cap": (110, 52, 22), "handle": (85, 40, 18)}   # target sRGB
MATS = {k: tuple((x / 255) ** 2.2 for x in v) for k, v in SRGB.items()}
def mat(n):
    m = bpy.data.materials.new(n); c = MATS[n]; m.diffuse_color = (*c, 1); return m
def build():
    bpy.context.scene.view_settings.view_transform = "Standard"
    ys, rs = np.array(PROFILE, float).T
    y = np.linspace(ys[0], ys[-1], NR); r = np.interp(y, ys, rs)
    th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    V = []; F = []; M = []
    for i in range(NR):
        for j in range(NT):
            V.append((r[i] * math.cos(th[j]) * S, r[i] * math.sin(th[j]) * S, -(y[i] - YM) * S))
    ring = lambda i, j: i * NT + j % NT
    for i in range(NR - 1):
        ym = (y[i] + y[i + 1]) / 2
        for j in range(NT):
            F.append((ring(i, j), ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j)))
            if ym < 445 or ym > 1150: k = 2
            elif any(abs(ym - h) < 7 for h in (560, 680, 800, 920, 1040)): k = 1      # horizontal hoops
            elif (j % 8) in (0,): k = 1                                               # 12 vertical ribs
            else: k = 0
            M.append(k)
    # top and bottom caps
    for z, i in ((0, 0), (1, NR - 1)):
        c = len(V); V.append((0, 0, -(y[i] - YM) * S))
        for j in range(NT): F.append((ring(i, j + 1), ring(i, j), c)); M.append(2)
    # handle: tube arc in the XZ plane above the top
    n, m, tube = 40, 8, 14 * S
    t = np.linspace(np.pi, 0, n)
    cx = [(190 * math.cos(a) * S, 0, (-(360 - YM) + 165 * math.sin(a)) * S) for a in t]
    base = len(V)
    for i in range(n):
        for q in range(m):
            a = 2 * math.pi * q / m
            V.append((cx[i][0] + tube * math.cos(a), tube * math.sin(a), cx[i][2] + tube * math.cos(a) * 0))
    for i in range(n - 1):
        for q in range(m):
            F.append((base + i * m + q, base + i * m + (q + 1) % m, base + (i + 1) * m + (q + 1) % m, base + (i + 1) * m + q)); M.append(3)
    me = bpy.data.meshes.new("lantern"); me.from_pydata(V, [], F)
    for n_ in ("paper", "rib", "cap", "handle"): me.materials.append(mat(n_))
    me.update()
    for p, k in zip(me.polygons, M): p.material_index = k
    ob = bpy.data.objects.new("lantern", me); bpy.context.scene.collection.objects.link(ob)
    return ob
if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    print(model3d.turntable(build, sys.argv[1], n=n, size=1024, elev=.18, dist=1.15))
