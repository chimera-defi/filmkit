"""Provider-agnostic generation client: submit -> poll -> download, with a cost log.

A Provider maps filmkit's neutral calls onto one HTTP API. Shipped: `ApiMart` (async task API, default) and
`google.Gemini` (GEN_PROVIDER=gemini). Add another by subclassing Provider (~30 lines) and setting
GEN_PROVIDER=module:Class; no kit edit needed (docs/EXTEND.md).
Key: env GEN_API_KEY, else file ~/secrets/<provider>_api_key. Never printed or logged.
"""
import os, re, stat, time, json, math, base64, pathlib, threading
import requests
from ..safeio import atomic_replace, append_text
from .collect import out_name

class Provider:
    name = "base"
    base = os.environ.get("GEN_BASE_URL", "")
    def submit_image(self, model, prompt, refs, size): raise NotImplementedError
    def submit_video(self, model, prompt, image, seconds): raise NotImplementedError
    def poll(self, task_id): raise NotImplementedError   # -> (state, result_url|None, cost|None)

def load_key(name):
    k = os.environ.get("GEN_API_KEY")
    if k and k.strip(): return k.strip()
    f = pathlib.Path.home() / "secrets" / f"{name}_api_key"
    missing = RuntimeError(f"no key: set GEN_API_KEY or write {f} (mode 600)")
    try: st = os.lstat(f)
    except FileNotFoundError: raise missing
    except OSError as e: raise RuntimeError(f"key file {f} unreadable: {e}") from e
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise RuntimeError(f"insecure key file {f}: not a regular, singly-linked file")
    if stat.S_IMODE(st.st_mode) & 0o077:
        raise RuntimeError(f"insecure key file {f}: mode {stat.S_IMODE(st.st_mode):o}, chmod 600 it")
    try: fd = os.open(f, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    except OSError as e: raise RuntimeError(f"key file {f} unreadable: {e}") from e
    try:
        rst = os.fstat(fd)
        if ((rst.st_dev, rst.st_ino) != (st.st_dev, st.st_ino) or not stat.S_ISREG(rst.st_mode)
                or rst.st_nlink != 1 or stat.S_IMODE(rst.st_mode) & 0o077):
            raise RuntimeError(f"insecure key file {f}: changed while opening")
        with os.fdopen(fd, "r", encoding="utf-8") as fh:
            fd = None
            k = fh.read(1 << 20).strip()
    except UnicodeDecodeError as e:
        raise RuntimeError(f"insecure key file {f}: not UTF-8") from e
    finally:
        if fd is not None: os.close(fd)
    if k: return k
    raise missing

class Refused(RuntimeError):
    """Raised by a provider when the submit was provably not accepted (HTTP 4xx, no task in the reply)."""

class CapRefused(RuntimeError):
    """A spend cap (total or video) refused the call before it was submitted."""

def read_budget(folder):
    """Parse `<folder>/BUDGET` ('dollars=D calls=N') -> (dollars, ncalls). Raises Refused if missing or invalid."""
    f = pathlib.Path(folder) / "BUDGET"
    if not f.exists():
        raise Refused(f"no budget: write '{f}' as 'dollars=D calls=N' (the brief or the operator sets it; a session does not raise it)")
    try:
        cap = dict(kv.split("=") for kv in f.read_text().split())
        dollars, ncalls = float(cap["dollars"]), int(cap["calls"])
        assert math.isfinite(dollars) and dollars >= 0 and ncalls >= 0
        return dollars, ncalls
    except Exception:
        raise Refused("BUDGET unreadable: need 'dollars=D calls=N' (finite, not negative); fix it before spending")

def never_sent(e):
    """True only for errors that prove the POST never reached the provider (connect failed); a ReadTimeout or reset may have."""
    return isinstance(e, Refused) or isinstance(e, requests.ConnectTimeout) or (
        isinstance(e, requests.ConnectionError) and ("NewConnectionError" in str(e) or "Failed to establish" in str(e)))

def check_download_url(url):
    """Download URLs from provider responses must be plain http(s) with a public host and no embedded credentials."""
    import ipaddress, socket
    from urllib.parse import urlsplit
    if not isinstance(url, str):
        raise RuntimeError("download URL must be a string")
    def shown():
        return re.sub(r"(?<=://)[^/@\s]+@", "[REDACTED]@", url)[:120]
    try:
        u = urlsplit(url)
    except ValueError as e:
        raise RuntimeError(f"refusing invalid download URL: {shown()}") from e
    if u.scheme not in ("http", "https") or not u.hostname or u.username is not None or u.password is not None:
        raise RuntimeError(f"refusing download URL with unsupported scheme, missing host, or credentials: {shown()}")
    host = u.hostname.rstrip(".").lower()
    if (not host or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in host)
            or host == "localhost" or host.endswith((".localhost", ".local", ".localdomain"))
            or host in ("ip6-localhost", "ip6-loopback")):
        raise RuntimeError(f"refusing download URL on a local or malformed host: {shown()}")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        try:  # decimal / octal / hex / short IPv4 forms that inet_aton resolves (e.g. 2130706433, 127.1)
            ip = ipaddress.ip_address(socket.inet_ntoa(socket.inet_aton(host)))
        except (OSError, ValueError):
            ip = None
    if ip is not None:
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped: ip = ip.ipv4_mapped
        if not ip.is_global:
            raise RuntimeError(f"refusing download URL on a non-public address: {shown()}")
    else:
        try: infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
        except (OSError, UnicodeError): infos = []
        for info in infos:
            try: addr = ipaddress.ip_address(str(info[4][0]).split("%")[0])
            except (IndexError, TypeError, ValueError): continue
            if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped: addr = addr.ipv4_mapped
            if not addr.is_global:
                raise RuntimeError(f"refusing download URL resolving to a non-public address: {shown()}")
    return url

