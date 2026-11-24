"""ChatGPT Instant images in your signed-in Chrome, driven by ONE cheap worker per batch (claude -p --chrome, haiku, effort low).
python3 -m filmkit.gen.chatgpt REQUESTS --out DIR [--chat URL] [--dry]
REQUESTS: line 1 is the style header sent with every request; then one 'name: prompt' per line, optionally ending in
'[attach /abs/a.png /abs/b.jpg]' to upload files with that request. '#' lines are comments.
Prints only 'name -> path, size, PASS|HAZE' or 'name -> FAILED: reason'. Recipe: recipes/chatgpt-images.md."""
import argparse, os, pathlib, re, subprocess, sys, time
# Host-specific (set in your environment): ChatGPT must be able to hand the PNG to your machine through a file connector.
COLLECT = os.environ.get("CHATGPT_COLLECT", "")   # script: --src FILE --name N --out DIR -> 'name -> path, size, PASS|HAZE'
INBOX = os.environ.get("CHATGPT_INBOX", "")       # directory where the delivered PNGs land
DELIVER = os.environ.get("CHATGPT_DELIVER", "Deliver the PNG to me through the file connector.")
REDELIVER = os.environ.get("CHATGPT_REDELIVER", "Please deliver that PNG through the file connector now.")
# selectors from research/image-model-bench/code/chatgpt_images.js (Playwright over CDP). The extension's javascript_tool returns about
# 1k chars, so the PNG cannot come back through the page as it does there; the page is used to detect the image, the inbox delivers it.
SEL = dict(box='div.ProseMirror[contenteditable="true"]', send='form button[aria-label="Send"]', image='img[alt^="Generated image"]')

def parse(text):
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if len(lines) < 2: raise ValueError("need a header line and at least one 'name: prompt' line")
    reqs = []
    for l in lines[1:]:
        m = re.fullmatch(r"([\w.-]+):\s*(.+?)\s*(?:\[attach\s+([^\]]+)\])?", l)
        if not m or "[attach" in m[2]: raise ValueError(f"bad request line (attach goes last, with paths): {l[:60]}")
        reqs.append(dict(name=m[1], prompt=m[2], attach=m[3].split() if m[3] else []))
    names = [r["name"] for r in reqs]
    if len(set(names)) != len(names): raise ValueError("duplicate names")
    return lines[0], reqs

def brief(head, reqs, chat=None):
    where = f"Open this chat in a new tab: {chat}" if chat else "Open https://chatgpt.com/ in a new tab (new chat); the model picker must say Instant."
    items = "\n".join(f"{i}. name={r['name']} attach={' '.join(r['attach']) or 'none'}\n   TEXT: {head} {r['prompt']} {DELIVER}"
                      for i, r in enumerate(reqs, 1))
    return f"""You send image requests to ChatGPT in the user's Chrome (claude-in-chrome tools; load them in ONE ToolSearch call:
tabs_context_mcp, tabs_create_mcp, browser_batch, computer, find, file_upload, javascript_tool, get_page_text, tabs_close_mcp).
Be brief; prefer javascript_tool checks to screenshots (scale 0.3 if you must). Selectors (checked on chatgpt.com 2026-11-22):
composer {SEL['box']}, send {SEL['send']}, generated image {SEL['image']} (src is a blob: URL; the Stop button lingers, ignore it).
{where} Wait 10 s after load. For each request below, in order:
a. Read the composer: javascript_tool `document.querySelector('{SEL['box']}').innerText`. If it holds ANY text you did not type, do not
   touch it: print 'STOP composer: <the exact text>' and end. Never select, clear or edit text in the composer. Login page, CAPTCHA or
   usage limit: print 'STOP page: <exact text>' and end.
b. If attach is not none: find the hidden file input "Attach files" and call file_upload with those paths (never click it).
c. Note n = document.querySelectorAll('{SEL['image']}').length. Run Bash `date '+%F %T'`, print 'SENT <name> <that output>'.
   Click the composer, type TEXT exactly, click the send button.
d. Every 20 s (browser_batch: two 10 s waits, then the javascript_tool count) until the count is above n; then wait 15 s and read the
   last reply with get_page_text. If it says delivery did not happen, send once: '{REDELIVER}' and wait 60 s.
   After 4 minutes without a new image print 'FAIL <name> timeout' and go on.
Close only the tab you opened. Final output: only the SENT/FAIL/STOP lines.
Requests:
{items}"""
def assign(sent, files):
    """sent: [(name, epoch)] in send order; files: [(path, mtime)] -> {name: newest file after its send and before the next send}."""
    out = {}
    for i, (n, t0) in enumerate(sent):
        t1 = sent[i + 1][1] if i + 1 < len(sent) else float("inf")
        hit = [p for p, m in sorted(files, key=lambda f: f[1]) if t0 <= m < t1]
        if hit: out[n] = hit[-1]
    return out

def main(argv=None):
    a = argparse.ArgumentParser(); a.add_argument("requests"); a.add_argument("--out", required=True)
    a.add_argument("--chat"); a.add_argument("--dry", action="store_true"); a = a.parse_args(argv)
    head, reqs = parse(pathlib.Path(a.requests).read_text()); b = brief(head, reqs, a.chat)
    if a.dry: print(b); return
    if not INBOX or not COLLECT: sys.exit("set CHATGPT_INBOX (where delivered PNGs land) and CHATGPT_COLLECT (the collect script); see recipes/chatgpt-images.md")
    t0 = time.time(); dirs = sorted({os.path.dirname(os.path.abspath(f)) for q in reqs for f in q["attach"]})
    cmd = ["claude", "-p", b, "--chrome", "--model", "haiku", "--effort", "low", *[x for d in dirs for x in ("--add-dir", d)],
           "--allowedTools", "ToolSearch", "mcp__claude-in-chrome__*", "Bash(date:*)"]; os.makedirs(a.out, exist_ok=True)
    try: r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300 + 300 * len(reqs)); log = r.stdout
    except subprocess.TimeoutExpired as e: log = (e.stdout or b"").decode(); print("worker timed out")   # TimeoutExpired keeps bytes
    pathlib.Path(a.out, "chatgpt_worker.log").write_text(log)
    sent = [(m[1], time.mktime(time.strptime(m[2], "%Y-%m-%d %H:%M:%S"))) for m in re.finditer(r"^SENT (\S+) (\S+ \S+)", log, re.M)]
    for m in re.finditer(r"^(STOP .*|FAIL .*)$", log, re.M): print(m[1])
    files = [(os.path.join(d, f), os.path.getmtime(os.path.join(d, f))) for d, _, fs in os.walk(INBOX) for f in fs
             if f.endswith(".png") and os.path.getmtime(os.path.join(d, f)) >= t0 - 5]
    got = assign(sent, files)
    for q in reqs:
        n = q["name"]
        if n not in got: print(f"{n} -> FAILED: no inbox PNG"); continue
        c = subprocess.run([sys.executable, COLLECT, "--src", got[n], "--name", n + ".png", "--out", a.out], capture_output=True, text=True)
        m = re.search(r"size=(\(\d+, \d+\)).*?(PASS|HAZE)", c.stdout)
        print(f"{n} -> {os.path.join(a.out, n + '.png')}, {m[1]}, {m[2]}" if c.returncode == 0 and m else f"{n} -> FAILED: {(c.stderr or c.stdout).strip()[-80:]}")

if __name__ == "__main__": main()
