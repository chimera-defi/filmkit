"""Automated media route: a still, a clip or a music track from code, and pick-up of Flow downloads that FlowDrop delivers.
python3 -m filmkit.gen.media still PROMPT --out DIR [--name N] [--size 16:9] [--model gpt-image-2]
python3 -m filmkit.gen.media clip  PROMPT --out DIR [--name N] [--seconds 3] [--res 360p] [--image F] [--model gemini-omni-1.2-flash]
python3 -m filmkit.gen.media music PROMPT --out DIR [--name N] [--seconds 10] [--bpm 100]
python3 -m filmkit.gen.media collect --out DIR [--inbox ~/drop-inbox] [--since 'YYYY-MM-DD HH:MM:SS'] [--n K] [--wait S]
A paid call needs DIR/BUDGET (`dollars=6 calls=40`): over it, the call is refused before it is sent. The same call twice is not paid
twice: it returns "CACHED" and copies the file (`--fresh` to pay again). Every delivery appends one line to DIR/media.log:
  DELIVERED <time> <kind> <model> task=<id> cost=<usd> <bytes>B sha256=<12 hex> <path>
Key: ~/secrets/apimart_api_key (or GEN_API_KEY), never printed. `collect` copies finished files out of the FlowDrop inbox
(the inbox is left alone). Recipe: recipes/media-route.md."""
import argparse, contextlib, fcntl, hashlib, json, math, os, pathlib, re, shutil, sys, tempfile, threading, time
import requests
from .gen import load_key, read_budget, Refused, media_log_state, media_task_of, pending_estimate, check_download_url, open_download, never_sent, read_marker
from .collect import out_name
from .. import safeio

BASE = os.environ.get("GEN_BASE_URL", "https://api.apimart.ai")
INBOX = os.environ.get("FLOW_INBOX", str(pathlib.Path.home() / "drop-inbox"))
DEFAULT = dict(still="gpt-image-2", clip="gemini-omni-1.2-flash", music="flowmusic")
EXT = {"still": ".png", "clip": ".mp4", "music": ".wav"}

MEDIA = (".mp4", ".mov", ".wav", ".mp3", ".m4a", ".png", ".jpg", ".jpeg", ".webp")   # what `collect` takes from the inbox
_LOCKS, _LOCKS_GUARD = {}, threading.Lock()
_INFLIGHT, _INFLIGHT_GUARD = set(), threading.Lock()   # task ids this process is already polling

@contextlib.contextmanager
def _dir_lock(out):
    """Serialize budget checks and submits per output directory across threads (global process lock) and processes (flock on the dir)."""
    with _LOCKS_GUARD: local = _LOCKS.setdefault(str(out), threading.Lock())
    with local:
        fd = os.open(out, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)

def _h():
    return {"Authorization": "Bearer " + load_key("apimart")}

def _red(text):
    """Strip the API key from any text that can reach a log or the terminal."""
    return str(text).replace(load_key("apimart"), "[KEY]")

def _post(path, body):
    r = requests.post(BASE + path, headers={**_h(), "Content-Type": "application/json"}, json=body, timeout=120)
    if 400 <= r.status_code < 500:
        raise Refused(_red(f"HTTP {r.status_code} " + r.text[:300]))
    if r.status_code >= 500:
        raise RuntimeError(_red(f"submit may have been accepted: HTTP {r.status_code} " + r.text[:300]))
    try: return r.json()["data"][0]["task_id"]
    except Exception: raise Refused(_red("no task id: " + r.text[:300]))

def _wait(tid, kind, timeout=900, poll_interval=5):
    """Poll the task until done; return (file url, usd cost or None). Retries transient 5xx/429/network errors."""
    path = f"/v1/music/tasks/{tid}" if kind == "music" else f"/v1/tasks/{tid}"
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            resp = requests.get(BASE + path, headers=_h(), timeout=60)
        except requests.RequestException:
            time.sleep(poll_interval); continue
        if resp.status_code >= 500 or resp.status_code == 429:
            time.sleep(poll_interval); continue
        if resp.status_code >= 400:
            raise RuntimeError(_red(f"task {tid} HTTP {resp.status_code}: {resp.text[:300]}"))
        try:
            j = resp.json()
        except ValueError:
            time.sleep(poll_interval); continue
        d = j.get("data") if isinstance(j, dict) else None
        if not isinstance(d, dict):
            time.sleep(poll_interval); continue
        st = d.get("status")
        if st in ("completed", "succeeded"):
            return _url(d["result"], kind), d.get("cost")
        if st in ("failed", "error", "cancelled"):
            raise RuntimeError(_red(f"task {tid} {st}: {str(d.get('error'))[:300]}"))
        time.sleep(poll_interval)
    raise TimeoutError(f"task {tid} still pending after {timeout}s")

