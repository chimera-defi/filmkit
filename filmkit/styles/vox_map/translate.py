"""The same film in another language: translate(story, script, text, cue) swaps the script, every shown text and the word in each cue.
CLI: python -m filmkit.styles.vox_map.translate story.json tr.json OUT.json, tr.json = {"script": [...], "text": {shown: shown}, "cue": {word: word}, "lang": "es"}
`text` maps every string the film shows (title, date, line, word, credit, label, tag, text, each of `lines`) and `cue` every cued word (also in the story's `cue_fields`); a miss raises KeyError."""
import json, re, sys
from ...safeio import atomic_replace

def translate(story, script, text, cue):
    if not isinstance(story, dict): raise ValueError("story: expected a JSON object")
    if not isinstance(text, dict): raise ValueError("text: expected a JSON object")
    if not isinstance(cue, dict): raise ValueError("cue: expected a JSON object")
    if not isinstance(script, (list, tuple)) or any(not isinstance(s, str) for s in script): raise ValueError("script: expected a list of strings")
    def c(v):                                                   # "beat:3" and seconds pass; "word#2+6" keeps its #2 and +6
        if not isinstance(v, str) or v.startswith("beat:"): return v
        if v in cue: return cue[v]                              # a real cue word may end in -digits ("Covid-19")
        m = re.fullmatch(r"(.*?)([+-]\d+)?", v); w, off = m[1], m[2] or ""
        if w in cue: return cue[w] + off
        b, sep, n = w.rpartition("#")
        return (cue[b] + sep + n if sep and n.isdigit() and b in cue else cue[w]) + off
    cf = story.get("cue_fields", [])
    def cl(v):                                                  # a cue, ["cue", ...] or [["cue", ...], ...]
        if isinstance(v, list) and v and isinstance(v[0], list): return [cl(x) for x in v]
        return [c(v[0]), *v[1:]] if isinstance(v, list) and v else c(v)
    def walk(o):
        if isinstance(o, list): return [walk(x) for x in o]
        if not isinstance(o, dict): return o
        return {k: c(v) if k in ("at", "end", "swap_sad") else cl(v) if k in cf else [text[x] for x in v] if k == "lines" else
                   text[v] if k in ("text", "date", "line", "word", "title", "credit", "label", "tag") else walk(v) for k, v in o.items()}
    out = walk(story)
    if not (isinstance(script, (list, tuple)) and script and all(isinstance(s, str) and s.strip() for s in script)):
        raise ValueError("script must be a list of non-empty strings")
    out.pop("lang", None); out["script"] = list(script); return out

def main(a=None):
    a = sys.argv[1:] if a is None else list(a)
    if len(a) != 3: sys.exit(__doc__)
    try:
        with open(a[1], encoding="utf-8") as f: tr = json.load(f)
        with open(a[0], encoding="utf-8") as f: story = json.load(f)
        out = translate(story, tr["script"], tr["text"], tr["cue"])
        if tr.get("lang"): out["lang"] = tr["lang"]
        with atomic_replace(a[2]) as tmp: tmp.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as e: sys.exit(f"translate: {e}")

if __name__ == "__main__":
    main()
