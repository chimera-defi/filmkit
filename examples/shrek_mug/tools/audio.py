# swamp chaos sound design, numpy synth -> art/audio_raw.wav; cue times read from timeline.json
import json, wave, numpy as np
from scipy import signal
SR = 44100
TL = json.load(open("timeline.json"))
N = int(TL["total"] * SR) + SR
out = np.zeros(N, np.float32)
rs = np.random.RandomState(7)
def T(d): return np.arange(int(d * SR)) / SR
def add(t0, x, g=1.0):
    i = int(t0 * SR); x = np.asarray(x, np.float32) * g
    j = min(N, i + len(x))
    if i < N: out[i:j] += x[:j - i]
def env(n, a=.005, d=.2): 
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def bp(x, lo, hi, o=2):
    sos = signal.butter(o, [lo, hi], "band", fs=SR, output="sos"); return signal.sosfilt(sos, x)
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "high", fs=SR, output="sos"), x)
def noise(d): return rs.randn(int(d * SR)).astype(np.float32)
def sweep(f0, f1, d, shape="sin", vib=0, vf=6):
    t = T(d); f = f0 * (f1 / f0) ** (t / d) * (1 + vib * np.sin(2 * np.pi * vf * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    if shape == "saw": return (2 * ((ph / 2 / np.pi) % 1) - 1).astype(np.float32)
    if shape == "sq": return np.sign(np.sin(ph)).astype(np.float32)
    return np.sin(ph).astype(np.float32)
def kick(): 
    x = sweep(140, 42, .28); return x * env(len(x), .002, .09) * 1.4
def thud(): x = sweep(90, 30, .5); return x * env(len(x), .003, .22) * 1.6
def snare(): n = noise(.18); return (hp(n, 1500) * env(len(n), .001, .05) * .8 + sweep(220, 150, .1)[:int(.1 * SR)].mean() * 0)
def hat(): n = noise(.05); return hp(n, 7000) * env(len(n), .001, .015) * .35
def burst(d=.08, lo=200, hi=6000, g=1): n = bp(noise(d), lo, hi); return n * env(len(n), .001, d / 3) * g
def bloop(f=300):
    d = .09 + .05 * rs.rand(); x = sweep(f, f * 2.6, d) * env(int(d * SR), .004, d / 2.5); return x
def croak(d=.3, f=95):
    t = T(d); x = (2 * ((np.cumsum(np.full_like(t, f)) / SR) % 1) - 1) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 28 * t)))
    return lp(x, 900) * env(len(t), .01, d / 2)
def growl(d=.9, f0=90, f1=60, vow=(700, 1100), rough=45, drive=4, breath=.25):
    t = T(d); f = f0 * (f1 / f0) ** (t / d) * (1 + .03 * np.sin(2 * np.pi * 5.5 * t) + .05 * rs.randn(len(t)) * 0.2)
    ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1
    saw *= (.55 + .45 * np.sign(np.sin(2 * np.pi * rough * t)) * np.sin(2 * np.pi * rough * t) ** 0 )
    v = sum(bp(saw, vf * .85, vf * 1.15, 2) * g for vf, g in zip(vow, (1.0, .7))) + hp(noise(d), 1200) * breath * .15
    v = np.tanh(v * drive) * .6
    return (v * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .12)).astype(np.float32)
def scream(d=.9, f0=380, f1=1100):
    x = sweep(f0, f1, d, "saw", .02, 7); v = bp(x, 800, 1400) + bp(x, 2300, 3200) * .6
    return np.tanh(v * 5) * .45 * np.minimum(1, T(d) / .02) * np.minimum(1, (d - T(d)) / .1)
def chord(freqs, d, g=.2, shape="saw"):
    x = sum(sweep(f, f, d, shape) for f in freqs) / len(freqs); return lp(x, 2500) * np.minimum(1, T(d) / .05) * np.minimum(1, (d - T(d)) / .2) * g
