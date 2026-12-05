# v5 assembly (59.6 s). Run from the film folder: PYTHONPATH=<kit> OUT=lantern_thief_v101.mp4 python3 code/assemble_v101.py
# Inputs: build/v4_body.mp4 (the uncaptioned v99 body, 1643 frames), lantern_thief_v97.mp4 (L1 frames 121-158 and the old poster),
#         build/v5/M_c.mp4 (new credits shot, `bash shots/Mc/build.sh`), audio/flow_score.m4a.
# Retimed by speeding holds and code shots (not A-E, H, I, K, L3); the music is cut to the new shot lengths, never stretched.
import json, os, pathlib, subprocess, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SR = 1080, 1350, 24, 44100
B = pathlib.Path("build/v5"); OUT = os.environ.get("OUT", "lantern_thief_v101.mp4")
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
run = lambda *c: subprocess.run(c, check=True)
# (name, input, first old frame, old frames, output frames, caption); input 0 = body, 1 = v97, 2 = new credits
SEG = [("A", 0, 0, 62, 62, "One story. Many styles."), ("B", 0, 62, 26, 26, ""), ("C", 0, 88, 88, 88, ""), ("D", 0, 176, 88, 88, ""),
       ("E", 0, 264, 67, 67, "Flat cartoon"), ("F", 0, 331, 168, 130, "Painted anime"), ("MAP", 0, 499, 84, 62, "The way to the lake"),
       ("G", 0, 583, 173, 130, "Action anime"), ("H", 0, 756, 32, 32, "3D, thrown in code"), ("I", 0, 788, 40, 40, "ASCII dots, drawn in code"),
       ("J", 0, 828, 96, 72, "Deep Dream look"), ("K", 0, 924, 84, 84, "Shaders, drawn live"), ("L1", 9, 1008, 159, 118, "Live action"),
       ("L3", 0, 1167, 68, 56, ""), ("L2", 0, 1235, 48, 36, ""), ("L4", 3, 0, 100, 100, ""), ("M", 2, 0, 192, 192, "")]
fl, lab, starts, t = [], [], {}, 0.0
for k, (n, inp, s, no, nn, c) in enumerate(SEG):
    sp = f"setpts=PTS*{nn}/{no},fps={FPS}" if nn != no else "setpts=PTS-STARTPTS"
    tail = f",trim=end_frame={nn}" if nn != no else ""
    if n == "L1":   # body frames up to the r5f insert, then v97's frames 121-158 (the v97 ending)
        fl.append(f"[0:v]trim=start_frame={s}:end_frame={s + 121},setpts=PTS-STARTPTS,setsar=1[l1a];"
                  f"[1:v]trim=start_frame={s + 121}:end_frame={s + no},setpts=PTS-STARTPTS,setsar=1[l1b];[l1a][l1b]concat=n=2:v=1:a=0,{sp}{tail},format=yuv420p[p{k}]")
    else:
        fl.append(f"[{inp}:v]trim=start_frame={s}:end_frame={s + no},setpts=PTS-STARTPTS,setsar=1,{sp}{tail},format=yuv420p[p{k}]")
    starts[n] = (t, nn / FPS); t += nn / FPS; lab.append(f"[p{k}]")
fl.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=0[v]")
SKIPV = os.environ.get("SKIPV")   # reuse build/v5/cap.mp4 when only the sound changed
if not SKIPV: run("ffmpeg", "-v", "error", "-y", "-i", "build/v4_body.mp4", "-i", "lantern_thief_v97.mp4", "-i", str(B / "M_c.mp4"), "-i", str(B / "L4w.mp4"), "-filter_complex", ";".join(fl),
    "-map", "[v]", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(B / "body.mp4"))
