"""CLEAN SWEEP sound: numpy-synth music bed and effects on the picture's cues, plus the two Kokoro voice lines.
Writes out/mix.wav (48 kHz stereo). Loudness to -16 LUFS happens at the mux (tools/assemble.sh).
Cue times are absolute seconds on the 89 s timeline; they follow the events drawn in tools/shots/*.py."""
import pathlib, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
from scipy.io import wavfile

SR = 48000; DUR = 89.0; N = int(SR * DUR)
ROOT = pathlib.Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)
music = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32); duck = np.zeros(N, np.float32)

def T(d): return np.arange(int(SR * d)) / SR
def filt(x, lo=None, hi=None, order=4):
    if lo and hi: sos = butter(order, [lo, hi], 'bandpass', fs=SR, output='sos')
    elif lo: sos = butter(order, lo, 'highpass', fs=SR, output='sos')
    else: sos = butter(order, hi, 'lowpass', fs=SR, output='sos')
    return sosfilt(sos, x).astype(np.float32)
def add(*xs):
    out = np.zeros(max(len(x) for x in xs), np.float32)
    for x in xs: out[:len(x)] += x
    return out
def noise(d): return rng.standard_normal(int(SR * d)).astype(np.float32)
def env(d, a=0.005, r=None, hold=0.0):
    t = T(d); r = r or d
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a - hold) / max(r, 1e-4) * 3)
    return e.astype(np.float32)
def fade(d, i=0.05, o=0.05):
    t = T(d); return (np.minimum(1, t / i) * np.minimum(1, (d - t) / o)).clip(0, 1).astype(np.float32)
def saw(f, t): return (2 * ((f * t) % 1) - 1).astype(np.float32)
def put(bus, t0, x, gain=1.0, pan=0.0, ducks=0.0):
    i = int(t0 * SR); x = x[:max(0, N - i)] * gain
    if x.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        x = np.stack([x * l * 1.41, x * r * 1.41], 1)
    bus[i:i + len(x)] += x
    if ducks: duck[i:i + len(x)] = np.maximum(duck[i:i + len(x)], ducks * np.minimum(1, np.abs(x).max(1) / (np.abs(x).max() + 1e-9) * 3))

# ---------- effects ----------
def boom(size=1.0, d=3.0):
    t = T(d); f = 30 + 55 * np.exp(-t * 4)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    crack = filt(noise(d), hi=1800) * np.exp(-t * 6) * 0.8
    return ((sub * 0.9 + crack) * size).astype(np.float32)
def whoosh(d, lo=300, hi=3000, peak=0.6):
    t = T(d); e = np.exp(-((t / d - peak) / 0.22) ** 2)
    return filt(noise(d), lo, hi, 2) * e.astype(np.float32)
def beep(f, d=0.12, a=0.003):
    t = T(d); return (np.sin(2 * np.pi * f * t) * env(d, a, d * 0.6)).astype(np.float32)
def click(d=0.03, lo=2000):
    return filt(noise(d), lo=lo) * env(d, 0.001, 0.01)
def buzz(f=110, d=0.28):
    t = T(d); return filt(np.sign(np.sin(2 * np.pi * f * t)).astype(np.float32), hi=1400) * fade(d, 0.01, 0.04)
def horn(d=0.6):
    t = T(d); v = 1 + 0.004 * np.sin(2 * np.pi * 6 * t)
    x = saw(233 * v, t) + saw(294 * v, t) * 0.8 + saw(349 * v, t) * 0.5
    return filt(x, 150, 2600, 2) * fade(d, 0.02, 0.08) * 0.6
def bell(f, d=1.6):
    t = T(d); return ((np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 3)).astype(np.float32)
def clank(f=900, d=0.5):
    t = T(d); return ((np.sin(2 * np.pi * f * t) * 0.6 + np.sin(2 * np.pi * f * 1.47 * t) * 0.4) * np.exp(-t * 9)
                      + filt(noise(d), lo=1500) * np.exp(-t * 40)).astype(np.float32)
def shot():
    d = 0.22; t = T(d)
    return (filt(noise(d), hi=5000) * np.exp(-t * 28) * 1.2 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 18)).astype(np.float32)
def bed_noise(d, lo, hi, mod=0.0, mf=0.3):
    t = T(d); m = 1 + mod * np.sin(2 * np.pi * mf * t + rng.uniform(0, 6))
    return filt(noise(d), lo, hi, 2) * m.astype(np.float32) * fade(d, 0.6, 0.6)
def wav(name):
    sr, x = wavfile.read(ROOT / 'art/vo' / name); x = x.astype(np.float32)
    x /= np.abs(x).max() + 1e-9
    return resample_poly(x, SR, sr).astype(np.float32)

