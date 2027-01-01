"""Canonical render driver: `filmkit render FILM [--preset draft|final] [--where host|sandbox] [--res 960x540|1080p]`.

Draft: 540p fast canvas encode into out/draft/. Final: native resolution crf16 fast master,
cut/finish.sh look + two-pass loudnorm (-16 LUFS / TP -1.5) + AAC 192k, 720p copy and poster
into out/. Reuses timeline.py, canvas/render.sh, cut/audio.py, cut/loud.py, cut/finish.sh,
check.probe/check_mp4 and env.py.
"""
import argparse, dataclasses, json, math, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, time

from . import check, env, styles, timeline
from .cut import loud
from .safeio import atomic_replace, append_text, render_lock

RES_HEIGHTS = {"960x540": 540, "1080p": 1080}
MAX_DIM = 65535
MAX_FRAMES = 10_000_000
MAX_JOBS = 1024
SANDBOX_TARBALL_LIMIT = 3_000_000
SANDBOX_ART_LIMIT = 300_000
_SANDBOX_EXCLUDE_EXT = (
    "mp4", "mov", "m4v", "webm", "mkv", "avi",
    "wav", "mp3", "flac", "ogg", "aac",
    "blend", "glb", "gltf", "psd", "tif", "tiff", "zip", "tar", "gz",
)
_SANDBOX_CODE_EXT = {
    ".py", ".js", ".cjs", ".mjs", ".ts", ".json", ".md", ".txt", ".sh", ".bash",
    ".html", ".css", ".svg", ".toml", ".yaml", ".yml", ".cfg", ".ini",
}


class RenderError(RuntimeError):
    """A clear, user-facing render failure (bad film/spec, preflight error, or failed step)."""


@dataclasses.dataclass
class RenderSpec:
    film: pathlib.Path
    preset: str
    where: str
    engine: str
    jobs: int
    timeline: dict
    manifest: dict
    fps: float
    duration: float
    frames: int
    src_w: int
    src_h: int
    width: int
    height: int
    scale: float
    x264: str
    grade: str | None
    finish: bool
    title: str
    output_dir: pathlib.Path
    raw: pathlib.Path
    out: pathlib.Path
    final_720p: pathlib.Path | None
    poster: pathlib.Path | None
    track: pathlib.Path
    events: pathlib.Path
    log: pathlib.Path
    report: pathlib.Path
    checks: pathlib.Path
    timeline_errors: list[str] = dataclasses.field(default_factory=list)


_is_num = timeline.is_num


def _positive_int(v):
    """A positive whole number: ints and integral floats, as timeline.validate accepts (JSON 1920.0)."""
    return _is_num(v) and v > 0 and float(v).is_integer()


def _even(n, scale):
    return max(2, 2 * int(n * scale / 2 + 0.5))


def _scale_str(scale):
    return f"{scale:.8f}".rstrip("0").rstrip(".") or "0"


def _rel(path, film):
    try:
        return str(pathlib.Path(path).relative_to(film))
    except ValueError:
        return str(path)


def _read_json(path, what, errors="raise"):
    try:
        return json.loads(pathlib.Path(path).read_text())
    except FileNotFoundError:
        if errors == "raise":
            raise RenderError(f"missing {what}: {path}")
        return None
    except (OSError, UnicodeDecodeError, ValueError, RecursionError) as e:
        if errors == "raise":
            raise RenderError(f"cannot read {what} {path}: {e}")
        return None


def _audio_generator(film):
    """A film can generate out/track.wav from audio/events.json or its audio/make.sh script."""
    return (film / "audio" / "events.json").is_file() or (film / "audio" / "make.sh").is_file()


def _res_height(res):
    if res is None:
        return None
    key = str(res).strip().lower()
    if key not in RES_HEIGHTS:
        raise RenderError(f"unsupported --res {res!r}: use 960x540 or 1080p")
    return RES_HEIGHTS[key]


def _default_jobs():
    """Canvas pool jobs by default: capped at the CPU count, never more than the old 3."""
    return min(3, max(1, os.cpu_count() or 1))


