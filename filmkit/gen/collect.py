"""Copy one delivered image into an art folder, check its alpha, optionally write a preview on a solid background.
python3 -m filmkit.gen.collect --name x.png [--src FILE | --since 'YYYY-MM-DD HH:MM:SS'] [--out DIR] [--preview P.jpg] [--bg R,G,B]
python3 -m filmkit.gen.collect --list --since '...'      # inbox PNGs newer than that time
Without --src it takes the newest PNG in $CHATGPT_INBOX (and its subfolders) after --since.
Prints: 'NAME src=... size=(W, H) mode=... clear=C half=H PASS|HAZE'. PASS means a clean cut-out
(clear > 0.4 and half < 0.03); opaque plates always read HAZE, so judge those by eye.
This is the default CHATGPT_COLLECT for filmkit.gen.chatgpt."""
import argparse, glob, os, shutil, sys, time

INBOX = os.environ.get("CHATGPT_INBOX", "")

def verdict(path):
    import numpy as np
    from PIL import Image
    a = np.array(Image.open(path).convert("RGBA"))[..., 3]
    clear = float((a < 8).mean()); half = float(((a >= 8) & (a <= 200)).mean())
    return clear, half, ("PASS" if clear > 0.4 and half < 0.03 else "HAZE")

def inbox_pngs(inbox, t0=0):
    exts = (".png", ".jpg", ".jpeg", ".webp")
    files = [f for f in glob.glob(os.path.join(inbox, "*")) + glob.glob(os.path.join(inbox, "*", "*"))
             if os.path.isfile(f) and f.lower().endswith(exts)]
    return sorted((f for f in files if os.path.getmtime(f) >= t0), key=os.path.getmtime)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--name"); p.add_argument("--src"); p.add_argument("--since")
    p.add_argument("--out", default="."); p.add_argument("--preview"); p.add_argument("--bg", default="30,70,40")
    p.add_argument("--list", action="store_true")
    a = p.parse_args(argv)
    t0 = time.mktime(time.strptime(a.since, "%Y-%m-%d %H:%M:%S")) if a.since else 0
    if a.list or not a.src:
        if not INBOX: sys.exit("set CHATGPT_INBOX (where delivered PNGs land), or pass --src")
        files = inbox_pngs(INBOX, t0)
        if a.list:
            for f in files: print(time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(f))), f)
            return
    if not a.name: sys.exit("--name is required")
    src = a.src or (files[-1] if files else None)
    if not src: sys.exit("no inbox PNG after --since")
    os.makedirs(a.out, exist_ok=True)
    dst = os.path.abspath(os.path.join(a.out, a.name))
    from PIL import Image
    if os.path.abspath(src) != dst:
        if open(src, "rb").read(8) == b"\x89PNG\r\n\x1a\n": shutil.copy2(src, dst)
        else:                                          # the connector may deliver JPEG or WebP; outputs are always PNG
            im = Image.open(src); im = im if im.mode in ("RGB", "RGBA", "L", "LA", "P") else im.convert("RGB"); im.save(dst, "PNG")
    im = Image.open(dst); clear, half, v = verdict(dst)
    print(f"{a.name} src={src} size={im.size} mode={im.mode} clear={clear:.3f} half={half:.3f} {v}")
    if a.preview:
        bg = tuple(int(x) for x in a.bg.split(","))
        im = im.convert("RGBA"); im.thumbnail((1200, 1200))
        base = Image.new("RGBA", im.size, bg + (255,)); base.alpha_composite(im)
        base.convert("RGB").save(a.preview, quality=85)

if __name__ == "__main__": main()
