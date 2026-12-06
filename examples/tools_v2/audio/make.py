#!/usr/bin/env python3
# /// script
# dependencies = ["numpy"]
# ///
"""Sound for the tools film. Usage: make.py schedule.json out.wav  (numpy + wave only, seeded)."""
import json, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(169)
sch = json.load(open(sys.argv[1]))
items, pull, end, dur = sch["items"], sch["pull"], sch["end"], sch["dur"]
N = int(dur * SR)
BEAT = 0.4
db = lambda x: 10 ** (x / 20)

def lp(x, fc):
    """one-pole low-pass; fc scalar or per-sample array"""
    a = 1 - np.exp(-2 * np.pi * np.broadcast_to(fc, x.shape) / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s += a[i] * (x[i] - s); y[i] = s
    return y

def hp(x, fc):
    return x - lp(x, fc)

def put(buf, t, s, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= len(buf): return   # a sticker already down at frame 0 makes no sound
    s = s[:len(buf) - i]
    buf[i:i + len(s)] += g * s

def tt(d): return np.arange(int(d * SR)) / SR

def env(d, tau): return np.exp(-tt(d) / tau)

def smack(f, scale=1.0):
    d = 0.04 * scale
    n = lp(rng.standard_normal(int(d * SR)), 3500) * np.exp(-tt(d) / (0.012 * scale)) * 1.6
    td = 0.12 * scale
    t = tt(td)
    th = np.sin(2 * np.pi * f * t) * np.exp(-t / (td / 3))
    click = hp(rng.standard_normal(int(0.008 * SR)), 4000) * np.hanning(int(0.008 * SR) * 2)[int(0.008 * SR):] * 0.5
    out = np.zeros(int(0.2 * SR)); out[:len(n)] += n * 0.7; out[:len(th)] += th * 1.1
    out[:len(click)] += click
    return out

def kick():
    t = tt(0.3)
    ph = 2 * np.pi * np.cumsum(55 + 70 * np.exp(-t / 0.03)) / SR
    return np.sin(ph) * np.exp(-t / 0.09)

def hat(d=0.04):
    return hp(rng.standard_normal(int(d * SR)), 7000) * np.exp(-tt(d) / (d / 4))

# stage spans (start of first item of each stage)
order = ["hook", "tools", "new", "skills", "looks", "finish"]
start = {s: min(i["t"] for i in items if i["stage"] == s) for s in order if any(i["stage"] == s for i in items)}
def stage_at(t):
    cur = "hook"
    for s in order:
        if s in start and t >= start[s] - 1e-6: cur = s
    return cur
lvl = {s: k for k, s in enumerate(order)}

# ---- bed
bed = np.zeros(N); hats = np.zeros(N); bass = np.zeros(N)
pent = [0, 3, 5, 7, 10]  # A minor pentatonic
pat = [0, None, 0, 3, None, 2, 0, None, 4, None, 3, 2, 0, None, 1, 2]  # 16 eighths = 2 bars of 4/4 at 0.2 s
nb = int((end + 2) / BEAT) + 1
for b in range(nb):
    t = b * BEAT
    st = "finish" if t >= pull else stage_at(t)
    fin_gap = st == "finish" and t < pull and t < start.get("finish", 1e9) + 2 * BEAT - 1e-6
    if not fin_gap: put(bed, t, kick(), 0.30)
    if lvl[st] >= 1: put(hats, t + 0.2, hat(), 0.12)
for e in range(int((end + 2) / 0.2)):
    t = e * 0.2
    st = "finish" if t >= pull else stage_at(t)
    if lvl[st] >= 2:
        k = pat[e % 16]
        if k is not None:
            f = 55 * 2 ** (pent[k] / 12) * (2 if t >= pull else 1)
            tn = tt(0.19)
            ph = 2 * np.pi * f * tn
            saw = 2 * ((f * tn) % 1) - 1
            put(bass, t, (0.6 * np.sin(ph) + 0.4 * saw) * np.minimum(1, tn * 200) * np.exp(-tn / 0.2), 0.2)
if "looks" in start:
    for t in np.arange(start["looks"], pull, 0.1):
        put(hats, t + 0.05, hat(0.025), 0.07)
bass = lp(bass, 400)
# rising filter on the hats+bass during looks, up to pull
mid = hats + bass
if "looks" in start:
    s0 = int(start["looks"] * SR); s1 = int(pull * SR)
    fc = np.full(N, 20000.0)
    fc[s0:s1] = np.geomspace(700, 12000, s1 - s0)
    fc[s0:] = np.maximum(fc[s0:], 1)
    seg = slice(s0, s1)
    mid[seg] = lp(mid[seg], fc[seg])
bedmix = bed + mid
# end decay
g = np.ones(N); i0 = int(end * SR); i1 = min(N, i0 + 2 * SR)
g[i0:i1] = np.linspace(1, 0, i1 - i0) ** 2; g[i1:] = 0
bedmix *= g

# ---- slaps + duck
slaps = np.zeros(N); duck = np.ones(N)
dl = np.exp(-tt(0.12) / 0.05) ; dcurve = 1 - (1 - db(-8)) * np.clip(dl / dl[0], 0, 1)
ts = sorted(i["t"] for i in items)
for it in items:
    t = it["t"]
    if t < 0: continue
    f = min(110, 60 * 2 ** ((it["idx"] // 2) / 12) * 1.15)
    close = any(abs(o - t) < 0.25 and o != t for o in ts) and it["stage"] == "looks"
    put(slaps, t, smack(f, 0.5 if close else 1.0), 1.0)
    i = int(t * SR); seg = duck[i:i + len(dcurve)]
    np.minimum(seg, dcurve[:len(seg)], out=seg)
bedmix *= duck
put(slaps, pull + 2.4, smack(50, 1.2), 1.0)  # FILMKIT re-slap

# ---- pull-back
fx = np.zeros(N)
rd = 2.4; r = rng.standard_normal(int(rd * SR))
fcr = np.geomspace(300, 9000, len(r))
ri = lp(r, fcr) * np.linspace(0.05, 1, len(r)) ** 2
put(fx, pull, ri, 0.5)
cr = hp(rng.standard_normal(int(1.8 * SR)), 3000) * env(1.8, 0.5)
put(fx, pull + rd, cr, 0.45)
# final hit
t = tt(2.0)
big = np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-t / 0.05)) / SR) * np.exp(-t / 0.5)
nz = lp(rng.standard_normal(len(t)), 5000) * np.exp(-t / 0.25) * 0.6
put(fx, end, (big + nz) * np.linspace(1, 0, len(t)) ** 1.5, 1.2)

# ---- pad
pad = np.zeros(N); a, bnd = int(end * SR), N
tp = tt(dur - end)[: bnd - a]
env_p = np.minimum(1, tp / 0.5) * np.clip((dur - end - tp) / (dur - end), 0, 1)
pad[a:bnd] = (np.sin(2 * np.pi * 220 * tp) + np.sin(2 * np.pi * 330 * tp)) * 0.5 * env_p * db(-30)

mix = slaps + bedmix + fx + pad
# stereo: slight width on hats/pad via short delay
L = mix.copy(); R = mix.copy()
d = int(0.0006 * SR); R[d:] = 0.85 * mix[d:] + 0.15 * (mid + pad)[:-d] if d else R
# normalise, soft limit, renormalise
pk = max(abs(L).max(), abs(R).max()); L, R = L / pk, R / pk
k = 0.7
sl = lambda x: np.where(abs(x) < k, x, np.sign(x) * (k + (1 - k) * np.tanh((abs(x) - k) / (1 - k))))
L, R = sl(L), sl(R)
tgt = db(-1.5); pk = max(abs(L).max(), abs(R).max()); L, R = L * tgt / pk, R * tgt / pk
pcm = (np.stack([L, R], 1) * 32767).astype("<i2")
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("wrote", sys.argv[2], len(pcm) / SR, "s")