def resolve_spec(film, preset="final", where="host", res=None, jobs=None, engine="auto"):
    """Resolve a film directory into a RenderSpec, validating arguments, timeline basics and paths."""
    if preset not in ("draft", "final"):
        raise RenderError(f"unsupported --preset {preset!r}: use draft or final")
    if where not in ("host", "sandbox"):
        raise RenderError(f"unsupported --where {where!r}: use host or sandbox")
    if engine not in ("auto", "canvas", "script"):
        raise RenderError(f"unsupported --engine {engine!r}: use auto, canvas or script")
    if jobs is None:
        jobs = _default_jobs()
    if isinstance(jobs, bool) or not isinstance(jobs, int) or jobs < 1 or jobs > MAX_JOBS:
        raise RenderError(f"jobs must be a positive integer up to {MAX_JOBS}, got {jobs!r}")

    film = pathlib.Path(film).resolve()
    if not film.is_dir():
        raise RenderError(f"film directory not found: {film}")
    tl = _read_json(film / "timeline.json", "timeline.json")
    if not isinstance(tl, dict):
        raise RenderError("timeline.json must be a JSON object")

    tl_errors = timeline.validate(tl, film, allow_missing_audio=_audio_generator(film))
    for k in ("w", "h", "fps", "shots"):
        if k not in tl:
            raise RenderError("invalid timeline: " + "; ".join(tl_errors or [f"missing '{k}'"]))
    for k in ("w", "h"):
        if not _positive_int(tl[k]):
            raise RenderError(f"invalid timeline: '{k}' must be a positive integer")
    if not (_is_num(tl["fps"]) and tl["fps"] > 0):
        raise RenderError("invalid timeline: 'fps' must be a positive number")
    shots = tl["shots"]
    if not isinstance(shots, list) or not shots:
        raise RenderError("invalid timeline: 'shots' must be a non-empty list")
    duration = tl.get("duration")
    if not (_is_num(duration) and duration > 0):
        last = shots[-1] if isinstance(shots[-1], dict) else {}
        duration = last.get("end")
        if not (_is_num(duration) and duration > 0):
            raise RenderError("invalid timeline: cannot determine a positive duration")

    manifest = {}
    mpath = film / "manifest.json"
    if mpath.exists():
        manifest = _read_json(mpath, "manifest.json")
        if not isinstance(manifest, dict):
            raise RenderError("manifest.json must be a JSON object")

    plan = _read_json(film / "plan.json", "plan.json", errors="quiet")
    if not isinstance(plan, dict):
        plan = {}

    draws = any(isinstance(s, dict) and s.get("draw") for s in shots)
    render_sh = film / "render.sh"
    if engine == "auto":
        if draws:
            engine = "canvas"
        elif render_sh.is_file():
            engine = "script"
        else:
            raise RenderError(
                "cannot choose a render engine: no shot has 'draw' and no render.sh exists; "
                "custom drivers are not supported by `filmkit render` (add a render.sh adapter)")
    if engine == "script" and not render_sh.is_file():
        raise RenderError(f"script engine needs {render_sh}")

    src_w, src_h = int(tl["w"]), int(tl["h"])
    if src_w > MAX_DIM or src_h > MAX_DIM:
        raise RenderError(f"invalid timeline: source dimensions {src_w}x{src_h} exceed {MAX_DIM}px")
    fps = float(tl["fps"])
    duration = float(duration)
    res_h = _res_height(res)
    if res_h is not None:
        target_h = res_h
    elif preset == "draft":
        target_h = 540
    else:
        target_h = src_h
    scale = target_h / float(src_h)
    if not math.isfinite(scale) or scale <= 0:
        raise RenderError(f"invalid scale {scale!r} from target height {target_h} and timeline height {src_h}")
    try:
        width, height = _even(src_w, scale), _even(src_h, scale)
    except (OverflowError, ValueError) as e:
        raise RenderError(f"invalid target dimensions from {src_w}x{src_h} at scale {scale:g}: {e}")
    if (width <= 0 or height <= 0 or width % 2 or height % 2
            or width > MAX_DIM or height > MAX_DIM):
        raise RenderError(f"invalid target dimensions {width}x{height}")
    frame_count = duration * fps
    if not math.isfinite(frame_count):
        raise RenderError("invalid timeline: duration * fps is not finite")
    if frame_count > MAX_FRAMES:
        raise RenderError(f"invalid timeline: {frame_count:g} frames exceeds {MAX_FRAMES}")
    frames = max(1 if duration > 0 else 0, int(frame_count + 0.5))

    look_name = plan.get("look")
    if look_name is not None and not isinstance(look_name, str):
        raise RenderError("invalid plan.json: 'look' must be a string")
    look = styles.look(look_name) or styles.look()
    grade = look.get("grade") if preset == "final" else None
    x264 = "-crf 16 -preset fast" if preset == "final" else "-crf 20 -preset fast"

    out_root = film / "out"
    if preset == "draft":
        d = out_root / "draft"
        out_dir = d
        raw, out, track = d / "raw.mp4", d / "draft.mp4", d / "track.wav"
        final_720p = poster = None
        log, report, checks_path = d / "renders.log", d / "REPORT.md", d / "checks.json"
    else:
        out_dir = out_root
        raw, out, track = out_root / "film.mp4", out_root / "final.mp4", out_root / "track.wav"
        final_720p, poster = out_root / "final_720p.mp4", out_root / "poster.jpg"
        log, report, checks_path = out_root / "renders.log", film / "REPORT.md", film / "review" / "checks.json"

    title = plan.get("title") if isinstance(plan.get("title"), str) else film.name
    return RenderSpec(
        film=film, preset=preset, where=where, engine=engine, jobs=jobs, timeline=tl,
        manifest=manifest, fps=fps, duration=duration, frames=frames,
        src_w=src_w, src_h=src_h, width=width, height=height, scale=scale,
        x264=x264, grade=grade, finish=(preset == "final"), title=title,
        output_dir=out_dir, raw=raw, out=out, final_720p=final_720p, poster=poster,
        track=track, events=film / "audio" / "events.json", log=log, report=report,
        checks=checks_path, timeline_errors=tl_errors,
    )


def _output_dirs(spec):
    dirs = {spec.out.parent, spec.raw.parent, spec.track.parent, spec.log.parent, spec.report.parent, spec.checks.parent}
    if spec.final_720p is not None:
        dirs.add(spec.final_720p.parent)
    if spec.poster is not None:
        dirs.add(spec.poster.parent)
    return sorted(dirs)


def _symlink_component(path, root):
    """First symlinked component of `path` below `root`, else None."""
    try:
        rel = pathlib.Path(path).relative_to(root)
    except ValueError:
        return None
    p = pathlib.Path(root)
    for part in rel.parts:
        p = p / part
        if p.is_symlink():
            return p
    return None


def _inter_sources(spec):
    """JS that may set font family Inter: the film's draw scripts and libs, the kit helpers it opts into, its shots/lib/scenes."""
    film = spec.film.resolve()
    srcs = []
    roots = [film]
    for sub in ("shots", "lib", "scenes"):
        link, own = film / sub, film.parent / sub
        try:
            if link.is_symlink() and link.resolve() == own.resolve():
                roots.append(own.resolve())
        except (OSError, RuntimeError):
            pass

    def inside(path, allowed):
        try:
            rp = path.resolve()
        except (OSError, RuntimeError):
            return None
        return rp if any(rp == r or r in rp.parents for r in allowed) else None

    def add(path, allowed=roots):
        rp = inside(path, allowed)
        if rp is not None and rp.is_file():
            srcs.append(rp)

    for s in spec.timeline.get("shots") or []:
        if isinstance(s, dict) and isinstance(s.get("draw"), str) and s["draw"]:
            add(film / s["draw"])
    man = spec.manifest if isinstance(spec.manifest, dict) else {}
    for l in man.get("libs") or []:
        if isinstance(l, str) and l and not re.search(r"^/|(^|/)\.\.(/|$)|\\", l):
            add(film / l)
    helpers = list(man.get("helpers") or [])
    if spec.timeline.get("endcard") and "endcard" not in helpers:
        helpers.append("endcard")
    kit = env.kit() / "filmkit"
    for h in helpers:
        if not isinstance(h, str):
            continue
        if not re.fullmatch(r"[a-z_]+(?:/[a-z_]+)*", h):
            continue
        rel = h if "/" in h else "helpers/" + h
        add(kit / (rel + ".js"), [kit.resolve()])
    for sub in ("shots", "lib", "scenes"):
        d = film / sub
        if d.is_dir():
            for p in d.rglob("*.js"):
                if "/out/" not in f"/{p}" and "/.fk_cache/" not in str(p):
                    add(p)
    return srcs


def _inter_asks(spec):
    """True when the film's own code or its opted-in helpers request font family Inter."""
    for p in dict.fromkeys(_inter_sources(spec)):
        try:
            t = p.read_text(errors="replace")
        except OSError:
            continue
        if re.search(r"(?i)font", t) and re.search(r"\bInter\b", t):
            return True
    return False


