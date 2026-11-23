"""Shared skip reason for Playwright tests: prints one line, once, when PW is unset or unresolvable."""
import subprocess, sys

_said = []

def no_pw():
    r = subprocess.run(["node", "-e", "require(process.env.PW||'playwright')"], capture_output=True)
    if r.returncode == 0:
        return None
    why = "playwright not resolvable (set PW=/path/to/node_modules/playwright)"
    if not _said:
        _said.append(1); print(f"NOTE: browser tests skipped: {why}", file=sys.stderr)
    return why