# s01-s02: wind, drone whine, servo, lens zoom, flash whoosh
put(sfx, 0.0, bed_noise(7.0, 80, 900, 0.5, 0.25), 0.22)
t = T(7.0); whine = np.sin(2 * np.pi * (620 + 25 * np.sin(2 * np.pi * 0.7 * t)) * t) + 0.3 * np.sin(2 * np.pi * 1240 * t)
put(sfx, 0.0, (whine * fade(7.0, 0.3, 0.4) * (0.5 + 0.5 * np.minimum(1, t / 4.5))).astype(np.float32), 0.05, pan=0.2)
put(sfx, 4.45, whoosh(0.9, 200, 2500), 0.5)
t = T(0.7); put(sfx, 4.7, (np.sin(2 * np.pi * (300 + 400 * t) * t) * fade(0.7) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t))).astype(np.float32), 0.08)
t = T(1.5); put(sfx, 5.3, (np.sin(2 * np.pi * (500 + 1600 * t ** 2) * t) * fade(1.5, 0.3, 0.1)).astype(np.float32), 0.06)
put(sfx, 6.6, whoosh(0.8, 800, 8000, 0.4), 0.55)
# s03: data chatter + glitch ticks
for i in range(46):
    put(sfx, 7.1 + i * 0.065 + rng.uniform(0, 0.03), beep(rng.choice([1800, 2400, 3100, 3600]), 0.03), 0.05, pan=rng.uniform(-.6, .6))
for tt in (7.6, 8.4, 9.1, 9.5):
    put(sfx, tt, click(0.05, 800), 0.4)
put(sfx, 9.2, whoosh(1.3, 400, 6000, 0.7), 0.35)
# s04 (10.5): shutter on each target, buzz on NO MATCH, bright beep on the robot, zoom whoosh
for tt in (10.9, 12.5, 14.1):
    put(sfx, tt, click(0.025, 3000), 0.5); put(sfx, tt + 0.07, click(0.03, 2000), 0.45)
for tt in (11.45, 13.05): put(sfx, tt, buzz(), 0.22)
put(sfx, 14.8, beep(1760, 0.35), 0.35); put(sfx, 14.8, beep(2637, 0.35), 0.15)
put(sfx, 16.6, whoosh(0.8, 300, 5000, 0.6), 0.4)
# s05-s09: whoosh down, street ambience
put(sfx, 16.9, whoosh(1.8, 150, 3000, 0.45), 0.55)
put(sfx, 17.4, bed_noise(21.4, 150, 2500, 0.25, 0.15), 0.13)
for i in range(7): put(sfx, 18 + i * 2.2 + rng.uniform(0, 1), whoosh(1.6, 100, 900, 0.5), 0.15, pan=rng.uniform(-.8, .8))  # passing traffic
# s06 (21.5): boot beeps, keys, sub hit on the line
put(sfx, 21.6, beep(880, 0.09), 0.18); put(sfx, 21.75, beep(1320, 0.12), 0.18)
for i in range(34): put(sfx, 21.7 + i * 0.07 + rng.uniform(0, .03), click(0.02, 2500), 0.12, pan=0.5)
for i in range(22): put(sfx, 24.2 + i * 0.027, click(0.02, 1800), 0.22, pan=0.5)
put(sfx, 24.85, boom(0.6, 2.0), 0.55, ducks=0.6)
# s07 (26.5): broom clatter on concrete
for tt, g in ((27.9, 0.6), (28.06, 0.45), (28.18, 0.3), (28.27, 0.15)):
    put(sfx, tt, add(clank(rng.uniform(500, 900), 0.4), filt(noise(0.15), 400, 3000) * env(0.15, 0.002, 0.05)), g)