def cap_png(txt, p, y=1105):
    f = ImageFont.truetype(FB, 54); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); w = d.textlength(txt, font=f)
    d.rounded_rectangle(((W - w) / 2 - 30, y - 45, (W + w) / 2 + 30, y + 45), 22, fill=(12, 10, 20, 225)); d.text((W / 2, y), txt, font=f, fill=(255, 248, 235), anchor="mm"); im.save(p)
CAPFIX = "Dry lantern. Soaked fox."   # L3: the fox is soaked, the lantern is the thing that stayed dry
caps = [(starts[n][0] + (0 if n == "A" else (1.0 if n == "K" else .15)), c, min(2.2, starts[n][1] - 0.25) if n != "A" else 2.8) for n, *_r, c in SEG if c]
caps.append((starts["L3"][0] + 1.0, CAPFIX, 1.3))
inputs, filt, last_l = [], [], "0:v"
for i, (s, c, dur) in enumerate(caps):
    p = str(B / f"cap_{i}.png"); cap_png(c, p, 190 if c == "Flat cartoon" else (122 if c == CAPFIX else 1105)); inputs += ["-framerate", str(FPS), "-loop", "1", "-t", f"{t:.3f}", "-i", p]
    a = 0 if i == 0 else .2
    filt.append(f"[{i + 1}:v]format=rgba,{'' if i == 0 else f'fade=in:st={s:.3f}:d={a}:alpha=1,'}fade=out:st={s + dur:.3f}:d=0.3:alpha=1[c{i}]")
    filt.append(f"[{last_l}][c{i}]overlay=0:0:shortest=1[v{i}]"); last_l = f"v{i}"
