"""filmkit clean FILM [--apply]: list regenerable caches, raw outputs and gate artifacts with sizes.

Dry run by default: nothing is deleted. --apply deletes only those paths -- never sources, approved art
(art/, final*.mp4, poster.jpg, review strips) -- and prints the bytes reclaimed per path.
"""
import argparse, pathlib, shutil, sys

from .render import _symlink_component


def _human(n):
    n = float(n)
    for unit, div in (("B", 1), ("KB", 1024), ("MB", 1024 ** 2), ("GB", 1024 ** 3), ("TB", 1024 ** 4)):
        if n < div * 1024 or unit == "TB":
            v = n / div
            return f"{v:.0f}{unit}" if unit == "B" else f"{v:.1f}{unit}"
    return f"{n:.0f}B"


def _dir_bytes(root):
    total = 0
    for p in pathlib.Path(root).rglob("*"):
        try:
            if not p.is_symlink() and p.is_file():
                total += p.lstat().st_size
        except OSError:
            pass
    return total


def _entry_bytes(p):
    p = pathlib.Path(p)
    try:
        if p.is_dir() and not p.is_symlink():
            return _dir_bytes(p)
        return p.stat().st_size if p.exists() else 0
    except OSError:
        return 0


def _refuses(film, paths):
    """Symlinked deletable paths (or symlinks inside deletable dirs): never delete through a link."""
    bad = []
    for p in paths:
        link = _symlink_component(p, film)
        if link is not None:
            bad.append(str(link))
            continue
        if pathlib.Path(p).is_dir() and not pathlib.Path(p).is_symlink():
            for q in pathlib.Path(p).rglob("*"):
                if q.is_symlink():
                    bad.append(str(q))
    return sorted(set(bad))


def candidates(film):
    """[(category, relpath)] existing regenerable paths, in delete order."""
    film = pathlib.Path(film)
    out = film / "out"
    final = out / "final.mp4"
    rows = []
    cache = film / ".fk_cache"
    if cache.exists():
        rows.append(("regenerable caches", ".fk_cache"))
    rej = film / "art" / "rejected"
    if rej.exists():
        rows.append(("regenerable caches", "art/rejected"))
    draft = out / "draft"
    if draft.exists():
        rows.append(("raw outputs", "out/draft"))
    if final.exists() and not final.is_symlink():
        for name in ("out/film.mp4", "out/track.wav"):
            p = film / name
            if p.exists() and not p.is_symlink():
                try:
                    fresh = final.stat().st_mtime >= p.stat().st_mtime
                except OSError:
                    fresh = True
                if fresh:
                    rows.append(("raw outputs", name))
    for name in ("review/gate", "review/reader"):
        p = film / name
        if p.exists():
            rows.append(("gate artifacts", name))
    return rows


def _is_film(film):
    """A film dir carries at least one of these; without one, --apply must not trust film-shaped names."""
    return any((film / n).is_file() for n in ("timeline.json", "manifest.json", "plan.json"))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="filmkit clean", description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("film", help="film directory")
    ap.add_argument("--apply", action="store_true", help="delete the listed paths (dry run by default)")
    o = ap.parse_args(argv)
    film = pathlib.Path(o.film).resolve()
    if not film.is_dir():
        print(f"filmkit clean: film directory not found: {film}", file=sys.stderr)
        return 2
    if o.apply and not _is_film(film):
        print(f"filmkit clean: not a film directory (no timeline.json, manifest.json or plan.json): "
              f"{film}", file=sys.stderr)
        return 2
    rows = candidates(film)
    paths = [film / rel for _, rel in rows]
    bad = _refuses(film, paths)
    if bad:
        for b in bad:
            print(f"filmkit clean: refusing symlinked path: {b}", file=sys.stderr)
        return 2
    total = 0
    if not rows:
        print("nothing regenerable to clean")
        return 0
    last = None
    for cat, rel in rows:
        if cat != last:
            print(cat + ":")
            last = cat
        p = film / rel
        n = _entry_bytes(p)
        total += n
        print(f"  {rel}  {_human(n)}  ({n} bytes)")
    if not o.apply:
        print(f"total {_human(total)} would be reclaimed (dry run; --apply deletes)")
        return 0
    reclaimed = 0
    for cat, rel in rows:
        p = film / rel
        n = _entry_bytes(p)
        try:
            if p.is_dir() and not p.is_symlink():
                shutil.rmtree(p)
            else:
                p.unlink()
        except OSError as e:
            print(f"filmkit clean: cannot delete {rel}: {e}", file=sys.stderr)
            return 1
        reclaimed += n
        print(f"deleted {rel}  ({n} bytes reclaimed)")
    print(f"total {_human(reclaimed)} reclaimed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
