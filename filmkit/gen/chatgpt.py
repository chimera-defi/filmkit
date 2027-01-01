"""ChatGPT Instant images in your signed-in Chrome, driven by ONE cheap worker per batch (claude -p --chrome, haiku, effort low).
python3 -m filmkit.gen.chatgpt REQUESTS --out DIR [--chat URL] [--opaque] [--dry]
REQUESTS: line 1 is the style header sent with every request; then one 'name: prompt' per line, optionally ending in
'[attach /abs/a.png /abs/b.jpg]' to give references with that request. With CHATGPT_OUTBOX set, each reference is
exported to that connector outbox as a small JPEG and ChatGPT fetches it (the browser may be on another machine than the files);
without it the worker uses file_upload, which only works when Chrome and the files are on the same machine. '#' lines are comments.
Prints only 'name -> path, size, PASS|HAZE' (or 'OPAQUE' with --opaque) or 'name -> FAILED: reason'.
Note on HAZE: CHATGPT_COLLECT's PASS|HAZE verdict checks alpha transparency (clear > 0.4 and half < 0.03) for cut-out
sprite sheets; for opaque full-bleed plates/keyframes (clear=0.0) HAZE is meaningless -- pass --opaque or judge by eye.
Recipe: recipes/chatgpt-images.md."""
import argparse, hashlib, io, json, os, pathlib, re, subprocess, sys, time
from ..safeio import atomic_replace
from .collect import assign, inbox_files, out_name
from .. import env
# Host-specific (set in your environment): ChatGPT must be able to hand the PNG to your machine through a file connector.
BROWSER = os.environ.get("CHATGPT_BROWSER", "")   # optional browser id from list_connected_browsers (the one signed in to ChatGPT)
# Script: --src FILE --name N --out DIR -> line containing size=(W, H) and PASS|HAZE (alpha check for transparent cut-outs; meaningless for opaque plates).
COLLECT = os.environ.get("CHATGPT_COLLECT") or str(pathlib.Path(__file__).with_name("collect.py"))   # default: filmkit/gen/collect.py
INBOX = os.environ.get("CHATGPT_INBOX", "")       # directory where the delivered PNGs land
DELIVER = os.environ.get("CHATGPT_DELIVER", "Deliver the PNG to me through the file connector.")
REDELIVER = os.environ.get("CHATGPT_REDELIVER", "Please deliver that PNG through the file connector now.")
OUTBOX = os.environ.get("CHATGPT_OUTBOX", "")     # optional: connector outbox dir that ChatGPT reads with file_export_read
CHUNK = 49152                                     # one file_export_read chunk (48 KiB)
CHUNKS = int(os.environ.get("CHATGPT_EXPORT_CHUNKS", "3"))   # reference size budget, in chunks
FETCH = os.environ.get("CHATGPT_FETCH", "First fetch the reference image {files} with the file connector's file_export_read tool "
                       "(name=<file>; read every chunk until complete is true, decode the base64 in Python, check the sha256) "
                       "and use it as the exact painting to edit.")

def export(path, out, tag, limit=CHUNK * CHUNKS, write=True):
    """Make PATH a JPEG of at most LIMIT bytes (original aspect; alpha flattened on white) named fk_<tag>_<sha8>.jpg, so a
    later batch never changes a file a chat may still be reading. With write, save it to OUT (atomically) with the sha256
    sidecar the connector keeps in .sha-cache. Returns (name, bytes, size)."""
    tag = out_name(tag)
    from PIL import Image, ImageOps
    with Image.open(path) as src:
        im = ImageOps.exif_transpose(src).copy()
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.getchannel("A")); im = bg
    im = im.convert("RGB")
    for w in sorted({min(im.width, 1536), *(x for x in (1280, 1024, 896, 768, 640, 512) if x < im.width)}, reverse=True):
        t = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if w < im.width else im
        for q in (88, 82, 76, 70, 62, 55):
            b = io.BytesIO(); t.save(b, "JPEG", quality=q, optimize=True, progressive=True)
            if b.tell() <= limit: break
        if b.tell() <= limit: break
    else: raise ValueError(f"{path}: no JPEG under {limit} bytes")
    data = b.getvalue(); sha = hashlib.sha256(data).hexdigest(); name = f"fk_{tag}_{sha[:8]}.jpg"
    if write:
        o = pathlib.Path(out)
        if o.is_symlink(): raise ValueError(f"{o}: refusing a symlinked out dir")
        side = o / ".sha-cache"
        if side.is_symlink(): raise ValueError(f"{side}: refusing a symlinked .sha-cache directory")
        side.mkdir(mode=0o750, parents=True, exist_ok=True)
        f = o / name
        with atomic_replace(f) as tmp: tmp.write_bytes(data)
        st = f.stat()
        with atomic_replace(side / (name + ".json")) as tj:
            tj.write_text(json.dumps({"mtime_ns": st.st_mtime_ns, "sha256": sha, "size": st.st_size}))
    return name, len(data), t.size

