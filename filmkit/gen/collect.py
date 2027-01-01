"""Copy one delivered image into an art folder, check its alpha, optionally write a preview on a solid background.
python3 -m filmkit.gen.collect --name x.png [--src FILE | --since 'YYYY-MM-DD HH:MM:SS'] [--out DIR] [--preview P.jpg] [--bg R,G,B]
python3 -m filmkit.gen.collect --list --since '...'      # inbox PNGs newer than that time
Without --src it takes the newest PNG in $CHATGPT_INBOX (and its subfolders) after --since.
Prints: 'NAME src=... size=(W, H) mode=... clear=C half=H PASS|HAZE'. PASS means a clean cut-out
(clear > 0.4 and half < 0.03); opaque plates always read HAZE, so judge those by eye.
This is the default CHATGPT_COLLECT for filmkit.gen.chatgpt."""
import argparse, os, shutil, stat, sys, tempfile, time

INBOX = os.environ.get("CHATGPT_INBOX", "")

def _dest_mode(path):
    """Mode a fresh output should get: keep a regular destination's mode, else 0666 & ~umask."""
    try: st = os.lstat(path)
    except FileNotFoundError: pass
    else:
        if stat.S_ISREG(st.st_mode): return stat.S_IMODE(st.st_mode)
    mask = os.umask(0); os.umask(mask)
    return 0o666 & ~mask

def out_name(name):
    if not isinstance(name, str) or not name or name in (".", "..") or "/" in name or "\\" in name or any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise ValueError(f"bad output name {name!r}: use a plain file name, not a path")
    return name

def inbox_files(inbox, exts, since=0.0, skip_hidden=False):
    """[(path, mtime)] for regular non-symlink files under inbox with a suffix in exts and mtime >= since; broken links are skipped."""
    found = []
    for d, dirs, names in os.walk(inbox):
        if skip_hidden: dirs[:] = [x for x in dirs if not x.startswith(".")]
        for n in names:
            if skip_hidden and n.startswith("."): continue
            if os.path.splitext(n)[1].lower() not in exts: continue
            f = os.path.join(d, n)
            try:
                if os.path.islink(f) or not os.path.isfile(f): continue
                m = os.path.getmtime(f)
            except OSError: continue
            if m >= since: found.append((f, m))
    return found

def assign(sent, files):
    """sent: [(name, epoch)] in send order; files: [(path, mtime)] -> {name: newest file after its send and before the next send}."""
    out = {}
    for i, (n, t0) in enumerate(sent):
        t1 = sent[i + 1][1] if i + 1 < len(sent) else float("inf")
        hit = [p for p, m in sorted(files, key=lambda f: f[1]) if t0 <= m < t1]
        if hit: out[n] = hit[-1]
    return out

def verdict(path):
    import numpy as np
    from PIL import Image
    with Image.open(path) as im:
        a = np.array(im.convert("RGBA"))[..., 3]
    clear = float((a < 8).mean()); half = float(((a >= 8) & (a <= 200)).mean())
    return clear, half, ("PASS" if clear > 0.4 and half < 0.03 else "HAZE")

def inbox_pngs(inbox, t0=0):
    """Images anywhere under the inbox (symlinked folders followed once, dot-names skipped), mtime >= t0, oldest first."""
    exts = (".png", ".jpg", ".jpeg", ".webp"); files = []; seen = set()
    for dirpath, dirs, names in os.walk(inbox, followlinks=True):
        real = os.path.realpath(dirpath)
        if real in seen: dirs[:] = []; continue
        seen.add(real)
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for n in sorted(names):
            if n.startswith("."): continue
            f = os.path.join(dirpath, n)
            if os.path.splitext(n)[1].lower() not in exts: continue
            try:
                if not os.path.isfile(f): continue
                mtime = os.path.getmtime(f)
            except OSError: continue                     # broken symlink or vanished entry
            if mtime >= t0: files.append((mtime, f))
    return [f for _, f in sorted(files)]

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--name"); p.add_argument("--src"); p.add_argument("--since")
    p.add_argument("--out", default="."); p.add_argument("--preview"); p.add_argument("--bg", default="30,70,40")
    p.add_argument("--list", action="store_true")
    a = p.parse_args(argv)
    try: t0 = time.mktime(time.strptime(a.since, "%Y-%m-%d %H:%M:%S")) if a.since else 0
    except ValueError: sys.exit(f"bad --since {a.since!r}: need 'YYYY-MM-DD HH:MM:SS'")
    if a.list or not a.src:
        if not INBOX: sys.exit("set CHATGPT_INBOX (where delivered PNGs land), or pass --src")
        files = inbox_pngs(INBOX, t0)
        if a.list:
            for f in files: print(time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(f))), f)
            return
    if not a.name: sys.exit("--name is required")
    try: a.name = out_name(a.name)
    except ValueError as e: sys.exit(str(e))
    bg = None
    if a.preview:
        try: bg = tuple(int(x) for x in a.bg.split(","))
        except ValueError: sys.exit("--bg must be R,G,B numbers")
        if len(bg) != 3 or any(not 0 <= x <= 255 for x in bg): sys.exit("--bg must be R,G,B numbers in 0..255")
    src = a.src or (files[-1] if files else None)
    if not src: sys.exit("no inbox PNG after --since")
    if os.path.islink(os.path.normpath(a.out)): sys.exit(f"{a.out}: refusing a symlinked out dir")
    try: os.makedirs(a.out, exist_ok=True)
    except OSError as e: sys.exit(f"cannot create output directory {a.out}: {e}")
    dst = os.path.abspath(os.path.join(a.out, a.name))
    from PIL import Image
    try:
        if os.path.abspath(src) != dst:
            mode = _dest_mode(dst)
            fd, tmp = tempfile.mkstemp(prefix=f".{a.name}.tmp.", dir=a.out); os.close(fd)
            try:
                with open(src, "rb") as fh: png = fh.read(8) == b"\x89PNG\r\n\x1a\n"
                if png: shutil.copy2(src, tmp)
                else:                                      # the connector may deliver JPEG or WebP; outputs are always PNG
                    with Image.open(src) as im0:
                        im = im0 if im0.mode in ("RGB", "RGBA", "L", "LA", "P") else im0.convert("RGB"); im.save(tmp, "PNG")
                clear, half, v = verdict(tmp)
                os.chmod(tmp, mode); os.replace(tmp, dst)
            finally:
                try: os.unlink(tmp)
                except FileNotFoundError: pass
        else:
            clear, half, v = verdict(dst)
    except OSError as e: sys.exit(f"{a.name}: cannot read {src}: {e}")
    try:
        with Image.open(dst) as im:
            print(f"{a.name} src={src} size={im.size} mode={im.mode} clear={clear:.3f} half={half:.3f} {v}")
            if a.preview:
                prev = im.convert("RGBA"); prev.thumbnail((1200, 1200))
                base = Image.new("RGBA", prev.size, bg + (255,)); base.alpha_composite(prev)
                mode = _dest_mode(a.preview)
                pdir = os.path.dirname(os.path.abspath(a.preview))
                fd, tmp = tempfile.mkstemp(prefix=".preview.tmp.", suffix=os.path.splitext(a.preview)[1], dir=pdir); os.close(fd)
                try:
                    base.convert("RGB").save(tmp, quality=85); os.chmod(tmp, mode); os.replace(tmp, a.preview)
                finally:
                    try: os.unlink(tmp)
                    except FileNotFoundError: pass
    except (OSError, ValueError) as e: sys.exit(f"{a.name}: cannot process {dst}: {e}")

if __name__ == "__main__": main()