def _url(res, kind):
    if kind == "music":
        m = res["music"][0]; return m.get("wav_url") or m["audio_url"]
    u = res["images" if kind == "still" else "videos"][0]["url"]
    return u[0] if isinstance(u, list) else u

def _save(src_bytes_iter, dest):
    fd, tmpname = tempfile.mkstemp(prefix=f".{dest.name}.tmp.", dir=dest.parent)
    tmp = pathlib.Path(tmpname)
    h = hashlib.sha256(); n = 0
    try:
        with os.fdopen(fd, "wb") as f:
            for chunk in src_bytes_iter:
                f.write(chunk); h.update(chunk); n += len(chunk)
        if n == 0:
            raise RuntimeError(f"empty download for {dest.name}")
        os.replace(tmp, dest)
    finally:
        try: tmp.unlink()
        except FileNotFoundError: pass
    return n, h.hexdigest()

def _log(out, kind, model, tid, cost, n, sha, dest):
    line = (f"DELIVERED {time.strftime('%F %T')} {kind} {model} task={tid} "
            f"cost={'?' if cost is None else cost} {n}B sha256={sha[:12]} {dest}")
    safeio.append_text(out / "media.log", line + "\n")
    if cost is not None:                                    # shared cost.log row (tag, model, cost, note); both `Gen` and `media` read BUDGET + cost.log
        safeio.append_text(out / "cost.log", f"{dest.stem}\t{model}\t{cost}\tmedia {kind} {tid}\n")
    return line

RATE = dict(still=0.0085, music=0.06, clip={"360p": 0.019, "720p": 0.056})   # measured 12-05 for the default models (recipes/media-route.md)
BILLED = {"gpt-image-2.6-flare": 0.105}                                          # billed above its models.json bench price (12-05: 2 calls, $0.2093); the gate uses the larger
MARGIN = 1.02                                                                   # billed cost runs a little over the measured rate (720p 3 s: $0.168188 vs $0.168)

def _norm(kind, name, kw):
    """The request fields that are really sent, defaults filled in; this is what makes two calls 'the same'."""
    if kind == "still": return {"size": kw.get("size") or "16:9"}
    secs = kw.get("seconds")
    if secs is None: secs = 10 if kind == "music" else 3
    try: ok_secs = isinstance(secs, (int, float)) and not isinstance(secs, bool) and math.isfinite(secs) and secs > 0
    except OverflowError: ok_secs = False
    if not ok_secs:
        raise Refused(f"{kind} needs seconds > 0, got {secs!r}")
    if kind == "clip": return {"seconds": secs, "res": kw.get("res") or "360p"}
    return {"seconds": secs, "bpm": str(kw["bpm"]) if kw.get("bpm") else "", "title": name}

def _price(kind, model, p):
    """Expected USD of one call (an estimate with a margin): measured rate for the default model, else the models.json row; None when unknown."""
    if kind == "clip" and (p["res"] not in RATE["clip"] or p["seconds"] <= 0): raise Refused(f"clip needs res in {sorted(RATE['clip'])} and seconds > 0")
    if model == DEFAULT[kind]:
        return (RATE["clip"][p["res"]] * p["seconds"] if kind == "clip" else RATE[kind]) * MARGIN
    if kind == "music": return None
    with open(pathlib.Path(__file__).with_name("models.json")) as f:
        models = json.load(f).get("video" if kind == "clip" else "image", [])
    for m in models:
        if m["model"] == model:
            return max(m["cost"], BILLED.get(model, 0)) * (p["seconds"] if m["unit"] == "per second" else 1) * MARGIN

def _lines(f): return f.read_text().splitlines() if f.exists() else []