def preflight(spec):
    """Required tools, timeline validity and writable output dirs; returns a list of clear error strings."""
    errs = []
    for e in timeline.validate(spec.timeline, spec.film, allow_missing_audio=_audio_generator(spec.film)):
        errs.append(f"timeline: {e}")
    if not spec.film.is_dir():
        errs.append(f"film directory not found: {spec.film}")
    bad_dirs = set()
    for d in sorted(set(_output_dirs(spec)) | {spec.film / ".fk_cache"}):
        link = _symlink_component(d, spec.film)
        if link is not None:
            errs.append(f"refusing symlinked output path: {link}")
            bad_dirs.add(d)
    for d in _output_dirs(spec):
        if d in bad_dirs:
            continue
        try:
            d.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            errs.append(f"cannot create output dir {d}: {e}")
            continue
        try:
            with tempfile.NamedTemporaryFile(dir=d, prefix=".filmkit-preflight-", delete=True):
                pass
        except OSError as e:
            errs.append(f"output dir not writable: {d}: {e}")
    rows = {n: (ok, d) for n, ok, d in env.doctor()}
    for tool in ("ffmpeg", "ffprobe"):
        ok, detail = rows.get(tool, (False, "not checked"))
        if not ok:
            errs.append(f"missing {tool}: {detail or 'not on PATH'}")
    if spec.engine == "canvas":
        node_ok = rows.get("node", (False, ""))[0] or bool(shutil.which("node") or shutil.which("bun"))
        if not node_ok:
            errs.append("missing node or bun: needed to run the canvas renderer")
        ok, detail = rows.get("playwright", (False, "not checked"))
        if not ok:
            errs.append(f"playwright not found: {detail or 'set PW=/path/to/node_modules/playwright'}")
        if _inter_asks(spec):
            ok, detail = rows.get("inter", (False, "not checked"))
            if not ok:
                errs.append(f"missing Inter font ({detail or 'not checked'}); {spec.film.name} asks for Inter and "
                            "Chromium would silently fall back to another face")
    if spec.finish:
        for mod in ("PIL", "numpy"):
            ok, detail = rows.get(mod, (False, "not checked"))
            if not ok:
                errs.append(f"missing Python module {mod}: needed for final checks")
    return errs


def _runtime():
    rt = os.environ.get("FK_JS") or shutil.which("bun") or shutil.which("node")
    if not rt:
        raise RenderError("missing node or bun: needed to run the canvas renderer")
    return rt


def prep(spec):
    """Run canvas/render.js --prep once for canvas films and verify .fk_cache/clips.json exists."""
    if spec.engine != "canvas":
        return None
    js = env.kit() / "filmkit" / "canvas" / "render.js"
    (spec.film / ".fk_cache").mkdir(parents=True, exist_ok=True)
    r = subprocess.run([_runtime(), str(js), "--project", str(spec.film), "--prep"],
                       cwd=spec.film, env=env.env(), capture_output=True, text=True)
    if r.returncode:
        raise RenderError(f"prep failed ({r.returncode}): {(r.stderr or r.stdout).strip()[-400:]}")
    clips = spec.film / ".fk_cache" / "clips.json"
    if not clips.is_file():
        raise RenderError("prep did not write .fk_cache/clips.json")
    return clips


def verify_output(spec, path, require_audio=False):
    """ffprobe assertions against the timeline spec: video format/size/fps, frame count, duration, optional AAC."""
    path = pathlib.Path(path)
    p = check.probe(path)
    if p is None:
        return [("file", False, f"missing or unreadable: {path}")]
    rows = []
    dur = p["duration"]
    tol = 1.0 / spec.fps + 0.02
    rows.append(("duration", abs(dur - spec.duration) <= tol, f"{dur:.3f}s of {spec.duration:g}s"))

    info_streams = p.get("info", {}).get("streams") or []
    vs = next((s for s in info_streams if isinstance(s, dict) and s.get("codec_type") == "video"), {})
    r_fps = check._fps(vs.get("r_frame_rate")) or p["fps"]
    a_fps = check._fps(vs.get("avg_frame_rate")) or r_fps
    video_ok = (
        p["video_codec"] == "h264" and p["pix_fmt"] == "yuv420p"
        and p["width"] == spec.width and p["height"] == spec.height
        and abs(r_fps - spec.fps) < 0.1 and abs(a_fps - spec.fps) < 0.1
    )
    rows.append(("video", video_ok,
                 f"{p['video_codec']} {p['pix_fmt']} {r_fps:.2f}fps {p['width']}x{p['height']} "
                 f"(expected h264 yuv420p {spec.fps:g}fps {spec.width}x{spec.height})"))
    nf = p["frames"]
    rows.append(("frames", nf == spec.frames, f"{nf} frames (expected {spec.frames} at {spec.fps:g}fps)"))
    if require_audio:
        audio_ok = p["audio_codec"] == "aac" and p["sample_rate"] == 48000 and p["channels"] == 2
        rows.append(("audio", audio_ok,
                     f"{p['audio_codec']} {p['sample_rate']}Hz {p['channels']}ch (expected aac 48000Hz 2ch)"))
    return rows


def render_picture(spec):
    """Capture the picture with the canvas pool or a film render.sh, then verify frames/size/fps."""
    spec.raw.parent.mkdir(parents=True, exist_ok=True)
    if spec.engine == "canvas":
        rs = env.kit() / "filmkit" / "canvas" / "render.sh"
    else:
        rs = spec.film / "render.sh"
        if not rs.is_file():
            raise RenderError(f"script engine needs {rs}")
    with atomic_replace(spec.raw) as tmp:
        if spec.engine == "canvas":
            cmd = ["bash", str(rs), str(spec.film), str(tmp), str(spec.jobs), _scale_str(spec.scale),
                   "--x264", spec.x264]
        else:
            cmd = ["bash", str(rs), str(tmp), str(spec.jobs), _scale_str(spec.scale)]
            if shutil.which("nice"):
                cmd = ["nice", "-n", "10", *cmd]
        r = subprocess.run([str(c) for c in cmd], cwd=spec.film, env=env.env(), capture_output=True, text=True)
        if r.returncode:
            detail = ((r.stderr or "") + "\n" + (r.stdout or "")).strip()[-600:]
            raise RenderError(f"{spec.engine} render failed ({r.returncode}): {detail}")
    rows = verify_output(spec, spec.raw, require_audio=False)
    bad = [(n, d) for n, ok, d in rows if ok is False]
    if bad:
        raise RenderError("render verification failed: " + "; ".join(f"{n}: {d}" for n, d in bad))
    return rows


