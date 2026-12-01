"""Generic file connector for the ChatGPT image route: file_upload (ChatGPT -> INBOX_DIR), file_export_read and file_list (OUTBOX_DIR -> ChatGPT).
Run: INBOX_DIR=... OUTBOX_DIR=... MCP_TOKEN=... uv run --with mcp server.py   (see README.md)"""
import base64, binascii, hashlib, hmac, json, os, pathlib, re

CHUNK = 49152                                   # 48 KiB, what filmkit/gen/chatgpt.py expects
MAGIC = ((b"\x89PNG\r\n\x1a\n", ".png"), (b"\xff\xd8\xff", ".jpg"))

def kind(b):
    for m, ext in MAGIC:
        if b.startswith(m): return ext
    return ".webp" if b[:4] == b"RIFF" and b[8:12] == b"WEBP" else None

def clean(name):
    return re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(name.replace("\\", "/"))).lstrip(".")[:100] or "image"

def save(inbox, name, b64, max_bytes):
    if len(b64) > max_bytes * 4 // 3 + 8: raise ValueError("file too large")
    try: data = base64.b64decode(b64, validate=True)
    except (binascii.Error, ValueError): raise ValueError("data is not valid base64")
    if len(data) > max_bytes: raise ValueError("file too large")
    ext = kind(data)
    if not ext: raise ValueError("not a PNG, JPEG or WebP image")
    stem, old = os.path.splitext(clean(name))
    stem = stem if old.lower() in (".png", ".jpg", ".jpeg", ".webp") else clean(name)
    d = pathlib.Path(inbox); d.mkdir(parents=True, exist_ok=True)
    tmp = d / f".{os.urandom(6).hex()}.tmp"; tmp.write_bytes(data)
    for i in range(1000):                       # link() fails if the target exists, so nothing is overwritten
        f = d / (stem + ("" if i == 0 else f"-{i}") + ext)
        try: os.link(tmp, f); break
        except FileExistsError: continue
    else: raise ValueError("no free name")
    os.unlink(tmp)
    return {"saved": f.name, "bytes": len(data)}

def _file(outbox, name):
    root = pathlib.Path(outbox).resolve(); f = (root / name).resolve()
    if f.parent != root or name.startswith(".") or not f.is_file(): raise ValueError("no such file")
    return f

def sha256(f):
    """sha256 of F, cached in .sha-cache/<file>.json as {mtime_ns, sha256, size} (the format the kit writes)."""
    st = f.stat(); side = f.parent / ".sha-cache" / (f.name + ".json")
    try:
        c = json.loads(side.read_text())
        if c["mtime_ns"] == st.st_mtime_ns and c["size"] == st.st_size: return c["sha256"]
    except (OSError, ValueError, KeyError): pass
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    try:
        side.parent.mkdir(exist_ok=True); tmp = side.with_name("." + side.name + ".tmp")
        tmp.write_text(json.dumps({"mtime_ns": st.st_mtime_ns, "sha256": h, "size": st.st_size})); os.replace(tmp, side)
    except OSError: pass
    return h

def read(outbox, name, offset=0):
    f = _file(outbox, name); size = f.stat().st_size
    if not 0 <= offset <= size: raise ValueError("offset out of range")
    with open(f, "rb") as fh: fh.seek(offset); b = fh.read(CHUNK)
    return {"name": f.name, "offset": offset, "size": size, "sha256": sha256(f),
            "data": base64.b64encode(b).decode(), "next_offset": offset + len(b), "complete": offset + len(b) >= size}

def listing(outbox):
    d = pathlib.Path(outbox)
    return [{"name": p.name, "size": p.stat().st_size} for p in sorted(d.iterdir()) if p.is_file() and not p.name.startswith(".")] if d.is_dir() else []

def build(inbox, outbox, max_mb=20):
    from mcp.server.fastmcp import FastMCP
    m = FastMCP("file-connector", stateless_http=True, json_response=True)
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

def guard(app, token):
    async def run(scope, receive, send):
        if scope["type"] == "http":
            got = dict(scope["headers"]).get(b"authorization", b"").decode()
            if not hmac.compare_digest(got.encode(), f"Bearer {token}".encode()):
                await send({"type": "http.response.start", "status": 401, "headers": [(b"content-type", b"text/plain")]})
                return await send({"type": "http.response.body", "body": b"unauthorized"})
        await app(scope, receive, send)
    return run

if __name__ == "__main__":
    import uvicorn
    e = os.environ; token = e.get("MCP_TOKEN", "")
    if not token or not e.get("INBOX_DIR"): raise SystemExit("set MCP_TOKEN and INBOX_DIR (and OUTBOX_DIR to serve reference files)")
    m = build(e["INBOX_DIR"], e.get("OUTBOX_DIR", e["INBOX_DIR"] + "-outbox"), float(e.get("MAX_MB", "20")))
    uvicorn.run(guard(m.streamable_http_app(), token), host=e.get("HOST", "127.0.0.1"), port=int(e.get("PORT", "8765")), log_level="warning")