if not SKIPV: run("ffmpeg", "-v", "error", "-y", "-i", str(B / "body.mp4"), *inputs, "-filter_complex", ";".join(filt), "-map", f"[{last_l}]", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(B / "cap.mp4"))
# ---- sound ----
def rd(p):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]); return np.frombuffer(raw, np.float32).copy()
sc = rd("audio/flow_score.m4a"); sl = lambda a, b: sc[int(a * SR):int(b * SR)]
total = int(round(t * SR)); T0 = starts["H"][0]; T1 = T0 + starts["H"][1]; TK = starts["K"][0]
# The score is quiet from 28.0 to 34.0 s and swells at 34.0 s. H+I+J last 6.0 s, so those land on the quiet bar and K on the swell:
# film time = score time + (T0 - 28.0) from H on. Before H: the score's own first 28 s, crossfaded in over 0.12 s.
assert abs((TK - T0) - 6.0) < 0.01, TK - T0
fade = .12; n = int(fade * SR); ramp = np.linspace(0, 1, n)
p1 = sl(0, T0); p2 = sl(28.0 - fade, 28.0 - fade + (t - T0 + fade) + 1.0)
music = np.zeros(total); music[:len(p1)] = p1; music[len(p1) - n:len(p1)] *= (1 - ramp)
a = int((T0 - fade) * SR); p2 = p2[:total - a].copy(); p2[:n] *= ramp; music[a:a + len(p2)] += p2
g = np.ones(total); a, b = int(T0 * SR), int(T1 * SR); g[a:b] = .3; r = int(.25 * SR); g[a - r:a] = np.linspace(1, .3, r); g[b:b + r] = np.linspace(.3, 1, r)
g[-int(1.6 * SR):] *= np.linspace(1, 0, int(1.6 * SR))   # end fade (the score was cut off at the end before)
music *= g
fx = np.zeros(total); rng = np.random.default_rng(7)
def add(x, at, gain=1): i = int(at * SR); x = x[:total - i] if i + len(x) > total else x; fx[i:i + len(x)] += x * gain
def noise(d, f=60): n_ = rng.normal(0, 1, int(d * SR)); return np.convolve(n_, np.ones(f) / f, "same")
def thunder(): L = 1.6; return noise(L, 400) * np.exp(-np.arange(int(L * SR)) / SR * 2.2) * 2.0
def pop(): L = .25; tt = np.arange(int(L * SR)) / SR; return np.sin(2 * np.pi * 180 * tt * np.exp(-tt * 8)) * np.exp(-tt * 16) * 1.4
def hiss(): L = .5; e = np.sin(np.linspace(0, np.pi, int(L * SR))) ** 2; return noise(L, 6) * e * .5
def flare(): L = 1.6; tt = np.arange(int(L * SR)) / SR; return noise(L, 120) * np.exp(-tt * 2.5) * 1.4 + .4 * np.sin(2 * np.pi * 660 * tt) * np.exp(-tt * 3)
def shake(): L = 1.6; e = np.abs(np.sin(np.arange(int(L * SR)) / SR * 2 * np.pi * 7)) * np.sin(np.linspace(0, np.pi, int(L * SR))); return noise(L, 25) * e * .6
tF, tG, tK2 = starts["F"][0], starts["G"][0], starts["K"][0]
# old length (68.458 - 13.792 + .1 s) keeps the random stream, so hiss and thunder match v97
bed = noise(68.458 - 13.792 + .1, 8)[:int((t - tF + .1) * SR)]; env = np.interp(np.arange(len(bed)) / SR + tF, [tF, tG, tG + 5, tK2, tK2 + 3, tK2 + 5.5], [0, .08, .2, .2, .15, .02])
fx[int(tF * SR):int(tF * SR) + len(bed)] += (bed * env)[:total - int(tF * SR)]
DB = 59 / 24; add(hiss(), 12.15 - DB - 0.06); add(pop(), 13.07 - DB); add(thunder(), 13.40 - DB + .25, .8)
GS = 173 / 130   # G was sped up by this factor; its thunder offsets scale with it
Gs = starts["G"][0]; gts = [ft / GS for ft in (0.775, 2.65, 3.9, 5.15, 5.775, 6.4, 7.025)]
for k_, ft in enumerate(gts): add(thunder(), Gs + ft + .25, .8 if ft < 5 / GS else (1.5 if k_ == 3 else 1))
add(flare(), TK, 1.5); add(shake(), starts["L3"][0] + .8)
mix = music * .85 + fx * .5
duck = np.ones(total)
for at in [13.07 - DB, TK] + [Gs + f for f in (gts[0], gts[1], gts[2], gts[3], 7.65 / GS)]:
    i = int(at * SR); n_ = int(.5 * SR); duck[i:i + n_] = np.minimum(duck[i:i + n_], np.linspace(.35, 1, min(n_, total - i)))
mix *= duck
def wv(path, x):
    with wave.open(str(path), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
wv(B / "mix.wav", mix)
cues = {"hiss": 10.0217, "pop": 10.9417, "flare": TK, **{f"thunder{i}": Gs + ft + .25 for i, ft in enumerate(gts)}}
json.dump({"fps": FPS, "shots": [{"id": k, "start": round(s, 3), "dur": round(d, 3)} for k, (s, d) in starts.items()], "cues": cues}, open(B / "timeline.json", "w"), indent=1)
run("ffmpeg", "-v", "error", "-y", "-i", str(B / "cap.mp4"), "-i", str(B / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "128k", str(B / "master.mp4"))
cuts = ",".join(f"{s:.3f}" for s, d in starts.values()); kb = int((13.0 * 8 * 1024) / t - 128)
for ps in (1, 2):
    run("ffmpeg", "-v", "error", "-y", "-i", str(B / "master.mp4"), "-c:v", "libx264", "-preset", "veryslow", "-b:v", f"{kb}k", "-pass", str(ps), "-passlogfile", str(B / "x264"),
        "-force_key_frames", cuts, "-pix_fmt", "yuv420p", "-movflags", "+faststart", *(["-an", "-f", "mp4", "/dev/null"] if ps == 1 else ["-c:a", "aac", "-b:a", "128k", OUT]))
print(f"{t:.2f}s {kb}kbps")
