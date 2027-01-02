"""Ready-made FILMKIT_JUDGE: `FILMKIT_JUDGE='python3 -m filmkit.judges.cli_judge'`.
Contract (filmkit/gen/pick.py): stdin {"image": path, "questions": [..]}, stdout {"answers": [bool, ..]}.
One call to a vision CLI chosen by env FILMKIT_JUDGE_CLI: `claude` (default; haiku reads the PNG with its Read tool) or
`agy` (gemini-4-hydrogen-medium, medium effort). FILMKIT_JUDGE_MODEL overrides the model. Errors print the exit code or a
short reason on stderr, never the CLI's output, env or keys. The pick has one 30 s window, so all questions go in one call."""
import json, os, subprocess, sys
from .. import env

CLIS = {"claude": lambda p, m: ["claude", "-p", "--model", m or "haiku", "--allowed-tools=Read", p],
        "agy": lambda p, m: ["agy", "-p", p, "--model", m or "gemini-4-hydrogen-medium", "--effort", "medium"]}

def prompt(image, questions):
    qs = "\n".join(f"{i + 1}. {q}?" for i, q in enumerate(questions))
    return (f"Open and look at the image file {image}. Answer each question about it with yes or no, judging only what you see.\n{qs}\n"
            f'Reply with one line of JSON and nothing else: {{"answers": ["yes" or "no", ...]}} with exactly {len(questions)} entries, in order.')

def parse(text, n):
    """The last {...answers...} object in the reply -> list of bools; None when it is not exactly n yes/no."""
    dec, best = json.JSONDecoder(), None
    for i, ch in enumerate(text):
        if ch != "{": continue
        try: o, end = dec.raw_decode(text, i)
        except ValueError: continue
        if isinstance(o, dict) and "answers" in o and (best is None or end >= best[0]): best = (end, o)
    if best is None: return None
    a = best[1]["answers"]
    if not isinstance(a, list) or len(a) != n: return None
    v = [x if isinstance(x, bool) else str(x).strip().lower().rstrip(".") for x in a]
    return [x is True or x == "yes" for x in v] if all(isinstance(x, bool) or x in ("yes", "no") for x in v) else None

def window():
    """Call limit in s: FILMKIT_JUDGE_TIMEOUT, bad values -> 25, capped to 1..28 (pick.py kills the judge at 30 s)."""
    try: t = float(os.environ.get("FILMKIT_JUDGE_TIMEOUT", "25"))
    except ValueError: t = 25.0
    if t != t: t = 25.0
    return min(28.0, max(1.0, t))

def main():
    try:
        d = json.load(sys.stdin)
        if not isinstance(d, dict): raise TypeError("expected a JSON object")
        image, qs = d["image"], d["questions"]
        if not isinstance(image, str) or not image: raise ValueError("image must be a non-empty string")
        if not isinstance(qs, list) or not all(isinstance(q, str) for q in qs): raise ValueError("questions must be a list of strings")
    except (ValueError, TypeError, KeyError) as e: sys.exit(f"cli_judge: bad input JSON: {e}")
    name = os.environ.get("FILMKIT_JUDGE_CLI", "claude").strip() or "claude"
    if name not in CLIS: sys.exit(f"cli_judge: FILMKIT_JUDGE_CLI must be one of {', '.join(CLIS)}")
    if not os.path.isfile(image): sys.exit("cli_judge: image not found")
    try: r = subprocess.run(CLIS[name](prompt(image, qs), os.environ.get("FILMKIT_JUDGE_MODEL", "").strip()), stdin=subprocess.DEVNULL,
                            capture_output=True, text=True, timeout=window(), env=env.clean_env())
    except subprocess.TimeoutExpired: sys.exit(f"cli_judge: {name} timed out")
    except OSError as e: sys.exit(f"cli_judge: could not start {name} ({type(e).__name__})")
    if r.returncode: sys.exit(f"cli_judge: {name} exited with code {r.returncode}")
    a = parse(r.stdout, len(qs))
    if a is None: sys.exit(f"cli_judge: {name} gave no usable yes/no answers")
    print(json.dumps({"answers": a}))

if __name__ == "__main__": main()