REDIRECTS = (301, 302, 303, 307, 308)

def _addr_key(addr):
    import ipaddress
    s = str(addr).split("%")[0]
    try:
        a = ipaddress.ip_address(s)
        if isinstance(a, ipaddress.IPv6Address) and a.ipv4_mapped: a = a.ipv4_mapped
        return str(a)
    except ValueError:
        return s.lower()

def _public_addrs(host):
    import ipaddress, socket
    ips = set()
    try: infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError): return ips
    for info in infos:
        try: a = ipaddress.ip_address(str(info[4][0]).split("%")[0])
        except (IndexError, TypeError, ValueError): continue
        if isinstance(a, ipaddress.IPv6Address) and a.ipv4_mapped: a = a.ipv4_mapped
        if a.is_global: ips.add(_addr_key(info[4][0]))
    return ips

def _requests_get_pinned(cur, timeout, headers, stream=False):
    """GET cur with the host's public addresses pinned, so a rebinding DNS cannot swap in a private address mid-request."""
    import socket
    from urllib.parse import urlsplit
    host = (urlsplit(cur).hostname or "").lower().rstrip(".")
    pinned = _public_addrs(host) if host else set()
    if not pinned: return requests.get(cur, timeout=timeout, headers=headers, allow_redirects=False, stream=stream)
    real_gai = socket.getaddrinfo
    def gai(h, *a, **k):
        infos = real_gai(h, *a, **k)
        if isinstance(h, str) and h.lower().rstrip(".") == host:
            infos = [i for i in infos if _addr_key(i[4][0]) in pinned]
        return infos
    socket.getaddrinfo = gai
    try:
        return requests.get(cur, timeout=timeout, headers=headers, allow_redirects=False, stream=stream)
    finally:
        socket.getaddrinfo = real_gai

def open_download(url, timeout, headers=None, stream=False):
    """GET a checked public URL with requests, loading a redirect only after its Location is also checked."""
    from urllib.parse import urljoin
    cur = check_download_url(url)
    for _ in range(6):
        r = _requests_get_pinned(cur, timeout, headers, stream=stream)
        if getattr(r, "status_code", None) not in REDIRECTS:
            return r
        hdrs = getattr(r, "headers", None)
        getter = getattr(hdrs, "get", None)
        loc = getter("Location") if callable(getter) else None
        close = getattr(r, "close", None)
        if callable(close): close()
        if not isinstance(loc, str) or not loc:
            raise RuntimeError(f"refusing download redirect without Location: {cur[:120]}")
        cur = check_download_url(urljoin(cur, loc))
    raise RuntimeError(f"refusing download with too many redirects: {url[:120]}")

def _marker_read(path):
    """(bytes or None, lstat) for a regular, singly-linked marker file opened without following symlinks."""
    try: st = os.lstat(path)
    except OSError: return None, None
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1: return None, st
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, "rb") as fh: return fh.read(1 << 20), st
    except OSError: return None, st

