"""Write a file through an unpredictable temp file in the same directory, then replace the destination."""
import contextlib, os, pathlib, tempfile


@contextlib.contextmanager
def atomic_replace(dest):
    """Yield a private temp path beside `dest`; replace `dest` with it only when the block succeeds.

    os.replace swaps the directory entry itself, so a pre-existing symlink (or hardlink) at `dest` is
    replaced rather than followed, and the random temp name cannot be planted in advance.
    """
    dest = pathlib.Path(dest)
    fd, tmpname = tempfile.mkstemp(prefix=f".{dest.name}.tmp.", suffix=dest.suffix, dir=dest.parent)
    os.close(fd)
    tmp = pathlib.Path(tmpname)
    try:
        yield tmp
        os.replace(tmp, dest)
    finally:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass


def append_text(dest, text, encoding="utf-8"):
    """Append to a text file by atomically replacing it, never following a symlink or modifying a hardlink target.

    Existing bytes are copied verbatim so line endings and non-UTF-8 history are not rewritten by a text round-trip.
    """
    dest = pathlib.Path(dest)
    old = dest.read_bytes() if dest.exists() and not dest.is_symlink() else b""
    with atomic_replace(dest) as tmp:
        tmp.write_bytes(old + text.encode(encoding))