def _budget(out, kind, model, p):
    """Refuse before submitting when DIR/BUDGET (`dollars=6 calls=40`) is missing or unreadable, the price is unknown, a delivery has no billed
    cost, or the call would overrun it. Dollars come from cost.log (every kit call); calls count `media` calls. One session per folder."""
    dollars, ncalls = read_budget(out)
    try:
        rows = [float(l.split("\t")[2]) for l in _lines(out / "cost.log") if l.strip()]
        spent = sum(rows)
        assert all(math.isfinite(x) and x >= 0 for x in (spent, *rows))
    except Exception:
        raise Refused("BUDGET or cost.log unreadable: need 'dollars=D calls=N' (finite, not negative) and cost.log rows 'tag<TAB>model<TAB>cost<TAB>note'; fix it before spending")
    ml, sub, done, failed, logged, pend, tids = media_log_state(out, Refused)
    if any(not media_task_of(l) for l in done): raise Refused("media.log has a DELIVERED line with no task id: repair it before spending (it cannot be counted against the budget)")
    for l in done:
        tid = media_task_of(l)
        if tid not in logged:
            if " cost=? " in l:
                raise Refused("a delivered call has no billed cost (cost=?): read its task's cost and add a row with the task id to cost.log before the next call")
            raise Refused(f"a delivered call (task {tid}) has no cost.log row: add its cost to cost.log before the next call")
    est = _price(kind, model, p)
    if est is None: raise Refused(f"no price for {model} as {kind}: add it to models.json or use a default model")
    if any(not media_task_of(l) for l in sub): raise Refused("media.log has a SUBMITTED line with no task id: repair it before spending (it cannot be counted against the budget)")
    reserved = sum(pending_estimate(l, est, Refused) for l in pend)
    calls = len(tids) + 1                        # one per task id, whether the log holds its SUBMITTED line, its DELIVERED line or both
    if spent + reserved + est > dollars or calls > ncalls:
        raise Refused(f"budget stop: spent ${spent:.3f} + {len(pend)} pending ${reserved:.3f} + this call ~${est:.3f} vs ${dollars}, call {calls} vs {ncalls}. Ask for a new line; do not edit BUDGET yourself")

def _key(kind, prompt, model, p, image):
    img = ""
    if image and kind == "clip":
        try:
            with open(image, "rb") as f:
                img = hashlib.sha256(f.read()).hexdigest()
        except OSError as e:
            raise Refused(f"image unreadable: {e}")
    return hashlib.sha256(json.dumps([kind, model, prompt, p, img], sort_keys=True).encode()).hexdigest()[:16]

def _sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

def _cached(out, key, dest, kind, model):
    """A line when the same call was already paid for and its file is unchanged (media.cache: key, file name, sha256); copies it to dest."""
    try: cache = _lines(out / "media.cache")
    except (OSError, UnicodeDecodeError) as e: raise Refused(f"media.cache unreadable: {e}")
    for l in reversed(cache):
        cols = l.split("\t")
        try: ok_row = len(cols) == 3 and bool(cols[1]) and out_name(cols[1]) == cols[1]
        except ValueError: ok_row = False
        if not ok_row:
            raise Refused("media.cache has a malformed row: repair it before spending")
        k, nm, sha = cols
        if k != key: continue
        src = out / nm
        try: src_ok = src.is_file()
        except OSError as e: raise Refused(f"media.cache file unreadable: {e}")
        if not src_ok: continue
        try: src_sha = _sha(src)
        except OSError as e: raise Refused(f"media.cache file unreadable: {e}")
        if src_sha != sha: continue
        try:
            if dest.exists() and not os.path.samefile(src, dest):
                try: same = _sha(dest) == sha
                except OSError as e: raise Refused(f"{dest.name} is not a readable file: {e}")
                if not same: raise Refused(f"{dest.name} already holds a different file; use another --name")
            if not dest.exists() or dest.is_symlink() or dest.stat().st_nlink > 1:
                fd, tmpname = tempfile.mkstemp(prefix=f".{dest.name}.tmp.", dir=dest.parent); os.close(fd)
                tmp = pathlib.Path(tmpname)
                try:
                    shutil.copyfile(src, tmp); os.replace(tmp, dest)
                finally:
                    try: tmp.unlink()
                    except FileNotFoundError: pass
        except OSError as e: raise Refused(f"media.cache copy failed: {e}")
        return f"CACHED {kind} {model} {dest} (same call as {nm}; --fresh pays again)"

def _pending_task(out, key):
    """Return the task_id of an unsettled SUBMITTED call matching `key` so a crashed poll resumes instead of paying twice."""
    try: ml = _lines(out / "media.log")
    except (OSError, UnicodeDecodeError) as e: raise Refused(f"media.log unreadable: {e}")
    settled = {m.group(1) for l in ml if l.startswith(("DELIVERED ", "FAILED ")) for m in [re.search(r"task=(\S+)", l)] if m}
    for l in reversed(ml):
        if l.startswith("SUBMITTED ") and f" key={key} " in l:
            m = re.search(r"task=(\S+)", l)
            if m and m.group(1) not in settled:
                return m.group(1)
    return None

