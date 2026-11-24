"""Provider-agnostic generation client: submit -> poll -> download, with a cost log.

A Provider maps filmkit's neutral calls onto one HTTP API. `ApiMart` is the one shipped adapter
(async task API); add another by subclassing Provider (~30 lines).
Key: env GEN_API_KEY, else file ~/secrets/<provider>_api_key. Never printed or logged.
"""
import os, time, json, base64, pathlib, threading
import requests

class Provider:
    name = "base"
    base = os.environ.get("GEN_BASE_URL", "")
    def submit_image(self, model, prompt, refs, size): raise NotImplementedError
    def submit_video(self, model, prompt, image, seconds): raise NotImplementedError
    def poll(self, task_id): raise NotImplementedError   # -> (state, result_url|None, cost|None)

def load_key(name):
    k = os.environ.get("GEN_API_KEY")
    if k: return k.strip()
    f = pathlib.Path.home() / "secrets" / f"{name}_api_key"
    if f.exists(): return f.read_text().strip()
    raise RuntimeError(f"no key: set GEN_API_KEY or write {f} (mode 600)")

class ApiMart(Provider):
    name = "apimart"
    base = os.environ.get("GEN_BASE_URL", "https://api.apimart.ai")
    def __init__(self):
        self.h = {"Authorization": "Bearer " + load_key(self.name), "Content-Type": "application/json"}
    def _post(self, path, body):
        r = requests.post(self.base + path, headers=self.h, json=body, timeout=120).json()
        try: return r["data"][0]["task_id"]
        except Exception: raise RuntimeError("submit failed: " + str(r)[:300])
    def submit_image(self, model, prompt, refs, size):
        body = {"model": model, "prompt": prompt, "size": size, "n": 1}
        if refs: body["image_urls"] = ["data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode() for p in refs]
        return self._post("/v1/images/generations", body)
    def submit_video(self, model, prompt, image, seconds):
        up = requests.post(self.base + "/v1/uploads/images", headers={"Authorization": self.h["Authorization"]},
                           files={"file": (pathlib.Path(image).name, open(image, "rb"), "image/jpeg")}, timeout=120).json()["url"]
        return self._post("/v1/videos/generations", {"model": model, "prompt": prompt, "duration": seconds, "image_urls": [up]})
    def poll(self, tid):
        d = requests.get(f"{self.base}/v1/tasks/{tid}", headers=self.h, timeout=60).json().get("data") or {}
        st = d.get("status")
        if st in ("completed", "succeeded"):
            res = d["result"]; kind = "videos" if "videos" in res else "images"
            u = res[kind][0]["url"]; return "done", (u[0] if isinstance(u, list) else u), d.get("cost")
        return ("failed" if st in ("failed", "error", "cancelled") else "pending"), None, None

class Gen:
    """gen = Gen(cap=2.5); gen.image('k1', prompt, refs=[...], quality=4.5); gen.video('k1', prompt, image=path)
    cap (USD): a call is refused BEFORE it is submitted when the log total plus `est` (what this call may cost) would
    pass the cap. A paid call is only logged after it returns, so pass an honest `est` for costly calls."""
    def __init__(self, provider=None, out="out", log=None, cap=None, cap_video=None):
        self.cap, self.cap_video = cap, cap_video
        self.p = provider or ApiMart(); self.out = pathlib.Path(out); self.out.mkdir(parents=True, exist_ok=True)
        # default: cost.log next to the film (the parent of an `art` dir), else inside `out`
        self.log = pathlib.Path(log) if log else (self.out.parent if self.out.name == "art" else self.out) / "cost.log"
        self.log = pathlib.Path(self.log); self._lock = threading.Lock()
    def _record(self, tag, model, cost, note=""):
        with self._lock, open(self.log, "a") as f: f.write(f"{tag}\t{model}\t{cost}\t{note}\n")
    def _claim(self, dest, timeout):
        """`<dest>.inflight`, created O_EXCL before submit and holding `<task id>[ recorded]` once submit returns:
        a second run of one key never pays twice; a marker with a task id is resumed (polled), not resubmitted.
        Known gap: a SIGKILL between the provider accepting the POST and the marker write leaves an empty marker
        (no task id), so that one call is paid again after the stale timeout."""
        mark = dest.with_name(dest.name + ".inflight")
        for _ in range(2):
            try: os.close(os.open(mark, os.O_CREAT | os.O_EXCL | os.O_WRONLY)); return mark, None, False
            except FileExistsError:
                try: parts = mark.read_text().split(); age = time.time() - mark.stat().st_mtime
                except FileNotFoundError: continue          # unlinked under us: claim again
                if parts: return mark, parts[0], "recorded" in parts[1:]
                if age < timeout: raise RuntimeError(f"{dest.name}: already in flight")
                mark.unlink(missing_ok=True)            # stale marker from a dead run
        raise RuntimeError(f"{dest.name}: already in flight")
    @staticmethod
    def _mark(mark, text):
        tmp = mark.with_name(mark.name + ".tmp"); tmp.write_text(text); os.replace(tmp, mark)
    def _wait(self, tid, timeout, every):
        t0 = time.time()
        while time.time() - t0 < timeout:
            time.sleep(every)
            try: st, url, cost = self.p.poll(tid)
            except requests.RequestException: continue   # transient network error: keep polling
            if st != "pending": return st, url, cost
        return "timeout", None, None
    def _run(self, tag, model, submit, ext, timeout, every, est=0.0):
        dest = self.out / f"{tag}.{ext}"
        if dest.exists(): return dest                       # idempotent: never pay twice
        mark, tid, recorded = self._claim(dest, timeout)
        if tid is None:                                     # a resumed task is already paid: no cap gates
            try:
                spent = total_cost(self.log) if self.log.exists() else 0.0
                if self.cap is not None and spent + est > self.cap + 1e-9:          # float sums: 3 x 0.14 > 0.42
                    raise RuntimeError(f"{tag}: spend cap {self.cap} reached (logged {spent:.3f} + est {est:.3f}); not submitted")
                if self.cap_video is not None and model in video_models() and video_cost(self.log) + est > self.cap_video + 1e-9:
                    raise RuntimeError(f"{tag}: video cap {self.cap_video} reached; not submitted")
            except BaseException: mark.unlink(missing_ok=True); raise
        done = False                                        # marker stays on timeout/interrupt: the task is live
        try:
            if tid is None:
                try: tid = submit()
                except BaseException: mark.unlink(missing_ok=True); raise   # nothing accepted: free the key
                if not tid: mark.unlink(missing_ok=True); raise RuntimeError(f"{tag}: submit returned no task id")
                self._mark(mark, str(tid))                  # from here a dead run can be resumed
            st, url, cost = self._wait(tid, timeout, every)
            if st == "timeout": raise RuntimeError(f"{tag}: {model} timeout (task {tid} kept for resume)")
            if not recorded: self._mark(mark, f"{tid} recorded"); self._record(tag, model, cost, st)
            if st != "done": done = True; raise RuntimeError(f"{tag}: {model} {st}")
            dest.write_bytes(requests.get(url, timeout=180).content); done = True; return dest
        finally:
            if done: mark.unlink(missing_ok=True)
    def image(self, tag, prompt, refs=(), model=None, quality=4.5, size="16:9", est=0.1):
        from .route import pick
        model = model or pick("image", quality)["model"]
        return self._run(tag, model, lambda: self.p.submit_image(model, prompt, list(refs), size), "png", 400, 4, est)
    def video(self, tag, prompt, image, model=None, quality=4.0, seconds=8, est=0.3):
        from .route import pick
        model = model or pick("video", quality, seconds)["model"]
        return self._run(tag, model, lambda: self.p.submit_video(model, prompt, str(image), seconds), "mp4", 900, 8, est)

def video_models():
    return {m["model"] for m in json.loads(pathlib.Path(__file__).with_name("models.json").read_text())["video"]}

def video_cost(log="cost.log"):
    """Sum of cost.log rows whose model is a video model."""
    s, vm = 0.0, video_models()
    if not pathlib.Path(log).exists(): return s
    for line in pathlib.Path(log).read_text().splitlines():
        c = line.split("\t")
        try:
            if c[1] in vm: s += float(c[2])
        except (IndexError, ValueError): pass
    return s

def total_cost(log="cost.log"):
    s = 0.0
    for line in open(log):
        try: s += float(line.split("\t")[2])
        except (IndexError, ValueError): pass
    return s