def arp(notes, step=.06, shape="sq"):
    o = np.zeros(int(step * len(notes) * SR + 2000), np.float32)
    for i, f in enumerate(notes):
        x = sweep(f, f, step, shape) * env(int(step * SR), .002, step / 1.5) * .3; o[int(i * step * SR):int(i * step * SR) + len(x)] += x
    return o
def clip(x): return np.tanh(x)

segs = {g["n"]: g for g in TL["seg"] if g["kind"] == "cut"}
total = TL["total"]
cuts_end = segs[29]["t1"]
dev = next(g for g in TL["seg"] if g["kind"] == "devour"); card = next(g for g in TL["seg"] if g["kind"] == "card")
min0, min1 = segs[24]["t0"], segs[24]["t1"]

# ---- swamp bed (continuous, rises with the film)
t = T(total + 1)
I = np.clip(t / cuts_end, 0, 1)
drone = (np.sin(2 * np.pi * 41 * t + 2 * np.sin(2 * np.pi * .13 * t)) + .7 * np.sin(2 * np.pi * 61.7 * t) + .5 * np.sin(2 * np.pi * 82.3 * t + 1)) * (.18 + .12 * I)
gur = lp(noise(total + 1), 450) * (.6 + .5 * np.sin(2 * np.pi * .9 * t))
bed = drone + gur * .35
bed = bed.astype(np.float32)
# silence pocket for the minimalist cut
mask = np.ones_like(t); a, b = int(min0 * SR), int(min1 * SR); mask[a:b] = .0
mask[a - 300:a] = np.linspace(1, 0, 300); mask[b:b + int(.04 * SR)] = np.linspace(0, 1, int(.04 * SR))
bed *= mask
out[:len(bed)] += bed[:N] if len(bed) >= N else np.pad(bed, (0, N - len(bed)))[:N]

# bubbles + croaks
tt = 0.0
while tt < dev["t0"]:
    if not (min0 <= tt < min1):
        add(tt, bloop(rs.choice([180, 240, 320, 420])), .35 + .2 * rs.rand())
        if rs.rand() < .12: add(tt + .05, croak(.28, rs.choice([85, 100, 120])), .35)
    tt += .45 - .3 * min(1, tt / cuts_end) * rs.rand() + .05

# beat grid: four hits per cut, tightening with the film
for n_, g in segs.items():
    if n_ == 24: continue
    st = (g["t1"] - g["t0"]) / 4
    for k in range(4):
        bt = g["t0"] + k * st
        add(bt, kick(), .9); add(bt + st / 2, hat(), 1)
        if n_ > 6 and k % 2 == 1: add(bt, snare(), .55)
        if n_ >= 21: add(bt + st / 2, kick(), .5); add(bt + st * .75, hat(), 1)
# ---- per-cut hits + format-flavoured sfx
curse = {1: dict(f0=85, f1=55, vow=(500, 900)), 4: dict(f0=100, f1=50, vow=(700, 1200)), 6: dict(f0=130, f1=70, vow=(800, 1400)), 9: None,
         12: dict(f0=75, f1=55, vow=(400, 800)), 15: dict(f0=95, f1=60, vow=(650, 1100)), 18: dict(f0=110, f1=65, vow=(350, 2200)),
         21: dict(f0=90, f1=50, vow=(600, 1000)), 23: dict(f0=140, f1=60, vow=(900, 1500)), 25: dict(f0=70, f1=45, vow=(450, 750)),
         27: dict(f0=100, f1=55, vow=(700, 1300)), 29: dict(f0=60, f1=38, vow=(500, 700))}