def _normalise_two_pass(src, dst=None, I=-16, TP=-1.5, LRA=11):
    """Two-pass ffmpeg loudnorm to 48 kHz stereo 16-bit WAV; silent tracks are left alone."""
    src = pathlib.Path(src); dst = pathlib.Path(dst or src)
    try:
        if loud.measure(src) is None:
            return None
    except RuntimeError as e:
        raise RenderError(f"audio unreadable: {e}")

    base = f"loudnorm=I={I}:TP={TP}:LRA={LRA}"
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src),
                         "-af", base + ":print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True, env=env.clean_env())
    if p1.returncode:
        raise RenderError(f"loudnorm pass 1 failed: {p1.stderr.strip()[-300:]}")
    blocks = re.findall(r"\{[^{}]*\}", p1.stderr)
    data = None
    for b in reversed(blocks):
        try:
            obj = json.loads(b)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "input_i" in obj:
            data = obj
            break
    if not data:
        raise RenderError("loudnorm pass 1 did not report measurements")
    af = (f"{base}:measured_I={data.get('input_i')}:measured_TP={data.get('input_tp')}:"
          f"measured_LRA={data.get('input_lra')}:measured_thresh={data.get('input_thresh')}:"
          f"offset={data.get('target_offset')}:linear=true,aresample=48000")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with atomic_replace(dst) as tmp:
        p2 = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af,
                             "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(tmp)],
                            capture_output=True, text=True, env=env.clean_env())
        if p2.returncode:
            raise RenderError(f"loudnorm pass 2 failed: {p2.stderr.strip()[-300:]}")
    return dst


def _pad_track(path, seconds):
    """Pad or trim a track to seconds: a shorter audio stream must not cut the last picture frame at mux time."""
    path = pathlib.Path(path)
    with atomic_replace(path) as tmp:
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path),
                            "-af", "apad", "-t", f"{seconds:.6f}", str(tmp)],
                           capture_output=True, text=True, env=env.clean_env())
        if r.returncode:
            raise RenderError(f"audio pad failed: {r.stderr.strip()[-300:]}")


def _run_audio_script(spec):
    """Run the film's audio/make.sh in the film directory (strips API keys via env.env())."""
    r = subprocess.run(["bash", "audio/make.sh"], cwd=spec.film, env=env.env(),
                       capture_output=True, text=True)
    if r.returncode:
        raise RenderError(f"audio synthesis failed: {(r.stderr or r.stdout).strip()[-400:]}")


def synthesize_audio(spec):
    """Cue audio from audio/events.json, run audio/make.sh, or reuse an existing track.wav;
    normalise for the preset. Silent -> None."""
    spec.track.parent.mkdir(parents=True, exist_ok=True)
    canonical = spec.film / "out" / "track.wav"
    source = None
    if spec.events.is_file():
        with atomic_replace(spec.track) as tmp:
            cmd = [sys.executable, "-m", "filmkit.cut.audio", "timeline.json", "audio/events.json", str(tmp)]
            r = subprocess.run(cmd, cwd=spec.film, env=env.env(), capture_output=True, text=True)
            if r.returncode:
                raise RenderError(f"audio synthesis failed: {(r.stderr or r.stdout).strip()[-400:]}")
        source = spec.track
    elif (spec.film / "audio" / "make.sh").is_file():
        _run_audio_script(spec)
        if spec.preset == "draft":
            if canonical.is_file():
                with atomic_replace(spec.track) as tmp:
                    shutil.copy2(canonical, tmp)
                source = spec.track
        elif spec.track.is_file():
            source = spec.track
        if source is None and spec.timeline.get("audio") is not None:
            raise RenderError("audio synthesis failed: audio/make.sh did not write out/track.wav")
    else:
        aud = spec.timeline.get("audio")
        aud_path = None
        if isinstance(aud, str) and aud:
            p = spec.film / aud
            try:
                inside = p.resolve().relative_to(spec.film.resolve())
            except (OSError, RuntimeError, ValueError):
                inside = None
            if inside is not None and p.is_file():
                aud_path = p
        if aud_path is not None:
            if aud_path.resolve() != spec.track.resolve():
                with atomic_replace(spec.track) as tmp:
                    shutil.copy2(aud_path, tmp)
            source = spec.track
        elif spec.preset == "draft":
            if canonical.is_file():
                with atomic_replace(spec.track) as tmp:
                    shutil.copy2(canonical, tmp)
                source = spec.track
        elif spec.track.is_file():
            source = spec.track
    if source is None or not pathlib.Path(source).is_file():
        return None
    normalise = _normalise_two_pass if spec.preset == "final" else loud.normalise
    seconds = spec.frames / spec.fps + 0.05
    try:
        if normalise(source) is None:
            # EBU R128 needs a 400 ms block. A shorter cue can still have a real peak.
            if loud.levels(source)[1] == float("-inf"):
                return None
            _pad_track(source, seconds)
            normalise(source)
        else:
            # Both muxers use -shortest. Keep the last picture frame.
            _pad_track(source, seconds)
    except RuntimeError as e:
        raise RenderError(f"audio normalise failed: {e}") from e
    return source


def _run_ffmpeg(cmd, what):
    r = subprocess.run([str(c) for c in cmd], env=env.env(), capture_output=True, text=True)
    if r.returncode:
        raise RenderError(f"{what} failed ({r.returncode}): {(r.stderr or r.stdout).strip()[-400:]}")
    return r


_AUTO_TRACK = object()


def finish_film(spec, raw_mp4, track_path=_AUTO_TRACK):
    """Draft: remux 540p raw with fast audio into out/draft/draft.mp4. Final: look finish, 720p copy, poster."""
    raw = pathlib.Path(raw_mp4)
    if not raw.is_file():
        raise RenderError(f"rendered picture not found: {raw}")
    if track_path is _AUTO_TRACK:
        track_path = spec.track if spec.track.is_file() else None
    spec.out.parent.mkdir(parents=True, exist_ok=True)
    if spec.preset == "draft":
        track = track_path
        with atomic_replace(spec.out) as tmp:
            if track:
                _run_ffmpeg(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", track,
                             "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                             "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                             "-shortest", "-movflags", "+faststart", tmp], "draft remux")
            else:
                _run_ffmpeg(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-c", "copy",
                             "-movflags", "+faststart", tmp], "draft remux")
        return spec.out

    track = str(track_path) if track_path is not None else ""
    grade = spec.grade or (styles.look() or {}).get("grade", "")
    with atomic_replace(spec.out) as tmp:
        _run_ffmpeg(["bash", env.kit() / "filmkit" / "cut" / "finish.sh",
                     raw, track, tmp, grade], "finish")
    if spec.final_720p is not None:
        with atomic_replace(spec.final_720p) as tmp:
            _run_ffmpeg(["ffmpeg", "-y", "-loglevel", "error", "-i", spec.out,
                         "-vf", "scale=-2:720", "-c:v", "libx264", "-crf", "22", "-c:a", "copy",
                         tmp], "720p copy")
    if spec.poster is not None:
        with atomic_replace(spec.poster) as tmp:
            _run_ffmpeg(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{spec.duration * 0.4:.3f}",
                         "-i", spec.out, "-frames:v", "1", "-q:v", "2", tmp], "poster frame")
    return spec.out