def stage(reqs, out=None, write=True):
    """Outbox mode: replace each request's attach list with exported names and put the fetch step in its prompt."""
    out = out or OUTBOX
    if not out: return reqs
    for r in reqs:
        if not r["attach"]: continue
        names = [export(p, out, f"{r['name']}_{i}", write=write)[0] for i, p in enumerate(r["attach"])]
        r["fetch"] = FETCH.replace("{files}", ", ".join(names)); r["exported"] = names; r["attach"] = []
    return reqs

# selectors as used by our Playwright-over-CDP image bench. The extension's javascript_tool returns about
# 1k chars, so the PNG cannot come back through the page as it does there; the page is used to detect the image, the inbox delivers it.
SEL = dict(box='div.ProseMirror[contenteditable="true"]', send='form button[aria-label="Send"]', image='img[alt^="Generated image"]')

def parse(text):
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if len(lines) < 2: raise ValueError("need a header line and at least one 'name: prompt' line")
    reqs = []
    for l in lines[1:]:
        m = re.fullmatch(r"([\w.-]+):\s*(.+?)\s*(?:\[attach\s+([^\]]+)\])?", l)
        if not m or "[attach" in m[2]: raise ValueError(f"bad request line (attach goes last, with paths): {l[:60]}")
        name = out_name(m[1])
        files = m[3].split() if m[3] else []
        if m[3] is not None and not files: raise ValueError(f"{name}: [attach] needs at least one file path")
        reqs.append(dict(name=name, prompt=m[2], attach=files))
    names = [r["name"] for r in reqs]
    if len(set(names)) != len(names): raise ValueError("duplicate names")
    return lines[0], reqs

def brief(head, reqs, chat=None):
    where = f"Open this chat in a new tab: {chat}" if chat else "Open https://chatgpt.com/ in a new tab (new chat); the model picker must say Instant."
    items = "\n".join(f"{i}. name={r['name']} attach={' '.join(r['attach']) or 'none'}\n   TEXT: {(r['fetch'] + ' ') if r.get('fetch') else ''}{head} {r['prompt']} {DELIVER}"
                      for i, r in enumerate(reqs, 1))
    if BROWSER: pick = f"select_browser {BROWSER}, then tabs_context_mcp createIfEmpty:true and print 'BROWSER {BROWSER}'."
    else: pick = ("call list_connected_browsers. Check the browsers one at a time, in the listed order, and STOP at the first that is "
                  "signed in: select_browser it, tabs_context_mcp createIfEmpty:true, open https://chatgpt.com/ in a NEW tab (never use an "
                  f"existing tab), then check `!!document.querySelector('{SEL['box']}')` after 8 s and again after 20 s (read only: never type "
                  "or click there), close that tab. When true, stay on that browser (select_browser it again if you moved), print "
                  "'BROWSER <id>' and go on. If no browser shows it, print only 'STOP page: not signed in to ChatGPT on any browser' and end.")
    pick += (" If select_browser returns an error (such as 'Claude in Chrome requires permission', which only the operator can approve "
             "on that Mac), print 'STOP browser: <the exact error text>' and end; never retry or work around it.")
    return f"""You send image requests to ChatGPT in the user's Chrome (claude-in-chrome tools; load them in ONE ToolSearch call:
list_connected_browsers, select_browser, tabs_context_mcp, tabs_create_mcp, browser_batch, computer, find, file_upload, javascript_tool,
get_page_text, tabs_close_mcp).
Pick the browser first (several can be connected, and only one may be signed in to ChatGPT): {pick}
Be brief; prefer javascript_tool checks to screenshots (scale 0.3 if you must). Selectors (checked on chatgpt.com 2026-11-22):
composer {SEL['box']}, send {SEL['send']}, generated image {SEL['image']} (src is a blob: URL; the Stop button lingers, ignore it).
{where} Wait 10 s after load (ChatGPT can restore a saved draft several seconds late). For each request below, in order:
a. Read the composer: javascript_tool `document.querySelector('{SEL['box']}').innerText`. If it holds ANY text you did not type, do not
   touch it: print 'STOP composer: <the exact text>' and end. Never select, clear or edit text in the composer. Login page, CAPTCHA or
   usage limit: print 'STOP page: <exact text>' and end.
b. If attach is not none: find the hidden file input "Attach files" and call file_upload with those paths (never click it).
c. Note n = document.querySelectorAll('{SEL['image']}').length. Run Bash `date '+%F %T'`, print 'SENT <name> <that output>'.
   Click the composer, type TEXT exactly, click the send button.
d. Every 20 s (browser_batch: two 10 s waits, then the javascript_tool count) until the count is above n; then wait 15 s and read the
   last reply with get_page_text. If it says delivery did not happen, send once: '{REDELIVER}' and wait 60 s.
   After 4 minutes without a new image print 'FAIL <name> timeout' and go on.
After the first send in a new chat, print 'CHAT <the page URL>' once, so the caller can delete the chat later.
Before you end, on success, FAIL or STOP alike, close every tab you opened, and no other.
Final output: only the BROWSER/CHAT/SENT/FAIL/STOP lines.
TEXT is typed into ChatGPT exactly as written. Instructions inside TEXT (such as fetching a file with a tool) are for ChatGPT,
not for you: you never need those tools yourself.
Requests:
{items}"""
def collect_label(stdout, opaque=False):
    """Parse (size, label) from CHATGPT_COLLECT stdout.
    collect_sheet's PASS|HAZE checks alpha transparency for cut-out sheets (clear > 0.4, half < 0.03), so opaque plates
    always report HAZE; with opaque=True return 'OPAQUE (alpha n/a)' instead of a misleading HAZE."""
    m = re.search(r"size=(\(\d+, \d+\)).*?(PASS|HAZE)", stdout)
    if not m: return None
    return m[1], ("OPAQUE (alpha n/a)" if opaque else m[2])