# s08 (29.5): rising sweep, then the white ping
t = T(1.9); put(sfx, 30.6, (saw(110 * 2 ** (t * 2), t) * fade(1.9, 0.2, 0.05) * np.minimum(1, t / 1.9)).astype(np.float32) * 0.5, 0.12)
put(sfx, 32.5, bell(2093), 0.3); put(sfx, 32.5, bell(1046), 0.15)
# s09 (34): music drops out; one boom on the card
put(sfx, 36.7, boom(1.0, 3.5), 0.8, ducks=1.0)
# s10 (38.5): two horn blasts, then the truck's voice (megaphone + ring mod)
put(sfx, 38.78, horn(0.55), 0.55, ducks=0.8); put(sfx, 39.43, horn(0.75), 0.6, ducks=0.8)
v = wav('truck.wav'); tv = np.arange(len(v)) / SR
robo = filt(v * 0.55 + v * np.sin(2 * np.pi * 55 * tv).astype(np.float32) * 0.6, 350, 3800, 2)
robo = np.round(robo * 24) / 24
put(sfx, 39.65, np.tanh(robo * 4.0) * 0.9, 1.0, ducks=1.0)
# s11 (43): the blast, glass, alarms
put(sfx, 43.0, boom(1.6, 5.0), 1.0, ducks=1.0)
put(sfx, 43.0, filt(noise(2.5), hi=400) * env(2.5, 0.01, 1.2), 0.8)
for i in range(30): put(sfx, 43.25 + rng.uniform(0, 1.6), add(beep(rng.uniform(3000, 7000), 0.05), click(0.04, 4000)), 0.12, pan=rng.uniform(-1, 1))
t = T(3.0); alarm = np.sign(np.sin(2 * np.pi * np.where((t * 4) % 2 < 1, 900, 1200) * t)).astype(np.float32)
put(sfx, 44.2, filt(alarm, hi=3000) * fade(3.0, 0.2, 0.8), 0.04, pan=-0.6)
# s12 (46.5): crowd panic, sirens, footsteps
put(sfx, 46.3, bed_noise(5.0, 300, 3500, 0.6, 2.3), 0.22)
t = T(5.0); siren = np.sin(2 * np.pi * np.cumsum(700 + 350 * np.sin(2 * np.pi * 0.5 * t)) / SR).astype(np.float32)
put(sfx, 46.5, siren * fade(5.0, 1.0, 0.6), 0.05, pan=0.5)
for i in range(30): put(sfx, 46.6 + i * 0.15 + rng.uniform(0, .05), filt(noise(0.06), 80, 700) * env(0.06, 0.002, 0.02), 0.35, pan=rng.uniform(-.5, .5))
# s13-s16: fire roar under the warehouse; gunfire; groan, hiss, crash; falling metal
t = T(16.2); crackle = (rng.random(len(t)) > 0.9993).astype(np.float32) * rng.standard_normal(len(t)).astype(np.float32)
fire = filt(noise(16.2), 40, 600, 2) * (1 + 0.4 * np.sin(2 * np.pi * 0.4 * t)).astype(np.float32) + filt(crackle, lo=1500) * 3
put(sfx, 50.8, fire * fade(16.2, 0.6, 1.5), 0.35)
for i in range(38): put(sfx, 55.5 + 0.85 + i / 12, shot(), 0.5 if i < 17 else 0.3, pan=-0.3 if i < 17 else 0.0, ducks=0.5)  # c15 fires from 0.85 s; quieter behind camera after the cut
_r = np.random.default_rng(14); _hits = [(2.3 + _r.uniform(0, 1.6), _r.uniform(.2, .95), _r.uniform(.35, .8)) for _ in range(40)]
for t0, hx, _hy in _hits: put(sfx, 55.5 + t0, add(click(0.05, 2500), beep(_r.uniform(2500, 4200), 0.09)), 0.22, pan=(hx - .5) * 1.4)
t = T(2.4); groan = filt(saw(55 - 15 * t / 2.4, t) + saw(82 - 20 * t / 2.4, t) * 0.5, hi=700) * fade(2.4, 0.3, 0.2)
put(sfx, 59.5, groan, 0.35); put(sfx, 59.6, filt(noise(3.0), lo=3000) * fade(3.0, 0.4, 0.8), 0.08)
put(sfx, 61.8, add(boom(0.8, 2.0), clank(300, 1.0) * 0.8), 0.75, ducks=0.8)
for tt in (63.3, 64.4, 65.1, 66.2): put(sfx, tt, clank(rng.uniform(250, 600), 0.8), 0.35, pan=rng.uniform(-.7, .7))
# s17 (67): news sting + anchor
for f in (392, 494, 587, 784):
    t = T(1.2); put(sfx, 67.0, filt(saw(f, t), hi=3000) * env(1.2, 0.01, 0.5), 0.09)
put(sfx, 67.35, np.tanh(wav('anchor.wav') * 3.0) * 0.85, 1.0, ducks=1.0)
# s18-s19: fan hum, keys typing by themselves, three ticks, the hit
t = T(9.4); hum = (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t) + 0.3 * filt(noise(9.4), 200, 900, 2)).astype(np.float32)
put(sfx, 72.4, hum * fade(9.4, 0.5, 0.4), 0.05)
for tt in np.cumsum(rng.uniform(0.06, 0.3, 30)) + 73.2:
    if tt < 76.8: put(sfx, tt, click(0.02, 1800), 0.18, pan=0.2)