def _write_checks(spec, rows):
    spec.checks.parent.mkdir(parents=True, exist_ok=True)
    with atomic_replace(spec.checks) as tmp:
        tmp.write_text(json.dumps([[n, ok, d] for n, ok, d in rows], indent=1) + "\n")


def check_film(spec, final_mp4):
    """Timeline-aware verification plus review checks; draft only runs the output assertions."""
    final_mp4 = pathlib.Path(final_mp4)
    if spec.preset == "draft":
        rows = verify_output(spec, final_mp4, require_audio=False)
        _write_checks(spec, rows)
        return rows

    expected_audio = measurable = False
    if spec.track.is_file():
        try:
            integrated, peak = loud.levels(spec.track)
            expected_audio = peak != float("-inf")
            measurable = integrated is not None
        except RuntimeError:
            expected_audio = measurable = True
    rows = verify_output(spec, final_mp4, require_audio=expected_audio)
    if not expected_audio:
        rows.append(("audio", None, "silent film (no audio track)"))

    tl = spec.timeline
    shots = [s for s in tl.get("shots", []) if isinstance(s, dict)]
    try:
        cmp_rows = check.check_mp4(final_mp4, timeline=spec.timeline, fps=spec.fps,
                                   w=spec.width, h=spec.height, audio_rate=48000, audio_channels=2)
    except Exception as e:
        cmp_rows = [("check_mp4", False, f"{type(e).__name__}: {e}")]
    seen = {n for n, _, _ in rows}
    for n, ok, d in cmp_rows:
        if n in seen or n in ("duration", "video", "frames", "audio"):
            continue
        if n == "loudness" and not measurable:
            continue
        if n == "frame0" and ok is False and shots:   # a planned fade-in opens on black: re-sample after it
            fade = shots[0].get("in") or {}
            fd = fade.get("dur") if fade.get("type") == "fade" else None
            if _is_num(fd) and fd > 0:
                end = shots[0].get("end")
                at = min(fd + 0.2, end) if _is_num(end) else fd + 0.2
                m, sd = check._frame_stats(final_mp4, at, dur=spec.duration)
                ok = sd is not None and sd > 5.0
                d = (f"after the {fd:g}s fade-in: mean={m:.1f} std={sd:.1f}" if sd is not None
                     else f"after the {fd:g}s fade-in: decode failed")
        rows.append((n, ok, d))
        seen.add(n)
    if not measurable and "loudness" not in seen:
        rows.append(("loudness", None, "below loudness gate" if expected_audio else "silent film"))
        seen.add("loudness")

    try:
        r = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "blackdetect=d=0.2", "-an",
                            "-f", "null", "-"], capture_output=True, text=True, env=env.clean_env())
        blk = [float(x) for x in re.findall(r"black_start:([\d.]+)", r.stderr)
               if 0.5 < float(x) < spec.duration - 0.9]
        rows.append(("black frames", not blk,
                     f"{len(blk)} outside the planned fades" + (f" at {blk}" if blk else "")))
    except Exception as e:
        rows.append(("black frames", None, f"skipped: {type(e).__name__}: {e}"[:200]))

    plan = _read_json(spec.film / "plan.json", "plan.json", errors="quiet")
    plan = plan if isinstance(plan, dict) else {}

    try:
        from .review import pops
        fl = pops.analyse(str(final_mp4), str(spec.film / "timeline.json"))["flags"]
        tr = {s.get("id"): (s.get("start", 0), s.get("start", 0) + (s.get("in") or {}).get("dur", 0) + 0.2)
              for s in shots if (s.get("in") or {}).get("type", "cut") != "cut"}
        clip_ids = {str(s.get("id")) for s in plan.get("shots", []) if isinstance(s, dict) and s.get("clip")}
        t0 = {s.get("id"): s.get("start", 0) for s in shots}
        ec = tl.get("endcard")
        tail = []
        if isinstance(ec, dict):
            secs = ec.get("seconds", 4)
            if _is_num(secs) and secs > 0:
                tail.append(spec.duration - min(secs, spec.duration * 0.4))
        ef = tl.get("end_fade")
        if isinstance(ef, dict) and _is_num(ef.get("dur")) and ef["dur"] > 0:
            tail.append(ef["start"] if _is_num(ef.get("start")) else spec.duration - ef["dur"])
        tail_start = min(tail) - 0.05 if tail else None   # planned closing overlay/fade is not a pop
        flags = [x for x in fl if not (
            x.get("shot") in clip_ids and x.get("t", 0) > t0.get(x.get("shot"), 0) + 0.5 / spec.fps)
            and not (x.get("shot") in tr and tr[x.get("shot")][0] <= x.get("t", 0) <= tr[x.get("shot")][1])
            and not (tail_start is not None and x.get("t", 0) >= tail_start)]
        rows.append(("pops", not flags,
                     f"{len(flags)} flagged" + (f" at {[x.get('t') for x in flags][:8]}" if flags else "")))
    except Exception as e:
        rows.append(("pops", None, f"skipped: {type(e).__name__}: {e}"[:200]))

    try:
        from .review import continuity
        stats = continuity.seg_stats_many(str(final_mp4), [
            (s["start"], s["end"], *(() if (m := continuity.shot_margins(tl, s)) == (0.0, 0.0) else (6, 0.25, *m)))
            for s in shots])
        lim = continuity.LIM
        lit = {str(s.get("id")): s.get("light") for s in plan.get("shots", []) if isinstance(s, dict)}
        hard = [shots[i].get("id") for i in range(1, len(stats))
                if any(abs(stats[i][k] - stats[i - 1][k]) > lim[k] for k in lim)
                and (shots[i].get("in") or {}).get("type", "cut") == "cut"
                and not continuity.planned_light(stats, i, lit.get(str(shots[i - 1].get("id"))), lit.get(str(shots[i].get("id"))), lim)]
        rows.append(("continuity", not hard,
                     f"{len(hard)} hard cuts with a palette jump" + (f": {hard}" if hard else "")))
    except Exception as e:
        rows.append(("continuity", None, f"skipped: {type(e).__name__}: {e}"[:200]))

    try:
        from .review import scan
        sr = scan.scan(str(final_mp4))
        rows.append(("scan", None,
                     f"{sr.get('seconds')}s, first/rest motion {sr.get('first_vs_rest')}, "
                     f"{len(sr.get('flash_candidates_s', []))} flash candidates, still from {sr.get('still_from_s')}"))
    except Exception as e:
        rows.append(("scan", None, f"skipped: {type(e).__name__}: {e}"[:200]))

    try:
        strip_out = spec.film / "review" / "strip.jpg"
        strip_out.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["bash", str(env.kit() / "filmkit" / "review" / "strip.sh"),
                            str(final_mp4), "0", f"{spec.duration:g}", "4", str(strip_out)],
                           cwd=spec.film, env=env.env(), capture_output=True, text=True)
        if r.returncode == 0 and strip_out.is_file():
            rows.append(("strip", True, _rel(strip_out, spec.film)))
        else:
            rows.append(("strip", None, f"skipped: ffmpeg exit {r.returncode}: {(r.stderr or '').strip()[-120:]}"))
    except Exception as e:
        rows.append(("strip", None, f"skipped: {type(e).__name__}: {e}"[:200]))

    _write_checks(spec, rows)
    return rows


