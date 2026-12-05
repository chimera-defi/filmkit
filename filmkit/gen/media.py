"""Automated media route: a still, a clip or a music track from code, and pick-up of Flow downloads that FlowDrop delivers.
python3 -m filmkit.gen.media still PROMPT --out DIR [--name N] [--size 16:9] [--model gpt-image-2]
python3 -m filmkit.gen.media clip  PROMPT --out DIR [--name N] [--seconds 3] [--res 360p] [--image F] [--model gemini-omni-1.2-flash]
python3 -m filmkit.gen.media music PROMPT --out DIR [--name N] [--seconds 10] [--bpm 100]
python3 -m filmkit.gen.media collect --out DIR [--inbox ~/drop-inbox] [--since 'YYYY-MM-DD HH:MM:SS'] [--n K] [--wait S]
Every delivery appends one line to DIR/media.log:
  DELIVERED <time> <kind> <model> task=<id> cost=<usd> <bytes>B sha256=<12 hex> <path>
Key: ~/secrets/apimart_api_key (or GEN_API_KEY), never printed. `collect` copies finished files out of the FlowDrop inbox
(the inbox is left alone). Recipe: recipes/media-route.md."""
import argparse, hashlib, os, pathlib, re, shutil, sys, time
import requests
from .gen import load_key, Refused

BASE = os.environ.get("GEN_BASE_URL", "https://api.apimart.ai")
INBOX = os.environ.get("FLOW_INBOX", str(pathlib.Path.home() / "drop-inbox"))
DEFAULT = dict(still="gpt-image-2", clip="gemini-omni-1.2-flash", music="flowmusic")
EXT = {"still": ".png", "clip": ".mp4", "music": ".wav"}

MEDIA = (".mp4", ".mov", ".wav", ".mp3", ".m4a", ".png", ".jpg", ".jpeg", ".webp")   # what `collect` takes from the inbox

def _h():
    return {"Authorization": "Bearer " + load_key("apimart")}

def _red(text):
    """Strip the API key from any text that can reach a log or the terminal."""
    return str(text).replace(load_key("apimart"), "[KEY]")

def _post(path, body):
    r = requests.post(BASE + path, headers={**_h(), "Content-Type": "application/json"}, json=body, timeout=120)
    if r.status_code >= 400:
        raise Refused(_red(f"HTTP {r.status_code} " + r.text[:300]))
    try: return r.json()["data"][0]["task_id"]
    except Exception: raise Refused(_red("no task id: " + r.text[:300]))

def _wait(tid, kind, timeout=900):
    """Poll the task until done; return (file url, usd cost or None)."""
    path = f"/v1/music/tasks/{tid}" if kind == "music" else f"/v1/tasks/{tid}"
    t0 = time.time()
    while time.time() - t0 < timeout:
        d = requests.get(BASE + path, headers=_h(), timeout=60).json().get("data") or {}
        st = d.get("status")
        if st in ("completed", "succeeded"):
            return _url(d["result"], kind), d.get("cost")
        if st in ("failed", "error", "cancelled"):
            raise RuntimeError(_red(f"task {tid} {st}: {str(d.get('error'))[:300]}"))
        time.sleep(5)
    raise TimeoutError(f"task {tid} still pending after {timeout}s")

def _url(res, kind):
    if kind == "music":
        m = res["music"][0]; return m.get("wav_url") or m["audio_url"]
    u = res["images" if kind == "still" else "videos"][0]["url"]
    return u[0] if isinstance(u, list) else u

def _save(src_bytes_iter, dest):
    tmp = dest.with_name(f".{dest.name}.tmp.{os.getpid()}")
    h = hashlib.sha256(); n = 0
    with open(tmp, "wb") as f:
        for chunk in src_bytes_iter:
            f.write(chunk); h.update(chunk); n += len(chunk)
    if n == 0:
        tmp.unlink(); raise RuntimeError(f"empty download for {dest.name}")
    os.replace(tmp, dest)
    return n, h.hexdigest()

