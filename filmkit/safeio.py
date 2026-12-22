"""Write a file through an unpredictable temp file in the same directory, then replace the destination."""
import contextlib, fcntl, os, pathlib, stat, tempfile


def _default_mode():
    try:
        with open("/proc/self/status", encoding="utf-8") as f:
            for line in f:
                if line.startswith("Umask:"):
                    return 0o666 & ~int(line.split()[1], 8)
    except OSError:
        pass
    mask = os.umask(0)
    os.umask(mask)
    return 0o666 & ~mask


def _dest_mode(dest):
    try:
        st = os.lstat(dest)
    except FileNotFoundError:
        return _default_mode()
    return stat.S_IMODE(st.st_mode) if stat.S_ISREG(st.st_mode) else _default_mode()


@contextlib.contextmanager
def atomic_replace(dest):
    """Yield a private temp path beside `dest`; replace `dest` with it only when the block succeeds.

    os.replace swaps the directory entry itself, so a pre-existing symlink (or hardlink) at `dest` is
    replaced rather than followed, and the random temp name cannot be planted in advance. A regular
    destination keeps its mode; a new one gets 0666 & ~umask.
    """
    dest = pathlib.Path(dest)
    mode = _dest_mode(dest)
    fd, tmpname = tempfile.mkstemp(prefix=f".{dest.name}.tmp.", suffix=dest.suffix, dir=dest.parent)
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
    root = pathlib.Path(tempfile.gettempdir()) / f"filmkit-locks-{os.getuid()}"
    root.mkdir(mode=0o700, exist_ok=True)
    return root / f"{os.name}-{st.st_dev}-{st.st_ino}.lock"


def append_text(dest, text, encoding="utf-8"):
    """Append to a text file by atomically replacing it, never following a symlink or modifying a hardlink target.

    Existing bytes are copied verbatim so line endings and non-UTF-8 history are not rewritten by a text round-trip.
    An exclusive flock on a per-directory sidecar in the system temp dir serialises concurrent appenders in different
    processes without leaving lock files in user folders or deadlocking callers that already flock the parent dir.
    """
    dest = pathlib.Path(dest)
    lock = _lock_file(dest)
    lock_fd = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o600) if lock else None
    try:
        if lock_fd is not None:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
        old = dest.read_bytes() if dest.exists() and not dest.is_symlink() else b""
        with atomic_replace(dest) as tmp:
            tmp.write_bytes(old + text.encode(encoding))
    finally:
        if lock_fd is not None:
            os.close(lock_fd)
