"""Google Flow video clips in your signed-in Chrome, driven by ONE cheap worker per batch (claude -p --chrome, haiku, effort low).
python3 -m filmkit.gen.flow REQUESTS --out DIR [--project URL] [--model MODEL] [--aspect 16:9] [--credit-cap N] [--dry]
REQUESTS: line 1 is the style/camera header sent with every request; then one 'name: prompt' per line, optionally ending in
'[frame /abs/start.png]' or '[frame /abs/start.png /abs/end.png]' for Frames-to-Video, or '[ingredients /abs/sheet.png ...]'
(1-3 character sheets) for Ingredients-to-Video, which keeps a character's look from its sheet (omit both for Text-to-Video).
'#' lines are comments. file_upload only works when Chrome and the frame files are on the same machine (on a remote Linux host driving
Mac Chrome, paths must be on the Mac or staged there first).
Prints only 'name -> path, <bytes> B' or 'name -> FAILED: reason' (plus any PROJECT/STOP/FAIL lines from the worker).
Recipe: recipes/google-flow.md."""
import argparse, os, pathlib, re, shutil, subprocess, sys, time
from ..safeio import atomic_replace
from .collect import assign, inbox_files, out_name
from .. import env

URL = os.environ.get("FLOW_URL", "https://labs.google/fx/tools/flow")
BROWSER = os.environ.get("FLOW_BROWSER", "")            # optional browser id from list_connected_browsers (signed in to Google Flow)
INBOX = os.environ.get("FLOW_INBOX", "")                # directory where downloaded .mp4 clips land (synced Chrome Downloads)
MODEL = os.environ.get("FLOW_MODEL", "Veo 3.1 Lite")    # 10 Flow credits per 8 s 720p clip on Google AI Plus (~$0.25)
ASPECT = os.environ.get("FLOW_ASPECT", "16:9")          # Landscape 16:9 (or 9:16)
CREDIT_CAP = os.environ.get("FLOW_CREDIT_CAP", "")      # optional integer max Flow credits to spend in one batch

def parse(text):
    """Parse a Flow requests file: header line + 'name: prompt [frame /start.png [/end.png]]' or '[ingredients a.png ...]' lines."""
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if len(lines) < 2:
        raise ValueError("need a header line and at least one 'name: prompt' line")
    reqs = []
    for l in lines[1:]:
        m = re.fullmatch(r"([\w.-]+):\s*(.+?)\s*(?:\[(frame|ingredients)\s+([^\]]+)\])?", l)
        if not m or "[frame" in m[2] or "[ingredients" in m[2]:
            raise ValueError(f"bad request line (one [frame ...] or [ingredients ...] goes last): {l[:60]}")
        name = out_name(m[1])
        files = m[4].split() if m[4] else []
        if m[3] and not files:
            raise ValueError(f"{name}: [{m[3]}] needs at least one file path")
        frames = files if m[3] == "frame" else []
        ingredients = files if m[3] == "ingredients" else []
        if len(frames) > 2:
            raise ValueError(f"{name}: at most 2 frames (start and optional end), got {len(frames)}")
        if len(ingredients) > 3:
            raise ValueError(f"{name}: at most 3 ingredients, got {len(ingredients)}")
        reqs.append(dict(name=name, prompt=m[2], frames=frames, ingredients=ingredients))
    names = [r["name"] for r in reqs]
    if len(set(names)) != len(names):
        raise ValueError("duplicate names")
    return lines[0], reqs