for i in range(30): put(sfx, 77.0 + i * 0.04, click(0.02, 1800), 0.2)
for tt in (78.8, 79.4, 80.0): put(sfx, tt, add(beep(1000, 0.06), click(0.03, 3000)), 0.35)
put(sfx, 80.6, boom(1.0, 2.0), 0.8, ducks=1.0); put(sfx, 81.7, whoosh(0.4, 500, 8000, 0.8), 0.3)
# s20 (82): title slam
put(sfx, 82.0, boom(1.5, 5.0), 1.0, ducks=1.0); put(sfx, 82.0, click(0.08, 600), 0.6)

# ---------- music bed (A minor, 112 bpm) ----------
BEAT = 60 / 112
def pad(d, notes, cut=1200):
    t = T(d); x = sum(saw(f * (1 + dt), t) for f in notes for dt in (-0.003, 0.003))
    return filt(x.astype(np.float32), hi=cut, order=2) / (len(notes) * 2)
def pluck(f, d=0.35):
    t = T(d); return filt(saw(f, t), hi=2500, order=2) * np.exp(-t * 9).astype(np.float32)
def kick():
    d = 0.4; t = T(d); return (np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-t * 30)) / SR) * np.exp(-t * 8)).astype(np.float32)
def braam(d=2.5):
    t = T(d); x = saw(55, t) + saw(55.4, t) + saw(110.3, t) * 0.6 + saw(82.4, t) * 0.5
    return filt(x, hi=900, order=2) * env(d, 0.05, 1.2)
# part 1: drone + arpeggio, building to the eyes
put(music, 0.0, pad(34.0, [55, 110, 164.8]) * fade(34.0, 2.0, 0.1) * np.linspace(0.6, 1.0, int(34 * SR)).astype(np.float32), 0.35)
arp = [220, 261.6, 329.6, 440, 329.6, 261.6, 220, 196]
for i in range(int(16.0 / (BEAT / 2))):
    tt = 17.4 + i * BEAT / 2
    if tt < 33.9: put(music, tt, pluck(arp[i % 8]), 0.10 + 0.08 * (tt - 17) / 17, pan=0.3 * np.sin(i))
for i in range(int(10 / (BEAT / 2))): put(music, 6.8 + i * BEAT / 2, pluck(arp[(i * 3) % 8] * 2, 0.2), 0.04, pan=-0.3)
# truck: low tension only
put(music, 38.5, pad(4.5, [55, 58.3], 400) * fade(4.5, 0.3, 0.2), 0.4)
# part 2: drums, sub ostinato, braams (low under s16, gone for the news)
for i in range(int((67 - 43.4) / BEAT)):
    tt = 43.4 + i * BEAT; g = 0.55 if tt < 62.5 else 0.25
    put(music, tt, kick(), g)
    if i % 2 == 1 and tt < 62.5: put(music, tt, filt(noise(0.12), lo=1500) * env(0.12, 0.002, 0.04), 0.12)
for i in range(int((62.5 - 43.4) / (BEAT / 2))):
    tt = 43.4 + i * BEAT / 2; f = [55, 55, 65.4, 55, 49, 49, 55, 73.4][i % 8]
    t = T(BEAT / 2); put(music, tt, filt(saw(f, t), hi=500, order=2) * fade(BEAT / 2, 0.005, 0.05), 0.25)
for tt in (43.4, 47.7, 51.0, 55.5, 59.5): put(music, tt, braam(), 0.35)
put(music, 62.5, pad(4.6, [55, 65.4, 82.4], 600) * fade(4.6, 0.3, 0.6), 0.3)
# news: a thin pad; basement: eerie pad rising to the hit
put(music, 67.0, pad(5.6, [110, 130.8], 500) * fade(5.6, 0.5, 0.5), 0.12)
t = T(8.1); put(music, 72.5, pad(8.1, [55, 82.4, 116.5], 900) * fade(8.1, 1.0, 0.05) * np.linspace(0.4, 1.0, len(t)).astype(np.float32), 0.35)
for i in range(int(8 / BEAT)): put(music, 72.6 + i * BEAT, kick(), 0.12 + 0.03 * i / 8)
# title + credits tail
put(music, 82.0, pad(7.0, [55, 110, 130.8, 164.8], 1500) * env(7.0, 0.02, 9.0) * fade(7.0, 0.02, 1.5), 0.45)
for i in range(8): put(music, 85.0 + i * BEAT / 2, pluck(arp[i] , 0.5), 0.08 * (1 - i / 9))

# ---------- mix ----------
k = int(0.12 * SR); dk = np.convolve(duck, np.ones(k) / k, 'same')            # smooth the duck
music *= (1 - 0.65 * np.clip(dk, 0, 1))[:, None]
mix = music + sfx
mix /= np.abs(mix).max() / 0.89
(ROOT / 'out').mkdir(exist_ok=True)
wavfile.write(ROOT / 'out/mix.wav', SR, (mix * 32767).astype(np.int16))
print('out/mix.wav', mix.shape[0] / SR, 's')
