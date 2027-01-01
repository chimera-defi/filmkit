"""Loudness: measure integrated LUFS + true peak, normalise a wav to -16 LUFS / -1.5 dBTP (idea from makevoid/claude-make-an-anime, MIT)."""
import math, re, subprocess, sys
from ..safeio import atomic_replace
from .. import env

def levels(path):
    """Return integrated LUFS (None below the gate) and true peak dBFS, even for short clips."""
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, env=env.clean_env())
    if r.returncode or "Summary:" not in r.stderr: raise RuntimeError(f"loudness unreadable: ffmpeg exit {r.returncode}: {r.stderr.strip()[-200:]}")
    s = r.stderr[r.stderr.rfind("Summary:"):]
    i, tp = re.search(r"I:\s+(-?[\d.]+|-inf)\s+LUFS", s), re.search(r"Peak:\s+(-?[\d.]+|-inf)\s+dBFS", s)
    if not i or not tp: raise RuntimeError("loudness unreadable: no I/Peak in ffmpeg summary")
    integrated = float(i.group(1))
    return (integrated if integrated > -70 else None), float(tp.group(1))

def measure(path):
    """Return (LUFS, true peak) or None when integrated loudness is unavailable."""
    integrated, peak = levels(path)
    return None if integrated is None else (integrated, peak)

def _num(v, name):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f"loud: {name} must be a finite number")
    try: ok = math.isfinite(v)
    except OverflowError: ok = False
    if not ok: raise ValueError(f"loud: {name} must be a finite number")
    return float(v)

def normalise(src, dst=None, I=-16, TP=-1.5):
    """loudnorm to a temp file, then replace dst (default src). None and untouched when silent. -ar is explicit: loudnorm upsamples to 192k"""
    I = _num(I, "I"); TP = _num(TP, "TP")
    integrated, peak = levels(src)
    if integrated is None and peak == float("-inf"): return None
    dst = str(dst or src)
    with atomic_replace(dst) as tmp:
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                            "-af", f"aformat=channel_layouts=mono,loudnorm=I={I}:TP={TP}:LRA=11",
                            "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(tmp)], capture_output=True, text=True, env=env.clean_env())
        if r.returncode: raise RuntimeError(r.stderr[-300:])
    return levels(dst)

if __name__ == "__main__":  # python -m filmkit.cut.loud in.wav [out.wav]
    if len(sys.argv) not in (2, 3): sys.exit("usage: python -m filmkit.cut.loud in.wav [out.wav]")
    try: m = normalise(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else None)
    except (OSError, RuntimeError, ValueError) as e: sys.exit(f"loud: {e}")
    print("silent" if m is None else ("I below gate, " if m[0] is None else f"I {m[0]:.1f} LUFS, ") + f"TP {m[1]:.1f} dBFS")
