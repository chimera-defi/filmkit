#!/usr/bin/env python3
# /// script
# dependencies = ["numpy"]
# ///
"""Sound for the journey film. Usage: make.py schedule.json out.wav (numpy + wave only, seeded). 120 bpm bed that lifts at the wall, a smack per slap, a rising chime per country."""
import json, sys, wave
import numpy as np
SR = 48000; rng = np.random.default_rng(5)
D = json.load(open(sys.argv[1])); N = int(D['dur'] * SR); buf = np.zeros(N)
tt = lambda d: np.arange(int(d * SR)) / SR
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); k = a ** np.arange(int(SR / fc * 4)); return np.convolve(x, k * (1 - a))[:len(x)]
def put(t, s, g=1.0):
    i = int(round(t * SR))
    if 0 <= i < N: s = s[:N - i]; buf[i:i + len(s)] += g * s
def smack(big):
    d = .09 if big else .06; n = lp(rng.standard_normal(int(d * SR)), 3800) * np.exp(-tt(d) / .014) * 1.4
    th = np.sin(2 * np.pi * (120 if big else 170) * tt(d) * np.exp(-tt(d) * 6)) * np.exp(-tt(d) / .05); return n + th * (1.3 if big else .7)
def pluck(f, d=.5):
    x = tt(d); return (np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * 2 * f * x) + .15 * np.sin(2 * np.pi * 3 * f * x)) * np.exp(-x / .16)
def whoosh(d, up=True):
    x = lp(rng.standard_normal(int(d * SR)), 1400); e = np.sin(np.pi * np.linspace(0, 1, len(x))) ** 2; return x * e * .8
PENTA = [0, 2, 4, 7, 9]
note = lambda k: 261.63 * 2 ** ((PENTA[k % 5] + 12 * (k // 5) + (2 if k > 4 else 0)) / 12)
if D.get('mode') == 'photo':
    P = D['photos']
    for k, p in enumerate(P):
        put(p['t'] + .06, pluck(note(k % 10)), .5)  # two octaves, then round again
        put(p['t'] + .03, smack(k == 0), 1.0 if k == 0 else .6)
        if k: put(p['t'] - .25, whoosh(.3), .5)
    B = .5; bass = [110, 110, 130.8, 98]
    for i in range(int(D['dur'] / B)):
        t = i * B; g = .5 if t < D.get('tWall', 0) else .8
        put(t, np.sin(2 * np.pi * 55 * tt(.22) * np.exp(-tt(.22) * 5)) * np.exp(-tt(.22) / .09), .55 * g)
        put(t + B / 2, lp(rng.standard_normal(int(.05 * SR)), 9000) * np.exp(-tt(.05) / .012), .16 * g)
        f = bass[(i // 2) % 4]; put(t, np.sin(2 * np.pi * f * tt(B * .9)) * np.exp(-tt(B * .9) / .25), .22 * g)
    buf[int((D['end'] + .2) * SR):] *= np.linspace(1, .5, N - int((D['end'] + .2) * SR))
    buf = np.tanh(buf * .9); buf *= .8 / np.abs(buf).max()
    with wave.open(sys.argv[2], 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype('<i2').tobytes())
    sys.exit(0)
stops = D['stops']
for k, s in enumerate(stops):
    for j, o in enumerate(s['objs']):
        if o['t'] >= 0: put(o['t'] + .03, smack(j == 0), 1.0 if j == 0 else .7)
    put(s['t'] + .06, pluck(note(k)), .5)
    if k: m = min(.85, .3 + np.hypot(s['x'] - stops[k - 1]['x'], s['y'] - stops[k - 1]['y']) / 5200); put(s['t'] - m, whoosh(m + .05), .55)
for n, w in enumerate(D['wall']): put(w['t'] + .03, smack(False)[:int(.045 * SR)], .5 + .3 * min(1, n / 40)); 
put(D['tWall'] - .05, whoosh(.35), .8); put(D['tLine'], pluck(note(11) * 2, .9), .6); put(D['tLine'] + .4, pluck(note(9) * 2, 1.2), .5)
# bed: kick on the beat, hat off-beat, a minor-pentatonic bass line; louder at the wall
B = .5; bass = [110, 110, 130.8, 98]
for i in range(int(D['dur'] / B)):
    t = i * B; g = .5 if t < D['tWall'] else .8
    if t > 1.0 or True: put(t, np.sin(2 * np.pi * 55 * tt(.22) * np.exp(-tt(.22) * 5)) * np.exp(-tt(.22) / .09), .55 * g)
    put(t + B / 2, lp(rng.standard_normal(int(.05 * SR)), 9000) * np.exp(-tt(.05) / .012), .16 * g)
    f = bass[(i // 2) % 4]; put(t, np.sin(2 * np.pi * f * tt(B * .9)) * np.exp(-tt(B * .9) / .25), .22 * g)
buf[int((D['end'] + .2) * SR):] *= np.linspace(1, .5, N - int((D['end'] + .2) * SR))
buf = np.tanh(buf * .9); buf *= .8 / np.abs(buf).max()
with wave.open(sys.argv[2], 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype('<i2').tobytes())
