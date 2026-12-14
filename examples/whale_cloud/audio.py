"""Sound in code for the whale film: a calm bed, a boom on the breach and on the re-entry, a rising shimmer through the sun-to-moon turn.
python3 audio.py out.wav [--breach 0.648 --apex 5.350 --hit 10.072] [--dur 18]   (times in film seconds; numpy only)"""
import argparse, wave
import numpy as np
a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('--breach', type=float, default=0.648); a.add_argument('--apex', type=float, default=5.350)
a.add_argument('--hit', type=float, default=10.072); a.add_argument('--dur', type=float, default=18)
o = a.parse_args(); sr = 44100; n = int(o.dur * sr); t = np.arange(n) / sr; rng = np.random.default_rng(3)
env = lambda t0, att, dec: np.where(t < t0, 0, np.minimum((t - t0) / att, 1) * np.exp(-np.maximum(t - t0 - att, 0) / dec))
def lp(x, k):  # one-pole low-pass, k in (0,1)
    y = np.empty_like(x); s = 0.
    for i, v in enumerate(x): s += k * (v - s); y[i] = s
    return y
# bed: A minor pad that opens up as the sky turns, slow wind
night = np.clip((t - o.apex + 1) / 3, 0, 1)
pad = sum(np.sin(2 * np.pi * f * t + p) * g for f, p, g in [(110, 0, .5), (164.8, 1, .35), (220, 2, .3), (261.6, 3, .25), (329.6, 4, .2 * 1)]) * (.05 + .06 * night)
pad *= 1 + .15 * np.sin(2 * np.pi * .25 * t)
wind = lp(rng.standard_normal(n), .01) * 1.8 * (.6 + .4 * np.sin(2 * np.pi * .1 * t))
shim = sum(np.sin(2 * np.pi * f * t) * env(o.apex - .8, 2.0, 2.5) for f in (880, 1318.5, 1760, 2637)) * .012   # the turn: sun to moon
def boom(t0, f0, gain, tail):
    e = env(t0, .004, tail); fr = f0 * np.exp(-np.maximum(t - t0, 0) * 5) + 28
    ph = 2 * np.pi * np.cumsum(fr) / sr; sp = lp(rng.standard_normal(n), .08) * env(t0, .003, tail * .7) * 1.4
    return gain * (np.sin(ph) * e + sp)
sw = lp(rng.standard_normal(n), .04) * np.exp(-((t - o.breach - .5) / .5) ** 2) * .5    # whoosh of the leap
x = pad + wind * .35 + shim + boom(o.breach, 95, .9, .9) + sw + boom(o.hit, 80, 1.0, 1.1) + .5 * boom(o.hit + .35, 60, .5, .8)
x *= np.clip(t / .3, 0, 1) * np.clip((o.dur - t) / 1.5, 0, 1)
x = np.tanh(x * 1.1) * .85; x = np.stack([x, np.roll(x, 40)], 1)
with wave.open(o.out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes())
