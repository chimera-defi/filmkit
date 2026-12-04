import sys, os, glob, shutil
sys.path.insert(0, "tools"); from prep import key
os.makedirs("art/k2", exist_ok=True); shutil.copy("art/k/00_base.png", "art/k2/00_base.png")
for p in sorted(glob.glob("art/g_*.png")):
    o = "art/k2/" + os.path.basename(p)[2:]; print(o, round(key(p, o), 3))
for k in ("L1", "L2", "L3", "L4", "G1", "G2"):
    if os.path.exists(f"art/{k}.png"): print(k, round(key(f"art/{k}.png", f"art/k/{k}.png"), 3))
