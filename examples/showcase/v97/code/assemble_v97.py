# v4 assembly. Run from the film folder: PYTHONPATH=<kit> python3 code/assemble_v4.py   (needs build/v4/*.mp4, audio/flow_score.m4a, art/r5*.mp4)
import json, os, pathlib, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SR = 1080, 1350, 24, 44100
V = pathlib.Path("build/v4"); B = pathlib.Path("build"); OUT = os.environ.get("OUT", "lantern_thief_v4.mp4")
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
run = lambda *c: subprocess.run(c, check=True)
def norm(src, ss, dur, out):
    run("ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", src, "-an", "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},setsar=1",
        "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", out)
if not (V / "J2.mp4").exists(): norm(str(V / "J.mp4"), 0, 2.0, str(V / "J2.mp4"))
for n, src, ss, d in [("L1", "art/r5a.mp4", 0, 4.0), ("L2", "art/r5b.mp4", 0, 2.5), ("L3", "art/r5d.mp4", 0.6, 3.5), ("L4", "art/r5c.mp4", 0, 3.0)]:
    if not (V / f"{n}.mp4").exists(): norm(src, ss, d, str(V / f"{n}.mp4"))
J_REAL = True
# (name, file, caption)   caption shows from its start for CAP s
SEG = [("A", "A_d", "One story. Many styles."), ("B", "B_x", ""), ("C", "C", ""), ("D", "D_au", ""), ("E", "E_w2", "Flat cartoon"), ("F", "F_c", "Painted anime"), ("MAP", "MAPFOLD", "The way to the lake"),
       ("G", "G_c", "Action anime"), ("H", "H_z", "3D, thrown in code"), ("I", "I_u", "ASCII dots, drawn in code"),
       ("J", os.environ.get("JFILE", "J4"), "Deep Dream look"), ("K", "K_r", "Shaders, drawn live"), ("L1", "L1_w", "Live action"), ("L3", "L3_z", ""), ("L2", "L2", ""), ("L4", "L4", ""), ("M0", "M0", ""), ("M", "M_c", "")]
starts, t = {}, 0.0; order = []
for n, f, c in SEG:
    p = V / f"{f}.mp4"
    if not p.exists(): print("missing", p); continue
    d = int(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(p)])) / FPS
    starts[n] = (t, d); order.append((n, f, c)); t += d
(B / "v4_list.txt").write_text("".join(f"file '../{V}/{f}.mp4'\n" for n, f, c in order))
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(B / "v4_list.txt"), "-c", "copy", str(B / "v4_body.mp4"))
def cap_png(txt, p, y=1105):
    f = ImageFont.truetype(FB, 54); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); w = d.textlength(txt, font=f)
    d.rounded_rectangle(((W - w) / 2 - 30, y - 45, (W + w) / 2 + 30, y + 45), 22, fill=(12, 10, 20, 225)); d.text((W / 2, y), txt, font=f, fill=(255, 248, 235), anchor="mm"); im.save(p)
caps = [(starts[n][0] + (0 if n == "A" else (1.0 if n == "K" else .15)), c, min(2.2, starts[n][1] - 0.25) if n != "A" else 2.8) for n, f, c in order if c]
caps.append((starts["L3"][0] + 1.0, "The fox kept it dry.", 1.3)) if "L3" in starts else None
inputs, filt, last_l = [], [], "0:v"
for i, (s, c, dur) in enumerate(caps):
    p = str(B / f"v4cap_{i}.png"); cap_png(c, p, 190 if c == "Flat cartoon" else (122 if c == "The fox kept it dry." else 1105)); inputs += ["-framerate", str(FPS), "-loop", "1", "-t", f"{t:.3f}", "-i", p]
    a = 0 if i == 0 else .2
    filt.append(f"[{i + 1}:v]format=rgba,{'' if i == 0 else f'fade=in:st={s:.3f}:d={a}:alpha=1,'}fade=out:st={s + dur:.3f}:d=0.3:alpha=1[c{i}]")
    filt.append(f"[{last_l}][c{i}]overlay=0:0:shortest=1[v{i}]"); last_l = f"v{i}"
run("ffmpeg", "-v", "error", "-y", "-i", str(B / "v4_body.mp4"), *inputs, "-filter_complex", ";".join(filt), "-map", f"[{last_l}]", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(B / "v4_cap.mp4"))
# ---- sound ----
def rd(p, **k):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]); return np.frombuffer(raw, np.float32).copy()
sc = rd("audio/flow_score.m4a"); sl = lambda a, b: sc[int(a * SR):int(b * SR)]
def xf(parts, fade=.15):
    out = parts[0]; n = int(fade * SR); ramp = np.linspace(0, 1, n)
    for p in parts[1:]: out = np.concatenate([out[:-n], out[-n:] * (1 - ramp) + p[:n] * ramp, p[n:]])
    return out