def read_marker(path):
    """Text of a regular, singly-linked marker file; '' when missing, unsafe or unreadable."""
    raw, _ = _marker_read(path)
    if raw is None: return ""
    try: return raw.decode("utf-8")
    except UnicodeDecodeError: return ""

def media_task_of(line):
    """Task id from a media.log line (`task=...`), or None."""
    m = re.search(r"task=(\S+)", line); return m.group(1) if m else None

def media_log_state(folder, err):
    """Parse a folder's media.log/cost.log for budget gates. Returns (ml, sub, done, failed, logged, pend, tids).
    `err` is the refusal exception class (CapRefused for Gen, Refused for media)."""
    mf = pathlib.Path(folder) / "media.log"
    if not mf.exists(): return [], [], [], [], set(), [], set()
    try: ml = mf.read_text().splitlines()
    except (OSError, UnicodeDecodeError) as e: raise err(f"media.log unreadable: {e}")
    def flowdrop(l): return (l.split() + ["", "", "", ""])[3] == "flowdrop"
    sub = [l for l in ml if l.startswith("SUBMITTED ")]
    failed = [l for l in ml if l.startswith("FAILED ")]
    done = [l for l in ml if l.startswith("DELIVERED ") and not flowdrop(l)]
    logged = set()                                   # task ids reconciled in the note column of cost.log
    sf = pathlib.Path(folder) / "cost.log"
    if sf.exists():
        try: rows = sf.read_text().splitlines()
        except (OSError, UnicodeDecodeError) as e: raise err(f"cost.log unreadable: {e}")
        for l in rows:
            cols = l.split("\t")
            if len(cols) >= 4: logged.update(cols[3].split())
    settled = {t for l in ml if l.startswith(("DELIVERED ", "FAILED ")) for t in [media_task_of(l)] if t}
    pend = [l for l in sub if media_task_of(l) not in settled]
    tids = {t for l in sub + done + failed for t in [media_task_of(l)] if t}
    return ml, sub, done, failed, logged, pend, tids

def pending_estimate(line, est, err):
    """est= value of a SUBMITTED media.log line, or `est` when the line predates est=; a bad value raises `err`."""
    m = re.search(r"est=(\S+)", line)
    if not m:
        if "est=" in line: raise err(f"media.log has an unreadable pending estimate: {line[:120]}")
        return est
    try: v = float(m.group(1))
    except ValueError: raise err(f"media.log has an unreadable pending estimate: {line[:120]}")
    if not math.isfinite(v) or v <= 0: raise err(f"media.log has an invalid pending estimate: {line[:120]}")
    return v

def _video_body(model, prompt, image_url, seconds):
    """Build /v1/videos/generations body; seedance-* uses image_with_roles (first_frame) + resolution (supports model@720p alias)."""
    base, _, res = model.partition("@")
    body = {"model": base, "prompt": prompt, "duration": seconds}
    if base == "seedance-2.5":
        body["image_with_roles"] = [{"url": image_url, "role": "first_frame"}]
        body["resolution"] = res or "720p"
    else:
        body["image_urls"] = [image_url]
        if base.startswith("MiniMax-Hailuo"): body["first_frame_image"] = image_url   # APIMart 2026-11-29: HTTP 400 "first_frame_image is required"
        if res:
            body["resolution"] = res
    return body

