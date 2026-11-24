"""Blind gate v3: new film vs cut 12 vs a disguised cut 12 twin (control). Rule: docs/coldstart/PASS_RULE_v3.md.
python3 gate3.py build NEW.mp4 C12.mp4 PACK KEY [seed]
python3 gate3.py judge PACK [models, default opus,sonnet,haiku]   (claude -p, Read only; writes PACK/ans_<m>.txt)
python3 gate3.py score PACK KEY
Twin = cut 12 re-encoded, cropped 2.5 % per side and scaled back, a slight warm/saturation shift, and sampled 0.25 s later,
so its frames are not byte- or pixel-identical to cut 12's. Pack per film letter: L_whole.jpg (2 fps), L_motion.jpg
(2 s at 12 fps from the middle)."""
import json, pathlib, random, re, subprocess, sys

CRIT = ["depth", "motion", "continuity", "polish"]
TWIN_VF = "crop=iw*0.95:ih*0.95,scale=1920:1080:flags=lanczos,eq=saturation=1.05:gamma_r=1.02:gamma_b=0.98"

def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def dur(v): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                   "-of", "csv=p=0", v]).decode())
def sheet(v, t0, t1, fps, cols, w, out):
    n = max(1, round((t1 - t0) * fps)); rows = -(-n // cols)
    ff("-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", v, "-vf", f"fps={fps},scale={w}:-2,tile={cols}x{rows}",
       "-frames:v", "1", "-map_metadata", "-1", "-q:v", "3", out)

def build(new, c12, pack, key, seed=11):
    pack, key = pathlib.Path(pack), pathlib.Path(key); pack.mkdir(parents=True, exist_ok=True)
    twin = key.parent / "c12_twin.mp4"
    if not twin.exists():
        ff("-i", c12, "-vf", TWIN_VF, "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p", "-an", str(twin))
    films = {"new": (new, 0.0), "c12": (c12, 0.0), "c12_twin": (str(twin), 0.25)}
    names = list(films); random.Random(seed).shuffle(names); L = dict(zip("ABC", names))
    key.write_text(json.dumps({"seed": seed, "key": L}, indent=1))
    for x, n in L.items():
        v, off = films[n]; d = dur(v)
        sheet(v, off, d - 0.3, 2, 8, 240, str(pack / f"{x}_whole.jpg"))
        sheet(v, d / 2 - 1 + off, d / 2 + 1 + off, 12, 8, 240, str(pack / f"{x}_motion.jpg"))
    imgs = "\n".join(str(pack / f"{x}_{k}.jpg") for x in "ABC" for k in ("whole", "motion"))
    (pack / "prompt.txt").write_text(f"""You are an independent film reviewer. Read-only: use only the Read tool on the image files listed below.
Three short hand-painted animated films (A, B, C) are compared. They may tell different stories; judge craft, not story.
For each there are two images: the whole film at 2 frames per second, and 2 seconds from the middle at 12 frames per second.
The yardstick is a Studio-Ghibli-quality painted look with natural, hand-made motion.

Read these 6 images:
{imgs}

Score each film 1-10 on four criteria (use the full range; separate the films where you can, ties only when truly equal):
- depth: layered space, parallax, foreground/background separation, light and atmosphere.
- motion: readable, natural movement of characters and things; no sliding, popping or frozen stretches.
- continuity: characters, scale, light and palette hold across cuts.
- polish: artifacts, keying halos, garbling, anything a first-time viewer would notice.

Answer in at most 20 lines, plain text, exactly:
SCORES (criterion: A B C):
depth: n n n
motion: n n n
continuity: n n n
polish: n n n
REASONS: up to 6 short lines citing an image.
VERDICT: <letter of the best film>
""")
    print(L)

def judge(pack, models="opus,sonnet,haiku"):
    pack = pathlib.Path(pack); p = (pack / "prompt.txt").read_text()
    for m in models.split(","):
        r = subprocess.run(["claude", "-p", p, "--model", m, "--disable-slash-commands", "--allowedTools", "Read",
                            "--add-dir", str(pack)], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=1200)
        (pack / f"ans_{m}.txt").write_text(r.stdout); print(m, "done", r.returncode)

def parse(txt):
    sec = txt.split("SCORES", 1)[1] if "SCORES" in txt else ""
    return {c: [int(x) for x in re.search(rf"{c}:\s*(\d+)\s+(\d+)\s+(\d+)", sec).groups()] for c in CRIT}

def score(pack, key):
    L = json.loads(pathlib.Path(key).read_text())["key"]; ix = {n: "ABC".index(x) for x, n in L.items()}
    res, panel = {}, 0
    for f in sorted(pathlib.Path(pack).glob("ans_*.txt")):
        t, m = f.read_text(), f.stem[4:]
        try: s = parse(t)
        except AttributeError: res[m] = dict(judge_pass=False, note="no score sheet (abstained)"); continue
        g = lambda n: {c: s[c][ix[n]] for c in CRIT}
        new, c12, tw = g("new"), g("c12"), g("c12_twin")
        above = sum(new[c] > max(c12[c], tw[c]) for c in CRIT); ctrl = max(abs(c12[c] - tw[c]) for c in CRIT)
        ok = above >= 3 and ctrl <= 1
        spotted = bool(re.search(r"(?i)\b(same film|identical|duplicate|same footage|re-?encode|same as [ABC])\b", t))
        verdict = (re.search(r"VERDICT:\s*([ABC])", t) or [None, None])[1]
        res[m] = dict(new=new, c12=c12, twin=tw, above=above, control_gap=ctrl, judge_pass=ok, twin_spotted=spotted,
                      verdict=L.get(verdict, verdict))
        if m != "fable": panel += ok
    res["PANEL"] = "PASS" if panel >= 2 else "FAIL"
    if "fable" in res: res["FINAL"] = "PASS" if res["PANEL"] == "PASS" and res["fable"].get("judge_pass") else "FAIL"
    print(json.dumps(res, indent=1)); return res

if __name__ == "__main__":
    a = sys.argv[1:]
    {"build": lambda: build(*a[1:5], *(int(x) for x in a[5:6])), "judge": lambda: judge(*a[1:3]),
     "score": lambda: score(a[1], a[2])}[a[0]]()
