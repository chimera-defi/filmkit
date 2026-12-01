# File connector sample (MCP)

A small MCP server for the ChatGPT image route (`recipes/chatgpt-images.md`). It runs on your own machine:

- `file_upload(name, data_base64)`: ChatGPT saves a PNG, JPEG or WebP image into `INBOX_DIR` (the kit's `CHATGPT_INBOX`).
- `file_export_read(name, offset)`: ChatGPT reads a reference file from `OUTBOX_DIR` (the kit's `CHATGPT_OUTBOX`) in 48 KiB base64 chunks, with `size`, `sha256` and `complete`. The sha256 is hashed on demand; the `.sha-cache` sidecar the kit writes is ignored.
- `file_list()`: the files in the outbox.

## Run

Tested with mcp 1.30 (the 1.x `FastMCP` API; 2.x renamed it).

```
export MCP_TOKEN=$(openssl rand -hex 24); echo "$MCP_TOKEN"   # keep this; you paste it into ChatGPT
INBOX_DIR=$HOME/chatgpt-inbox OUTBOX_DIR=$HOME/chatgpt-outbox PORT=8765 PUBLIC_HOST=mcp.example.com \
  uv run --with "mcp<2" server.py
```

Optional: `MAX_MB` (default 20), `HOST` (default 127.0.0.1). The local endpoint is `http://127.0.0.1:8765/mcp`.
`PUBLIC_HOST` is the public name your tunnel or proxy serves (see below). Without it the SDK's DNS-rebinding check answers `421 Invalid Host header` to any other Host.

## Expose over HTTPS

ChatGPT needs a public HTTPS URL. Use a tunnel (for example a Cloudflare Tunnel or ngrok) or a reverse proxy with a TLS certificate (Caddy, nginx), pointing at `127.0.0.1:8765`. Keep the server bound to loopback, and set `PUBLIC_HOST` to the public host name (for example `mcp.example.com`).

## Add it in ChatGPT

Settings, Connectors, Advanced, turn on Developer mode, then create a connector: URL `https://<your-host>/mcp`, authentication with the token as a bearer token (`Authorization: Bearer <MCP_TOKEN>`). Then set `CHATGPT_INBOX` and `CHATGPT_OUTBOX` for the kit to the same two folders.

## Security

- `MCP_TOKEN` is required, checked in constant time, and never logged. Treat it like a password.
- Bind to loopback and put TLS in front; do not expose the plain port.
- Uploads are capped by `MAX_MB` (an oversized request is refused with 413 before its body is read), must be PNG, JPEG or WebP (checked by magic bytes), are written atomically and never overwrite (a `-1`, `-2` suffix is added).
- The server touches one inbox folder and reads only files directly inside the outbox folder.
- On the first fetch ChatGPT may ask "Allow file materialization?". Only the account owner can click Allow; the kit never does.
