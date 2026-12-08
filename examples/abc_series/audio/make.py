#!/usr/bin/env python3
# /// script
# dependencies = ["numpy"]
# ///
"""Sound for the abc series. Usage: make.py schedule.json out.wav (numpy + wave only, seeded). 120 bpm; a pop on every cut; a bed that builds."""
import json, sys, wave
import numpy as np
SR = 48000; rng = None
sch = json.load(open(sys.argv[1])); rng = np.random.default_rng(45 + 7 * sch.get('part', 1)); shots, DUR, END = sch['shots'], sch['dur'], sch['end']
N = int(DUR * SR); BEAT = 60 / sch['bpm']; db = lambda x: 10 ** (x / 20)
tt = lambda d: np.arange(int(d * SR)) / SR
def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
hp = lambda x, fc: x - lp(x, fc)
def put(buf, t, s, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= len(buf): return
    s = s[:len(buf) - i]; buf[i:i + len(s)] += g * s
def kick():
    t = tt(.3); return np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t / .03)) / SR) * np.exp(-t / .09)
def hat(d=.04): return hp(rng.standard_normal(int(d * SR)), 7000) * np.exp(-tt(d) / (d / 4))
def pop(f):  # a soft wooden pop for a cut
    t = tt(.16); return (np.sin(2 * np.pi * f * t) * np.exp(-t / .045) + lp(rng.standard_normal(len(t)), 3000) * np.exp(-t / .01) * .6)
def pluck(f, d=.34):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t * 300) * np.exp(-t / .11)
pent = [0, 3, 5, 7, 10, 12]; pat = [0, None, 2, None, 3, 2, None, 4, 3, None, 2, 0, None, 1, 2, None]
def level(t): return 0 if t < .06 * END else 1 if t < .2 * END else 2 if t < .88 * END else 1   # kick+hat; add bass+pluck; calm for the last cards
bed = np.zeros(N); bass = np.zeros(N); lead = np.zeros(N); hats = np.zeros(N)
for b in range(int(END / BEAT) + 1):
    t = b * BEAT
    if t < END - .2: put(bed, t, kick(), .30)
    if level(t) >= 1 and t < END - .2: put(hats, t + BEAT / 2, hat(), .12)
for e in range(int(END / (BEAT / 2)) + 1):
    t = e * BEAT / 2; k = pat[e % 16]
    if k is None or t >= END - .3: continue
    f = 55 * 2 ** (pent[k] / 12)
    if level(t) >= 2:
        tn = tt(.2); put(bass, t, (.6 * np.sin(2 * np.pi * f * tn) + .4 * (2 * ((f * tn) % 1) - 1)) * np.minimum(1, tn * 200) * np.exp(-tn / .2), .2)
    if level(t) >= 1: put(lead, t, pluck(f * 4), .10)
bass = lp(bass, 400)
duck = np.ones(N); dl = np.exp(-tt(.12) / .05); dc = 1 - (1 - db(-7)) * dl / dl[0]
slaps = np.zeros(N)
for k, sh in enumerate(shots):
    t = sh['s']; put(slaps, t, pop(180 + 14 * (k % 8)), .55)
    i = int(t * SR); seg = duck[i:i + len(dc)]; np.minimum(seg, dc[:len(seg)], out=seg)
def boom():  # impact: falling sine + noise burst
    t = tt(.7); return (np.sin(2 * np.pi * np.cumsum(32 + 90 * np.exp(-t / .08)) / SR) * np.exp(-t / .22) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t / .03) * .7)
BOOM = {'k01': .0, 'k03': .0, 'k05': .85}   # hook, the 234 pop, the winner bar landing (film 8 only)
for sh in shots:
    if sch.get('part') == 8 and sh['id'] in BOOM:
        t = sh['s'] + BOOM[sh['id']]; put(slaps, t, boom(), 1.6)
        i = int(t * SR); seg = duck[i:i + len(dc)]; np.minimum(seg, dc[:len(seg)], out=seg)
mix = (bed + hats + bass + lead) * duck + slaps
g = np.ones(N); i0 = int((END - .4) * SR); i1 = min(N, i0 + 2 * SR); g[i0:i1] = np.linspace(1, 0, i1 - i0) ** 2; g[i1:] = 0; mix *= g
tp = tt(DUR - END); pad = np.zeros(N); a = int(END * SR)
pad[a:a + len(tp)] = (np.sin(2 * np.pi * 220 * tp) + np.sin(2 * np.pi * 330 * tp)) * .5 * np.minimum(1, tp / .5) * np.clip((DUR - END - tp) / (DUR - END), 0, 1) * db(-28)
mix += pad; L = mix.copy(); R = mix.copy(); d = int(.0006 * SR); R[d:] = .85 * mix[d:] + .15 * (hats + pad)[:-d]
pk = max(abs(L).max(), abs(R).max()); L, R = L / pk, R / pk
k = .7; sl = lambda x: np.where(abs(x) < k, x, np.sign(x) * (k + (1 - k) * np.tanh((abs(x) - k) / (1 - k))))
L, R = sl(L), sl(R); tgt = db(-1.5); pk = max(abs(L).max(), abs(R).max()); L, R = L * tgt / pk, R * tgt / pk
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([L, R], 1) * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[2], DUR, 's')
