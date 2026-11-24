"""Blind gate for the cold-start film. python3 gate.py build NEW.mp4 FOX.mp4 C12.mp4 PACK KEY [seed]
python3 gate.py judge PACK            (runs opus, sonnet, haiku through claude -p, Read only; writes PACK/ans_<m>.txt)
python3 gate.py score PACK KEY        (rule fixed in PASS_RULE.md)
Pack per film letter: L_whole.jpg (2 fps), L_motion.jpg (2 s at 12 fps from the middle). ref.jpg = cut 12 at 1 fps."""
import json, pathlib, random, re, subprocess, sys

CRIT = ["depth", "motion", "continuity", "polish"]

def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def dur(v): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                   "-of", "csv=p=0", v]).decode())
def sheet(v, t0, t1, fps, cols, w, out):
    n = max(1, round((t1 - t0) * fps)); rows = -(-n // cols)
    ff("-ss", str(t0), "-t", str(t1 - t0), "-i", v, "-vf", f"fps={fps},scale={w}:-2,tile={cols}x{rows}",
       "-frames:v", "1", "-map_metadata", "-1", "-q:v", "3", out)

def build(new, fox, c12, pack, key, seed=7):
    pack, key = pathlib.Path(pack), pathlib.Path(key); pack.mkdir(parents=True, exist_ok=True)
    twin = key.parent / "fox_twin.mp4"   # re-encoded copy of the fox film: the control
    ff("-i", fox, "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-an", str(twin))
    films = {"new": new, "fox": fox, "fox_twin": str(twin)}; names = list(films); random.Random(seed).shuffle(names)
    L = dict(zip("ABC", names)); key.write_text(json.dumps({"seed": seed, "key": L}, indent=1))
    for x, n in L.items():
        v = films[n]; d = dur(v)
        sheet(v, 0, d, 2, 8, 240, str(pack / f"{x}_whole.jpg"))
        sheet(v, d / 2 - 1, d / 2 + 1, 12, 8, 240, str(pack / f"{x}_motion.jpg"))
    sheet(c12, 0, dur(c12), 1, 8, 240, str(pack / "ref.jpg"))
    imgs = "\n".join(str(pack / f"{x}_{k}.jpg") for x in "ABC" for k in ("whole", "motion"))
    (pack / "prompt.txt").write_text(f"""You are an independent film reviewer. Read-only: use only the Read tool on the image files listed below.
Three short hand-painted animated films (A, B, C) are compared. They tell different small stories; judge craft, not story.
For each there are two images: the whole film at 2 frames per second, and 2 seconds from the middle at 12 frames per second.
The yardstick is a Studio-Ghibli-quality painted look with natural, hand-made motion. A reference made by a skilled
team, a 44-second film, is in {pack / 'ref.jpg'} at 1 frame per second.

Read these 6 images, then the reference:
{imgs}

Score each film 1-10 on four criteria (use the full range; separate them if you can):
- depth: layered space, parallax, foreground/background separation, light and atmosphere.
- motion: readable, natural movement; no sliding, popping or frozen stretches.
- continuity: characters, scale, light and palette hold across cuts.
- polish: artifacts, keying halos, garbling, anything a first-time viewer would notice.
Then score each film 1-10 against the reference on the same four criteria (10 = as good as the reference).

Answer in at most 25 lines, plain text, exactly:
SCORES (criterion: A B C):
depth: n n n
motion: n n n
continuity: n n n
polish: n n n
VS_REF (criterion: A B C):
depth: n n n
motion: n n n
continuity: n n n
polish: n n n
REASONS: up to 6 short lines citing an image.
VERDICT: <letter of the best film>
""")
    print(L)

def judge(pack):
    pack = pathlib.Path(pack); p = (pack / "prompt.txt").read_text()
    for m in ("opus", "sonnet", "haiku"):
        r = subprocess.run(["claude", "-p", p, "--model", m, "--disable-slash-commands", "--allowedTools", "Read",
                            "--add-dir", str(pack)], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
        (pack / f"ans_{m}.txt").write_text(r.stdout); print(m, "done", r.returncode)

def parse(txt, head):
    sec = txt.split(head, 1)[1] if head in txt else ""
    return {c: [int(x) for x in re.search(rf"{c}:\s*(\d+)\s+(\d+)\s+(\d+)", sec).groups()] for c in CRIT}

def score(pack, key):
    L = json.loads(pathlib.Path(key).read_text())["key"]; ix = {n: "ABC".index(x) for x, n in L.items()}
    res, wins = {}, 0
    for f in sorted(pathlib.Path(pack).glob("ans_*.txt")):
        t = f.read_text()
        try: s = parse(t, "SCORES"); v = parse(t, "VS_REF")
        except AttributeError: res[f.stem[4:]] = dict(judge_pass=False, note="no score sheet (abstained)"); continue
        new = {c: s[c][ix["new"]] for c in CRIT}; fox = {c: max(s[c][ix["fox"]], s[c][ix["fox_twin"]]) for c in CRIT}
        above = sum(new[c] > fox[c] for c in CRIT); ctrl = max(abs(s[c][ix["fox"]] - s[c][ix["fox_twin"]]) for c in CRIT)
        ok = above >= 3 and ctrl <= 1; wins += ok
        res[f.stem[4:]] = dict(new=new, fox_best=fox, above=above, control_gap=ctrl, judge_pass=ok,
                               new_vs_ref={c: v[c][ix["new"]] for c in CRIT}, fox_vs_ref={c: v[c][ix["fox"]] for c in CRIT})
    res["GATE"] = "PASS" if wins >= 2 else "FAIL"; print(json.dumps(res, indent=1)); return res

if __name__ == "__main__":
    a = sys.argv[1:]
    {"build": lambda: build(*a[1:6], *(int(x) for x in a[6:7])), "judge": lambda: judge(a[1]),
     "score": lambda: score(a[1], a[2])}[a[0]]()
