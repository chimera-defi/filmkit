#!/usr/bin/env python3
# /// script
# dependencies = ["numpy"]
# ///
"""Procedural sound for Chapter A (Szpiro, numpy + wave only, seeded, 96 bpm)."""
import json, sys, wave
import numpy as np

SR = 48000
sch = json.load(open(sys.argv[1]))
rng = np.random.default_rng(20261209)
shots, DUR, END = sch['shots'], sch['dur'], sch['end']
N = int(round(DUR * SR))
BEAT = 60.0 / sch['bpm']
db = lambda x: 10 ** (x / 20.0)
tt = lambda d: np.arange(int(round(d * SR))) / SR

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
    if i < 0 or i >= len(buf):
        return
    s = s[:len(buf) - i]
    buf[i:i + len(s)] += g * s

def kick():
    t = tt(0.30)
    return np.sin(2 * np.pi * np.cumsum(52 + 70 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.09)

def hat(d=0.04):
    return hp(rng.standard_normal(int(d * SR)), 7200) * np.exp(-tt(d) / (d / 4.0))

def pop(f):
    t = tt(0.16)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.045)
            + lp(rng.standard_normal(len(t)), 2800) * np.exp(-t / 0.01) * 0.55)

def pluck(f, d=0.34):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.30 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t * 300) * np.exp(-t / 0.12)

def boom():
    t = tt(0.65)
    return (np.sin(2 * np.pi * np.cumsum(34 + 90 * np.exp(-t / 0.075)) / SR) * np.exp(-t / 0.20)
            + lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.028) * 0.65)

pent = [0, 3, 5, 7, 10, 12]
pat = [0, None, 2, 3, None, 4, 2, None, 3, None, 2, 0, None, 1, 2, None]

def level(t):
    if t < 0.06 * END:
        return 0
    if t < 0.18 * END:
        return 1
    if t < 0.92 * END:
        return 2
    return 1

bed = np.zeros(N)
bass = np.zeros(N)
lead = np.zeros(N)
hats = np.zeros(N)

for b in range(int(END / BEAT) + 1):
    t = b * BEAT
    if t < END - 0.15:
        put(bed, t, kick(), 0.28)
    if level(t) >= 1 and t < END - 0.15:
        put(hats, t + BEAT / 2.0, hat(), 0.11)

for e in range(int(END / (BEAT / 2.0)) + 1):
    t = e * BEAT / 2.0
    k = pat[e % 16]
    if k is None or t >= END - 0.25:
        continue
    f = 55.0 * (2.0 ** (pent[k] / 12.0))
    if level(t) >= 2:
        tn = tt(0.20)
        put(bass, t, (0.6 * np.sin(2 * np.pi * f * tn) + 0.4 * (2 * ((f * tn) % 1) - 1))
            * np.minimum(1, tn * 200) * np.exp(-tn / 0.20), 0.19)
    if level(t) >= 1:
        put(lead, t, pluck(f * 4.0), 0.10)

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
    's01': [(0.0, 1.35)],
    's02': [(1.4, 1.05)],
    's03': [(1.8, 1.20)],
    's04': [(2.0, 1.25)],
    's05': [(1.5, 1.45)],
    's06': [(0.8, 1.50)],
    's07': [(1.8, 1.35)],
    's08': [(2.1, 1.35)],
    's10': [(1.2, 1.15)],
}
for sh in shots:
    for off, gain in BOOMS.get(sh['id'], []):
        t = sh['s'] + off
        put(slaps, t, boom(), gain)
        i = int(t * SR)
        seg = duck[i:i + len(dc)]
        np.minimum(seg, dc[:len(seg)], out=seg)

mix = (bed + hats + bass + lead) * duck + slaps

pad = np.zeros(N)
if DUR > END + 0.05:
    g = np.ones(N)
    i0 = int((END - 0.4) * SR)
    i1 = min(N, i0 + 2 * SR)
    g[i0:i1] = np.linspace(1, 0, i1 - i0) ** 2
    g[i1:] = 0
    mix *= g
    tp = tt(DUR - END)
    a = int(END * SR)
    n_p = min(len(tp), N - a)
    tp = tp[:n_p]
    pad[a:a + n_p] = (
        (np.sin(2 * np.pi * 220 * tp) + np.sin(2 * np.pi * 330 * tp))
        * 0.5 * np.minimum(1, tp / 0.5) * np.clip((DUR - END - tp) / (DUR - END), 0, 1) * db(-28)
    )
    mix += pad
else:
    # Stitchable mode (--no-endcard): clean 80 ms tail ramp to prevent clicks
    fade_n = min(N, int(0.08 * SR))
    mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)

L = mix.copy()
R = mix.copy()
d = int(0.0006 * SR)
R[d:] = 0.85 * mix[d:] + 0.15 * (hats + pad)[:-d]
pk = max(abs(L).max(), abs(R).max(), 1e-9)
L, R = L / pk, R / pk
k = 0.7
sl = lambda x: np.where(abs(x) < k, x, np.sign(x) * (k + (1 - k) * np.tanh((abs(x) - k) / (1 - k))))
L, R = sl(L), sl(R)
tgt = db(-1.5)
pk = max(abs(L).max(), abs(R).max(), 1e-9)
L, R = L * tgt / pk, R * tgt / pk

with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    pcm = np.stack([L, R], axis=1)
    w.writeframes((np.clip(pcm, -1, 1) * 32767).astype('<i2').tobytes())
