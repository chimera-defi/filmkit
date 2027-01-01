#!/usr/bin/env python3
"""Fast CLI pre-ship check: python3 -m filmkit.check <mp4> [--style steel] [--dir <example_dir>]
[--timeline FILM/timeline.json] [--fps N] [--size WxH] [--audio-rate HZ] [--audio-channels N].
Defaults: 30 fps, 48000 Hz, 2 channels; size is checked only when given.
Note: when --dir is given, executes <example_dir>/verify_math.py if present."""
import argparse, json, math, pathlib, re, subprocess, sys
from . import env


def _run(cmd, timeout=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env.clean_env())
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
        p = subprocess.run(cmd, capture_output=True, timeout=60, env=env.clean_env())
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


def _parse_probe_json(stdout):
    info = json.loads(stdout)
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
    return info, streams, fmt


def _dur(v):
    try:
        x = float(str(v).strip().rstrip(","))
        return x if math.isfinite(x) else 0.0
    except (TypeError, ValueError): return 0.0


def _finite(v, name):
    x = float(v)
    if not math.isfinite(x):
        raise ValueError(f"{name} must be finite")
    return x


def probe(path):
    """Return ffprobe facts for path plus the read video frame count; None on error."""
    p = _run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-count_frames", "-of", "json", str(path)], timeout=120)
    if p.returncode != 0:
        return None
    try:
        info, streams, fmt = _parse_probe_json(p.stdout)
    except (json.JSONDecodeError, ValueError, TypeError):
        return None
    vs = next((s for s in streams if s.get("codec_type") == "video"), None)
    aus = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = _dur(fmt.get("duration")) or _dur(vs and vs.get("duration"))
    return {
        "duration": dur,
        "fps": (_fps(vs.get("r_frame_rate")) or _fps(vs.get("avg_frame_rate"))) if vs else 0.0,
        "width": _int(vs.get("width")) if vs else 0,
        "height": _int(vs.get("height")) if vs else 0,
        "video_codec": vs.get("codec_name") if vs else None,
        "pix_fmt": vs.get("pix_fmt") if vs else None,
        "audio_codec": aus.get("codec_name") if aus else None,
        "sample_rate": _int(aus.get("sample_rate")) if aus else 0,
        "channels": _int(aus.get("channels")) if aus else 0,
        "frames": _int(vs.get("nb_read_frames") or vs.get("nb_read_packets")) if vs else 0,
        "info": info,
    }


def check_mp4(mp4, style=None, ex_dir=None, fps=None, w=None, h=None,
              audio_rate=None, audio_channels=None, timeline=None):
    results = []
    def rec(name, ok, detail):
        results.append((name, bool(ok), detail))

    if timeline is not None:
        try:
            tl = timeline if isinstance(timeline, dict) else json.loads(pathlib.Path(timeline).read_text())
            if not isinstance(tl, dict):
                raise ValueError("timeline must be a JSON object")
            if fps is None and tl.get("fps") is not None:
                fps = _finite(tl["fps"], "fps")
            if w is None and tl.get("w") is not None:
                w = int(tl["w"])
            if h is None and tl.get("h") is not None:
                h = int(tl["h"])
        except (OSError, json.JSONDecodeError, ValueError, TypeError, OverflowError, RecursionError) as e:
            rec("timeline", False, f"cannot read timeline: {e}")
            return results
    try:
        exp_fps = 30.0 if fps is None else _finite(fps, "fps")
    except (TypeError, ValueError, OverflowError) as e:
        rec("fps", False, f"invalid fps: {e}")
        return results
    exp_rate = 48000 if audio_rate is None else int(audio_rate)
    exp_ch = 2 if audio_channels is None else int(audio_channels)

    mp4 = pathlib.Path(mp4)
    if not mp4.is_file():
        rec("file", False, f"not found: {mp4}")
        return results

    p = _run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-count_frames", "-of", "json", str(mp4)], timeout=120)
    if p.returncode != 0:
        rec("ffprobe", False, p.stderr.strip() or "ffprobe failed")
        return results
    try:
        info, streams, fmt = _parse_probe_json(p.stdout)
    except (json.JSONDecodeError, ValueError) as e:
        rec("ffprobe", False, f"invalid JSON: {e}")
        return results
    vs = next((s for s in streams if s.get("codec_type") == "video"), None)
    aus = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = _dur(fmt.get("duration")) or _dur(vs and vs.get("duration"))
    vdur = _dur(vs and vs.get("duration")) or dur

    rec("duration", dur > 0, f"{dur:.2f}s")
    if vs:
        vfps = _fps(vs.get("r_frame_rate")) or _fps(vs.get("avg_frame_rate"))
        v_ok = (vs.get("codec_name") == "h264" and vs.get("pix_fmt") == "yuv420p"
                and abs(vfps - exp_fps) < 0.1)
        if w is not None and h is not None:
            v_ok = v_ok and _int(vs.get("width")) == int(w) and _int(vs.get("height")) == int(h)
        rec("video", v_ok, f"{vs.get('codec_name')} {vs.get('pix_fmt')} {vfps:.2f}fps {vs.get('width')}x{vs.get('height')}")
        nf = _int(vs.get("nb_read_frames") or vs.get("nb_read_packets"))
        expected = round(vdur * exp_fps)
        rec("frames", vdur > 0 and nf == expected, f"{nf} frames (expected {expected} at {exp_fps:g}fps)")
    else:
        rec("video", False, "no video stream")

    if aus:
        sr = _int(aus.get("sample_rate"))
        ch = _int(aus.get("channels"))
        a_ok = aus.get("codec_name") == "aac" and sr == exp_rate and ch == exp_ch
        rec("audio", a_ok, f"{aus.get('codec_name')} {sr}Hz {ch}ch")
    else:
        rec("audio", False, "no audio stream")

    m0, s0 = _frame_stats(mp4, 0.0, dur=vdur)
    rec("frame0", s0 is not None and s0 > 5.0,
        f"mean={m0:.1f} std={s0:.1f}" if s0 is not None else "decode failed")

    if style == "steel":
        t_chk = min(2.0, max(0.0, vdur - 0.1)) if vdur > 0 else 0.0
        m2, _ = _frame_stats(mp4, t_chk, dur=vdur)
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


