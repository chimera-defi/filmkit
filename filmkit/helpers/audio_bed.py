#!/usr/bin/env python3
"""Shared procedural beat-locked soundtrack generator ($0, numpy + wave + two-pass ffmpeg loudnorm to -16.0 LUFS).
CLI: python3 -m filmkit.helpers.audio_bed schedule.json out.wav [--seed 42] [--lufs -16.0] [--no-loudnorm]
API: from filmkit.helpers.audio_bed import render_bed, loudnorm_wav
"""
import argparse, json, os, re, subprocess, sys, tempfile, wave
import numpy as np
from .. import env
from ..safeio import atomic_replace

SR = 48000
PENT = [0, 3, 5, 7, 10, 12]
PAT = [0, None, 2, None, 3, 2, None, 4, 3, None, 2, 0, None, 1, 2, None]
_db = lambda x: 10.0 ** (x / 20.0)
_tt = lambda d: np.arange(max(1, int(round(d * SR)))) / SR

def _lp(x, fc):
    tau = SR / (2.0 * np.pi * fc)
    h = np.exp(-np.arange(int(6 * tau) + 1) / tau)
    return np.convolve(x, h / h.sum())[:len(x)]

def _put(buf, t, sig, gain=1.0):
    i = int(round(t * SR))
    if 0 <= i < len(buf):
        s = sig[:len(buf) - i]
        buf[i:i + len(s)] += gain * s

def _kick():
    t = _tt(0.30)
    return np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.09)

def _hat(rng, d=0.04):
    n = rng.standard_normal(int(d * SR))
    return (n - _lp(n, 7000)) * np.exp(-_tt(d) / (d / 4))

def _pop(rng, f):
    t = _tt(0.16)
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.045) + _lp(rng.standard_normal(len(t)), 3200) * np.exp(-t / 0.01) * 0.6

def _snap(rng, f=520):
    t, n = _tt(0.12), rng.standard_normal(int(0.12 * SR))
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.03) + (n - _lp(n, 2400)) * np.exp(-t / 0.012) * 0.55

def _pluck(f, d=0.32):
    t = _tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t * 300) * np.exp(-t / 0.11)

def _boom(rng):
    t = _tt(0.75)
    return (np.sin(2 * np.pi * np.cumsum(30 + 95 * np.exp(-t / 0.08)) / SR) * np.exp(-t / 0.24)
            + _lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.03) * 0.75)

def loudnorm_wav(in_wav, out_wav, lufs=-16.0, tp=-1.5, lra=7.0):
    """Compress/limit + two-pass ffmpeg loudnorm to target integrated LUFS."""
    ln = f"I={lufs}:TP={tp}:LRA={lra}"
    comp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    try:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", in_wav, "-af",
                        "acompressor=threshold=-26dB:ratio=4:attack=3:release=120:makeup=6,alimiter=limit=0.5:level=0", comp], check=True, env=env.clean_env())
        p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", comp, "-af", f"loudnorm={ln}:print_format=json", "-f", "null", "-"],
                            capture_output=True, text=True, check=True, env=env.clean_env())
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
        if not m:
            raise RuntimeError("loudnorm pass-1 JSON missing")
        d = json.loads(m.group(0))
        af = (f"loudnorm={ln}:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:"
              f"measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true,aresample={SR}")
        with atomic_replace(out_wav) as tmp:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", comp, "-af", af, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", str(tmp)], check=True, env=env.clean_env())
    finally:
        if os.path.exists(comp):
            os.remove(comp)