T0 = starts["H"][0]; T1 = T0 + starts["H"][1]; TK = starts["K"][0]
pre = xf([sl(0, 28.1), sl(18, 25.3), sl(28, 34.2)]); need = TK - len(pre) / SR + .15
music = xf([pre, sl(28, 28 + max(need, .3)), sl(34, 63.19)])   # quiet bar from 35.1, swell at the K start
# lengths: 28.1-.15+7.3-.15+6.2-.15+3.5-.15 = 44.3 -> swell at TK (44.3)
total = int(t * SR); music = music[:total] if len(music) >= total else np.pad(music, (0, total - len(music)))
g = np.ones(total); a, b = int(T0 * SR), int(T1 * SR); g[a:b] = .3; r = int(.25 * SR); g[a - r:a] = np.linspace(1, 0, r); g[b:b + r] = np.linspace(0, 1, r)
music *= g
fx = np.zeros(total); rng = np.random.default_rng(7)
def add(x, at, gain=1): i = int(at * SR); x = x[:total - i] if i + len(x) > total else x; fx[i:i + len(x)] += x * gain
def noise(d, f=60): n = rng.normal(0, 1, int(d * SR)); return np.convolve(n, np.ones(f) / f, "same")
def thunder(): L = 1.6; n = noise(L, 400) * np.exp(-np.arange(int(L * SR)) / SR * 2.2); return n * 2.0
def pop(): L = .25; tt = np.arange(int(L * SR)) / SR; return np.sin(2 * np.pi * 180 * tt * np.exp(-tt * 8)) * np.exp(-tt * 16) * 1.4
def hiss(): L = .5; e = np.sin(np.linspace(0, np.pi, int(L * SR))) ** 2; return noise(L, 6) * e * .5
def flare(): L = 1.6; tt = np.arange(int(L * SR)) / SR; return (noise(L, 120) * np.exp(-tt * 2.5) * 1.4 + .4 * np.sin(2 * np.pi * 660 * tt) * np.exp(-tt * 3))
def shake(): L = 1.6; e = np.abs(np.sin(np.arange(int(L * SR)) / SR * 2 * np.pi * 7)) * np.sin(np.linspace(0, np.pi, int(L * SR))); return noise(L, 25) * e * .6
# rain bed grows from F to G, thins through K
tF, tG, tK2 = starts["F"][0], starts["G"][0], starts["K"][0]
bed = noise(t - tF + .1, 8); env = np.interp(np.arange(len(bed)) / SR + tF, [tF, tG, tG + 6, tK2, tK2 + 3, tK2 + 5.5], [0, .08, .2, .2, .15, .02]); fx[int(tF * SR):int(tF * SR) + len(bed)] += (bed * env)[:total - int(tF * SR)]
TE = starts["E"][0]; DB = 59 / 24; add(hiss(), 12.15 - DB); add(pop(), 13.07 - DB); add(thunder(), 13.40 - DB + .25, .8)
Gs = starts["G"][0]
for ft in (0.775, 2.65, 3.9, 5.15, 5.775, 6.4, 7.025): add(thunder(), Gs + ft + .25, .8 if ft < 5 else 1)
add(flare(), TK, 1.5); add(shake(), starts["L3"][0] + .8) if "L3" in starts else None
mix = music * .85 + fx * .5
duck = np.ones(total)
for at in [13.07 - DB, TK] + [Gs + f for f in (0.775, 2.65, 3.9, 5.15, 7.65)]:
    i = int(at * SR); n = int(.5 * SR); duck[i:i + n] = np.minimum(duck[i:i + n], np.linspace(.35, 1, min(n, total - i)))
mix *= duck
import wave
def wv(path, x):
    with wave.open(str(path), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
wv(B / "v4_fx.wav", fx * .5)
cues = {"hiss": 12.48, "pop": 13.40, "flare": TK, **{f"thunder{i}": Gs + ft + .25 for i, ft in enumerate((0.775, 2.65, 3.9, 5.15, 5.775, 6.4, 7.025))}}
json.dump({"fps": FPS, "shots": [{"id": n, "start": round(s, 3), "dur": round(d, 3)} for n, (s, d) in starts.items()], "cues": cues}, open(B / "v4_timeline.json", "w"), indent=1)
mf = np.clip(mix, -1, 1)
with wave.open(str(B / "v4_mix.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mf * 32767).astype(np.int16).tobytes())
run("ffmpeg", "-v", "error", "-y", "-i", str(B / "v4_cap.mp4"), "-i", str(B / "v4_mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "160k", "-shortest", str(B / "v4_master.mp4"))
cuts = ",".join(f"{s:.3f}" for s, d in starts.values()); kb = int((13.0 * 8 * 1024) / t - 128)
for ps in (1, 2):
    run("ffmpeg", "-v", "error", "-y", "-i", str(B / "v4_master.mp4"), "-c:v", "libx264", "-preset", "veryslow", "-b:v", f"{kb}k", "-pass", str(ps), "-passlogfile", str(B / "x264v4"),
        "-force_key_frames", cuts, "-pix_fmt", "yuv420p", "-movflags", "+faststart", *(["-an", "-f", "mp4", "/dev/null"] if ps == 1 else ["-c:a", "aac", "-b:a", "128k", OUT]))
json.dump({n: [round(s, 3), round(d, 3)] for n, (s, d) in starts.items()}, open(B / "v4_cuts.json", "w"), indent=1)
print(f"{t:.2f}s {kb}kbps")
