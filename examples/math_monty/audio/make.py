#!/usr/bin/env python3
# /// script
# dependencies = ["numpy"]
# ///
"""Sound for Why switching doubles your odds (Monty Hall). Usage: make.py schedule.json out.wav (numpy + wave only, seeded). 120 bpm."""
import json, sys, wave
import numpy as np

SR = 48000
sch = json.load(open(sys.argv[1]))
rng = np.random.default_rng(202612)
shots, DUR, END = sch['shots'], sch['dur'], sch['end']
N = int(round(DUR * SR))
BEAT = 60.0 / sch['bpm']
db = lambda x: 10 ** (x / 20)
tt = lambda d: np.arange(int(round(d * SR))) / SR


def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR)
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
    t = tt(.3)
    return np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t / .03)) / SR) * np.exp(-t / .09)


def hat(d=.04):
    return hp(rng.standard_normal(int(d * SR)), 7000) * np.exp(-tt(d) / (d / 4))


def pop(f):
    t = tt(.16)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / .045)
            + lp(rng.standard_normal(len(t)), 3200) * np.exp(-t / .01) * .6)


def snap_hit(f=520):
    t = tt(.12)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / .03)
            + hp(rng.standard_normal(len(t)), 2400) * np.exp(-t / .012) * .55)


def pluck(f, d=.32):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t * 300) * np.exp(-t / .11)


def boom():
    t = tt(.75)
    return (np.sin(2 * np.pi * np.cumsum(30 + 95 * np.exp(-t / .08)) / SR) * np.exp(-t / .24)
            + lp(rng.standard_normal(len(t)), 900) * np.exp(-t / .03) * .75)


pent = [0, 3, 5, 7, 10, 12]
pat = [0, None, 2, None, 3, 2, None, 4, 3, None, 2, 0, None, 1, 2, None]


def level(t):
    return 0 if t < 2.0 else 1 if t < 10.5 else 2 if t < END - 2.0 else 1


bed = np.zeros(N)
bass = np.zeros(N)
lead = np.zeros(N)
hats = np.zeros(N)

for b in range(int(END / BEAT) + 1):
    t = b * BEAT
    if t < END - .2:
        put(bed, t, kick(), .28)
    if level(t) >= 1 and t < END - .2:
        put(hats, t + BEAT / 2, hat(), .11)

for e in range(int(END / (BEAT / 2)) + 1):
    t = e * BEAT / 2
    k = pat[e % 16]
    if k is None or t >= END - .3:
        continue
    f = 55 * 2 ** (pent[k] / 12)
    if level(t) >= 2:
        tn = tt(.2)
        wave_b = (.6 * np.sin(2 * np.pi * f * tn) + .4 * (2 * ((f * tn) % 1) - 1)) * np.minimum(1, tn * 200) * np.exp(-tn / .2)
        put(bass, t, wave_b, .18)
    if level(t) >= 1:
        put(lead, t, pluck(f * 4), .09)

bass = lp(bass, 400)
duck = np.ones(N)
dl = np.exp(-tt(.14) / .055)
dc = 1 - (1 - db(-7)) * dl / dl[0]
slaps = np.zeros(N)


def duck_at(t):
    i = int(round(t * SR))
    if 0 <= i < N:
        seg = duck[i:i + len(dc)]
        np.minimum(seg, dc[:len(seg)], out=seg)


# Cut pops + scene-specific door reveals, 100-door cascade clicks, and payoff booms
BOOMS = {'s01': 0.0, 's02': 3.0, 's03': 3.7, 's05': 1.6}
SNAPS = {
    's02': [1.2, 3.0],
    's03': [1.6, 1.9, 2.2, 2.5, 2.8, 3.1, 3.4],
    's04': [0.35, 1.15, 1.95],
    's05': [0.45, 0.95],
}

for k, sh in enumerate(shots):
    t0 = sh['s']
    sid = sh['id']
    put(slaps, t0, pop(190 + 18 * k), .55)
    duck_at(t0)
    for j, dt in enumerate(SNAPS.get(sid, [])):
        put(slaps, t0 + dt, snap_hit(420 + 50 * k + 28 * j), .48)
    if sid in BOOMS:
        tb = t0 + BOOMS[sid]
        put(slaps, tb, boom(), 1.6)
        duck_at(tb)

mix = (bed + hats + bass + lead) * duck + slaps

# Clean fade out into 5 s end card
g = np.ones(N)
i0 = int((END - .4) * SR)
i1 = min(N, i0 + int(1.8 * SR))
g[i0:i1] = np.linspace(1, 0, i1 - i0) ** 2
g[i1:] = 0
mix *= g

# Warm fifth pad on end card
tp = tt(DUR - END)
pad = np.zeros(N)
a = int(END * SR)
pad_sig = (np.sin(2 * np.pi * 220 * tp) + np.sin(2 * np.pi * 330 * tp)) * .5 * np.minimum(1, tp / .45) * np.clip((DUR - END - tp) / (DUR - END), 0, 1) * db(-26)
pad[a:a + len(pad_sig)] = pad_sig[:max(0, N - a)]
mix += pad

L = mix.copy()
R = mix.copy()
d = int(.0006 * SR)
R[d:] = .85 * mix[d:] + .15 * (hats + pad)[:-d]

pk = max(abs(L).max(), abs(R).max())
L, R = L / pk, R / pk
k = .7
sl = lambda x: np.where(abs(x) < k, x, np.sign(x) * (k + (1 - k) * np.tanh((abs(x) - k) / (1 - k))))
L, R = sl(L), sl(R)
tgt = db(-1.5)
pk = max(abs(L).max(), abs(R).max())
L, R = L * tgt / pk, R * tgt / pk

with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.stack([L, R], 1) * 32767).astype('<i2').tobytes())

print('wrote', sys.argv[2], DUR, 's')
