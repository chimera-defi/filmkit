# v2 stills: (a) 29 format stills with an evolving grotesque tier, (b) intro look stills (art/L*, art/G*)
import sys, subprocess, concurrent.futures as cf, os
sys.path.insert(0, "tools"); from styles import S, BASE
env = dict(os.environ, PYTHONPATH=os.environ.get("KIT", "../.."))
T1 = " Also the mug is getting grotesque: warty skin, bloodshot veiny eyes, crooked sharp teeth, extra thick drool."
T2 = " Also the mug is far more grotesque: a third eye in the middle of the forehead, a long forked tongue lolling out, rotting patches, wet flesh sprouting through the glaze, the ears turned into gaping toothy mouths."
T3 = " Also the mug is utterly grotesque and mutated: five or more mismatched eyes at random places, the mouth stretched across the whole face with rows of teeth, fused flesh-and-ceramic tumours, veins everywhere, the handle muscular and veiny but in the same place."
def tier(n): return "" if n == 1 else T1 if n <= 9 else T2 if n <= 19 else T3
FRAME = "Re-render this exact green ogre-face ceramic mug, same composition, same position and size, whole mug visible on a wide 16:9 frame. Background must stay plain flat solid magenta #ff00ff with no scenery or shadows; only the mug is restyled. "
LOOKS = {
 "L1": "Hand-painted watercolour anime, soft light, pastel. The mug is adorable and kawaii: big sparkling anime eyes, a gentle smile, rosy cheeks, no scowl, no teeth, tiny sparkles.",
 "L2": "Layered cut-paper craft look: flat matte coloured paper pieces with scissor-cut edges and visible paper fibre, no outlines. The mug looks slightly annoyed, brows lowered.",
 "L3": "East Asian ink-wash painting look, black sumi ink in graded washes on warm rice paper with a green accent. The mug glares with a scowl and has a second, extra eye on its forehead.",
 "L4": "Mid-century picture-book gouache look: flat simple shapes, dry-brush texture, warm palette. The mug has fangs, drool, three bloodshot eyes and a crooked grin.",
 "G1": "Glossy photoreal ceramic. The mug is grotesque: four eyes, a forked tongue, veiny wet flesh through the glaze, rows of crooked teeth, slime dripping.",
 "G2": "Glossy photoreal ceramic. The mug is extremely grotesque and mutated: a dozen mismatched eyes everywhere, the mouth stretched across the whole face with rows of teeth, tumours, veins, tongues, slime pouring.",
}
jobs = []
for k, p in LOOKS.items(): jobs.append((f"art/{k}.png", FRAME + p))
for i, (slug, name, p) in enumerate(S, 1):
    if i == 1: continue
    jobs.append((f"art/g_{i:02d}_{slug}.png", BASE + p + tier(i)))
def run(j):
    out, p = j
    if os.path.exists(out): return out, 0, "skip"
    r = subprocess.run(["python3", "-m", "filmkit", "image", "edit", "art/mug_1.png", p, out], capture_output=True, text=True, env=env)
    return out, r.returncode, r.stderr[-120:]
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(run, jobs): print(r, flush=True)
print("ALLDONE")
