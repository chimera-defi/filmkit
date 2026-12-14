"""Sound in code (numpy -> wav): jaunty dinner music, hit on the crack, dream warble, resolve. Same timeline as make.py."""
import numpy as np, wave, sys
SR = 44100; N = int(34 * SR); out = np.zeros(N, np.float32); mus = np.zeros(N, np.float32); _dst = [out]; rng = np.random.default_rng(4)
def add(t, x, g=1.0):
    i = int(t * SR); x = x[:max(0, N - i)]; _dst[0][i:i + len(x)] += x * g
def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a=0.005, r=None):
    t = tt(d); r = r or d * 0.9; return np.minimum(t / a, 1) * np.exp(-t / (r * 0.35))
def tone(f, d, kind='sq', g=1.0, a=0.005, r=None):
    t = tt(d); ph = 2 * np.pi * f * t
    w = {'sq': np.sign(np.sin(ph)) * 0.5 + np.sin(ph) * 0.5, 'sin': np.sin(ph), 'tri': 2 / np.pi * np.arcsin(np.sin(ph))}[kind]
    return w * env(d, a, r) * g
def noise(d, lo, hi):
    n = rng.normal(0, 1, int(d * SR)); F = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1 / SR); F[(fr < lo) | (fr > hi)] = 0
    y = np.fft.irfft(F, len(n)); return y / (np.abs(y).max() + 1e-9)
midi = lambda m: 440 * 2 ** ((m - 69) / 12)
# jaunty music (C major, 128 bpm) until the hit, dream pad, resolve
beat = 60 / 128
MUS = 0.5   # music is its own bus, ducked into the hit and mixed ~12 dB under it
def jaunty(t0, t1, root=48):
    t = t0; i = 0; prog = [0, 5, 7, 5]
    while t < t1 - 1e-6:
        bar = (i // 4) % 4; r = root + prog[bar]; b = i % 4
        add(t, tone(midi(r if b % 2 == 0 else r + 7), beat * 0.9, 'sq', 0.16 * MUS))
        for k, n in enumerate([0, 4, 7, 12, 7, 4][(i * 2) % 6:(i * 2) % 6 + 2] or [0, 4]):
            add(t + k * beat / 2, tone(midi(r + 24 + n), beat * 0.45, 'tri', 0.12 * MUS, 0.003))
        if b in (1, 3): add(t, noise(0.06, 3000, 9000) * np.exp(-tt(0.06) * 60), 0.10 * MUS)
        t += beat; i += 1
_dst[0] = mus; jaunty(0, 11.66); _dst[0] = out
# Music is silent from 11.66 to 12.4 s while the hit rings out.
# swing whoosh 10.2-11.66
d = 1.46; w = noise(d, 300, 3000) * (np.linspace(0, 1, int(d * SR)) ** 2); add(10.2, w, 0.35)
for p in (5.6, 6.4): add(p, tone(380, 0.18, 'sin', 0.5, 0.002) * np.exp(-tt(0.18) * 18) * np.sin(2 * np.pi * np.linspace(380, 120, int(0.18 * SR)) * tt(0.18)) * 1.0 + 0, 1.0)
# 1+1=2 plinks
for k, n in enumerate([72, 74, 76]): add(7.6 + k * 0.5, tone(midi(n), 0.4, 'sin', 0.25))
# THE HIT: noise burst + 55 Hz thump + ceramic tick, ~ +10 dB over music
h = 11.66
add(h, noise(0.5, 100, 9000) * np.exp(-tt(0.5) * 9) * 1.0, 0.9)
add(h, np.sin(2 * np.pi * (55 + 90 * np.exp(-tt(0.8) * 14)) * tt(0.8)) * np.exp(-tt(0.8) * 4), 1.0)
add(h + 0.02, tone(2400, 0.12, 'sin', 0.5, 0.0005) * np.exp(-tt(0.12) * 30), 0.8)
for k, dt in enumerate([0.15, 0.27, 0.42]): add(h + dt, noise(0.05, 1500, 8000) * np.exp(-tt(0.05) * 70), 0.5)   # crack ticks
# lid pops, glug, brain swell
add(12.3, np.sin(2 * np.pi * (200 + 700 * tt(0.25) / 0.25) * tt(0.25)) * np.exp(-tt(0.25) * 8), 0.45)
for k in range(8): add(12.5 + k * 0.17, np.sin(2 * np.pi * (180 + 90 * (k % 3)) * tt(0.14) * (1 + tt(0.14) * 3)) * np.exp(-tt(0.14) * 22), 0.35)
# dream: detuned warbling pad + rising arps + eye blips
t = tt(10.8); pad = np.zeros_like(t)
for k, f in enumerate([midi(48), midi(55), midi(60), midi(63), midi(70)]):
    fm = f * (1 + 0.004 * k) ; pad += np.sin(2 * np.pi * fm * t + 2.5 * np.sin(2 * np.pi * (0.2 + 0.07 * k) * t) * (1 + t / 4))
pad *= np.minimum(t / 1.2, 1) * np.minimum((10.8 - t) / 1.0, 1) * 0.07
add(13.2, pad)
for i in range(44):
    tm = 14.3 + i * 0.2; n = [72, 76, 79, 83, 84, 88][i % 6] + (i // 6) * 0
    add(tm, tone(midi(n), 0.16, 'sin', 0.12, 0.001) * (1 + 0.5 * np.sin(2 * np.pi * 8 * tt(0.16))), 1)
for tm in (15.6, 17.6, 20.0, 22.2): add(tm, noise(0.4, 400, 4000) * np.linspace(0, 1, int(0.4 * SR)) * np.linspace(1, 0, int(0.4 * SR)), 0.3)
# back to dinner 24: whoosh, happy resolve, ding, tape rip
add(23.6, noise(0.6, 200, 5000) * np.linspace(0, 1, int(0.6 * SR)), 0.35)
_dst[0] = mus; jaunty(24.0, 29.9, 55); _dst[0] = out
add(25.1, tone(midi(88), 0.9, 'sin', 0.35, 0.001, 0.9) + tone(midi(95), 0.9, 'sin', 0.2, 0.001, 0.9))
add(24.45, noise(0.3, 1500, 7000) * np.exp(-tt(0.3) * 7), 0.25)
for k, n in enumerate([60, 64, 67, 72]): add(29.2 + k * 0.1, tone(midi(n), 1.2, 'tri', 0.14, 0.01, 1.2))
add(30.0, tone(midi(48), 1.5, 'sin', 0.2, 0.01, 1.5) + tone(midi(60), 1.5, 'sin', 0.12, 0.01, 1.5))
# duck the music into the hit (-12 dB from 10.2 s, silent from 11.66 s until 12.4 s), then mix under the effects
duck = np.ones(N, np.float32); tx = np.arange(N) / SR
duck *= np.interp(tx, [0, 10.2, 11.5, 11.66, 12.4, 13.0, 34], [1, 1, 0.25, 0.0, 0.0, 1, 1])
MUS_BUS = 1.6   # explicit music-bus gain; effects stay at their own gains, so the hit leads the music by ~12 dB RMS
stem = mus * duck * MUS_BUS; out += stem
# soft clip + normalise
out = np.tanh(out * 1.1); out *= 0.89 / np.abs(out).max()
fade = np.ones(N, np.float32); fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR)); out *= fade
def save(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
save(sys.argv[1], out)
if len(sys.argv) > 2: save(sys.argv[2], np.clip(stem * fade, -1, 1))   # music stem (same fade), for check_audio.py
