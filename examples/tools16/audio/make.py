#!/usr/bin/env python3
"""Sound for the tools16 film: bed, peel rasp, landing tack, pull-back sweep, settle note. Pure numpy, seeded, no samples.
usage: make.py landings.json out.wav   (landings.json: {"peels":[s...],"lands":[s...],"pull":s,"line":s,"dur":s})"""
import json, sys, wave
import numpy as np
SR = 48000
rng = np.random.default_rng(1205)

def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)

def lp(x, k):  # one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc); y[i] = acc
    return y

def tack(n=int(.5 * SR)):  # vinyl on steel: short low thud + tick
    t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * (95 * np.exp(-t * 18) + 48) * t) * env(n, .002, .09)
    tick = lp(rng.standard_normal(n), .35) * env(n, .0005, .012) * .55
    return (thud * .9 + tick)

def rasp(n=int(.9 * SR)):  # paper peel: band noise with a rising amplitude then cut
    t = np.arange(n) / SR
    x = rng.standard_normal(n); x = x - lp(x, .04); x = lp(x, .5)
    a = (t / t[-1]) ** 1.5 * np.exp(-((t - t[-1]) / .08) ** 2 * (t > t[-1] * .9))
    return x * a * .22

def main(spec, out):
    dur = spec["dur"]; N = int(dur * SR); mix = np.zeros(N)
    t = np.arange(N) / SR
    bed = (np.sin(2 * np.pi * 55 * t) * .5 + np.sin(2 * np.pi * 82.5 * t + 1) * .25) * (.5 + .5 * np.sin(2 * np.pi * t / 11))
    air = lp(rng.standard_normal(N), .03) * 3.0
    bed = (bed * .5 + air * .25) * .22
    duck = np.ones(N)
    def put(x, at, g=1.0):
        i = int(at * SR)
        if i < 0 or i >= N: return
        j = min(N, i + len(x)); mix[i:j] += x[:j - i] * g
    for at in spec["lands"]:
        put(tack(), at, 1.0)
        i = int(at * SR); j = min(N, i + int(.25 * SR))
        duck[i:j] = np.minimum(duck[i:j], .45)
    for at in spec["peels"]: put(rasp(), at - 0.85)
    # pull-back sweep
    sw = int(3.6 * SR); ts = np.arange(sw) / SR
    f = 120 * (2 ** (ts / 3.6 * 2.2))
    sweep = np.sin(2 * np.pi * np.cumsum(f) / SR) * (ts / 3.6) ** 2 * .10
    put(sweep, spec["pull"])
    # settle note at the line
    nn = int(2.4 * SR); tn = np.arange(nn) / SR
    note = (np.sin(2 * np.pi * 220 * tn) + .4 * np.sin(2 * np.pi * 440 * tn)) * env(nn, .01, .9) * .16
    put(note, spec["line"])
    out_sig = bed * duck + mix
    fade = np.minimum(1, (dur - t) / 0.8); out_sig *= fade
    out_sig = np.tanh(out_sig * 1.4) / np.tanh(1.4)
    pk = np.max(np.abs(out_sig)); out_sig = out_sig / pk * 0.89
    pcm = (out_sig * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

if __name__ == "__main__":
    main(json.load(open(sys.argv[1])), sys.argv[2])
