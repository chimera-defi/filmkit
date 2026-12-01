"""Generic file connector for the ChatGPT image route: file_upload (ChatGPT -> INBOX_DIR), file_export_read and file_list (OUTBOX_DIR -> ChatGPT).
Run: INBOX_DIR=... OUTBOX_DIR=... MCP_TOKEN=... uv run --with "mcp<2" server.py   (see README.md; tested with mcp 1.30)"""
import base64, binascii, hashlib, hmac, os, pathlib, re

CHUNK = 49152                                   # 48 KiB, what filmkit/gen/chatgpt.py expects

def kind(b):
    if b.startswith(b"\x89PNG\r\n\x1a\n"): return ".png"
    if b.startswith(b"\xff\xd8\xff"): return ".jpg"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return ".webp"
    return None

def clean(name):
    name = os.path.basename(name.replace("\\", "/"))
    return re.sub(r"[^A-Za-z0-9._-]", "_", name).lstrip(".")[:100] or "image"

def save(inbox, name, b64, max_bytes):
    if len(b64) > max_bytes * 4 // 3 + 8: raise ValueError("file too large")
    try: data = base64.b64decode(b64, validate=True)
    except (binascii.Error, ValueError): raise ValueError("data is not valid base64")
    if len(data) > max_bytes: raise ValueError("file too large")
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

def build(inbox, outbox, max_mb=20, public_host=""):
    from mcp.server.fastmcp import FastMCP
    from mcp.server.transport_security import TransportSecuritySettings
    hosts, origins = ["127.0.0.1:*", "localhost:*"], ["http://127.0.0.1:*", "http://localhost:*"]
    if public_host: hosts.append(public_host); origins.append("https://" + public_host)
    m = FastMCP("file-connector", stateless_http=True, json_response=True,
                transport_security=TransportSecuritySettings(allowed_hosts=hosts, allowed_origins=origins))
    @m.tool()
    def file_upload(name: str, data_base64: str) -> dict:
        """Save a base64 PNG/JPEG/WebP image into the inbox under a sanitized name; never overwrites."""
        return save(inbox, name, data_base64, int(max_mb * 1024 * 1024))
    @m.tool()
    def file_export_read(name: str, offset: int = 0) -> dict:
        """Read one 48 KiB base64 chunk of an outbox file from offset; repeat with next_offset until complete is true."""
        return read(outbox, name, offset)
    @m.tool()
    def file_list() -> list:
        """List the files in the outbox."""
        return listing(outbox)
    return m

def guard(app, token, max_bytes):
    async def reply(send, status, text):
        await send({"type": "http.response.start", "status": status, "headers": [(b"content-type", b"text/plain")]})
        await send({"type": "http.response.body", "body": text})
    async def run(scope, receive, send):
        if scope["type"] == "http":
            h = dict(scope["headers"])
            if not hmac.compare_digest(h.get(b"authorization", b"").decode().encode(), f"Bearer {token}".encode()):
                return await reply(send, 401, b"unauthorized")
            if int(h.get(b"content-length", b"0") or 0) > max_bytes * 4 // 3 + 4096:   # before the body is read
                return await reply(send, 413, b"too large")
        await app(scope, receive, send)
    return run

if __name__ == "__main__":
    import uvicorn
    e = os.environ
    token = e.get("MCP_TOKEN", "")
    if not token or not e.get("INBOX_DIR"): raise SystemExit("set MCP_TOKEN and INBOX_DIR (and OUTBOX_DIR to serve reference files)")
    cap = int(float(e.get("MAX_MB", "20")) * 1024 * 1024)
    m = build(e["INBOX_DIR"], e.get("OUTBOX_DIR", e["INBOX_DIR"] + "-outbox"), cap / 1048576, e.get("PUBLIC_HOST", ""))
    uvicorn.run(guard(m.streamable_http_app(), token, cap), host=e.get("HOST", "127.0.0.1"), port=int(e.get("PORT", "8765")), log_level="warning")