for n, g in segs.items():
    t0 = g["t0"]; quiet = n == 24
    if not quiet:
        add(t0, thud(), .8); add(t0, burst(.12, 300, 8000), .7)
        add(t0, sweep(200, 1200, .12) * env(int(.12 * SR), .002, .04), .3)
    d = g["t1"] - t0
    if n == 2: add(t0, lp(noise(1.2), 400) * env(int(1.2 * SR), .1, .5) * 2, .6)           # squelch
    if n == 3: add(t0, hp(noise(.7), 3000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 70 * T(.7)))) * env(int(.7 * SR), .01, .3), .6)
    if n == 4: add(t0 + .1, lp(noise(1.2), 800) * env(int(1.2 * SR), .05, .5) * (.5 + .5 * np.sin(2 * np.pi * 9 * T(1.2))), 1.0)
    if n == 5: add(t0, chord([349, 440, 523, 659], 1.0), .9); add(t0 + .5, chord([392, 494, 587, 740], .9), .8)
    if n == 6: x = sweep(440, 450, .55, "saw"); add(t0, np.tanh(x * 6) * env(len(x), .01, .35), .4); add(t0 + .2, np.tanh(sweep(660, 650, .35, "saw") * 6) * env(int(.35 * SR), .01, .2), .3)
    if n == 7: add(t0, sweep(80, 400, 1.2) * np.sin(np.pi * T(1.2) / 1.2) * .5, 1.0); add(t0, lp(noise(1.2), 2000) * np.sin(np.pi * T(1.2) / 1.2), .4)
    if n == 8: add(t0, arp([262, 330, 392, 523, 392, 330, 262, 330, 392, 523, 659, 523]), .8)
    if n == 9: add(t0 + .1, scream(1.2, 360, 1250), .8)
    if n == 10: add(t0, thud(), 1.0); add(t0, burst(.4, 100, 4000, 1), 1.2); add(t0 + .05, sweep(60, 2500, .35) * env(int(.35 * SR), .001, .1), .4)
    if n == 11: [add(t0 + .25 * i, burst(.03, 1000, 5000), .6) for i in range(6)]; add(t0, lp(noise(1.3), 600) * env(int(1.3 * SR), .1, .5), .4)
    if n == 12: [add(t0 + .12 * i, burst(.06, 500, 4000) * 2, .5) for i in range(10)]
    if n == 13: x = sweep(300, 1800, 1.4, "sin", .08, 3) + sweep(305, 1810, 1.4, "sin", .08, 3.1); add(t0, x * np.sin(np.pi * T(1.4) / 1.4) * .5, .6)
    if n == 14: add(t0, lp(noise(1.5), 500) * env(int(1.5 * SR), .2, .7) * .8, .5); add(t0 + .6, sweep(520, 480, .6) * env(int(.6 * SR), .05, .3), .2)
    if n == 15: add(t0, np.tanh(sweep(110, 110, .5, "saw") * 3) * env(int(.5 * SR), .01, .2), .5); add(t0 + .25, np.tanh(sweep(1500, 700, .4, "saw") * 3) * env(int(.4 * SR), .001, .15), .35)
    if n == 16: add(t0, arp([392, 494, 587, 784, 988, 1175], .09, "sin"), .8); add(t0, chord([196, 247, 294, 392], 1.4), .6)
    if n == 17: add(t0, burst(.35, 2000, 12000, 1.4), .9); [add(t0 + .05 + .04 * i, sweep(rs.choice([2200, 3100, 4000]), 1500, .1) * env(int(.1 * SR), .001, .03), .2) for i in range(10)]
    if n == 18: add(t0, arp([196, 294, 392, 587, 392, 294, 196, 147], .12, "sin"), .8); add(t0, lp(noise(1.4), 900) * env(int(1.4 * SR), .3, .7), .3)
    if n == 19: add(t0, chord([262, 330, 392, 523, 659], 1.4, .3, "sin"), .8)
    if n == 20: add(t0 + .15, scream(.9, 280, 900), .7)
    if n == 21: [add(t0 + .35 * i, hp(noise(.3), 1000) * np.sin(np.pi * T(.3) / .3) * .8, .6) for i in range(4)]
    if n == 22: [add(t0 + .17 * i, burst(.07, 800 + 300 * (i % 4), 5000), .7) for i in range(8)]
    if n == 23: add(t0, np.tanh(sum(chord([f, f * 1.5, f * 2], 1.3, .4) for f in (130, 196, 233, 330)) * 3), .6); [add(t0 + .1 * i, bloop(rs.choice([500, 700, 900])), .5) for i in range(12)]
    if n == 24:
        add(t0 + .1, sweep(880, 880, 1.3) * env(int(1.3 * SR), .01, .6), .35)
        add(t0 + .55, bloop(900), .7)
    if n == 25:
        for k in range(3): add(t0 + .45 * k, thud(), .5); add(t0 + .45 * k + .18, thud(), .35)
        add(t0, bp(noise(1.2), 300, 2500) * env(int(1.2 * SR), .3, .5), .5)
    if n == 26: add(t0, sweep(60, 700, .8, "saw") * (.5 + .5 * np.sign(np.sin(2 * np.pi * 22 * T(.8)))) * env(int(.8 * SR), .02, .5), .5); [add(t0 + .2 * i, burst(.04, 1500, 9000), .5) for i in range(5)]
    if n == 27: [add(t0 + .05 * i * rs.rand() * 6, burst(.025, 2000, 9000) * np.sign(rs.randn()), .6) for i in range(14)]; add(t0, sweep(1000, 4000, .5, "sq") * env(int(.5 * SR), .001, .2) * .4, .4)
    if n == 28: add(t0, arp([196, 220, 233, 196, 220, 233, 262, 233, 220, 196], .07, "sq"), .7); add(t0, np.tanh(sweep(45, 45, 1.3, "saw") * 3) * .5, .5)
    if n == 29:
        add(t0, sweep(40, 25, 2.3) * np.minimum(1, T(2.3) / .8) * .8, 1.2)
        add(t0, lp(noise(2.4), 1200) * np.minimum(1, T(2.4) / 1.5) * .6, .6)
        for k in range(6): add(t0 + .2 + .35 * k, hp(bp(noise(.3), 2000, 6000), 100) * np.sin(np.pi * T(.3) / .3) * .5, .5)   # whispers
    c = curse.get(n)
    if n in curse:
        if n == 9: pass
        else: add(t0 + .12, growl(min(d - .15, 1.0), **c), 1.0)
        if n == 21 or n == 29: add(t0 + .5, growl(.8, c["f0"] * 1.2, c["f1"], c["vow"]), .5)