def _log(out, kind, model, tid, cost, n, sha, dest):
    line = (f"DELIVERED {time.strftime('%F %T')} {kind} {model} task={tid} "
            f"cost={'?' if cost is None else cost} {n}B sha256={sha[:12]} {dest}")
    with open(out / "media.log", "a") as f: f.write(line + "\n")
    if cost is not None:                                    # the kit's cost.log row (tag, model, cost, note); `Gen` caps do not gate media calls
        with open(out / "cost.log", "a") as f: f.write(f"{dest.stem}\t{model}\t{cost}\tmedia {kind} {tid}\n")
    return line

def make(kind, prompt, out, name=None, model=None, **kw):
    """Generate one still, clip or music track into out/<name>; returns the log line."""
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    model = model or DEFAULT[kind]
    name = name or re.sub(r"\W+", "_", prompt)[:32].strip("_") or kind
    dest = out / (name + EXT[kind])
    if kind == "still":
        tid = _post("/v1/images/generations", {"model": model, "prompt": prompt, "size": kw.get("size", "16:9"), "n": 1})
    elif kind == "clip":
        body = {"model": model, "prompt": prompt, "duration": kw.get("seconds", 3), "resolution": kw.get("res", "360p")}
        if kw.get("image"):
            with open(kw["image"], "rb") as fh:
                body["image_urls"] = [requests.post(BASE + "/v1/uploads/images", headers=_h(), timeout=120,
                                      files={"file": (pathlib.Path(kw["image"]).name, fh, "image/png")}).json()["url"]]
        tid = _post("/v1/videos/generations", body)
    else:
        body = {"model": model, "version": "lyria-3.5", "title": name, "sound_prompt": prompt, "length": kw.get("seconds", 10)}
        if kw.get("bpm"): body["bpm"] = str(kw["bpm"])
        tid = _post("/v1/music/generations", body)
    url, cost = _wait(tid, kind)
    with requests.get(url, stream=True, timeout=300) as r:
        r.raise_for_status()
        n, sha = _save(r.iter_content(1 << 16), dest)
    return _log(out, kind, model, tid, cost, n, sha, dest)

def collect(out, inbox=INBOX, since=0.0, n=1, wait=0):
    """Copy up to n finished files that arrived in the FlowDrop inbox after `since` (epoch), oldest first, waiting up to `wait` s.
    FlowDrop links a file into place only after its sha256 matches, so a visible file is complete."""
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    while True:
        new = sorted((p for p in pathlib.Path(inbox).iterdir()
                      if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in MEDIA and p.stat().st_size > 0 and p.stat().st_mtime >= since),
                     key=lambda p: p.stat().st_mtime)
        if len(new) >= n or time.time() - t0 >= wait: break
        time.sleep(5)
    lines = []
    for p in new[:n]:
        dest = out / p.name
        tmp = dest.with_name(f".{dest.name}.tmp.{os.getpid()}")
        shutil.copy2(p, tmp); os.replace(tmp, dest)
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
    p.add_argument("--n", type=int, default=1); p.add_argument("--wait", type=int, default=0)
    a = p.parse_args(argv)
    if a.kind == "collect":
        since = time.mktime(time.strptime(a.since, "%Y-%m-%d %H:%M:%S")) if a.since else 0.0
        lines = collect(a.out, a.inbox, since, a.n, a.wait)
        print("\n".join(lines) or "nothing new in " + a.inbox); return 0 if lines else 1
    if not a.prompt: p.error("prompt required")
    secs = a.seconds or (10 if a.kind == "music" else 3)
    print(make(a.kind, a.prompt, a.out, a.name, a.model, size=a.size, seconds=secs, res=a.res, image=a.image, bpm=a.bpm))
    return 0

if __name__ == "__main__": sys.exit(main())
