# Run from this folder after gen.py and the seg4 render (README). Assemble the showcase: normalise clips to 1080x1350@24, code seams, cold open, credits, captions, music, x-reach encode.
import json, os, subprocess, sys, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from filmkit.cut import music
import opening                                             # match-cut opening + fan-out (opening.py, opening.json)
W, H, FPS = 1080, 1350, 24   # Kling clips are 24 fps; 30 would duplicate every 4th frame on pans
B = pathlib.Path("build"); B.mkdir(exist_ok=True)
FB = os.environ.get("FONT_BOLD", "/usr/share/fonts/opentype/inter/Inter-Bold.otf")    # any bold and regular .ttf/.otf
FR = os.environ.get("FONT_REGULAR", "/usr/share/fonts/opentype/inter/Inter-Regular.otf")
OUT = os.environ.get("OUT", "lantern_thief_4x5.mp4"); MODE = os.environ.get("OPENING", "light")   # light | dots: how the lantern fans out
run = lambda *c: subprocess.run(c, check=True)

def norm(src, ss, dur, out):
    run("ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", src, "-an", "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},setsar=1",
        "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", out)

def last(src, png): run("ffmpeg", "-v", "error", "-y", "-sseof", "-0.05", "-i", src, "-frames:v", "1", "-update", "1", png)
def first(src, png): run("ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", "1", png)

def fit(p):
    im = Image.open(p).convert("RGB"); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2; return np.asarray(im.crop((l, t, l + W, t + H)), np.float32)

def frames_out(out, frames):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()

def zoom(a, k):                                            # slow push-in so a held seam frame still moves
    if k <= 1.0001: return a
    im = Image.fromarray(a.astype(np.uint8)); w, h = round(W / k), round(H / k); l, t = (W - w) // 2, (H - h) // 2
    return np.asarray(im.crop((l, t, l + w, t + h)).resize((W, H), Image.BICUBIC), np.float32)