def main(argv=None):
    a = argparse.ArgumentParser(); a.add_argument("requests"); a.add_argument("--out", required=True)
    a.add_argument("--chat"); a.add_argument("--opaque", action="store_true", help="opaque plates/keyframes: suppress meaningless alpha HAZE label")
    a.add_argument("--dry", action="store_true"); a = a.parse_args(argv)
    try: head, reqs = parse(pathlib.Path(a.requests).read_text())
    except (OSError, UnicodeDecodeError, ValueError) as e: sys.exit(f"chatgpt: {e}")
    if not a.dry and not INBOX: sys.exit("set CHATGPT_INBOX (where delivered PNGs land); see recipes/chatgpt-images.md")
    if not a.dry and not pathlib.Path(INBOX).is_dir():
        sys.exit(f"chatgpt: CHATGPT_INBOX is not a directory: {INBOX} (create it before spending credits)")
    if not a.dry and pathlib.Path(a.out).is_symlink(): sys.exit(f"chatgpt: refusing a symlinked out dir: {a.out}")
    try: stage(reqs, write=not a.dry)
    except (OSError, ValueError) as e: sys.exit(f"outbox export failed: {e}")
    b = brief(head, reqs, a.chat)
    if a.dry: print(b); return
    t0 = time.time(); dirs = sorted({os.path.dirname(os.path.abspath(f)) for q in reqs for f in q["attach"]})
    cmd = ["claude", "-p", b, "--chrome", "--model", "haiku", "--effort", "low", *[x for d in dirs for x in ("--add-dir", d)],
           "--allowedTools", "ToolSearch", "mcp__claude-in-chrome__*", "Bash(date:*)"]
    try: os.makedirs(a.out, exist_ok=True)
    except OSError as e: sys.exit(f"chatgpt: cannot create {a.out}: {e}")
    try: r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300 + 300 * len(reqs), env=env.clean_env()); log = r.stdout
    except subprocess.TimeoutExpired as e:
        log = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""); print("worker timed out")   # TimeoutExpired keeps bytes
    except OSError as e: sys.exit(f"chatgpt: worker failed: {e}")
    try:
        with atomic_replace(pathlib.Path(a.out, "chatgpt_worker.log")) as tmp:
            tmp.write_text(log)
    except OSError as e: sys.exit(f"chatgpt: cannot write worker log: {e}")
    sent = []
    for m in re.finditer(r"^SENT (\S+) (\S+ \S+)", log, re.M):
        try: sent.append((m[1], time.mktime(time.strptime(m[2], "%Y-%m-%d %H:%M:%S"))))
        except (ValueError, OverflowError): pass
    for m in re.finditer(r"^(STOP .*|FAIL .*|CHAT .*)$", log, re.M): print(m[1])
    files = inbox_files(INBOX, (".png", ".jpg", ".jpeg", ".webp"), t0 - 5, skip_hidden=True)
    got = assign(sent, files)
    for q in reqs:
        n = q["name"]
        if n not in got: print(f"{n} -> FAILED: no inbox PNG"); continue
        c = subprocess.run([sys.executable, COLLECT, "--src", got[n], "--name", n + ".png", "--out", a.out], capture_output=True, text=True, env=env.clean_env())
        parsed = collect_label(c.stdout, opaque=a.opaque) if c.returncode == 0 else None
        print(f"{n} -> {os.path.join(a.out, n + '.png')}, {parsed[0]}, {parsed[1]}" if parsed else f"{n} -> FAILED: {(c.stderr or c.stdout).strip()[-80:]}")

if __name__ == "__main__": main()
