"""Where things are: the kit, Playwright, Chrome, the API key. `doctor()` lists them; `env()` is for subprocesses."""
import importlib.util, os, pathlib, shutil, stat, subprocess
from .safeio import atomic_replace

CACHE = pathlib.Path.home() / ".cache" / "filmkit" / "pw"

def kit():
    return pathlib.Path(__file__).resolve().parents[1]

def _ok(p):
    return bool(p) and (pathlib.Path(p) / "package.json").is_file()

def clean_env(extra=None):
    """Environment for child processes with the API key removed (other settings, PATH and proxy vars kept)."""
    e = {k: v for k, v in os.environ.items() if k != "GEN_API_KEY"}
    if extra: e.update(extra)
    return e

def ff(*a):
    """Run ffmpeg on args (str() each): errors only, overwrite, never reads stdin, key-free env; raises on failure."""
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], check=True, env=clean_env())

def _sh(*cmd):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=clean_env()).stdout.strip()
    except (OSError, subprocess.SubprocessError): return ""

def playwright():
    """Path of the playwright package: $PW, cache, node resolve, global npm root, bounded search of ~."""
    pw = os.environ.get("PW")
    if _ok(pw): return pathlib.Path(pw).resolve()  # Node loads PW from the film or renderer directory
    try: cached = CACHE.read_text().strip() if CACHE.is_file() else ""
    except (OSError, UnicodeDecodeError): cached = ""
    if _ok(cached): return pathlib.Path(cached)
    r = _sh("node", "-e", "console.log(require.resolve('playwright'))")
    hits = [cached, str(pathlib.Path(r).parent) if r else "", _sh("npm", "root", "-g") + "/playwright"]
    if not any(_ok(h) for h in hits):
        found = _sh("find", str(pathlib.Path.home()), "-maxdepth", "8", "-type", "d", "-path",
                    "*node_modules/playwright")
        hits = sorted(found.splitlines(), key=lambda p: "backups" in p)
    pw = next((h for h in hits if _ok(h)), None)
    if pw and pw != cached:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        with atomic_replace(CACHE) as tmp: tmp.write_text(pw)
    return pathlib.Path(pw) if pw else None

def inter_font():
    """Inter reachable by Chromium (fontconfig first, then the fonts-inter package dir); (ok, detail)."""
    hits = _sh("fc-list", ":family=Inter")
    if hits.strip():
        return True, hits.splitlines()[0].split(":")[0].strip() or "Inter"
    d = pathlib.Path("/usr/share/fonts/opentype/inter")
    if d.is_dir():
        files = sorted(d.glob("Inter*"))
        if files:
            return True, str(files[0])
    return False, "Inter missing: install fonts-inter (apt install fonts-inter) or ship it, or Chromium silently falls back to another face"


def doctor():
    """[(name, ok, detail)]: what a film needs on this machine. The key is only ever 'present' or 'missing'."""
    out = [(m, importlib.util.find_spec(m) is not None, "") for m in ("PIL", "requests", "numpy", "scipy")]
    out += [(b, shutil.which(b) is not None, shutil.which(b) or "not on PATH") for b in ("node", "ffmpeg", "ffprobe")]
    pw = playwright(); out.append(("playwright", bool(pw), str(pw or "set PW=/path/to/node_modules/playwright")))
    ch = next((c for c in (os.environ.get("CHROME"), "/usr/bin/google-chrome") if c and os.path.exists(c)), None)
    out.append(("chrome", True, ch or "playwright chromium"))
    ik, idet = inter_font(); out.append(("inter", ik, idet))
    f = pathlib.Path.home() / "secrets" / "apimart_api_key"
    try: st = os.lstat(f)
    except OSError: st = None
    file_ok = st is not None and (stat.S_ISREG(st.st_mode) or f.is_file())
    warn = ""
    if file_ok:
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            warn = "; WARNING key file is not a regular, singly-linked file"
        elif st.st_mode & 0o077:
            warn = "; WARNING file mode is not 600"
        try:
            file_ok = bool(f.read_text(encoding="utf-8").strip())
        except (OSError, UnicodeDecodeError):
            file_ok = False
    ok = bool((os.environ.get("GEN_API_KEY") or "").strip()) or file_ok
    out.append(("api key", ok, ("present" if ok else "missing") + warn))
    return out

def env():
    py = os.pathsep.join(filter(None, [str(kit()), os.environ.get("PYTHONPATH")]))
    e = clean_env()
    e.update(FILMKIT_HOME=str(kit()), PYTHONPATH=py)
    pw = playwright()
    if pw: e["PW"] = str(pw)
    return e
