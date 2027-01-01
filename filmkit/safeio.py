"""Write a file through an unpredictable temp file in the same directory, then replace the destination."""
import contextlib, fcntl, os, pathlib, stat, tempfile, threading

_UMASK_LOCK = threading.Lock()


def _default_mode():
    try:
        with open("/proc/self/status", encoding="utf-8") as f:
            for line in f:
                if line.startswith("Umask:"):
                    return 0o666 & ~int(line.split()[1], 8)
    except (OSError, ValueError, IndexError):
        pass
    with _UMASK_LOCK:
        mask = os.umask(0)
        os.umask(mask)
    return 0o666 & ~mask


def _dest_mode(dest):
    try:
        st = os.lstat(dest)
    except FileNotFoundError:
        return _default_mode()
    return stat.S_IMODE(st.st_mode) if stat.S_ISREG(st.st_mode) else _default_mode()


def _temp_affixes(dest):
    limit = 255
    try:
        limit = os.pathconf(dest.parent, "PC_NAME_MAX") or 255
    except (OSError, ValueError):
        pass
    budget = max(limit - 8, 1)  # mkstemp appends 8 random characters
    suffix = os.fsencode(dest.suffix)
    if len(suffix) > budget:
        suffix = suffix[-budget:]
    prefix = os.fsencode(f".{dest.name}.tmp.")
    room = max(budget - len(suffix), 0)
    if len(prefix) > room:
        prefix = prefix[:room]
    return os.fsdecode(prefix), os.fsdecode(suffix)


@contextlib.contextmanager
def atomic_replace(dest):
    """Yield a private temp path beside `dest`; replace `dest` with it only when the block succeeds.

    os.replace swaps the directory entry itself, so a pre-existing symlink (or hardlink) at `dest` is
    replaced rather than followed, and the random temp name cannot be planted in advance. A regular
    destination keeps its mode; a new one gets 0666 & ~umask.
    """
    dest = pathlib.Path(dest)
    mode = _dest_mode(dest)
    prefix, suffix = _temp_affixes(dest)
    fd, tmpname = tempfile.mkstemp(prefix=prefix, suffix=suffix, dir=dest.parent)
    os.close(fd)
    tmp = pathlib.Path(tmpname)
    try:
        yield tmp
        os.chmod(tmp, mode)
        os.replace(tmp, dest)
    finally:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass


def _lock_file(dest):
    try:
        st = os.stat(dest.parent)
    except OSError:
        return None
    uid = os.getuid()
    root = pathlib.Path(tempfile.gettempdir()) / f"filmkit-locks-{uid}"
    root.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        rst = os.fstat(fd)
        if rst.st_uid != uid or stat.S_IMODE(rst.st_mode) & 0o077:
            raise PermissionError(f"unsafe lock directory: {root}")
    finally:
        os.close(fd)
    return root / f"{os.name}-{st.st_dev}-{st.st_ino}.lock"


def render_lock_path():
    """One host-wide lock file per user: renders serialise through it in every worktree."""
    return pathlib.Path(tempfile.gettempdir()) / f"filmkit-render-{os.getuid()}.lock"


@contextlib.contextmanager
def render_lock():
    """Hold the host-wide render lock: one render at a time across agents and worktrees.

    Exclusive flock on `render_lock_path()`, the same file `flock(1)` uses in canvas/render.sh, so a Python
    render and a shell render queue behind one lock. FK_RENDER_LOCK=off skips it (tests, one-off previews);
    FK_RENDER_LOCK_HELD=1 skips it too (child of the holder: the parent already serialises this render).
    """
    if os.environ.get("FK_RENDER_LOCK") == "off" or os.environ.get("FK_RENDER_LOCK_HELD") == "1":
        yield
        return
    path = render_lock_path()
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        rst = os.fstat(fd)
        if rst.st_uid != os.getuid() or not stat.S_ISREG(rst.st_mode) or rst.st_nlink != 1:
            raise OSError(f"filmkit: unsafe render lock file {path}")
        if stat.S_IMODE(rst.st_mode) & 0o077:
            try:
                os.fchmod(fd, 0o600)
            except OSError:
                pass
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"waiting for render lock (pid {os.getpid()})", flush=True)
            fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def append_text(dest, text, encoding="utf-8"):
    """Append to a text file by atomically replacing it, never following a symlink or modifying a hardlink target.

    Existing bytes are copied verbatim so line endings and non-UTF-8 history are not rewritten by a text round-trip.
    An exclusive flock on a per-directory sidecar in the system temp dir serialises concurrent appenders in different
    processes without leaving lock files in user folders or deadlocking callers that already flock the parent dir.
    """
    dest = pathlib.Path(dest)
    lock = _lock_file(dest)
    lock_fd = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC | os.O_NOFOLLOW, 0o600) if lock else None
    try:
        if lock_fd is not None:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
        try:
            st = os.lstat(dest)
        except OSError:
            old = b""
        else:
            old = dest.read_bytes() if stat.S_ISREG(st.st_mode) else b""
        with atomic_replace(dest) as tmp:
            tmp.write_bytes(old + text.encode(encoding))
    finally:
        if lock_fd is not None:
            os.close(lock_fd)