def _claim(tid):
    """Reserve a submitted task for this process; a parallel call for the same task is refused instead of polling it too."""
    with _INFLIGHT_GUARD:
        if tid in _INFLIGHT:
            raise Refused(f"the same call (task {tid}) is already in flight: wait for it to finish instead of paying twice")
        _INFLIGHT.add(tid)

def _release(tid):
    with _INFLIGHT_GUARD:
        _INFLIGHT.discard(tid)

def make(kind, prompt, out, name=None, model=None, fresh=False, **kw):
    """Generate one still, clip or music track into out/<name>; returns the log line (CACHED, with no spend, when the same call was already paid for)."""
    out = pathlib.Path(out)
    if out.is_symlink(): raise Refused(f"refusing a symlinked out dir: {out}")
    try: out.mkdir(parents=True, exist_ok=True)
    except OSError as e: raise Refused(f"cannot create output directory {out}: {e}")
    model = model or DEFAULT[kind]
    if name is None: name = re.sub(r"\W+", "_", prompt)[:32].strip("_") or kind
    try: name = out_name(name)
    except ValueError as e: raise Refused(str(e))
    if kind == "clip" and kw.get("image") and not pathlib.Path(kw["image"]).is_file():
        raise Refused(f"image not found: {kw['image']}")
    dest = out / (name + EXT[kind])
    p = _norm(kind, name, kw)
    key = _key(kind, prompt, model, p, kw.get("image"))
    if not fresh and (hit := _cached(out, key, dest, kind, model)): return hit
    with _dir_lock(out):
        if not fresh and (hit := _cached(out, key, dest, kind, model)): return hit
        tid = None if fresh else _pending_task(out, key)
        mark = dest.with_name(dest.name + ".inflight")
        if tid is not None:
            # Our own marker (a submit that crashed after logging SUBMITTED) is redundant once the row
            # records the task; a marker holding another key may guard that submit, so keep it.
            if read_marker(mark) == key: mark.unlink(missing_ok=True)
        else:
            _budget(out, kind, model, p)
            load_key("apimart")                         # a missing or insecure key is local: fail before the marker claims an ambiguous submit
            try:
                with os.fdopen(os.open(mark, os.O_CREAT | os.O_EXCL | os.O_WRONLY), "w") as fh: fh.write(key)
            except FileExistsError:
                raise Refused(f"{dest.name}: a previous submit may have been accepted; check the provider, then delete {mark.name} to retry")
            try:
                if kind == "still":
                    tid = _post("/v1/images/generations", {"model": model, "prompt": prompt, "size": p["size"], "n": 1})
                elif kind == "clip":
                    body = {"model": model, "prompt": prompt, "duration": p["seconds"], "resolution": p["res"]}
                    if kw.get("image"):
                        try:
                            with open(kw["image"], "rb") as fh:
                                up = requests.post(BASE + "/v1/uploads/images", headers=_h(), timeout=120,
                                                   files={"file": (pathlib.Path(kw["image"]).name, fh, "image/png")})
                                up.raise_for_status()
                                body["image_urls"] = [up.json()["url"]]
                        except (requests.RequestException, KeyError, ValueError, TypeError, OSError) as e:
                            raise Refused(_red(f"image upload failed: {e}"))
                    tid = _post("/v1/videos/generations", body)
                else:
                    body = {"model": model, "version": "lyria-3.5", "title": name, "sound_prompt": prompt, "length": p["seconds"]}
                    if p["bpm"]: body["bpm"] = p["bpm"]
                    tid = _post("/v1/music/generations", body)
                safeio.append_text(out / "media.log", f"SUBMITTED {time.strftime('%F %T')} {kind} {model} key={key} task={tid} est={_price(kind, model, p):.4f} {dest}\n")   # persisted before polling so a crash resumes without double-paying
                mark.unlink(missing_ok=True)
            except BaseException as e:
                if never_sent(e): mark.unlink(missing_ok=True)   # provably not accepted: free the retry
                raise
        _claim(tid)                                  # inside the lock: a parallel caller for the same task is refused, not polled twice
    try:
        try: url, cost = _wait(tid, kind)
        except RuntimeError:                              # the task failed on the vendor side (billed nothing)
            safeio.append_text(out / "media.log", f"FAILED {time.strftime('%F %T')} {kind} {model} task={tid}\n")
            raise
        with open_download(check_download_url(url), 300) as r:
            r.raise_for_status()
            if isinstance(getattr(r, "url", None), str): check_download_url(r.url)
            n, sha = _save(r.iter_content(1 << 16), dest)
        safeio.append_text(out / "media.cache", f"{key}\t{dest.name}\t{sha}\n")
        return _log(out, kind, model, tid, cost, n, sha, dest)
    finally:
        # Release under the dir lock: a parallel caller reads media.log and claims inside this lock, so it
        # either sees our task still in flight or sees it settled, never a stale pending row after release.
        with _dir_lock(out): _release(tid)