def brief(head, reqs, project=None, model=None, aspect=None, credit_cap=None):
    """Build the single-worker claude -p --chrome brief for Google Flow."""
    url = project or URL
    mdl = model or MODEL
    asp = aspect or ASPECT
    if credit_cap is not None:
        cap = credit_cap
    elif str(CREDIT_CAP).strip():
        try: cap = int(CREDIT_CAP)
        except ValueError: raise ValueError(f"FLOW_CREDIT_CAP must be an integer, got {CREDIT_CAP!r}")
    else:
        cap = None
    where = f"Open this Flow project in a NEW tab: {url}" if project else f"Open {url} in a NEW tab and start a new project."
    cap_line = (f"Credit cap for this batch: {cap} Flow credits total. Read the credit balance before every clip; "
                f"if spending the next clip would pass {cap} spent in this batch or drop below the clip's credit cost, "
                "do NOT click Generate: print 'STOP credits: <balance> (cap reached)' and end.") if cap is not None else (
                "Read the credit balance before and after every clip; if the page shows insufficient credits or a quota/limit wall, "
                "print 'STOP credits: <exact text>' and end.")
    def mode(r):
        if r.get("ingredients"): return f"ingredients-to-video ingredients={' '.join(r['ingredients'])}"
        return f"{'frames-to-video' if r['frames'] else 'text-to-video'} frames={' '.join(r['frames']) or 'none'}"
    items = "\n".join(f"{i}. name={r['name']} mode={mode(r)}\n   TEXT: {head} {r['prompt']}" for i, r in enumerate(reqs, 1))
    if BROWSER:
        pick = f"select_browser {BROWSER}, then tabs_context_mcp createIfEmpty:true and print 'BROWSER {BROWSER}'."
    else:
        pick = ("call list_connected_browsers. Check the browsers one at a time, in the listed order, and STOP at the first that is "
                f"signed in to Google Flow: select_browser it, tabs_context_mcp createIfEmpty:true, open {URL} in a NEW tab (never use an "
                "existing tab), wait 8 s, and check page text/DOM (read only: never click sign-in or type credentials). Close that probe tab. "
                "When signed in (no Google sign-in button/login form), stay on that browser (select_browser it again if you moved), print "
                "'BROWSER <id>' and go on. If no browser is signed in, print only 'STOP page: not signed in to Google Flow on any browser' and end.")
    pick += (" If select_browser returns an error (such as 'Claude in Chrome requires permission', which only the operator can approve "
             "on that Mac), print 'STOP browser: <the exact error text>' and end; never retry or work around it.")
    return f"""You generate video clips in Google Flow in the user's Chrome (claude-in-chrome tools; load them in ONE ToolSearch call:
list_connected_browsers, select_browser, tabs_context_mcp, tabs_create_mcp, browser_batch, computer, find, file_upload, javascript_tool,
get_page_text, tabs_close_mcp).
Pick the browser first (several can be connected, and only one may be signed in to Google Flow): {pick}
Be brief; prefer get_page_text / javascript_tool checks to screenshots (scale 0.5 if you must; javascript_tool returns ~1k chars max).
{where} Wait 8 s after load.
Hard safety rules:
- Login form, Google sign-in wall, CAPTCHA, consent/terms wall, or quota/limit notice: print 'STOP page: <exact text>' and end.
  Never enter credentials, never click through a CAPTCHA, never bypass a gate.
- Never select, clear or edit prompt text you did not type: if the prompt composer already holds text, print 'STOP composer: <exact text>' and end.
- Before the first Generate, open Flow's settings menu and verify: model = '{mdl}', aspect = '{asp}', and outputs per prompt = 1
  (Flow can default to 2 outputs, which doubles credit spend). If you cannot confirm 1 output, print 'STOP page: could not set 1 output' and end.
- {cap_line}
For each request below, in order:
a. Check the prompt box is empty (read only). If non-empty, print 'STOP composer: <exact text>' and end.
b. Read the current Flow credit balance (before). Check mode: if frames is not none, select Frames to Video and upload the start frame
   (and second path as end frame if given); if mode is ingredients-to-video, select Ingredients to Video and add each ingredients path
   as an ingredient (only those; remove any ingredient left from an earlier clip). In text or frames mode, remove any
   ingredient left from an earlier clip first. Upload via file_upload on the hidden file input
   (never click an OS file picker). If file_upload fails (e.g. remote host path missing on the Chrome machine), print
   'FAIL <name> upload: <exact error>' and go on.
c. Run Bash `date '+%F %T'`, print 'SENT <name> <that output>'. Type TEXT into the prompt box and click Generate.
d. Poll every 20 s (browser_batch: two 10 s computer waits — wait max is 10 s — then get_page_text / javascript_tool check for the new
   finished <video> tile) until the clip finishes (typically 55-95 s on Veo 3.1 Lite). After 4 minutes without a finished clip,
   print 'FAIL <name> timeout' and go on.
e. Click Download (720p MP4) on the new clip so Chrome saves the MP4, wait 5 s, read the credit balance (after), and print
   'DONE <name> credits=<before>-><after>'.
When you start a new project, print 'PROJECT <the project URL>' once, so the caller can delete it later.
Before you end, on success, FAIL or STOP alike, close every tab you opened, and no other.
Final output: only the BROWSER/PROJECT/SENT/DONE/FAIL/STOP lines.
Requests:
{items}"""

def assign_in_order(done, files):
    """FlowDrop stamps a file when it reaches the host, seconds after the click, so send windows can mix clips up.
    done: names in send order that printed DONE; files: [(path, mtime)]. Pairs the k-th DONE with the k-th arrival;
    None unless the counts match (main() then names nothing and prints COUNTS DIFFER)."""
    arrived = [p for p, _ in sorted(files, key=lambda f: f[1])]
    return dict(zip(done, arrived)) if len(arrived) == len(done) else None

def parse_log(log):
    """Extract structured events from flow_worker.log."""
    sent = []
    for m in re.finditer(r"^SENT (\S+) (\S+ \S+)", log, re.M):
        try: sent.append((m[1], time.mktime(time.strptime(m[2], "%Y-%m-%d %H:%M:%S"))))
        except (ValueError, OverflowError): pass
    done = {m[1]: m[2] for m in re.finditer(r"^DONE (\S+)[ \t]*(.*)$", log, re.M)}
    notes = [m[1] for m in re.finditer(r"^(PROJECT .*|STOP .*|FAIL .*)$", log, re.M)]
    return dict(sent=sent, done=done, notes=notes)

