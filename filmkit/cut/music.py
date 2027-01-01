"""Code-made music bed: `python3 -m filmkit.cut.music FILM_DIR [--mux]`. Numpy only, seeded, so the same story gives the same bytes.
Reads FILM_DIR/story_resolved.json (fps, frames, beats: written by the vox-map build) and the optional story field
  "music": {"bpm": 96, "sections": [[beat_index, "calm"|"tense"|"tune"], ...]}   (default: "calm" from beat 0)
calm = major plucked arpeggio + soft pad; tense = minor + a drum pulse; tune = major with a small melody on top; the last beat fades out.
Writes out/music.wav (44.1 kHz mono 16-bit). With out/track.wav (the effects track) also out/mix.wav: music ducked ~6 dB where the
effects are loud, summed, peak-limited to <= -1 dBFS. --mux: out/film.mp4 + the mix (or music) -> out/final.mp4 (AAC 192k). The double
lowpass keeps AAC peaks under -1 dBFS; without it the encoder overshoots to 0 dB."""
import json, math, pathlib, subprocess, sys, wave
import numpy as np
from .. import env
from ..safeio import atomic_replace

SR, CEIL = 44100, 10 ** (-1 / 20)
MAJ = [[0, 4, 7, 12], [7, 11, 14, 19], [9, 12, 16, 21], [5, 9, 12, 17]]        # I V vi IV, semitones above the root
MIN = [[0, 3, 7, 12], [-2, 2, 5, 10], [-4, 0, 3, 8], [-5, -1, 2, 7]]           # i VII VI V
TUNE = [12, 16, 19, 16, 21, 19, 16, 14, 12, 16, 19, 24, 23, 19, 16, 12]        # quarter notes
hz = lambda s: 146.83 * 2 ** (s / 12)                                          # D3 + semitones

def pluck(f, dur, bright):
    t = np.arange(int(dur * SR)) / SR; y = sum(np.sin(2 * np.pi * f * h * t) * bright ** (h - 1) / h for h in range(1, 7))
    return y * np.exp(-t * 3.2) * np.minimum(1, t * 800)

def pad(f, dur):
    t = np.arange(int(dur * SR)) / SR; env = np.minimum(1, t / .8) * np.minimum(1, np.maximum(0, dur - t) / 1.2)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.003 * t) + .25 * np.sin(4 * np.pi * f * t)) * env

def drum(low, rng):
    t = np.arange(int(.35 * SR)) / SR
    return (np.sin(2 * np.pi * (58 if low else 92) * t * (1 + .6 * np.exp(-t * 30))) + .1 * rng.normal(0, 1, len(t)) * np.exp(-t * 40)) * np.exp(-t * 11)

def section_at(secs, beat_of_t):
    kind = "calm"
    for b, k in secs:
        if beat_of_t >= b: kind = k
    return kind