# ---- ending: devour (swallow at +1.1), glow, slow rumble
d0 = dev["t0"]
add(d0, np.tanh(sweep(300, 900, 1.1) * np.sin(np.pi * T(1.1) / 1.1 / 1.2) * 1.5) * .4, .5)
for k in range(10): add(d0 + .1 * k, sweep(1200 + 150 * k, 1200 + 150 * k, .15) * env(int(.15 * SR), .002, .06), .12)
add(d0 + .5, hp(noise(.6), 500) * np.sin(np.pi * T(.6) / .6) * .5, .8)
x = sweep(700, 70, .55); add(d0 + 1.05, x * env(len(x), .005, .25), 1.1); add(d0 + 1.05, lp(noise(.5), 700) * env(int(.5 * SR), .005, .2), .9)
add(d0 + 1.1, thud(), 1.4); add(d0 + 1.1, burst(.5, 100, 9000, 1), .8)
gl = sweep(120, 125, 3.2, "saw"); add(d0 + 1.1, lp(np.tanh(gl * 2), 1800) * np.minimum(1, T(3.2) / .5) * .5, .7)
for k in range(25): add(d0 + 1.2 + .08 * k, burst(.02, 3000, 12000), .35 * rs.rand())
add(d0 + 2.4, growl(1.6, 70, 40, (500, 800)), .8)
add(d0 + 3.4, sweep(90, 40, .9) * env(int(.9 * SR), .01, .5), .8)
# ---- card: quiet pad
add(card["t0"] + .1, chord([110, 165, 196], 2.2, .5, "sin"), .5)
# global ducking on hits is implicit; master: soft clip, trim
out = np.tanh(out * .9)
out = out[:int(total * SR)]
pk = np.abs(out).max(); out = out / pk * .9
w = wave.open("art/audio_raw.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close(); print("ok", len(out) / SR)