def collect(out, inbox=INBOX, since=0.0, n=1, wait=0):
    """Copy up to n finished files that arrived in the FlowDrop inbox after `since` (epoch), oldest first, waiting up to `wait` s.
    FlowDrop links a file into place only after its sha256 matches, so a visible file is complete."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 1: raise Refused(f"collect needs n >= 1, got {n!r}")
    inbox = pathlib.Path(inbox)
    if not inbox.is_dir(): raise Refused(f"inbox is not a directory: {inbox}")
    out = pathlib.Path(out)
    if out.is_symlink(): raise Refused(f"refusing a symlinked out dir: {out}")
    try: out.mkdir(parents=True, exist_ok=True)
    except OSError as e: raise Refused(f"cannot create output directory {out}: {e}")
    t0 = time.time()
    def ready():
        out_rows = []
        for p in inbox.iterdir():
            if not p.is_file() or p.is_symlink() or p.name.startswith(".") or p.suffix.lower() not in MEDIA: continue
            try: out_name(p.name)
            except ValueError: continue
            try: st = p.stat()
            except OSError: continue
            if st.st_size > 0 and st.st_mtime >= since: out_rows.append((st.st_mtime, p))
        return [p for _, p in sorted(out_rows, key=lambda row: row[0])]
    while True:
        new = ready()
        if len(new) >= n or time.time() - t0 >= wait: break
        time.sleep(5)
    lines = []
    for p in new[:n]:
        dest = out / p.name
        fd, tmpname = tempfile.mkstemp(prefix=f".{dest.name}.tmp.", dir=out); os.close(fd)
        tmp = pathlib.Path(tmpname)
        try:
            shutil.copy2(p, tmp); os.replace(tmp, dest)
        finally:
            try: tmp.unlink()
            except FileNotFoundError: pass
        sha = hashlib.sha256(dest.read_bytes()).hexdigest()
        lines.append(_log(out, "flowdrop", "flow", "-", None, dest.stat().st_size, sha, dest))
    return lines

def main(argv=None):
    p = argparse.ArgumentParser(prog="media", description=__doc__.split("\n")[0])
    p.add_argument("kind", choices=["still", "clip", "music", "collect"])
    p.add_argument("prompt", nargs="?", default="")
    p.add_argument("--out", required=True); p.add_argument("--name"); p.add_argument("--model")
    p.add_argument("--size", default="16:9"); p.add_argument("--seconds", type=int, default=None)
    p.add_argument("--res", default="360p"); p.add_argument("--image"); p.add_argument("--bpm")
    p.add_argument("--inbox", default=INBOX); p.add_argument("--since", help="'YYYY-MM-DD HH:MM:SS' local time")
    p.add_argument("--fresh", action="store_true", help="pay again for a call already made"); p.add_argument("--n", type=int, default=1); p.add_argument("--wait", type=int, default=0)
    a = p.parse_args(argv)
    if a.kind == "collect":
        try:
            since = time.mktime(time.strptime(a.since, "%Y-%m-%d %H:%M:%S")) if a.since else 0.0
            lines = collect(a.out, a.inbox, since, a.n, a.wait)
        except (Refused, ValueError, OSError) as e: print("REFUSED:", e, file=sys.stderr); return 2
        print("\n".join(lines) or "nothing new in " + a.inbox); return 0 if lines else 1
    if not a.prompt: p.error("prompt required")
    secs = a.seconds if a.seconds is not None else (10 if a.kind == "music" else 3)
    try: print(make(a.kind, a.prompt, a.out, a.name, a.model, size=a.size, seconds=secs, res=a.res, image=a.image, bpm=a.bpm, fresh=a.fresh))
    except Refused as e: print("REFUSED:", e, file=sys.stderr); return 2
    except (RuntimeError, requests.RequestException, TimeoutError) as e: print("ERROR:", e, file=sys.stderr); return 1
    except OSError as e: print("REFUSED:", e, file=sys.stderr); return 2
    return 0

if __name__ == "__main__": sys.exit(main())