def compose(r, music=None):
    fps, frames, beats = r["fps"], r["frames"], r["beats"]; dur = frames / fps; n = int(round(dur * SR))
    if music is not None and not isinstance(music, dict): raise ValueError("music must be an object")
    m = music or {}; bpm = m.get("bpm", 96)
    if isinstance(bpm, bool) or not isinstance(bpm, (int, float)) or not math.isfinite(bpm) or not (0 < bpm <= 1000):
        raise ValueError(f"music bpm must be a finite number in (0, 1000], got {bpm!r}")
    step = 60 / bpm / 2
    secs = sorted((int(b), k) for b, k in m.get("sections", [[0, "calm"]]))
    for _, k in secs:
        if k not in ("calm", "tense", "tune"): raise ValueError(f"music section {k!r}: use calm, tense or tune")
    bt = [b / fps for b in beats]; kind_at = lambda t: section_at(secs, sum(1 for x in bt if x <= t + 1e-9) - 1)
    rng = np.random.default_rng(7); out = np.zeros(n + SR * 5)
    def put(y, t, g):
        i = int(t * SR); y = y[:max(0, len(out) - i)]; out[i:i + len(y)] += y * g
    cache = {}; note = lambda s, b: cache.setdefault((s, b), pluck(hz(s), 1.4, b))
    k, t, tune_t0 = 0, 0.2, None
    while t < dur - 0.5:
        kind = kind_at(t); tense = kind == "tense"; bar, st = divmod(k, 8); ch = (MIN if tense else MAJ)[bar % 4]
        if st == 0: put(pad(hz(ch[0] - 12), step * 8 + .6), t, .05 if tense else .035)
        if st in ((0, 2, 3, 5, 6) if tense else (0, 3, 4, 6)): put(note(ch[(st * 3) % 4], .35 if tense else .6), t, .16)
        if st == 0: put(note(ch[0] - 12, .3), t, .2)
        if tense and st in (0, 3, 4, 6): put(drum(st in (0, 4), rng), t, .22)
        if kind == "tune" and st % 2 == 0:
            tune_t0 = t if tune_t0 is None else tune_t0; put(note(TUNE[int(round((t - tune_t0) / (step * 2))) % len(TUNE)] + 12, .8), t, .13)
        if kind != "tune": tune_t0 = None
        k += 1; t += step
    y = out[:n]; end = beats[-1] / fps if beats else dur
    fade = np.clip((dur - np.arange(n) / SR) / max(.5, dur - end), 0, 1) if dur > end else np.ones(n)   # fade-out over the last beat
    y = y * np.minimum(1, np.arange(n) / (SR * .3)) * np.minimum(1, fade)
    return y / (np.abs(y).max() or 1) * 10 ** (-9 / 20)

def read(p):
    with wave.open(str(p)) as w:
        if w.getsampwidth() != 2: sys.exit(f"{p} is {8 * w.getsampwidth()}-bit, expected 16-bit")
        z = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32767
        return (z.reshape(-1, w.getnchannels()).mean(1) if w.getnchannels() > 1 else z), w.getframerate()

def write(p, y):
    with atomic_replace(p) as tmp:
        with wave.open(str(tmp), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())

def mix(y, fx):
    n = len(y); z = np.zeros(n); z[:min(n, len(fx))] = fx[:n]
    w = SR // 20; env = np.sqrt(np.convolve(z ** 2, np.ones(w) / w, "same"))       # 50 ms effects loudness
    duck = 1 - (1 - 10 ** (-6 / 20)) * np.clip(env / .05, 0, 1)                      # up to -6 dB under loud effects
    pad = (w - 1) // 2
    duck = np.convolve(np.pad(duck, (pad, w - 1 - pad), mode="edge"), np.ones(w) / w, "valid")
    m = y * duck + z
    return m * min(1, CEIL / (np.abs(m).max() or 1))                                 # sample peak <= -1 dBFS

def main(a):
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    try:
        d = pathlib.Path(a[0])
        if d.is_symlink(): raise ValueError(f"refusing a symlinked film dir: {d}")
        if (d / "out").is_symlink(): raise ValueError(f"refusing a symlinked out dir: {d / 'out'}")
        r = json.loads((d / "story_resolved.json").read_text()); (d / "out").mkdir(exist_ok=True)
        y = compose(r, r.get("music")); write(d / "out/music.wav", y); final = d / "out/music.wav"
        if (d / "out/track.wav").exists():
            fx, sr = read(d / "out/track.wav")
            if sr != SR: sys.exit(f"out/track.wav is {sr} Hz, expected {SR}")
            write(d / "out/mix.wav", mix(y, fx)); final = d / "out/mix.wav"
        print(f"{final.relative_to(d)} {len(y) / SR:.2f}s")
        if "--mux" in a:
            with atomic_replace(d / "out/final.mp4") as tmp:
                cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(d / "out/film.mp4"), "-i", str(final), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                       "-af", "lowpass=f=14000,lowpass=f=14000", "-c:a", "aac", "-b:a", "192k", "-shortest", str(tmp)]
                subprocess.run(cmd, check=True, env=env.clean_env()); print("out/final.mp4")
    except (OSError, ValueError, KeyError, TypeError, RecursionError, ZeroDivisionError, OverflowError, wave.Error, EOFError, subprocess.CalledProcessError) as e: sys.exit(f"music: {e}")

if __name__ == "__main__":
    main(sys.argv[1:])
