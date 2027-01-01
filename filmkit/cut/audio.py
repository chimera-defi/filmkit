"""Cue-locked sound: place synth blips / wav samples at timeline cues -> 16-bit mono track.wav (stdlib only).
events: [{"cue":"hit","kind":"thud"|"chime"|"noise"|"slap"|"scratch"|"tick"|"scribble"|"whoosh"|"wind"|"river"(sustained, needs dur)|"wav","file":"x.wav","gain":0.5,"dur":0.4,"offset":0.0}]"""
import array, math, pathlib, random, struct, sys, wave
from .. import timeline
from ..safeio import atomic_replace
SR = 44100

def bed(kind, dur, seed=1):
    """sustained ambience: 'wind' (slow swell, low-passed noise) or 'river' (steadier, brighter hiss); fades in/out over 1 s"""
    n = int(SR * dur); r = random.Random(seed); lp = 0.0; k = 0.02 if kind == "wind" else 0.12; out = []
    for i in range(n):
        t = i / SR; lp += k * (r.uniform(-1, 1) - lp)
        sw = (0.6 + 0.4 * math.sin(2 * math.pi * 0.13 * t)) if kind == "wind" else 0.8
        out.append(lp * sw * min(1, t, dur - t) * (6 if kind == "wind" else 3))
    return out

def vox(kind, dur, seed=1):
    """vox-map paper sounds: slap (thump + paper burst), scratch/scribble (band-passed noise, fluttering), tick, whoosh"""
    n = int(SR * dur); r = random.Random(seed); a = b = 0.0; out = []
    for i in range(n):
        t = i / SR; x = r.uniform(-1, 1); p = t / dur; a += .35 * (x - a); b += .04 * (x - b)
        if kind == "slap": v = math.sin(2 * math.pi * (140 - 80 * p) * t) + .7 * (a - b) * math.exp(-30 * t); e = math.exp(-14 * p)
        elif kind == "tick": v = (a - b) * 2 + math.sin(2 * math.pi * 1800 * t); e = math.exp(-60 * t)
        elif kind == "whoosh":
            c = .02 + .3 * math.sin(math.pi * p); b += (c - .04) * (x - b); v = b * 2.2; e = math.sin(math.pi * p) ** 2
        else:  # scratch, scribble: wavering strokes
            f = 40 if kind == "scratch" else 9 + 6 * math.sin(2 * math.pi * 3 * t)
            v = (a - b) * 2.5 * (.55 + .45 * math.sin(2 * math.pi * f * t)); e = min(1, t * 80, (dur - t) * 40)
        out.append(v * e * .5)
    return out

def synth(kind, dur, seed=1):
    if kind in ("wind", "river"): return bed(kind, dur, seed)
    if kind in ("slap", "scratch", "tick", "scribble", "whoosh"): return vox(kind, dur, seed)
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
        ch, frames = w.getnchannels(), w.getnframes()
        if w.getsampwidth() != 2:
            raise ValueError(f"WAV must be 16-bit PCM: {path}")
        d = w.readframes(frames)
        if len(d) != frames * ch * w.getsampwidth():
            raise ValueError(f"truncated WAV data in {path}")
        s = struct.unpack("<%dh" % (len(d) // 2), d)
        return [sum(s[i:i + ch]) / ch / 32768 for i in range(0, len(s), ch)]  # assumes 44.1k 16-bit

def _wav_path(base, rel):
    if not isinstance(rel, str) or not rel:
        raise ValueError("wav event needs a relative file path inside the film")
    q = pathlib.PurePosixPath(rel)
    root = pathlib.Path(base).resolve()
    if q.is_absolute() or ".." in q.parts or "\\" in rel:
        raise ValueError(f"wav path must be inside the film: {rel}")
    p = (root / rel).resolve()
    if root not in p.parents:
        raise ValueError(f"wav path must be inside the film: {rel}")
    return p

def mix(tl, events, base="."):
    buf = [0.0] * int(SR * tl["duration"])
    for e in events:
        s = read_wav(_wav_path(base, e["file"])) if e["kind"] == "wav" else synth(e["kind"], e.get("dur", .4))
        o = int((timeline.cue(tl, e["cue"]) + e.get("offset", 0)) * SR); g = e.get("gain", 1)
        k = min(int(.01 * SR), len(s) // 2)   # 10 ms linear edge fades so placed samples never click
        n, b = len(s), buf
        lo, hi = max(0, -o), min(len(s), len(b) - o)
        for i in range(lo, hi):
            v = s[i]
            if i < k: v *= i / k
            elif i >= n - k: v *= (n - 1 - i) / k
            b[o + i] += v * g
    return buf

def write(buf, path):
    pk = max((abs(v) for v in buf if v == v), default=0)
    if pk > .98: buf = [v * .98 / pk for v in buf]   # scale the whole buffer, never hard-clamp
    with atomic_replace(path) as tmp:
        with wave.open(str(tmp), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(array.array("h", (32767 if v >= 1 or v != v else -32767 if v <= -1 else int(v * 32767) for v in buf)).tobytes())

if __name__ == "__main__":  # python -m filmkit.cut.audio timeline.json events.json out.wav
    if len(sys.argv) != 4:
        sys.exit("usage: python -m filmkit.cut.audio timeline.json events.json out.wav")
    import json
    try: write(mix(timeline.load(sys.argv[1]), json.load(open(sys.argv[2]))), sys.argv[3])
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, MemoryError, wave.Error, EOFError, struct.error) as e: sys.exit(f"audio: {e}")