def write_report(spec, checks, timings):
    """Append a renders.log line and write REPORT.md (checks, files, open questions)."""
    spec.log.parent.mkdir(parents=True, exist_ok=True)
    render_s = timings.get("render", timings.get("total", 0.0)) if timings else 0.0
    append_text(spec.log, f"{time.strftime('%F %T')}\t{render_s:.0f}s\t{spec.frames} frames\n")
    used = len(spec.log.read_text().splitlines())

    L = [f"# {spec.title}", "",
         f"{spec.preset} render: {spec.width}x{spec.height} at {spec.fps:g} fps, {spec.frames} frames, {spec.duration:g} s",
         f"- engine: {spec.engine}, where: {spec.where}, scale: {spec.scale:g} (native {spec.src_w}x{spec.src_h})",
         f"- renders: {used}"]
    if timings:
        order = [k for k in ("prep", "render", "audio", "finish", "checks", "total") if k in timings]
        L.append("- timings: " + ", ".join(f"{k} {timings[k]:.1f}s" for k in order))
    if (spec.film / "cost.log").is_file():
        try:
            from . import make
            img, vid = make.spend(spec.film)
            L.append(f"- spend: images ${img:.3f}, video ${vid:.3f}, total ${img + vid:.3f}")
        except Exception:
            pass

    L += ["", "## Checks"]
    if checks:
        L += [f"- {'INFO' if ok is None else 'PASS' if ok else 'FAIL'} {n}: {d}" for n, ok, d in checks]
    else:
        L.append("- none")
    L += ["", "## Files"]
    files = [spec.out]
    if spec.final_720p is not None:
        files.append(spec.final_720p)
    if spec.poster is not None:
        files.append(spec.poster)
    files += [spec.checks, spec.report]
    strip_jpg = spec.film / "review" / "strip.jpg" if spec.finish else spec.film / "out" / "draft" / "strip.jpg"
    if spec.finish and strip_jpg.is_file():
        files.append(strip_jpg)
    L += [f"- {_rel(p, spec.film)}" for p in files]

    L += ["", "## Open questions"]
    failed = [(n, d) for n, ok, d in checks if ok is False]
    L += [f"- {n}: {d}. Look at the output around it." for n, d in failed]
    if not failed:
        L.append("- none flagged; still read the output and review strip yourself")
    spec.report.parent.mkdir(parents=True, exist_ok=True)
    with atomic_replace(spec.report) as tmp:
        tmp.write_text("\n".join(L) + "\n")
    return spec.report


def _swarm_dir():
    override = os.environ.get("FILMKIT_SWARM_DIR")
    if override:
        return pathlib.Path(override).expanduser().resolve()
    return pathlib.Path.home() / ".filmkit" / "swarm"


def _stamp():
    return time.strftime("%Y%m%d-%H%M%S", time.gmtime())


def _slug(name):
    s = re.sub(r"[^A-Za-z0-9._-]+", "-", str(name)).strip("-")
    return s or "film"


def _git(top, *args):
    try:
        r = subprocess.run(["git", "-C", str(top), *args], capture_output=True, text=True, env=env.clean_env())
    except OSError:
        return None
    return r.stdout if r.returncode == 0 else None


def _repo_context(film):
    """(cwd, film relative to cwd) for the sandbox brief: repo root when the film is in git, else its parent."""
    film = pathlib.Path(film).resolve()
    out = _git(film, "rev-parse", "--show-toplevel")
    top = pathlib.Path(out.strip()).resolve() if out and out.strip() else None
    if top and top != film:
        try:
            return top, film.relative_to(top).as_posix()
        except ValueError:
            pass
    if top and top == film:
        return top, "."
    return film.parent, film.name


def _tracked_files(top, paths):
    out = _git(top, "ls-files", "-z", "--", *paths)
    if not out:
        return []
    return [p for p in out.split("\0") if p]


def _sandbox_pathspecs(film, cwd, rel):
    """Narrow git pathspecs: kit code plus the film, excluding video/audio, generated out/ and large art."""
    top = pathlib.Path(cwd).resolve()
    includes = []
    for p in ("filmkit", "bin", "pyproject.toml", "uv.lock"):
        if (top / p).exists():
            includes.append(p)
    if rel not in ("", "."):
        includes.append(rel)
    else:
        includes.append(".")

    excludes = []
    seen = set()

    def add_exclude(s):
        if s not in seen:
            seen.add(s)
            excludes.append(s)

    for ext in _SANDBOX_EXCLUDE_EXT:
        add_exclude(f":(exclude)*.{ext}")
    add_exclude(":(exclude)**/out/**")
    add_exclude(":(exclude)out/**")
    if rel not in ("", "."):
        add_exclude(f":(exclude){rel}/out/**")

    tracked = _tracked_files(top, includes)
    if tracked:
        keep_total = 0
        trimmable = []
        for f in tracked:
            p = top / f
            try:
                size = p.stat().st_size
            except OSError:
                continue
            if rel not in ("", ".") and not (f == rel or f.startswith(rel.rstrip("/") + "/")):
                continue
            if "/out/" in f"/{f}" or f.endswith(("/out",)):
                continue
            ext = p.suffix.lower()
            if ext.lstrip(".") in _SANDBOX_EXCLUDE_EXT:
                continue
            if ext not in _SANDBOX_CODE_EXT and size > SANDBOX_ART_LIMIT:
                add_exclude(f":(exclude){f}")
                continue
            keep_total += size
            if ext not in _SANDBOX_CODE_EXT:
                trimmable.append((size, f))
        # Keep the selected tree comfortably under the 3 MB gzip cap; trim the largest non-code art first.
        for size, f in sorted(trimmable, reverse=True):
            if keep_total <= SANDBOX_TARBALL_LIMIT:
                break
            add_exclude(f":(exclude){f}")
            keep_total -= size
    return " ".join(includes + excludes)


