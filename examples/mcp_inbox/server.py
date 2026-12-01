"""Generic file connector for the ChatGPT image route: file_import (ChatGPT -> INBOX_DIR), file_export_read and file_list (OUTBOX_DIR -> ChatGPT).
Run: INBOX_DIR=... OUTBOX_DIR=... MCP_TOKEN=... uv run --with "mcp<2" server.py   (see README.md; tested with mcp 1.30)"""
import asyncio, base64, hashlib, hmac, os, pathlib, re, time, urllib.parse, urllib.request

CHUNK = 49152                                   # 48 KiB, what filmkit/gen/chatgpt.py expects

def kind(b):
    if b.startswith(b"\x89PNG\r\n\x1a\n"): return ".png"
    if b.startswith(b"\xff\xd8\xff"): return ".jpg"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return ".webp"
    return None

def clean(name):
    name = os.path.basename(name.replace("\\", "/"))
    return re.sub(r"[^A-Za-z0-9._-]", "_", name).lstrip(".")[:100] or "image"

FILE_HOSTS = ("oaiusercontent.com", "oaisdmntprcentralus.blob.core.windows.net")   # where ChatGPT serves materialized files

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): raise ValueError("redirect refused")

def fetch(url, hosts, max_bytes):
    """Download a materialized file: HTTPS on 443, no credentials, allowed hosts only, no redirects, capped."""
    u = urllib.parse.urlsplit(url)
    host = (u.hostname or "").lower()
    if u.scheme != "https" or u.port not in (None, 443) or u.username or u.password:
        raise ValueError("download_url must be HTTPS on port 443 without credentials")
    if not any(host == h or host.endswith("." + h) for h in hosts): raise ValueError("download host not allowed")
    end, data = time.monotonic() + 60, b""                    # one deadline for the whole download (a stalled read can add up to its 20 s timeout)
    with urllib.request.build_opener(NoRedirect, urllib.request.ProxyHandler({})).open(url, timeout=20) as r:
        while len(data) <= max_bytes:
            if time.monotonic() > end: raise ValueError("download too slow")
            b = r.read(1 << 16)
            if not b: break
            data += b
    if len(data) > max_bytes: raise ValueError("file too large")
    return data

def save(inbox, name, data, expected_sha256=""):
    if expected_sha256 and hashlib.sha256(data).hexdigest() != expected_sha256.lower(): raise ValueError("sha256 mismatch")
    ext = kind(data)
    if not ext: raise ValueError("not a PNG, JPEG or WebP image")
    stem, old = os.path.splitext(clean(name))
    if old.lower() not in (".png", ".jpg", ".jpeg", ".webp"): stem = clean(name)
    d = pathlib.Path(inbox)
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / f".{os.urandom(6).hex()}.tmp"
    try:
        tmp.write_bytes(data)
        for i in range(1000):                   # link() fails if the target exists, so nothing is overwritten
            f = d / (stem + ("" if i == 0 else f"-{i}") + ext)
            try: os.link(tmp, f); break
            except FileExistsError: continue
        else: raise ValueError("no free name")
    finally:
        tmp.unlink(missing_ok=True)
    return {"saved": f.name, "bytes": len(data)}

def _file(outbox, name):
    root = pathlib.Path(outbox).resolve()
    f = (root / name).resolve()
    if f.parent != root or f.name.startswith(".") or (root / name).is_symlink() or not f.is_file():
        raise ValueError("no such file")
    return f

def sha256(f):
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""): h.update(block)
    return h.hexdigest()

def read(outbox, name, offset=0):
    f = _file(outbox, name)
    size = f.stat().st_size
    if not 0 <= offset <= size: raise ValueError("offset out of range")
    with open(f, "rb") as fh:
        fh.seek(offset)
        b = fh.read(CHUNK)
    return {"name": f.name, "offset": offset, "size": size, "sha256": sha256(f), "data": base64.b64encode(b).decode(),
            "next_offset": offset + len(b), "complete": offset + len(b) >= size}

def listing(outbox):
    d = pathlib.Path(outbox)
    if not d.is_dir(): return []
    files = [p for p in sorted(d.iterdir()) if p.is_file() and not p.is_symlink() and not p.name.startswith(".")]
    return [{"name": p.name, "size": p.stat().st_size} for p in files]

def build(inbox, outbox, max_mb=20, public_host="", hosts=FILE_HOSTS):
    from mcp.server.fastmcp import FastMCP
    from mcp.server.transport_security import TransportSecuritySettings
    allowed, origins = ["127.0.0.1:*", "localhost:*"], ["http://127.0.0.1:*", "http://localhost:*"]
    if public_host: allowed.append(public_host); origins.append("https://" + public_host)
    m = FastMCP("file-connector", stateless_http=True, json_response=True,
                transport_security=TransportSecuritySettings(allowed_hosts=allowed, allowed_origins=origins))
    @m.tool(meta={"openai/fileParams": ["file"]})   # ChatGPT hands the file over as {download_url, file_id, file_name}
    async def file_import(file: dict, expected_sha256: str = "") -> dict:
        """Save the attached PNG/JPEG/WebP image into the inbox under a sanitized name; never overwrites.
        Pass the sha256 you computed in your sandbox as expected_sha256."""
        data = await asyncio.to_thread(fetch, str(file.get("download_url", "")), hosts, int(max_mb * 1024 * 1024))
        return save(inbox, file.get("file_name") or file.get("file_id") or "image", data, expected_sha256)
    @m.tool()
    def file_export_read(name: str, offset: int = 0) -> dict:
        """Read one 48 KiB base64 chunk of an outbox file from offset; repeat with next_offset until complete is true."""
        return read(outbox, name, offset)
    @m.tool()
    def file_list() -> list:
        """List the files in the outbox."""
        return listing(outbox)
    return m

def guard(app, token):
    async def reply(send, status, text):
        await send({"type": "http.response.start", "status": status, "headers": [(b"content-type", b"text/plain")]})
        await send({"type": "http.response.body", "body": text})
    async def run(scope, receive, send):
        if scope["type"] == "http":
            h = dict(scope["headers"])
            if not hmac.compare_digest(h.get(b"authorization", b"").decode().encode(), f"Bearer {token}".encode()):
                return await reply(send, 401, b"unauthorized")
            try: n = int(h.get(b"content-length", b"0") or 0)
            except ValueError: n = 1 << 30
            if n > 65536:                                      # tool calls are small; the image itself is downloaded
                return await reply(send, 413, b"too large")
        await app(scope, receive, send)
    return run

if __name__ == "__main__":
    import uvicorn
    e = os.environ
    token = e.get("MCP_TOKEN", "")
    if not token or not e.get("INBOX_DIR"): raise SystemExit("set MCP_TOKEN and INBOX_DIR (and OUTBOX_DIR to serve reference files)")
    cap = int(float(e.get("MAX_MB", "20")) * 1024 * 1024)
    hosts = tuple(h.strip() for h in e.get("FILE_HOSTS", ",".join(FILE_HOSTS)).split(",") if h.strip())
    m = build(e["INBOX_DIR"], e.get("OUTBOX_DIR", e["INBOX_DIR"] + "-outbox"), cap / 1048576, e.get("PUBLIC_HOST", ""), hosts)
    uvicorn.run(guard(m.streamable_http_app(), token), host=e.get("HOST", "127.0.0.1"), port=int(e.get("PORT", "8765")), log_level="warning")