def _size(text):
    m = re.fullmatch(r"(\d+)x(\d+)", str(text).strip())
    if not m:
        raise argparse.ArgumentTypeError("expected WIDTHxHEIGHT, e.g. 1920x1080")
    return int(m.group(1)), int(m.group(2))


def shot_holds(timeline):
    """Warnings (printed, never failing the check): a shot longer than 12 s holds its camera framing that long (24 Dec review)."""
    try:
        tl = timeline if isinstance(timeline, dict) else json.loads(pathlib.Path(timeline).read_text())
        if not isinstance(tl, dict): raise ValueError("timeline must be an object")
        out = []
        for s in tl.get("shots") or []:
            if not isinstance(s, dict): continue
            a, b, dur = s.get("start"), s.get("end"), s.get("dur")
            try:
                if dur is None and isinstance(a, (int, float)) and isinstance(b, (int, float)): dur = float(b) - float(a)
                if dur is not None: dur = float(dur)
            except (TypeError, ValueError): dur = None
            if dur is not None and dur > 12:
                out.append(f"shot {s.get('id')} holds its framing {dur:g} s (>12 s)")
        return out
    except (OSError, ValueError, TypeError, json.JSONDecodeError, RecursionError, OverflowError):
        return []


def main(argv=None):
    ap = argparse.ArgumentParser(description="FilmKit fast pre-ship check")
    ap.add_argument("mp4", help="Rendered MP4 to verify")
    ap.add_argument("--style", choices=["steel"], help="Optional style luma check")
    ap.add_argument("--dir", dest="ex_dir", help="Optional example directory (verify_math.py, make.py)")
    ap.add_argument("--timeline", help="timeline.json to take fps and width/height from")
    ap.add_argument("--fps", type=float, help="Expected frame rate (default 30)")
    ap.add_argument("--size", type=_size, help="Expected WIDTHxHEIGHT")
    ap.add_argument("--audio-rate", type=int, help="Expected audio sample rate (default 48000)")
    ap.add_argument("--audio-channels", type=int, help="Expected audio channels (default 2)")
    a = ap.parse_args(argv)
    w, h = a.size if a.size else (None, None)
    res = check_mp4(a.mp4, style=a.style, ex_dir=a.ex_dir, timeline=a.timeline,
                    fps=a.fps, w=w, h=h, audio_rate=a.audio_rate, audio_channels=a.audio_channels)
    ok = True
    for name, passed, detail in res:
        ok = ok and passed
        print(f"[{'PASS' if passed else 'FAIL'}] {name:14s} {detail}")
    if a.timeline:
        for w in shot_holds(a.timeline):
            print(f"[warn] {w}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()


def main_facts(argv=None):
    """One-line summary of a video: duration, size, fps, frames, MB, loudness/peak or no audio."""
    ap = argparse.ArgumentParser(prog="filmkit facts", description="One-line facts about a video.")
    ap.add_argument("video")
    a = ap.parse_args(argv)
    p = pathlib.Path(a.video)
    try:
        if not p.is_file(): raise FileNotFoundError(f"video not found: {p}")
        info = probe(p)
        if info is None: raise RuntimeError(f"ffprobe could not read {p}")
        audio = "no audio"
        if info.get("audio_codec"):
            from .cut import loud
            m = loud.measure(p)
            audio = "silent" if m is None else f"{m[0]:.1f} LUFS, TP {m[1]:.1f} dBFS"
        mb = p.stat().st_size / (1024 * 1024)
        print(f"{info['duration']:.2f}s  {info['width']}x{info['height']}  {info['fps']:.3f} fps  "
              f"{info['frames']} frames  {mb:.2f} MB  {audio}")
    except (OSError, RuntimeError, ValueError) as e:
        print(f"facts: {e}", file=sys.stderr); return 2
    return 0