def _sandbox_collect(spec, cwd):
    cwd = pathlib.Path(cwd).resolve()
    wanted = [spec.out, getattr(spec, "raw", None), spec.report]
    if getattr(spec, "final_720p", None) is not None:
        wanted.append(spec.final_720p)
    if getattr(spec, "poster", None) is not None:
        wanted.append(spec.poster)
    wanted.append(spec.checks)
    paths = []
    for p in wanted:
        if p is None: continue
        p = pathlib.Path(p)
        try:
            rel = p.resolve().relative_to(cwd).as_posix()
        except ValueError:
            rel = p.name
        if rel not in paths:
            paths.append(rel)
    return " ".join(shlex.quote(p) for p in paths)


def _sandbox_run_cmd(spec, film_arg, res):
    q = shlex.quote(film_arg)
    res_opt = f" --res {shlex.quote(str(res))}" if res else ""
    return (
        "set -o pipefail; "
        "command -v ffprobe >/dev/null || { "
        "S=$([ \"$(id -u)\" = 0 ] || echo 'sudo -n'); "
        "aptlog=/tmp/filmkit-ffmpeg-install.log; : >\"$aptlog\"; "
        "$S env DEBIAN_FRONTEND=noninteractive timeout 300 apt-get update </dev/null >>\"$aptlog\" 2>&1; "
        "$S env DEBIAN_FRONTEND=noninteractive timeout 300 apt-get install -y ffmpeg </dev/null >>\"$aptlog\" 2>&1; "
        "command -v ffprobe >/dev/null || cat \"$aptlog\"; } || true; "
        "mkdir -p /tmp/pw && (cd /tmp/pw && npm i playwright >/dev/null 2>&1); "
        "export PW=/tmp/pw/node_modules/playwright; "
        "export CHROME=\"$(command -v google-chrome || true)\"; "
        "[ -n \"$CHROME\" ] || { (cd /tmp/pw && npx playwright install --with-deps chromium) >/dev/null 2>&1; "
        "export CHROME=\"$(node -e \"console.log(require('/tmp/pw/node_modules/playwright').chromium.executablePath())\")\"; }; "
        "(uv venv -q && uv pip install -q --python .venv/bin/python pillow numpy scipy requests) >/dev/null 2>&1 || true; "
        "export PATH=\"$PWD/.venv/bin:$PWD/bin:$PATH\"; "
        f"filmkit render {q} --preset {spec.preset}{res_opt} --where host "
        f"--jobs {spec.jobs} --engine {spec.engine}"
    )


def write_queue(spec, res, swarm=None, stamp=None):
    """Write the sandbox brief; returns (job_id, queue_path, cwd, rel)."""
    swarm = pathlib.Path(swarm) if swarm is not None else _swarm_dir()
    queue = swarm / "queue"
    if queue.is_symlink():
        raise RenderError(f"refusing symlinked sandbox queue {queue}")
    try:
        queue.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise RenderError(f"cannot create sandbox queue {queue}: {e}")
    cwd, rel = _repo_context(spec.film)
    film_arg = "." if rel == "." else rel
    job_id = f"render-{_slug(spec.film.name)}-{stamp or _stamp()}"
    path = queue / f"{job_id}.md"
    n = 2
    while path.exists():
        path = queue / f"{job_id}-{n}.md"
        n += 1
    job_id = path.stem
    paths = _sandbox_pathspecs(spec.film, cwd, rel)
    run = _sandbox_run_cmd(spec, film_arg, res)
    collect = _sandbox_collect(spec, cwd)
    text = (
        f"cwd: {cwd}\n"
        f"lane: devin\n"
        f"where: sandbox\n"
        f"paths: {paths}\n"
        f"run: {run}\n"
        f"collect: {collect}\n"
        f"Render {spec.film.name} ({spec.preset}, {res or 'default res'}) with the sandbox command above. "
        "Do not edit the film or add a render script; the queue is driven by `filmkit render --where sandbox`.\n"
    )
    try:
        with atomic_replace(path) as tmp:
            tmp.write_text(text)
    except OSError as e:
        raise RenderError(f"cannot write sandbox job {path}: {e}")
    return job_id, path, cwd, rel


def _status_log_path(swarm, job_id, cells):
    for c in reversed(cells):
        c = c.strip()
        if c.endswith(".log"):
            p = pathlib.Path(c)
            return p if p.is_absolute() else swarm / "out" / p
    return swarm / "out" / f"{job_id}.devin.log"


def poll_status(swarm, job_id, interval=None, timeout=None):
    """Wait for a terminal ok/fail STATUS.tsv row for job_id; returns (kind, raw_state, log_path)."""
    swarm = pathlib.Path(swarm)
    status = swarm / "STATUS.tsv"
    raw_interval = os.environ.get("FILMKIT_SWARM_POLL", "2") if interval is None else interval
    try:
        interval = float(raw_interval)
    except (TypeError, ValueError):
        raise RenderError(f"invalid sandbox poll interval {raw_interval!r}: must be a number")
    if not math.isfinite(interval) or interval < 0:
        raise RenderError(f"invalid sandbox poll interval {raw_interval!r}: must be a non-negative finite number")
    raw_timeout = os.environ.get("FILMKIT_SWARM_TIMEOUT", "3600") if timeout is None else timeout
    try:
        timeout = float(raw_timeout)
    except (TypeError, ValueError):
        raise RenderError(f"invalid sandbox timeout {raw_timeout!r}: must be a number")
    if not math.isfinite(timeout):
        raise RenderError(f"invalid sandbox timeout {raw_timeout!r}: must be a finite number")
    deadline = time.time() + timeout if timeout and timeout > 0 else None
    last = None
    while True:
        if status.is_file():
            try:
                lines = status.read_text().splitlines()
            except OSError:
                lines = []
            for line in lines:
                cells = line.split("\t")
                if len(cells) >= 4 and cells[2].strip() == job_id:
                    last = cells
            if last:
                state = last[3].strip()
                if state == "ok" or state.startswith("ok "):
                    return "ok", state, _status_log_path(swarm, job_id, last)
                if state.startswith("fail"):
                    return "fail", state, _status_log_path(swarm, job_id, last)
        if deadline is not None and time.time() >= deadline:
            log = _status_log_path(swarm, job_id, last or [])
            raise RenderError(f"sandbox job {job_id} timed out after {timeout:g}s; log: {log}")
        time.sleep(interval)