def wipe(a, b, out, n=FPS, seed=3):                         # brush reveal A -> B, organic noise front sweeping left -> right
    A, Bm = fit(a), fit(b); rng = np.random.default_rng(seed)
    nz = Image.fromarray((rng.random((H // 24, W // 24)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
    nz = np.asarray(nz, np.float32) / 255; x = np.linspace(0, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]
    field = .65 * x + .15 * y + .35 * (nz - .5); lo, hi = field.min(), field.max()
    def gen():
        for i in range(n):
            t = i / (n - 1); t = t * t * (3 - 2 * t); m = np.clip((lo + (hi - lo + .1) * t - .05 - field) / .04, 0, 1)[..., None]
            yield zoom(A * (1 - m) + Bm * m, 1 + .02 * i / n)
    frames_out(out, gen())

def coldopen(looks, out, n):                               # the same story frame in several styles, as slices
    S = [fit(p) for p in looks]; k = len(S); sw = W // k
    f0 = ImageFont.truetype(FB, 64)
    def gen():
        for i in range(n):
            u = i / (n - 1); img = np.zeros((H, W, 3), np.float32)
            for j, s in enumerate(S):
                z = zoom(s, 1.04 - .04 * u)
                img[:, j * sw:(j + 1) * sw if j < k - 1 else W] = z[:, j * sw:(j + 1) * sw if j < k - 1 else W]
                if j: img[:, j * sw - 2:j * sw + 2] = 250
            im = Image.fromarray(img.astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
            txt = "One story. Many styles."; w = d.textlength(txt, font=f0)
            d.rounded_rectangle(((W - w) / 2 - 34, 1050, (W + w) / 2 + 34, 1150), 24, fill=(12, 10, 20, 200))
            d.text((W / 2, 1100), txt, font=f0, fill=(255, 248, 235), anchor="mm")
            yield np.asarray(im, np.float32)
    frames_out(out, gen())

def credits(out, n, lines):
    mk = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "art/endmark.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    def gen():
        for i in range(n):
            raw = mk.stdout.read(W * H * 3)                      # the dot-lattice lantern (endmark project), top of the card
            im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3)) if len(raw) == W * H * 3 else Image.new("RGB", (W, H), (14, 12, 20))
            d = ImageDraw.Draw(im); a = min(1, i / 12, (n - 1 - i) / 15)
            y = 430
            for txt, size, bold, col in lines:
                f = ImageFont.truetype(FB if bold else FR, size); c = tuple(int(14 + (v - 14) * a) for v in col)
                d.text((W / 2, y), txt, font=f, fill=c, anchor="mm"); y += size * 1.7
            yield np.asarray(im, np.float32)
    try: frames_out(out, gen())
    finally: mk.stdout.close(); mk.wait()

def caption_png(txt, p):
    f = ImageFont.truetype(FB, 54); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); w = d.textlength(txt, font=f)
    d.rounded_rectangle(((W - w) / 2 - 30, 1080, (W + w) / 2 + 30, 1170), 22, fill=(12, 10, 20, 170))
    d.text((W / 2, 1125), txt, font=f, fill=(255, 248, 235), anchor="mm"); im.save(p)

A = "art/"
def halftone(src, out, S=14):                              # the "drawn in code" slice: the flat key as colour dots
    im = Image.open(src).convert("RGB"); w, h = im.size; a = np.asarray(im.resize((w // S, h // S), Image.BOX), np.float32)
    o = Image.new("RGB", (w, h), (16, 14, 28)); d = ImageDraw.Draw(o)
    for j in range(a.shape[0]):
        for i in range(a.shape[1]):
            c = a[j, i]; r = S * .62 * (.25 + .9 * ((.3 * c[0] + .59 * c[1] + .11 * c[2]) / 255) ** .8)
            x, y = i * S + S / 2 + (S / 2 if j % 2 else 0), j * S + S / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(min(255, v * 1.15)) for v in c))
    o.save(out)
if not pathlib.Path(A + "open_code.png").exists(): halftone(A + "look_flat.png", A + "open_code.png")
last(A + "seg4.mp4", str(B / "seg4_last.png")); first(A + "r5a.mp4", str(B / "r5a_first.png"))
first(A + "seg4.mp4", str(B / "seg4_first.png"))
run("ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-i", A + "seg4.mp4", "-frames:v", "1", str(B / "marble.png"))
def need_open():                                           # the cold open's first frame is where the lantern's light lands
    if not (B / "open.mp4").exists(): [b(str(B / "open.mp4")) for n, b, *_ in SEG if n == "open"]
    first(str(B / "open.mp4"), str(B / "open0.png")); return fit(str(B / "open0.png"))
def opening_parts():
    fr, lantern = opening.cuts("opening.json"); return fr, lantern, ImageFont.truetype(FB, 54), len(fr)
def opening_mc(o): fr, L, f, n = opening_parts(); frames_out(o, opening.montage(fr, f))
def opening_ring(o): fr, L, f, n = opening_parts(); frames_out(o, opening.ring(n, f))
def opening_lit(o): fr, L, f, n = opening_parts(); frames_out(o, opening.ignite(L, n + opening.RING, f))
def opening_bloom(o): fr, L, f, n = opening_parts(); frames_out(o, opening.bloom(L, need_open(), n + opening.RING + opening.LIT, MODE))
# (name, builder, seconds, caption, music section)
SEG = [
 ("mc", opening_mc, "", "tune"),
 ("mring", opening_ring, "", "calm"),
 ("mlit", opening_lit, "", "calm"),
 ("sbloom", opening_bloom, "", "tune"),
 ("open", lambda o: coldopen([A + "open_real.png", A + "look_flat.png", A + "open_code.png", A + "open_cel.png", A + "open_paint.png"], o, round(1.4 * FPS)), "", "tune"),
 ("c1a", lambda o: norm(A + "c1a.mp4", 0.5, 4.54, o), "Flat cartoon", "tune"),
 ("c1b", lambda o: norm(A + "c1b.mp4", 0, 5.04, o), "", "tense"),
 ("s1", lambda o: wipe(A + "c1b_last.png", A + "seam_paint.png", o), "Painted anime", "calm"),
 ("c2a", lambda o: norm(A + "c2a.mp4", 0, 4.0, o), "", "calm"),
 ("c2b", lambda o: norm(A + "c2b.mp4", 0, 5.04, o), "", "calm"),
 ("s2", lambda o: wipe(A + "c2b_last.png", A + "seam_cel.png", o, seed=5), "Action anime", "tense"),
 ("c3a", lambda o: norm(A + "c3a.mp4", 1.0, 4.5, o), "", "tense"),
 ("c3b", lambda o: norm(A + "c3b.mp4", 1.6, 3.44, o), "", "tense"),
 ("seg4", lambda o: norm(A + "seg4.mp4", 0, 6.0, o), "Shaders, drawn live", "calm"),
 ("s4", lambda o: wipe(str(B / "seg4_last.png"), str(B / "r5a_first.png"), o, seed=9), "Live action", "tune"),
 ("r5a", lambda o: norm(A + "r5a.mp4", 0, 5.04, o), "", "tune"),
 ("r5b", lambda o: norm(A + "r5b.mp4", 0, 5.04, o), "", "tune"),
 ("r5c", lambda o: norm(A + "r5c.mp4", 0, 4.0, o), "", "calm"),
 ("end", lambda o: credits(o, round(3.5 * FPS), [("The Lantern Thief", 70, True, (255, 240, 215)), ("Made with FilmKit", 46, True, (255, 190, 110)),
      ("github.com/chimera-defi/filmkit", 34, False, (220, 215, 230)), ("", 20, False, (0, 0, 0)),
      ("Images: gpt-image-2   Video: Kling v3", 30, False, (190, 185, 200)), ("Shaders: shader-skills by gokayfem (MIT)", 28, False, (190, 185, 200)), ("Dot lattice: ascii-art by 0xSero (MIT)", 28, False, (190, 185, 200)),
      ("Clay lantern: image-to-sculpt by gokayfem (MIT)", 28, False, (190, 185, 200)), ("Match cut: match-cut skill", 28, False, (190, 185, 200)),
      ("Opening: NASA (Jupiter, Sun), 1830 silver qiran", 26, False, (170, 165, 182)), ("All public domain", 26, False, (170, 165, 182)), ("Music: code", 28, False, (190, 185, 200)),
      ("Original characters. Not affiliated with any studio or show.", 26, False, (150, 145, 160))]), "", "calm"),
]
only = set(sys.argv[1:])
starts, t = [], 0.0
for name, build, cap, sec in SEG:
    o = str(B / f"{name}.mp4")
    if name in only or "all" in only or not pathlib.Path(o).exists(): build(o)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", o])) / FPS
    starts.append((name, t, d, cap, sec)); t += d
(B / "list.txt").write_text("".join(f"file '{n}.mp4'\n" for n, *_ in SEG))
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(B / "list.txt"), "-c", "copy", str(B / "body.mp4"))
# captions: each style's name for 2.2 s from its first frame, faded
caps = [(n, s + (.45 if n.startswith("s") else 0), c) for n, s, d, c, _ in starts if c]   # seam captions wait for the new style
inputs, filt, last_lbl = [], [], "0:v"
for i, (n, s, c) in enumerate(caps):
    p = str(B / f"cap_{n}.png"); caption_png(c, p); inputs += ["-framerate", str(FPS), "-loop", "1", "-t", f"{t:.3f}", "-i", p]
    filt.append(f"[{i + 1}:v]format=rgba,fade=in:st={s + .15:.3f}:d=0.25:alpha=1,fade=out:st={s + 2.2:.3f}:d=0.35:alpha=1[c{i}]")
    filt.append(f"[{last_lbl}][c{i}]overlay=0:0:shortest=1[v{i}]"); last_lbl = f"v{i}"
run("ffmpeg", "-v", "error", "-y", "-i", str(B / "body.mp4"), *inputs, "-filter_complex", ";".join(filt), "-map", f"[{last_lbl}]",
    "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(B / "captioned.mp4"))
# music: one section per segment; a soft whoosh at each seam, lake water under the live-action end
frames = round(t * FPS)
beats = [round(s * FPS) for _, s, *_ in starts[:-1]] + [round(starts[-1][1] * FPS)]
y = music.compose({"fps": FPS, "frames": frames, "beats": beats}, {"bpm": 96, "sections": [[i, sec] for i, (*_, sec) in enumerate(starts)]})
SR = music.SR; fx = np.zeros(len(y)); rng = np.random.default_rng(11)
for n, s, d, *_ in starts:
    if n.startswith("s"):
        L = int(1.0 * SR); nz = rng.normal(0, 1, L); env = np.sin(np.linspace(0, np.pi, L)) ** 2
        b = np.convolve(nz, np.ones(40) / 40, "same") * env * .5; i = int(s * SR); fx[i:i + L] += b[:len(fx) - i]
lake = [x for x in starts if x[0] in ("r5a", "r5b", "r5c")]
if lake:
    i0, i1 = int(lake[0][1] * SR), int((lake[-1][1] + lake[-1][2]) * SR); L = i1 - i0
    w = np.convolve(rng.normal(0, 1, L), np.ones(300) / 300, "same") * (1 + .5 * np.sin(np.arange(L) / SR * 1.3)) * .3
    fx[i0:i1] += w * np.minimum(1, np.arange(L) / SR / .8) * np.minimum(1, (L - np.arange(L)) / SR / 2)
S = {n: (s, d) for n, s, d, *_ in starts}
if "mc" in S:                                              # a soft tick per cut; the pulse drops out for the missed beat; a chime when the lantern ignites
    for k in range(4):
        i = int((S["mc"][0] + k * opening.CUT / FPS) * SR); L = int(.05 * SR); tt = np.arange(L) / SR
        fx[i:i + L] += .35 * np.sin(2 * np.pi * (1500 if k < 3 else 1100) * tt) * np.exp(-tt * 70)
    i0, i1 = int(S["mring"][0] * SR), int((S["mring"][0] + S["mring"][1]) * SR); y[i0:i1] *= .12
    i = int(S["mlit"][0] * SR); L = int(.9 * SR); tt = np.arange(L) / SR; fx[i:i + L] += .3 * (np.sin(2 * np.pi * 523 * tt) + .5 * np.sin(2 * np.pi * 784 * tt)) * np.exp(-tt * 4)
music.write(B / "mix.wav", music.mix(y, fx))
run("ffmpeg", "-v", "error", "-y", "-i", str(B / "captioned.mp4"), "-i", str(B / "mix.wav"), "-map", "0:v", "-map", "1:a",
    "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "160k", "-shortest", str(B / "master_hq.mp4"))
# x-reach encode: two-pass x264 veryslow, keyframe at each cut, under 10 MB
cuts = ",".join(f"{s:.3f}" for _, s, *_ in starts)
kb = int((9.4 * 8 * 1024) / t - 128)
for ps in (1, 2):
    run("ffmpeg", "-v", "error", "-y", "-i", str(B / "master_hq.mp4"), "-c:v", "libx264", "-preset", "veryslow", "-b:v", f"{kb}k", "-pass", str(ps),
        "-passlogfile", str(B / "x264"), "-force_key_frames", cuts, "-x264-params", f"zones=0,{3 * FPS}:b=1.6", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        *(["-an", "-f", "mp4", "/dev/null"] if ps == 1 else ["-c:a", "aac", "-b:a", "128k", OUT]))
json.dump([{"seg": n, "start": round(s, 3), "dur": round(d, 3), "caption": c, "music": m} for n, s, d, c, m in starts], open(B / "cuts.json", "w"), indent=1)
print(f"{t:.2f}s", kb, "kbps")
