#!/usr/bin/env python3
# /// script
# dependencies = ["numpy"]
# ///
"""Procedural sound for Chapter C: Vojta & Bombieri-Lang (numpy + wave, seeded, 120 bpm)."""
import json, sys, wave
import numpy as np

SR = 48000
sch = json.load(open(sys.argv[1]))
rng = np.random.default_rng(2026120903)
shots, DUR, END = sch['shots'], sch['dur'], sch['end']
N = int(round(DUR * SR))
BEAT = 60.0 / sch['bpm']
db = lambda x: 10 ** (x / 20.0)
tt = lambda d: np.arange(max(0, int(round(d * SR)))) / SR

def lp(x, fc):
    a = 1.0 - np.exp(-2.0 * np.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s)
        y[i] = s
    return y

hp = lambda x, fc: x - lp(x, fc)

def put(buf, t, s, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= len(buf) or len(s) == 0:
        return
    s = s[:len(buf) - i]
    buf[i:i + len(s)] += g * s

def kick():
    t = tt(0.28)
    return np.sin(2 * np.pi * np.cumsum(52 + 78 * np.exp(-t / 0.028)) / SR) * np.exp(-t / 0.085)

def hat(d=0.038):
    t = tt(d)
    return hp(rng.standard_normal(len(t)), 7200) * np.exp(-t / (d / 4.2))

def pop(f):
    t = tt(0.15)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.042)
            + lp(rng.standard_normal(len(t)), 2800) * np.exp(-t / 0.01) * 0.55)

def pluck(f, d=0.30):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.32 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t * 280) * np.exp(-t / 0.11)

def boom():
    t = tt(0.62)
    return (np.sin(2 * np.pi * np.cumsum(33 + 90 * np.exp(-t / 0.07)) / SR) * np.exp(-t / 0.19)
            + lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.026) * 0.65)

# D-minor pentatonic pulse for architectural weight
pent = [0, 3, 5, 7, 10, 12]
pat = [0, None, 2, 0, 3, None, 4, 2, 0, None, 5, 4, 3, None, 2, 0]

def level(t):
    if t < 0.06 * END: return 0
    if t < 0.18 * END: return 1
    if t < 0.90 * END: return 2
    return 1

bed = np.zeros(N)
bass = np.zeros(N)
lead = np.zeros(N)
hats = np.zeros(N)

for b in range(int(END / BEAT) + 1):
    t = b * BEAT
    if t < END - 0.18:
        put(bed, t, kick(), 0.28)
    if level(t) >= 1 and t < END - 0.18:
        put(hats, t + BEAT / 2.0, hat(), 0.11)

for e in range(int(END / (BEAT / 2.0)) + 1):
    t = e * BEAT / 2.0
    k = pat[e % 16]
    if k is None or t >= END - 0.25:
        continue
    f = 73.42 * (2.0 ** (pent[k] / 12.0))  # D2
    if level(t) >= 2:
        tn = tt(0.19)
        put(bass, t, (0.65 * np.sin(2 * np.pi * f * tn) + 0.35 * (2 * ((f * tn) % 1) - 1))
            * np.minimum(1, tn * 200) * np.exp(-tn / 0.18), 0.19)
    if level(t) >= 1:
        put(lead, t, pluck(f * 4.0), 0.095)

bass = lp(bass, 380)

duck = np.ones(N)
dl = np.exp(-tt(0.12) / 0.05)
dc = 1.0 - (1.0 - db(-7)) * dl / dl[0]
slaps = np.zeros(N)

for k, sh in enumerate(shots):
    t = sh['s']
    put(slaps, t, pop(185 + 16 * (k % 6)), 0.52)
    i = int(t * SR)
    seg = duck[i:i + len(dc)]
    np.minimum(seg, dc[:len(seg)], out=seg)

BOOMS = {
    'v01': [(0.0, 1.35)],
    'v03': [(2.2, 1.15)],
    'v04': [(2.4, 1.25)],
    'v06': [(1.4, 1.40)],
    'v07': [(2.8, 1.30)],
    'v08': [(1.2, 1.20)],
    'v10': [(2.0, 1.45)],
    'v11': [(1.8, 1.35)],
}
for sh in shots:
    for off, gain in BOOMS.get(sh['id'], []):
        t = sh['s'] + off
        put(slaps, t, boom(), gain)
        i = int(t * SR)
        seg = duck[i:i + len(dc)]
        np.minimum(seg, dc[:len(seg)], out=seg)

mix = (bed + hats + bass + lead) * duck + slaps

if DUR > END + 0.05:
    g = np.ones(N)
    i0 = int((END - 0.35) * SR)
    i1 = min(N, i0 + int(1.6 * SR))
    g[i0:i1] = np.linspace(1, 0, i1 - i0) ** 2
    g[i1:] = 0
    mix *= g
    tp = tt(DUR - END)
    pad = np.zeros(N)
    a = int(END * SR)
    pad[a:a + len(tp)] = (
        (np.sin(2 * np.pi * 220 * tp) + np.sin(2 * np.pi * 293.66 * tp))
        * 0.5 * np.minimum(1, tp / 0.45) * np.clip((DUR - END - tp) / (DUR - END), 0, 1) * db(-27)
    )
    mix += pad
else:
    i0 = max(0, N - int(0.35 * SR))
    mix[i0:] *= np.linspace(1, 0, N - i0)

L = mix.copy()
R = mix.copy()
d = int(0.0006 * SR)
R[d:] = 0.85 * mix[d:] + 0.15 * hats[:-d]
pk = max(abs(L).max(), abs(R).max(), 1e-6)
L, R = L / pk, R / pk
k = 0.7
sl = lambda x: np.where(abs(x) < k, x, np.sign(x) * (k + (1 - k) * np.tanh((abs(x) - k) / (1 - k))))
L, R = sl(L), sl(R)
tgt = db(-1.5)
pk = max(abs(L).max(), abs(R).max(), 1e-6)
L, R = L * tgt / pk, R * tgt / pk

with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.stack([L, R], 1) * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[2], DUR, 's')