def _collect_dest(rel):
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    if not parts or any(p == ".." for p in parts):
        return None
    if parts[0] == "out":
        parts = parts[1:]
    return pathlib.Path(*parts) if parts else None


def collect_results(swarm, job_id, film):
    """Copy swarm/out/<id>.files/ into the film's out/ directory; returns copied paths."""
    swarm = pathlib.Path(swarm)
    src = swarm / "out" / f"{job_id}.files"
    if not src.is_dir():
        raise RenderError(f"sandbox job {job_id} produced no collected files: {src}")
    film = pathlib.Path(film).resolve()
    cwd, _ = _repo_context(film)
    try:
        prefix = film.relative_to(cwd).as_posix()
    except ValueError:
        prefix = ""
    if prefix == ".":
        prefix = ""
    out = film / "out"
    if out.is_symlink():
        raise RenderError(f"refusing to collect into symlinked output directory: {out}")
    try:
        out.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise RenderError(f"cannot create output directory {out}: {e}")
    try:
        entries = sorted(src.rglob("*"))
    except OSError as e:
        raise RenderError(f"cannot read collected files from {src}: {e}")
    copied = []
    for p in entries:
        if not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(src).as_posix()
        mapped = rel[len(prefix) + 1:] if prefix and rel.startswith(prefix + "/") else rel
        sub = _collect_dest(mapped)
        if sub is None:
            continue
        dest = out / sub
        try:
            dest.parent.resolve().relative_to(out.resolve())
        except ValueError:
            continue
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with atomic_replace(dest) as tmp:
                shutil.copy2(p, tmp)
        except OSError as e:
            raise RenderError(f"cannot collect {rel} into {dest}: {e}")
        copied.append(dest)
    if not copied:
        raise RenderError(f"sandbox job {job_id} collected no usable files from {src}")
    return copied


def run_sandbox(spec, res):
    """Queue the render in a sandbox, wait for STATUS.tsv, and collect its files. Never runs on the host."""
    swarm = _swarm_dir()
    # Without a runner nothing ever writes STATUS.tsv, so the poll would sit out the whole timeout.
    if not any(os.path.exists(swarm / n) for n in ("STATUS.tsv", "queue")):
        raise RenderError(
            f"no sandbox runner at {swarm} (no STATUS.tsv or queue/): set FILMKIT_SWARM_DIR to the runner's "
            f"directory, or render locally with `filmkit render {spec.film} --where host`")
    job_id, qpath, cwd, rel = write_queue(spec, res, swarm=swarm)
    print(f"sandbox job: {job_id}", flush=True)
    print(f"queue: {qpath}", flush=True)
    try:
        kind, state, log = poll_status(swarm, job_id)
    except RenderError:
        raise
    if kind != "ok":
        print(f"filmkit render: sandbox failed ({state}); log: {log}", file=sys.stderr)
        print(f"log: {log}", flush=True)
        return 1
    print(f"sandbox ok; log: {log}", flush=True)
    try:
        copied = collect_results(swarm, job_id, spec.film)
    except RenderError as e:
        print(f"filmkit render: {e}", file=sys.stderr)
        return 1
    for p in copied:
        print(f"collected: {_rel(p, spec.film)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit render",
                                 description="Render a film directory (draft 540p fast, or final with look + 720p + poster).")
    ap.add_argument("film", help="film directory containing timeline.json")
    ap.add_argument("--preset", choices=["draft", "final"], default="final")
    ap.add_argument("--where", choices=["host", "sandbox"], default="host")
    ap.add_argument("--res", help="target resolution: 960x540 or 1080p")
    ap.add_argument("--jobs", type=int, help="canvas pool jobs (default: capped at the CPU count, at most 3)")
    ap.add_argument("--engine", choices=["auto", "canvas", "script"], default="auto")
    o = ap.parse_args(argv)
    if o.where == "sandbox":
        res = o.res
        try:
            spec = resolve_spec(o.film, preset=o.preset, where="sandbox", res=res,
                                jobs=o.jobs, engine=o.engine)
        except RenderError as e:
            print(f"filmkit render: {e}", file=sys.stderr)
            return 2
        if spec.timeline_errors:
            for e in spec.timeline_errors:
                print(f"filmkit render: timeline: {e}", file=sys.stderr)
            return 2
        try:
            return run_sandbox(spec, res)
        except RenderError as e:
            print(f"filmkit render: {e}", file=sys.stderr)
            return 1
    try:
        spec = resolve_spec(o.film, preset=o.preset, where=o.where, res=o.res,
                            jobs=o.jobs, engine=o.engine)
    except RenderError as e:
        print(f"filmkit render: {e}", file=sys.stderr)
        return 2
    errs = preflight(spec)
    if errs:
        print("filmkit render: " + "; ".join(errs), file=sys.stderr)
        return 2

    print(f"render: {spec.preset} {spec.engine} {spec.width}x{spec.height} @ {spec.fps:g} fps, "
          f"{spec.frames} frames -> {_rel(spec.out, spec.film)}", flush=True)
    timings = {}
    start = time.time()
    prev_held = os.environ.get("FK_RENDER_LOCK_HELD")
    try:
        with render_lock():
            os.environ["FK_RENDER_LOCK_HELD"] = "1"
            try:
                t = time.time(); prep(spec); timings["prep"] = time.time() - t
                t = time.time(); render_picture(spec); timings["render"] = time.time() - t
                t = time.time(); track = synthesize_audio(spec); timings["audio"] = time.time() - t
                t = time.time(); finish_film(spec, spec.raw, track); timings["finish"] = time.time() - t
                t = time.time(); checks = check_film(spec, spec.out); timings["checks"] = time.time() - t
                timings["total"] = time.time() - start
                write_report(spec, checks, timings)
            except RenderError as e:
                print(f"filmkit render: {e}", file=sys.stderr)
                return 1
    finally:
        if prev_held is None:
            os.environ.pop("FK_RENDER_LOCK_HELD", None)
        else:
            os.environ["FK_RENDER_LOCK_HELD"] = prev_held
    for n, ok, d in checks:
        tag = "INFO" if ok is None else "PASS" if ok else "FAIL"
        print(f"[{tag}] {n}: {d}")
    print(f"report: {_rel(spec.report, spec.film)}")
    return 1 if any(ok is False for _, ok, _ in checks) else 0


if __name__ == "__main__":
    sys.exit(main())