def collect_mp4(src, out_dir, name):
    """Copy a downloaded MP4 atomically into out_dir/<name>.mp4; returns (dest_path, size_bytes)."""
    if pathlib.Path(out_dir).is_symlink(): raise ValueError(f"refusing a symlinked out dir: {out_dir}")
    name = out_name(name)
    dest = pathlib.Path(out_dir) / f"{name}.mp4"
    with atomic_replace(dest) as tmp:
        shutil.copy2(src, tmp)
    return str(dest), dest.stat().st_size

def main(argv=None):
    p = argparse.ArgumentParser(prog="flow", description=__doc__.split("\n")[0])
    p.add_argument("requests"); p.add_argument("--out", required=True)
    p.add_argument("--project", help="existing Google Flow project URL (default: start new project)")
    p.add_argument("--model", default=None, help=f"Flow model name (default: {MODEL})")
    p.add_argument("--aspect", default=None, help=f"aspect ratio (default: {ASPECT})")
    p.add_argument("--credit-cap", type=int, default=None, help="max Flow credits to spend in this batch")
    p.add_argument("--dry", action="store_true", help="print worker brief without launching Chrome/claude")
    a = p.parse_args(argv)
    try: head, reqs = parse(pathlib.Path(a.requests).read_text())
    except (OSError, UnicodeDecodeError, ValueError) as e: sys.exit(f"flow: {e}")
    if not a.dry and not INBOX:
        sys.exit("set FLOW_INBOX (directory where downloaded Flow .mp4 clips land); see recipes/google-flow.md")
    if not a.dry and not pathlib.Path(INBOX).is_dir():
        sys.exit(f"flow: FLOW_INBOX is not a directory: {INBOX} (create it before spending credits)")
    if not a.dry and pathlib.Path(a.out).is_symlink(): sys.exit(f"flow: refusing a symlinked out dir: {a.out}")
    try: b = brief(head, reqs, project=a.project, model=a.model, aspect=a.aspect, credit_cap=a.credit_cap)
    except ValueError as e: sys.exit(f"flow: {e}")
    if a.dry:
        print(b); return 0
    raw_wait = os.environ.get("FLOW_WAIT", "180")
    try: wait = int(raw_wait)
    except ValueError: sys.exit(f"flow: FLOW_WAIT must be an integer number of seconds, got {raw_wait!r}")
    t0 = time.time()
    dirs = sorted({os.path.dirname(os.path.abspath(f)) for q in reqs for f in q["frames"] + q["ingredients"]})
    cmd = ["claude", "-p", b, "--chrome", "--model", "haiku", "--effort", "low",
           *[x for d in dirs for x in ("--add-dir", d)],
           "--allowedTools", "ToolSearch", "mcp__claude-in-chrome__*", "Bash(date:*)"]
    try: os.makedirs(a.out, exist_ok=True)
    except OSError as e: sys.exit(f"flow: cannot create {a.out}: {e}")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300 + 360 * len(reqs), env=env.clean_env())
        log = r.stdout
    except subprocess.TimeoutExpired as e:
        log = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        print("worker timed out")
    except OSError as e: sys.exit(f"flow: worker failed: {e}")
    try:
        with atomic_replace(pathlib.Path(a.out, "flow_worker.log")) as tmp:
            tmp.write_text(log)
    except OSError as e: sys.exit(f"flow: cannot write worker log: {e}")
    ev = parse_log(log)
    for line in ev["notes"]:
        print(line)
    done = [n for n, _ in ev["sent"] if n in ev["done"]]
    def scan():
        return inbox_files(INBOX, (".mp4",), t0, skip_hidden=True)   # arrival is stamped on this host, after the batch started
    files = scan()
    for _ in range(wait // 5):   # FlowDrop copies after the Mac's 5 s check; wait for the last clip
        if len(files) >= len(done): break
        time.sleep(5); files = scan()
    got = assign_in_order(done, files)
    if got is None:
        print(f"COUNTS DIFFER: {len(done)} clips DONE, {len(files)} MP4s arrived in {INBOX}; naming none by send window (files stay in the inbox: python3 -m filmkit.gen.media collect)")
        got = {}
    for q in reqs:
        n = q["name"]
        if n not in got:
            print(f"{n} -> FAILED: no inbox MP4"); continue
        try:
            dest, size = collect_mp4(got[n], a.out, n)
        except OSError as e:
            print(f"{n} -> FAILED: inbox MP4 unreadable: {e}"); continue
        extra = f" ({ev['done'][n]})" if ev["done"].get(n) else ""
        print(f"{n} -> {dest}, {size} B{extra}")
    return 0

if __name__ == "__main__": sys.exit(main())
