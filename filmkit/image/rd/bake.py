"""Serve rd.html, run it in headless Chrome, collect the per-frame B-field PNGs. usage: bake.py OUTDIR 'query'"""
import http.server, threading, subprocess, sys, pathlib, tempfile, os, shutil
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from filmkit.safeio import atomic_replace
out = pathlib.Path(sys.argv[1])
for _p in (out, *out.parents):
    if _p.is_symlink(): sys.exit(f"bake: refusing a symlinked output dir: {_p}")
if out.exists() and not out.is_dir(): sys.exit(f"bake: output is not a directory: {out}")
out.mkdir(parents=True, exist_ok=True)
for _f in out.glob("b_*.png"):
    if _f.is_symlink() or _f.is_file(): _f.unlink()
q = sys.argv[2]
here = pathlib.Path(__file__).parent; done = threading.Event(); err = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        b = (here / "rd.html").read_bytes(); self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); d = self.rfile.read(n)
        if self.path.startswith("/frame/"):
            with atomic_replace(out / f"b_{int(self.path.split('/')[-1]):03d}.png") as tmp: tmp.write_bytes(d)
        elif self.path == "/done": done.set()
        else: err.append(d.decode()); done.set()
        self.send_response(200); self.end_headers()
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
prof = tempfile.mkdtemp()
p = subprocess.Popen(["/usr/bin/google-chrome", "--headless=new", "--no-sandbox", f"--user-data-dir={prof}", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                      "--ignore-gpu-blocklist", f"http://127.0.0.1:{s.server_port}/?{q}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     env={k: v for k, v in os.environ.items() if k != "GEN_API_KEY"})
done.wait(600); p.terminate(); p.wait(); shutil.rmtree(prof, ignore_errors=True); s.shutdown()
print("ERR", err) if err else print("frames", len(list(out.glob("b_*.png"))))
