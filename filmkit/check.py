#!/usr/bin/env python3
"""Fast CLI pre-ship check: python3 -m filmkit.check <mp4> [--style steel] [--dir <example_dir>].
Note: when --dir is given, executes <example_dir>/verify_math.py if present."""
import argparse, json, math, os, pathlib, re, subprocess, sys


def _run(cmd, timeout=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", f"timed out after {timeout}s")


def _fps(rate):
    rate = str(rate).strip().rstrip(",") if rate is not None else ""
    if not rate or rate == "0/0":
        return 0.0
    try:
        if "/" in rate:
            a, b = rate.split("/", 1)
            return float(a) / float(b) if float(b) else 0.0
        return float(rate)
    except (TypeError, ValueError, ZeroDivisionError):
        return 0.0


def _int(v):
    try:
        return int(str(v).strip().rstrip(","))
    except (TypeError, ValueError):
        return 0


def _frame_stats(mp4, t=0.0, dur=None):
    """Return (mean_luma, std_luma) of decoded gray8 frame at timestamp t."""
    if dur is not None:
        t = min(t, max(0.0, dur - 0.1))
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(mp4),
           "-frames:v", "1", "-vf", "scale=160:-1,format=gray", "-f", "rawvideo", "-"]
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return None, None
    if p.returncode != 0 or not p.stdout:
        return None, None
    data = p.stdout
    n = len(data)
    mean = sum(data) / n
    var = sum((b - mean) ** 2 for b in data) / n
    return mean, math.sqrt(var)


def _ebur128_lufs(mp4):
    p = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4),
              "-af", "ebur128=framelog=quiet", "-f", "null", "-"], timeout=120)
    m = re.findall(r"^\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", p.stderr, re.M)
    return float(m[-1]) if m else None


def check_mp4(mp4, style=None, ex_dir=None):
    results = []
    def rec(name, ok, detail):
        results.append((name, bool(ok), detail))

    mp4 = pathlib.Path(mp4)
    if not mp4.is_file():
        rec("file", False, f"not found: {mp4}")
        return results

    p = _run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4)], timeout=60)
    if p.returncode != 0:
        rec("ffprobe", False, p.stderr.strip() or "ffprobe failed")
        return results
    try:
        info = json.loads(p.stdout)
        if not isinstance(info, dict):
            raise ValueError("expected a JSON object")
        streams = info.get("streams") or []
        if not isinstance(streams, list):
            raise ValueError("streams is not a list")
        if any(not isinstance(s, dict) for s in streams):
            raise ValueError("streams entries must be objects")
        fmt = info.get("format")
        if fmt is None: fmt = {}
        if not isinstance(fmt, dict):
            raise ValueError("format is not an object")
    except (json.JSONDecodeError, ValueError) as e:
        rec("ffprobe", False, f"invalid JSON: {e}")
        return results
    vs = next((s for s in streams if s.get("codec_type") == "video"), None)
    aus = next((s for s in streams if s.get("codec_type") == "audio"), None)
    def _dur(v):
        try: return float(str(v).strip().rstrip(","))
        except (TypeError, ValueError): return 0.0
    dur = _dur(fmt.get("duration")) or _dur(vs and vs.get("duration"))

    rec("duration", dur > 0, f"{dur:.2f}s")
    if vs:
        fps = _fps(vs.get("r_frame_rate") or vs.get("avg_frame_rate"))
        v_ok = vs.get("codec_name") == "h264" and vs.get("pix_fmt") == "yuv420p" and abs(fps - 30.0) < 0.1
        rec("video", v_ok, f"{vs.get('codec_name')} {vs.get('pix_fmt')} {fps:.2f}fps {vs.get('width')}x{vs.get('height')}")
    else:
        rec("video", False, "no video stream")

    if aus:
        sr = _int(aus.get("sample_rate"))
        ch = _int(aus.get("channels"))
        a_ok = aus.get("codec_name") == "aac" and sr == 48000 and ch == 2
        rec("audio", a_ok, f"{aus.get('codec_name')} {sr}Hz {ch}ch")
    else:
        rec("audio", False, "no audio stream")

    m0, s0 = _frame_stats(mp4, 0.0, dur=dur)
    rec("frame0", s0 is not None and s0 > 5.0,
        f"mean={m0:.1f} std={s0:.1f}" if s0 is not None else "decode failed")

    if style == "steel":
        t_chk = min(2.0, max(0.0, dur - 0.1)) if dur > 0 else 0.0
        m2, s2 = _frame_stats(mp4, t_chk, dur=dur)
        rec("steel_luma", m2 is not None and m2 < 95.0,
            f"t={t_chk:.1f}s AvgLuma={m2:.1f} (<95)" if m2 is not None else "decode failed")

    lufs = _ebur128_lufs(mp4)
    rec("loudness", lufs is not None and -18.0 <= lufs <= -14.0,
        f"{lufs:.1f} LUFS (target -16.0 ±2.0)" if lufs is not None else "ebur128 parse failed")

    if ex_dir:
        d = pathlib.Path(ex_dir)
        vm = d / "verify_math.py"
        if vm.is_file():
            r = _run([sys.executable, str(vm)], timeout=120)
            rec("verify_math", r.returncode == 0,
                (r.stdout.strip() or r.stderr.strip() or "ok").splitlines()[-1])
        mk = d / "make.py"
        if mk.is_file():
            src = mk.read_text()
            bad_sym = bool(re.search(r"symlink\s*\([^)]*['\"]\.\./", src)) and "relpath" not in src
            rec("make_symlinks", not bad_sym, "uses relpath" if not bad_sym else "hardcoded ../ symlink without relpath")
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description="FilmKit fast pre-ship check")
    ap.add_argument("mp4", help="Rendered MP4 to verify")
    ap.add_argument("--style", choices=["steel"], help="Optional style luma check")
    ap.add_argument("--dir", dest="ex_dir", help="Optional example directory (verify_math.py, make.py)")
    a = ap.parse_args(argv)
    res = check_mp4(a.mp4, style=a.style, ex_dir=a.ex_dir)
    ok = True
    for name, passed, detail in res:
        ok = ok and passed
        print(f"[{'PASS' if passed else 'FAIL'}] {name:14s} {detail}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
