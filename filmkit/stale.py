"""Stale-art keys: a sidecar `<art>.key` holds a hash of what made an image, so an edited prompt or reference is noticed
instead of silently kept (idea from makevoid/claude-make-an-anime, MIT). Nothing here ever pays; a redo archives the old art."""
import datetime, hashlib, json, os, pathlib, stat
from .safeio import append_text, atomic_replace

def input_key(prompt, refs, size, model=None):
    """The exact final prompt, the size and the bytes of each ref in order, plus the model when the plan names one (a changed model is a changed input)."""
    mdl = model.strip() or None if isinstance(model, str) else model
    return hashlib.sha256(json.dumps([prompt, size, [hashlib.sha256(pathlib.Path(r).read_bytes()).hexdigest() for r in refs]] + ([mdl] if mdl else [])).encode()).hexdigest()

def side(dest): return dest.with_name(dest.name + ".key")

def stamp(dest, key, model=None):
    mdl = model.strip() or None if isinstance(model, str) else model
    with atomic_replace(side(dest)) as tmp:
        tmp.write_text(key + (f"\n{mdl}" if mdl else ""))

def _sidecar_lines(dest):
    """Sidecar lines: None when absent; [] when it is a symlink, non-regular, hardlinked, unreadable or not UTF-8."""
    s = side(dest)
    try: st = os.lstat(s)
    except FileNotFoundError: return None
    except OSError: return []
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1: return []
    try:
        fd = os.open(s, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, "rb") as fh: raw = fh.read(1 << 20)
    except OSError: return []
    try: return raw.decode("utf-8").split("\n")
    except UnicodeDecodeError: return []

def model_of(dest):
    """The image model recorded in the sidecar (second line), or None."""
    l = _sidecar_lines(dest) or []
    return l[1].strip() or None if len(l) > 1 else None

def state(dest, key, adopt=True, legacy=None, model=None):
    """'missing', 'fresh' or 'stale'. Art with no sidecar is legacy: fresh, and (adopt) given the key, so old films never pay again.
    `legacy` (the key without a model) still counts as fresh when the sidecar names no model and `model` is unset or the route
    default, the model that made that art; naming any other model is a changed input."""
    if not dest.exists(): return "missing"
    mdl = model.strip() or None if isinstance(model, str) else model
    l = _sidecar_lines(dest)
    if l is None:
        if adopt: stamp(dest, key)
        return "fresh"
    got = l[0].strip() if l else ""
    if got == key or (legacy and got == legacy and model_of(dest) is None and mdl in (None, _default_model())): return "fresh"
    return "stale"

def _default_model():
    from .gen import route
    return route._provider_default_image() or route.pick("image", 4.5)["model"]

def archive(dest, reason, extra=()):
    """Move dest, its sidecar and any extra files to rejected/<stem>_<n><suffix> (n = next free integer); log one line."""
    rej = dest.parent / "rejected"
    if rej.is_symlink(): raise OSError(f"refusing a symlinked rejected dir: {rej}")
    rej.mkdir(exist_ok=True)
    def free(p):
        n = 1
        while (rej / f"{p.stem}_{n}{p.suffix}").exists(): n += 1
        return rej / f"{p.stem}_{n}{p.suffix}"
    for p in [dest, *extra]:
        if p.exists():
            q = free(p); p.rename(q)
            if side(p).exists(): side(p).rename(side(q))
    append_text(rej / "rejected.log", f"{datetime.datetime.now().isoformat(timespec='seconds')}\t{dest.stem}\t{reason}\n")
