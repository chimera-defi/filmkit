"""Cue-locked sound: place synth blips / wav samples at timeline cues -> 16-bit mono track.wav (stdlib only).
events: [{"cue":"hit","kind":"thud"|"chime"|"noise"|"wind"|"river"(sustained, needs dur)|"wav","file":"x.wav","gain":0.5,"dur":0.4,"offset":0.0}]"""
import math, random, struct, sys, wave
from .. import timeline
SR = 44100

def bed(kind, dur, seed=1):
    """sustained ambience: 'wind' (slow swell, low-passed noise) or 'river' (steadier, brighter hiss); fades in/out over 1 s"""
    n = int(SR * dur); r = random.Random(seed); lp = 0.0; k = 0.02 if kind == "wind" else 0.12; out = []
    for i in range(n):
        t = i / SR; lp += k * (r.uniform(-1, 1) - lp)
        sw = (0.6 + 0.4 * math.sin(2 * math.pi * 0.13 * t)) if kind == "wind" else 0.8
        out.append(lp * sw * min(1, t, dur - t) * (6 if kind == "wind" else 3))
    return out

def synth(kind, dur, seed=1):
    if kind in ("wind", "river"): return bed(kind, dur, seed)
    n = int(SR * dur); r = random.Random(seed); out = []
    for i in range(n):
        t = i / SR; env = math.exp(-5 * t / dur) * min(1, t * 200)
        if kind == "thud": v = math.sin(2 * math.pi * (110 - 60 * t / dur) * t)
        elif kind == "chime": v = math.sin(2 * math.pi * 880 * t) + .5 * math.sin(2 * math.pi * 1320 * t)
        else: v = r.uniform(-1, 1)
        out.append(v * env * .5)
    return out

def read_wav(path):
    with wave.open(str(path)) as w:
        ch, d = w.getnchannels(), w.readframes(w.getnframes())
        s = struct.unpack("<%dh" % (len(d) // 2), d)
        return [sum(s[i:i + ch]) / ch / 32768 for i in range(0, len(s), ch)]  # assumes 44.1k 16-bit

def mix(tl, events, base="."):
    buf = [0.0] * int(SR * tl["duration"])
    for e in events:
        s = read_wav(f"{base}/{e['file']}") if e["kind"] == "wav" else synth(e["kind"], e.get("dur", .4))
        o = int((timeline.cue(tl, e["cue"]) + e.get("offset", 0)) * SR); g = e.get("gain", 1)
        for i, v in enumerate(s):
            if 0 <= o + i < len(buf): buf[o + i] += v * g
    return buf

def write(buf, path):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 32767)) for v in buf))

if __name__ == "__main__":  # python -m filmkit.cut.audio timeline.json events.json out.wav
    if len(sys.argv) != 4:
        sys.exit("usage: python -m filmkit.cut.audio timeline.json events.json out.wav")
    import json
    write(mix(timeline.load(sys.argv[1]), json.load(open(sys.argv[2]))), sys.argv[3])
