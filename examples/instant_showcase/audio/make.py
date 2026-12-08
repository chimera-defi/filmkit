#!/usr/bin/env python3
# /// script
# dependencies = ["numpy"]
# ///
"""Sound for the Instant film: warm 120 bpm bed (soft kick, plucked A-minor pentatonic, brushed hats), a swish on each brush wipe,
a chime on each amber handoff, a gentle end swell. Usage: make.py schedule.json out.wav (numpy + wave only, seeded)."""
import json, sys, wave
import numpy as np
SR = 48000; rng = np.random.default_rng(54)
S = json.load(open(sys.argv[1])); DUR = S['dur']; B = 60 / S['bpm']; N = int(DUR * SR)
wipes = [b['s'] for b in S['beats'][1:]]   # each beat start after the first is a handoff
tt = lambda d: np.arange(int(d * SR)) / SR
def put(buf, t, s, g=1.0):
    i = int(round(t * SR))
    if i < 0 or i >= len(buf): return
    s = s[:len(buf) - i]; buf[i:i + len(s)] += g * s
def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * np.broadcast_to(fc, x.shape) / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a[i] * (x[i] - s); y[i] = s
    return y
def hp_fast(x, n=6): return x - np.convolve(x, np.ones(n) / n, mode='same')
def kick():
    t = tt(.35); return np.sin(2 * np.pi * np.cumsum(48 + 80 * np.exp(-t / .03)) / SR) * np.exp(-t / .11)
def pluck(f, d=.9):
    t = tt(d); w = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + 3 * k)) for k, a in ((1, 1), (2, .35), (3, .15)))
    return w * np.minimum(1, t * 400)
def chime(f=880, d=1.6):
    t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d / 3.2) * (1 + .5 * k)) for k, (r, a) in enumerate(((1, 1), (2.01, .5), (3.02, .25), (4.2, .12))))
def swish(d=.8):
    n = rng.standard_normal(int(d * SR)); x = np.arange(len(n)) / len(n)
    y = lp(n, 500 + 5500 * np.sin(np.pi * x) ** 2) * np.sin(np.pi * x) ** 1.5
    return y * 1.6
bed = np.zeros(N); hats = np.zeros(N); mel = np.zeros(N); sfx = np.zeros(N)
pent = [0, 3, 5, 7, 10]; roots = [0, 0, 3, 5, 0, 0, 7, 0]   # chord roots per beat, in semitones above A
pat = [0, 2, 4, 2, 1, 3, 2, 4]   # pentatonic degrees, 8 eighths per bar
nbeat = int(DUR / B)
for b in range(nbeat):
    t = b * B; lvl = 0.55 if t < 5 else 1.0
    put(bed, t, kick(), .32 * lvl)
    put(hats, t + B / 2, hp_fast(rng.standard_normal(int(.05 * SR))) * np.exp(-tt(.05) / .012), .5 if t > 2 else .25)
    if b % 4 == 0: bt = np.sin(2 * np.pi * 55 * 2 ** (roots[min(int(sum(t >= x for x in (5, 12, 19, 26, 33, 40, 50))), 7)] / 12) * tt(1.9)); put(bed, t, bt * np.exp(-tt(1.9) / .9) * np.minimum(1, tt(1.9) * 60), .35)
for e in range(int(DUR / (B / 2))):
    t = e * B / 2
    if t >= 50 - 1e-6 or (e % 8 in (2, 5) and t > 3): continue
    f = 220 * 2 ** ((pent[pat[e % 8]] + roots[min(int(sum(t >= x for x in (5, 12, 19, 26, 33, 40, 50))), 7)]) / 12)
    put(mel, t, pluck(f), .22 * (1 if t > 5 else .6))
for w in wipes:
    put(sfx, w - .4, swish(), .9); put(sfx, w, chime(880 * (1 if w < 40 else 1.25)), .42)
put(sfx, 0, chime(660, 1.2), .3)   # frame 0: already lit
# end swell
t = tt(4.0); env = np.sin(np.pi / 2 * np.minimum(1, t / 2.5)) * np.exp(-np.maximum(0, t - 2.8) / .5)
pad = sum(np.sin(2 * np.pi * f * t) for f in (220, 261.6, 329.6, 440)) * env * .09
put(sfx, 50, pad); put(sfx, 53.0, chime(880, 1.0), .35)
mix = bed + hats + mel + sfx
g = np.ones(N); g[-int(.4 * SR):] = np.linspace(1, 0, int(.4 * SR)); mix *= g
L = mix.copy(); R = mix.copy(); d = int(.0007 * SR); R[d:] = .85 * mix[d:] + .15 * (hats + mel)[:-d]
pk = max(abs(L).max(), abs(R).max()); L, R = L / pk * .8, R / pk * .8
pcm = (np.stack([L, R], 1) * 32767).astype('<i2')
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', sys.argv[2], len(pcm) / SR, 's')