def render_bed(sch, out_wav, seed=42, booms=None, snaps=None, lufs=-16.0, normalize=True):
    """Synthesize beat-locked stereo WAV from schedule dict {shots, bpm, dur, end}."""
    rng, shots, dur = np.random.default_rng(seed), sch["shots"], float(sch["dur"])
    end, beat, n = float(sch.get("end", dur)), 60.0 / float(sch.get("bpm", 120)), int(round(dur * SR))
    booms = booms if booms is not None else sch.get("booms", {})
    snaps = snaps if snaps is not None else sch.get("snaps", {})
    bed, bass, lead, hats, slaps = (np.zeros(n) for _ in range(5))
    lvl = lambda t: 0 if t < 2.0 else 1 if t < min(9.0, end * 0.35) else 2 if t < end - 2.5 else 1
    for b in range(int(end / beat) + 1):
        t = b * beat
        if t < end - 0.2:
            _put(bed, t, _kick(), 0.28)
            if lvl(t) >= 1:
                _put(hats, t + beat / 2, _hat(rng), 0.11)
    for e in range(int(end / (beat / 2)) + 1):
        t, k = e * beat / 2, PAT[e % 16]
        if k is None or t >= end - 0.3:
            continue
        f = 55.0 * 2 ** (PENT[k] / 12.0)
        if lvl(t) >= 2:
            tn = _tt(0.20)
            _put(bass, t, (0.6 * np.sin(2 * np.pi * f * tn) + 0.4 * (2 * ((f * tn) % 1) - 1)) * np.minimum(1, tn * 200) * np.exp(-tn / 0.2), 0.18)
        if lvl(t) >= 1:
            _put(lead, t, _pluck(f * 4), 0.09)
    bass, duck, dl = _lp(bass, 400), np.ones(n), np.exp(-_tt(0.14) / 0.055)
    dc = 1.0 - (1.0 - _db(-7)) * dl / dl[0]
    def duck_at(t):
        i = int(round(t * SR))
        if 0 <= i < n:
            seg = duck[i:i + len(dc)]; np.minimum(seg, dc[:len(seg)], out=seg)
    for k, sh in enumerate(shots):
        t0, sid = float(sh["s"]), sh["id"]
        _put(slaps, t0, _pop(rng, 190 + 18 * k), 0.55); duck_at(t0)
        for dt in (snaps.get(sid) or []):
            _put(slaps, t0 + float(dt), _snap(rng, 440 + 60 * k), 0.52)
        if sid in booms:
            for dt in ([booms[sid]] if isinstance(booms[sid], (int, float)) else booms[sid]):
                _put(slaps, t0 + float(dt), _boom(rng), 1.65); duck_at(t0 + float(dt))
    if not booms and shots:
        _put(slaps, float(shots[0]["s"]), _boom(rng), 1.45)
    mix = (bed + hats + bass + lead) * duck + slaps
    g, i0 = np.ones(n), max(0, int((end - 0.4) * SR))
    i1 = min(n, i0 + int(1.8 * SR))
    if i1 > i0:
        g[i0:i1] = np.linspace(1, 0, i1 - i0) ** 2
    g[i1:] = 0; mix *= g
    if dur > end + 0.1:
        tp, a = _tt(dur - end), int(end * SR)
        pad = (np.sin(2 * np.pi * 220 * tp) + np.sin(2 * np.pi * 330 * tp)) * 0.5 * np.minimum(1, tp / 0.45) * np.clip((dur - end - tp) / (dur - end), 0, 1) * _db(-26)
        mix[a:a + len(pad)] += pad[:max(0, n - a)]
    L, R, d = mix.copy(), mix.copy(), int(0.0006 * SR)
    R[d:] = 0.85 * mix[d:] + 0.15 * hats[:-d]
    pk = max(abs(L).max(), abs(R).max(), 1e-9); L, R = L / pk, R / pk
    sl = lambda x: np.where(abs(x) < 0.7, x, np.sign(x) * (0.7 + 0.3 * np.tanh((abs(x) - 0.7) / 0.3)))
    L, R = sl(L), sl(R); sc = _db(-1.5) / max(abs(L).max(), abs(R).max(), 1e-9)
    def write_wav(path):
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.stack([L * sc, R * sc], 1) * 32767).astype("<i2").tobytes())
    if normalize:
        raw = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
        try:
            write_wav(raw)
            loudnorm_wav(raw, out_wav, lufs=lufs)
        finally:
            if os.path.exists(raw):
                os.remove(raw)
    else:
        with atomic_replace(out_wav) as tmp:
            write_wav(str(tmp))
    return out_wav

def main(argv=None):
    ap = argparse.ArgumentParser(description="Beat-locked procedural soundtrack generator ($0)")
    ap.add_argument("schedule"); ap.add_argument("out_wav")
    ap.add_argument("--seed", type=int, default=42); ap.add_argument("--lufs", type=float, default=-16.0)
    ap.add_argument("--no-loudnorm", action="store_true")
    a = ap.parse_args(argv)
    try:
        sch = json.load(open(a.schedule))
        render_bed(sch, a.out_wav, seed=a.seed, lufs=a.lufs, normalize=not a.no_loudnorm)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, RuntimeError) as e: sys.exit(f"audio_bed: {e}")
    print(f"wrote {a.out_wav} ({sch['dur']}s, {'raw' if a.no_loudnorm else f'{a.lufs} LUFS'})")

if __name__ == "__main__":
    main()