class ApiMart(Provider):
    name = "apimart"
    base = os.environ.get("GEN_BASE_URL", "https://api.apimart.ai")
    def __init__(self):
        self._k = load_key(self.name)
        self.h = {"Authorization": "Bearer " + self._k, "Content-Type": "application/json"}
    def _red(self, t): return t.replace(self._k, "[REDACTED]") if self._k else t
    def _post(self, path, body):
        resp = requests.post(self.base + path, headers=self.h, json=body, timeout=120)
        if 400 <= resp.status_code < 500: raise Refused(f"submit refused: HTTP {resp.status_code} " + self._red(resp.text[:200]))
        r = resp.json()
        try: return r["data"][0]["task_id"]
        except Exception: raise Refused("submit failed: " + self._red(str(r)[:300]))
    def submit_image(self, model, prompt, refs, size):
        body = {"model": model, "prompt": prompt, "size": size, "n": 1}
        if refs: body["image_urls"] = ["data:image/jpeg;base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode() for p in refs]
        return self._post("/v1/images/generations", body)
    def submit_video(self, model, prompt, image, seconds):
        with open(image, "rb") as fh:
            up = requests.post(self.base + "/v1/uploads/images", headers={"Authorization": self.h["Authorization"]},
                               files={"file": (pathlib.Path(image).name, fh, "image/jpeg")}, timeout=120).json()["url"]
        return self._post("/v1/videos/generations", _video_body(model, prompt, up, seconds))
    def poll(self, tid):
        resp = requests.get(f"{self.base}/v1/tasks/{tid}", headers=self.h, timeout=60)
        if resp.status_code == 404: return "failed", None, None      # expired/unknown task: never pending forever
        if resp.status_code in (408, 429) or resp.status_code >= 500: return "pending", None, None   # transient: retry, never fail a paid task
        if resp.status_code >= 400: return "failed", None, None
        try: data = resp.json()
        except ValueError: return "pending", None, None
        d = data.get("data") if isinstance(data, dict) else None
        if not d: return "failed", None, None
        st = d.get("status")
        if st in ("completed", "succeeded"):
            res = d["result"]; kind = "videos" if "videos" in res else "images"
            u = res[kind][0]["url"]; return "done", (u[0] if isinstance(u, list) else u), d.get("cost")
        return ("failed" if st in ("failed", "error", "cancelled") else "pending"), None, None

GEMINI_PREFIXES = ("gemini-", "nano-banana")

def is_gemini_model(model):
    """True when model name explicitly targets Google Gemini / Nano Banana."""
    return isinstance(model, str) and model.startswith(GEMINI_PREFIXES)

def select_provider(model=None):
    """Instantiate the provider for `model` or env GEN_PROVIDER (default: apimart)."""
    if is_gemini_model(model):
        from .google import Gemini
        return Gemini()
    raw = (os.environ.get("GEN_PROVIDER") or "apimart").strip()
    if ":" in raw:   # your own provider, no kit edit: GEN_PROVIDER=my_pkg.my_module:MyProvider (a Provider subclass)
        import importlib
        mod, cls = raw.split(":", 1)
        return getattr(importlib.import_module(mod), cls)()
    env = raw.lower()
    if env == "gemini":
        from .google import Gemini
        return Gemini()
    if env in ("", "apimart"):
        return ApiMart()
    raise ValueError(f"unknown GEN_PROVIDER: {env!r}")

class Gen:
    """gen = Gen(cap=2.5); gen.image('k1', prompt, refs=[...], quality=4.5); gen.video('k1', prompt, image=path)
    cap (USD): a call is refused BEFORE it is submitted when the log total plus `est` (what this call may cost) would
    pass the cap. A paid call is only logged after it returns, so pass an honest `est` for costly calls."""
    def __init__(self, provider=None, out="out", log=None, cap=None, cap_video=None):
        self.cap, self.cap_video = cap, cap_video
        self._explicit_p = provider; self._providers = {}
        self.out = pathlib.Path(out)
        if self.out.is_symlink(): raise ValueError(f"refusing a symlinked out dir: {self.out}")
        self.out.mkdir(parents=True, exist_ok=True)
        # default: cost.log next to the film (the parent of an `art` dir), else inside `out`
        self.log = pathlib.Path(log) if log else (self.out.parent if self.out.name == "art" else self.out) / "cost.log"
        self.log = pathlib.Path(self.log); self._lock = threading.Lock(); self._res = [0.0, 0.0, 0]
        self.cap_calls = None
        if (self.log.parent / "BUDGET").exists():
            try: b_dollars, b_calls = read_budget(self.log.parent)
            except Refused as e: raise CapRefused(str(e)) from e
            self.cap = b_dollars if self.cap is None else min(self.cap, b_dollars)
            self.cap_calls = b_calls
    @property
    def p(self):
        return self._explicit_p if self._explicit_p is not None else self._provider_for(None)
    def _provider_for(self, model=None):
        if self._explicit_p is not None: return self._explicit_p
        raw = (os.environ.get("GEN_PROVIDER") or "apimart").strip()
        key = "gemini" if is_gemini_model(model) else (raw if ":" in raw else raw.lower())
        if key not in self._providers: self._providers[key] = select_provider(model)
        return self._providers[key]
    def _record(self, tag, model, cost, note=""):
        with self._lock: append_text(self.log, f"{tag}\t{model}\t{cost}\t{note}\n")
    def _claim(self, dest, timeout):
        """`<dest>.inflight`, created O_EXCL before submit and holding `<task id>[ recorded]` once submit returns:
        a second run of one key never pays twice; a marker with a task id is resumed (polled), not resubmitted.
        Known gap: a SIGKILL between the provider accepting the POST and the marker write leaves an empty marker
        (no task id), so that one call is paid again after the stale timeout. An empty marker also stays after a
        ReadTimeout or Ctrl-C during submit (the POST may have been accepted): check the provider, then delete it."""
        mark = dest.with_name(dest.name + ".inflight")
        for _ in range(2):
            try: os.close(os.open(mark, os.O_CREAT | os.O_EXCL | os.O_WRONLY)); return mark, None, False
            except FileExistsError:
                raw, st = _marker_read(mark)
                if st is None: continue                     # unlinked under us: claim again
                if stat.S_ISLNK(st.st_mode) or (stat.S_ISREG(st.st_mode) and st.st_nlink != 1):
                    try: mark.unlink()                      # planted symlink or extra hardlink: drop only the link
                    except FileNotFoundError: pass
                    continue
                if not stat.S_ISREG(st.st_mode): raise RuntimeError(f"{dest.name}: marker is not a regular file")
                if raw is None:                             # undecodable marker: treat as empty (no task id) until stale
                    try: age = time.time() - os.lstat(mark).st_mtime
                    except FileNotFoundError: continue
                    parts = []
                else:
                    try: parts = raw.decode("utf-8").split()
                    except UnicodeDecodeError: parts = []
                    age = time.time() - st.st_mtime
                if parts: return mark, parts[0], "recorded" in parts[1:]
                if age < timeout: raise RuntimeError(f"{dest.name}: already in flight")
                mark.unlink(missing_ok=True)            # stale marker from a dead run
        raise RuntimeError(f"{dest.name}: already in flight")
    @staticmethod
    def _mark(mark, text):
        with atomic_replace(mark) as tmp:
            tmp.write_text(text)
    @staticmethod
    def _lock_poll(mark):
        """O_EXCL `<marker>.poll` holding our pid: two live runs never poll one task. A dead owner's lock is taken over."""
        pl = mark.with_name(mark.name + ".poll")
        for _ in range(3):
            try: fd = os.open(pl, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode()); os.close(fd); return pl
            except FileExistsError:
                try:
                    st = os.lstat(pl)
                    if stat.S_ISLNK(st.st_mode) or (stat.S_ISREG(st.st_mode) and st.st_nlink != 1):
                        pl.unlink(missing_ok=True); continue
                    if not stat.S_ISREG(st.st_mode): break
                    fd = os.open(pl, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
                    with os.fdopen(fd, "rb") as fh: raw = fh.read(4096)
                    pid = int(raw.decode("utf-8").strip() or 0)
                    if pid <= 0:                                          # empty lock: its owner may sit between create and write, so only an old one is stale; never kill(0/-1)
                        if time.time() - st.st_mtime < 30: break
                        raise ProcessLookupError
                    os.kill(pid, 0)
                except FileNotFoundError: continue
                except (ProcessLookupError, ValueError, OverflowError, UnicodeDecodeError): pl.unlink(missing_ok=True); continue    # owner is dead
                except PermissionError: pass
                break
        raise RuntimeError(f"{mark.name[:-9]}: already being polled by a live run")
    def _wait(self, tid, timeout, every, prov=None):
        p = prov or self.p
        t0 = time.time()
        while time.time() - t0 < timeout:
            if every and not getattr(p, "sync", False): time.sleep(every)
            try: st, url, cost = p.poll(tid)
            except requests.RequestException: continue   # transient network error: keep polling
            if st != "pending": return st, url, cost
        return "timeout", None, None
    def _pending_media(self, est=0.0):
        """Return (reserved_usd, reserved_video_usd, call_count) from sibling media.log so Gen shares BUDGET with media.py."""
        ml, sub, done, failed, logged, pend, tids = media_log_state(self.log.parent, CapRefused)
        if any(not media_task_of(l) for l in sub):
            raise CapRefused("media.log has a SUBMITTED line with no task id: repair it before spending (it cannot be counted against the budget)")
        if any(not media_task_of(l) for l in done):
            raise CapRefused("media.log has a DELIVERED line with no task id: repair it before spending (it cannot be counted against the budget)")
        for l in done:
            if media_task_of(l) not in logged:
                raise CapRefused(f"media.log has a delivered call (task {media_task_of(l)}) with no cost.log row: add its cost to cost.log before spending")
        def kind_model(l):
            toks = l.split()
            for i, t in enumerate(toks[:6]):
                if t in ("still", "clip", "music"):
                    return t, (toks[i + 1] if i + 1 < len(toks) else "")
            return "", ""
        vid = video_models()
        reserved = video_reserved = 0.0
        for l in pend:
            v = pending_estimate(l, est, CapRefused)
            reserved += v
            kind, model = kind_model(l)
            if kind == "clip" or model.partition("@")[0] in vid:
                video_reserved += v
        return reserved, video_reserved, len(tids)
    def _run(self, tag, model, submit, ext, timeout, every, est=0.0, prov=None):
        p = prov or self.p
        tag = out_name(tag)
        if tag.splitlines() != [tag]:
            raise ValueError(f"bad output name {tag!r}: use a plain file name, not a path")
        if (not isinstance(model, str) or not model or model.splitlines() != [model] or "\t" in model
                or any(ord(c) < 32 or ord(c) == 127 for c in model)):
            raise ValueError(f"bad model name {model!r}: use a plain single-line model name")
        dest = self.out / f"{tag}.{ext}"
        if dest.exists(): return dest                       # idempotent: never pay twice
        mark, tid, recorded = self._claim(dest, timeout)
        try: pl = self._lock_poll(mark)
        except BaseException:
            if tid is None: mark.unlink(missing_ok=True)
            raise
        res = [0.0, 0.0, 0]                                 # this call's reservation: [total, video, calls]
        if tid is None:                                     # a resumed task is already paid: no cap gates
            try:
                with self._lock:                            # check + reserve atomically: parallel calls can't all pass
                    m_res, m_vres, m_calls = self._pending_media(est)
                    capped = self.cap is not None or self.cap_video is not None or self.cap_calls is not None
                    logged_total, logged_video = spend_costs(self.log) if capped and self.log.exists() else (0.0, 0.0)
                    spent = logged_total + self._res[0] + m_res
                    if self.cap is not None and spent + est > self.cap + 1e-9:          # float sums: 3 x 0.14 > 0.42
                        raise CapRefused(f"{tag}: spend cap {self.cap} reached (logged+reserved {spent:.3f} + est {est:.3f}); not submitted")
                    if self.cap_calls is not None:
                        try: rows = self.log.read_text().splitlines() if self.log.exists() else []
                        except (OSError, UnicodeDecodeError) as e: raise CapRefused(f"cost.log unreadable: {e}")
                        g_calls = sum(1 for l in rows if l.strip() and "\tmedia " not in l)
                        if g_calls + m_calls + self._res[2] + 1 > self.cap_calls:
                            raise CapRefused(f"{tag}: call cap {self.cap_calls} reached; not submitted")
                    isv = model in video_models() or model.partition("@")[0] in video_models()
                    if self.cap_video is not None and isv and logged_video + m_vres + self._res[1] + est > self.cap_video + 1e-9:
                        raise CapRefused(f"{tag}: video cap {self.cap_video} reached; not submitted")
                    self._res[0] += est; res[0] = est
                    self._res[2] += 1; res[2] = 1
                    if isv: self._res[1] += est; res[1] = est
            except BaseException: pl.unlink(missing_ok=True); mark.unlink(missing_ok=True); raise
        done = False                                        # marker stays on timeout/Ctrl-C/unknown submit error: the task may be live
        try:
            if tid is None:
                try: tid = submit()
                except BaseException as e:
                    if never_sent(e): mark.unlink(missing_ok=True); raise      # provably refused / never sent: free the key
                    raise RuntimeError(f"{tag}: submit may have been accepted ({type(e).__name__}); empty marker {mark.name} kept so "
                                       "it is not paid twice. Check the provider, then delete the marker to retry") from e
                if not tid: mark.unlink(missing_ok=True); raise RuntimeError(f"{tag}: submit returned no task id")
                self._mark(mark, str(tid))                  # from here a dead run can be resumed
            st, url, cost = self._wait(tid, timeout, every, prov=p)
            if st == "timeout": raise RuntimeError(f"{tag}: {model} timeout (task {tid} kept for resume)")
            extra = p.note(tid) if hasattr(p, "note") else ""
            note = f"{st} {tid}" + (f" {extra}" if extra else "")
            if not recorded and not self._logged(tid):      # cost row first (task id in the note), then the marker
                self._record(tag, model, cost if cost is not None else (0.0 if st != "done" else "?"), note)
            if not recorded: self._mark(mark, f"{tid} recorded")
            if st != "done": done = True; raise RuntimeError(f"{tag}: {model} {st}")
            if isinstance(url, str) and url.startswith("data:"):
                data = base64.b64decode(url.split(",", 1)[1])
            elif isinstance(url, str) and url.startswith("file://"):
                from urllib.parse import unquote, urlparse
                data = pathlib.Path(unquote(urlparse(url).path)).read_bytes()
            else:
                url = check_download_url(url)
                r = open_download(url, 180); r.raise_for_status()
                if isinstance(getattr(r, "url", None), str): check_download_url(r.url)
                if str(r.headers.get("content-type", "")).startswith("text/"): raise RuntimeError(f"{tag}: download is {r.headers['content-type']}, not media (task {tid} kept)")
                data = r.content
            with atomic_replace(dest) as tmp:
                tmp.write_bytes(data)
            done = True; return dest
        finally:
            with self._lock: self._res[0] -= res[0]; self._res[1] -= res[1]; self._res[2] -= res[2]
            pl.unlink(missing_ok=True)
            if done: mark.unlink(missing_ok=True)
    def _logged(self, tid):
        return self.log.exists() and any(tid in l.split("\t")[3:4][0].split() for l in self.log.read_text().splitlines() if l.count("\t") >= 3)
    def image(self, tag, prompt, refs=(), model=None, quality=4.5, size="16:9", est=0.1):
        from .route import pick
        prov = self._provider_for(model)
        model = model or getattr(prov, "default_image", None) or pick("image", quality)["model"]
        return self._run(tag, model, lambda: prov.submit_image(model, prompt, list(refs), size), "png", 400, 4, est, prov=prov)
    def video(self, tag, prompt, image, model=None, quality=4.0, seconds=8, est=0.3):
        from . import route
        if model is None:
            m, seconds, _ = route.video_plan(seconds, quality)
            model = m["model"]
        else:
            base_m = model.partition("@")[0]
            m = next((x for x in route._DB["video"] if x["model"] in (model, base_m)), None)
            if m:
                want = seconds if isinstance(seconds, (int, float)) and not isinstance(seconds, bool) and seconds > 0 else 4
                seconds = route.fit_seconds(m, want)
        prov = self._provider_for(model)
        return self._run(tag, model, lambda: prov.submit_video(model, prompt, str(image), seconds), "mp4", 900, 8, est, prov=prov)


def _video_row(cols, vm):
    """True for video spend: a routed video model (alias ok) or a media clip row (its model may not be in models.json)."""
    if len(cols) > 1 and cols[1].partition("@")[0] in vm: return True
    return len(cols) > 3 and cols[3].split()[:2] == ["media", "clip"]

def spend_costs(log):
    """Strict (total, video) cost sums for a cap decision: every nonblank row must hold a finite, non-negative cost."""
    total, video, vm = 0.0, 0.0, video_models()
    try: lines = pathlib.Path(log).read_text().splitlines()
    except (OSError, UnicodeDecodeError) as e: raise CapRefused(f"cost.log unreadable: {e}")
    for n, line in enumerate(lines, 1):
        if not line.strip(): continue
        c = line.split("\t")
        try: cost = float(c[2])
        except (IndexError, ValueError):
            raise CapRefused(f"cost.log row {n} has no readable cost: repair it before spending")
        if not math.isfinite(cost) or cost < 0:
            raise CapRefused(f"cost.log row {n} has an invalid cost {c[2]!r}: repair it before spending")
        total += cost
        if _video_row(c, vm): video += cost
    return total, video

def video_models():
    return {m["model"] for m in json.loads(pathlib.Path(__file__).with_name("models.json").read_text())["video"]}

def video_cost(log="cost.log"):
    """Sum of cost.log rows for a video model or a media clip."""
    s, vm = 0.0, video_models()
    if not pathlib.Path(log).exists(): return s
    for line in pathlib.Path(log).read_text().splitlines():
        c = line.split("\t")
        try:
            if _video_row(c, vm): s += float(c[2])
        except (IndexError, ValueError): pass
    return s

def total_cost(log="cost.log"):
    s = 0.0
    with open(log) as fh:
        for line in fh:
            try: s += float(line.split("\t")[2])
            except (IndexError, ValueError): pass
    return s
