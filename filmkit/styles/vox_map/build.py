"""python -m filmkit.styles.vox_map.build FILM [--voice voice.wav]: story.json -> timing.json, story_resolved.json,
timeline.json, audio/events.json (+ out/track.wav), review/sheet.jpg. Pure data; JS (vox.js) only reads story_resolved.json.
Timing: faster-whisper word stamps, else ffmpeg silencedetect spans, else a syllable duration model (timing.json "source").
Optional story fields, read only when the story has "pace" (s per syllable, or {syl, comma, stop, beat}): "hold" {beat: s}, "tail" (s), "lang": "es".
Any story, model timing only (no voice): "match": the original film's timing.json, relative to FILM. Each beat is refitted
linearly onto the same beat there, so a translation starts every beat on the original's frame; with the same "tail" it
also has the same length."""
import json, math, pathlib, re, subprocess, sys
from ... import env, safeio
from ...cut import audio
from .earth import earth

TOK = json.loads((pathlib.Path(__file__).parent / "tokens.json").read_text())["sfx"]
TOK_EVERY = json.loads((pathlib.Path(__file__).parent / "tokens.json").read_text())["ransom"]["every"][0]
V0, LEAD, TAIL, MERGE, REL, PEAK = 4, 6, 1.3, TOK["merge"], TOK["gain"], TOK["peak_db"]
DUR = {"slap": .18, "scratch": .25, "tick": .05, "scribble": .5, "whoosh": .35}
INK = ("arrow", "circle", "x", "note", "trail", "highlight")
key = lambda w: re.sub(r"[^\w]", "", w.lower())
syl = lambda w: len(key(w)) if key(w).isdigit() else max(1, len(re.findall(r"[aeiouy]+", key(w))) - (key(w).endswith("e") and len(key(w)) > 3 and key(w)[-2] not in "aeiouy"))

def tokens(script):
    return [dict(w=w, beat=b, i=i, end=i == len(s.split()) - 1, comma=w.endswith((",", ";", ":")))
            for b, s in enumerate(script) for i, w in enumerate(s.split())]

def model_timing(script):
    """no voice: syllables x 0.2 s, +0.12 s after a comma, +0.35 s after a sentence"""
    t, out = 0.0, []
    for k in tokens(script):
        t1 = t + .2 * syl(k["w"]); out.append(dict(w=k["w"], beat=k["beat"], i=k["i"], t0=round(t, 3), t1=round(t1, 3)))
        t = t1 + (.35 if k["end"] else .12 if k["comma"] else 0)
    return out

_MODEL = model_timing                                  # a film that patches model_timing keeps its own model
STOP = re.compile(r"[.?!][\"']?$")
ES_V, ES_S, ES_W = "aeiouáéíóúü", "aeoáéó", "íú"         # Spanish: vowel groups, plus one for each hiatus
syl_es = lambda w: len(key(w)) if key(w).isdigit() else max(1, len(re.findall(f"[{ES_V}]+", key(w))) + len(re.findall(f"[{ES_S}](?=[{ES_S}{ES_W}])|[{ES_W}](?=[{ES_S}])", key(w))))

def paced_timing(script, story):
    """the model for a story with "pace" (s/syllable, or {syl, comma, stop, beat} seconds), "hold" {beat: s after that beat}, "lang": "es".
    Pauses: end of beat (hold, else pace.beat .9), else comma .2, else a sentence end inside a beat .5. Spanish defaults to .215 s/syllable."""
    p = story.get("pace"); p = p if isinstance(p, dict) else {"syl": p}; es = story.get("lang") == "es"
    per, sy = p.get("syl") or (.215 if es else .27), syl_es if es else syl
    hold = {int(k): v for k, v in story.get("hold", {}).items()}
    t, out = 0.0, []
    for k in tokens(script):
        t1 = t + per * sy(k["w"]); out.append(dict(w=k["w"], beat=k["beat"], i=k["i"], t0=round(t, 3), t1=round(t1, 3)))
        t = t1 + (hold.get(k["beat"], p.get("beat", .9)) if k["end"] else p.get("comma", .2) if k["comma"] else p.get("stop", .5) if STOP.search(k["w"]) else 0)
    return out

def speech_spans(voice, thresh="-35dB", d=.15):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", str(voice), "-af", f"silencedetect=noise={thresh}:d={d}", "-f", "null", "-"],
                       capture_output=True, text=True, env=env.clean_env()).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r)
    total = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0
    ss = [float(x) for x in re.findall(r"silence_start: ([\d.-]+)", r)]; se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    spans, cur = [], 0.0
    for a, b in zip(ss, se + [total] * len(ss)):
        if a - cur > .05: spans.append((cur, max(a, cur)))
        cur = b
    if total - cur > .05: spans.append((cur, total))
    return spans

def span_timing(script, spans):
    """words spread by syllables inside speech spans: 1:1 with sentences if the counts match, else over all speech"""
    toks = tokens(script); out = []
    if len(spans) == len(script): groups = [(spans[k:k + 1], [t for t in toks if t["beat"] == k]) for k in range(len(script))]
    else: groups = [(spans, toks)]
    for sp, ts in groups:
        tot, cum = sum(syl(t["w"]) for t in ts), 0; L = sum(b - a for a, b in sp)
        def at(x):                                    # x in 0..L of speech time -> real time skipping gaps
            for a, b in sp:
                if x <= b - a + 1e-9: return a + x
                x -= b - a
            return sp[-1][1]
        for t in ts:
            s = syl(t["w"]); out.append(dict(w=t["w"], beat=t["beat"], i=t["i"], t0=round(at(L * cum / tot), 3), t1=round(at(L * (cum + s) / tot), 3))); cum += s
    return out

def whisper_timing(voice, script):
    """faster-whisper word stamps, kept only if its word count equals the script's (else None -> next path)"""
    try: from faster_whisper import WhisperModel
    except ImportError: return None
    segs, _ = WhisperModel("base", compute_type="int8").transcribe(str(voice), word_timestamps=True)
    ws = [w for s in segs for w in s.words]; toks = tokens(script)
    if len(ws) != len(toks): return None
    return [dict(w=k["w"], beat=k["beat"], i=k["i"], t0=round(w.start, 3), t1=round(w.end, 3)) for k, w in zip(toks, ws)]

def timing(script, voice=None, story=None):
    if not isinstance(script, (list, tuple)) or not script or any(not isinstance(s, str) or not s.strip() for s in script):
        raise ValueError('story: field "script" must be a non-empty list of strings')
    paced = story and "pace" in story and model_timing is _MODEL         # without "pace" (or with a voice that is heard) nothing below changes
    if paced and not voice: return paced_timing(script, story), "model"
    if voice:
        ws = whisper_timing(voice, script)
        if ws: return ws, "faster-whisper"
        sp = speech_spans(voice)
        if sp: return span_timing(script, sp), "silencedetect"
    return (paced_timing(script, story) if paced else model_timing(script)), "model"

def match_timing(words, ref):
    """each beat's span (its first word to the next beat's first word) mapped linearly onto the same beat's span in ref"""
    def starts(ws):
        st = {}
        for w in ws: st.setdefault(w["beat"], w["t0"])
        return st
    a, r = starts(words), starts(ref)
    if sorted(a) != sorted(r): raise ValueError(f"match: {len(a)} beats here, {len(r)} in the original")
    nb = sorted(a)
    span = lambda st, b, end: (st[b], st[nb[nb.index(b) + 1]] if b != nb[-1] else end)
    out = []
    for w in words:
        (a0, a1), (r0, r1) = span(a, w["beat"], words[-1]["t1"]), span(r, w["beat"], ref[-1]["t1"])
        if a1 <= a0 or r1 <= r0: raise ValueError(f"match: beat {w['beat']} has no length")
        k = (r1 - r0) / (a1 - a0)
        out.append({**w, "t0": round(r0 + (w["t0"] - a0) * k, 3), "t1": round(r0 + (w["t1"] - a0) * k, 3)})
    return out

class Cues:
    def __init__(self, words, fps):
        self.fps, self.w = fps, words; self.fr = lambda t: V0 + round(t * fps)
        self.first = {}
        for x in words: self.first.setdefault(x["beat"], x)
        self.beats = [max(0, self.fr(self.first[b]["t0"]) - LEAD) for b in sorted(self.first)]
        self.frames = self.fr(words[-1]["t1"]) + math.ceil(TAIL * fps)
    def __call__(self, c):
        if isinstance(c, (int, float)): return round(c * self.fps)
        c = c.strip(); m = re.fullmatch(r"beat:end([+-]\d+)?", c)
        if m: return self.frames + int(m[1] or 0)                                         # "beat:end", "beat:end-12": the film's last frame
        m = re.fullmatch(r"(.+#\d+)([+-]\d+)", c)
        if m: return self(m[1]) + int(m[2])                                               # "word#2+6": occurrence, then frames
        m = re.fullmatch(r"(.*?)([+-]\d+)?", c); ref, off = m[1].strip(), int(m[2] or 0)
        if any(key(x["w"]) == key(c.partition("#")[0]) for x in self.w): ref, off = c, 0     # "Covid-19": the word wins
        if re.fullmatch(r"beat:\d+", ref):
            k = int(ref[5:])
            if k >= len(self.beats): raise ValueError(f"cue {c!r}: beat {k} not in script ({len(self.beats)} beats; beats are 0..{len(self.beats) - 1}; use \"beat:end\" for the last frame)")
            return self.beats[k] + off
        w, _, n = ref.partition("#"); hits = [x for x in self.w if key(x["w"]) == key(w)]
        if not hits: raise ValueError(f"cue {c!r}: word {w!r} not in script")
        if n and not (n.isdigit() and int(n) >= 1): raise ValueError(f"cue {c!r}: occurrence must be #1, #2, ...")
        if int(n or 1) > len(hits): raise ValueError(f"cue {c!r}: word {w!r} occurs only {len(hits)}x")
        return self.fr(hits[int(n or 1) - 1]["t0"]) + off
    def next_beat(self, f):
        return next((b for b in self.beats if b > f), self.frames)

def resolve(story, words, src="model"):
    """every cue string -> integer frame; missing `end` -> start of the next beat after `at`"""
    c = Cues(words, story.get("fps", 30)); r = json.loads(json.dumps(story)); r["fps"] = c.fps; r["frames"] = c.frames
    if "pace" in story and "tail" in story and src == "model": c.frames = c.fr(words[-1]["t1"]) + math.ceil(story["tail"] * c.fps); r["frames"] = c.frames   # story "tail" (s) replaces TAIL
    def label(e, i):
        t = e.get("type")
        return f"element {i}" + (f" ({t})" if isinstance(t, str) else "")
    def cue(e, f, where):
        if f not in e: raise ValueError(f"{where}: missing field {f!r}")
        try: return c(e[f])
        except (AttributeError, KeyError, OverflowError, TypeError, ValueError) as err: raise ValueError(f"{where} field {f!r}: {err}") from None
    if not isinstance(r.get("map"), dict): raise ValueError('story: field "map" must be an object')
    if not isinstance(r.get("elements"), list): raise ValueError('story: field "elements" must be a list')
    if not isinstance(r.get("camera", []), list): raise ValueError('story: field "camera" must be a list')
    earth(r["map"])
    for i, k in enumerate(r.get("camera", [])):
        if not isinstance(k, dict): raise ValueError(f"camera {i}: not an object")
        k["at"] = cue(k, "at", f"camera {i}")
    for i, e in enumerate(r["elements"]):
        if not isinstance(e, dict): raise ValueError(f"element {i}: not an object")
        where = label(e, i)
        e["at"] = cue(e, "at", where)
        for f in ("end", "swap_sad"):
            if f in e: e[f] = cue(e, f, where)
        e.setdefault("end", c.next_beat(e["at"]))
        if e["end"] <= e["at"]: raise ValueError(f"{where}: end {e['end']} is not after at {e['at']}")
    bad = [k for k in story.get("cue_fields", []) if k in ("at", "end", "swap_sad")]
    if bad: raise ValueError(f"cue_fields: {bad[0]!r} is already a cue field")
    for key_ in story.get("cue_fields", []):      # extra cue-valued element fields: "word#2", ["cue", ...], or [["cue", ...], ...]
        for i, e in enumerate(r["elements"]):
            v = e.get(key_)
            try:
                if isinstance(v, list) and v and isinstance(v[0], list): e[key_] = [[c(x[0]), *x[1:]] for x in v]
                elif isinstance(v, list) and v: e[key_] = [c(v[0]), *v[1:]]
                elif isinstance(v, (str, int, float)): e[key_] = c(v)
            except (AttributeError, IndexError, KeyError, OverflowError, TypeError, ValueError) as err:
                raise ValueError(f"{label(e, i)} field {key_!r}: {err}") from None
    r["beats"] = c.beats
    return r

def hash32(i, seed=0):
    """FK.hash (canvas/core.js) in Python, so sounds can follow the ransom letters the JS draws"""
    h = (i * 374761393 + seed * 668265263) & 0xFFFFFFFF; h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 4294967296

def when(n, seed):
    """collage.js when(): frame of each ransom letter (spaces count as letters)"""
    a = [0]
    for j in range(1, n): a.append(a[-1] + TOK_EVERY + (hash32(seed, j) > .5))
    return a

def sfx(r):
    """[(frame, kind)] before merging; see the schedule in docs"""
    ev, cam = [], r.get("camera", [])
    for i, e in enumerate(r["elements"]):
        t, a = e["type"], e["at"]
        if t in ("piece", "tag", "sheet"): ev.append((a, "slap"))
        if t == "piece" and "swap_sad" in e: ev.append((e["swap_sad"], "slap"))
        if t == "title": ev += [(a, "slap")] + [(a + j, "tick") for j in range(len("".join(e["lines"])))]
        if t == "ransom": ev += [(a + w, "slap") for w, ch in zip(when(len(e["text"]), i), e["text"]) if ch != " "]
        if t in INK: ev.append((a, "scratch"))
        if t == "reveal": ev.append((a, "scribble"))
    for p, k in zip([None] + cam, cam):
        if p and (k["dur"] < 20 or max(k["zoom"], p["zoom"]) / min(k["zoom"], p["zoom"]) > 1.8): ev.append((k["at"], "whoosh"))
    return merge(ev)

def merge(ev, gap=MERGE):
    """same kind within `gap` frames of the previous kept one -> dropped"""
    out, last = [], {}
    for f, k in sorted(ev):
        if k in last and f - last[k] < gap: continue
        out.append((f, k)); last[k] = f
    return out

def audio_events(r, voice=None, base="."):
    """events.json for filmkit.cut.audio; sfx scaled to REL x voice peak, or to PEAK dB with no voice"""
    fps, ev = r["fps"], sfx(r); cues = {f"e{i}": max(0, min(f / fps, r["frames"] / fps)) for i, (f, k) in enumerate(ev)}
    evs = [{"cue": f"e{i}", "kind": k, "gain": 1, "dur": DUR[k]} for i, (f, k) in enumerate(ev)]
    tl = {"duration": r["frames"] / fps, "cues": cues, "shots": []}
    vp = 0
    if voice:
        cues["voice"] = V0 / fps; v44 = pathlib.Path(base) / "audio/voice44.wav"; v44.parent.mkdir(exist_ok=True)
        with safeio.atomic_replace(v44) as tmp:
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(voice), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(tmp)], check=True, env=env.clean_env())
        vp = max(map(abs, audio.read_wav(v44)), default=1) or 1
    pk = max(map(abs, audio.mix(tl, evs, base)), default=1) or 1
    g = REL * vp / pk if voice else 10 ** (PEAK / 20) / pk
    for e in evs: e["gain"] = round(g, 4)
    if voice: evs.append({"cue": "voice", "kind": "wav", "file": "audio/voice44.wav", "gain": 1})
    return evs, cues

def master(buf):
    """voice + sfx can sum past full scale: scale the whole mix down so its peak is at most the tokens peak_db"""
    top, pk = 10 ** (PEAK / 20), max(map(abs, buf), default=0)
    return [v * top / pk for v in buf] if pk > top else buf

def timeline(r, cues):
    w, h = map(int, r["size"].split("x")); d = r["frames"] / r["fps"]
    cues = {**cues, **{f"beat{k}": b / r["fps"] for k, b in enumerate(r["beats"])}}
    return {"fps": r["fps"], "w": w, "h": h, "duration": d, "cues": cues,
            "shots": [{"id": "vox", "start": 0, "end": d, "draw": "shots/vox.js"}]}

def sheet(film, d):
    pw, kit = env.playwright(), env.kit()
    if not (kit / "filmkit/styles/vox_map/vox.js").is_file(): return "skipped sheet: filmkit/styles/vox_map/vox.js not there yet"
    if not pw: return "skipped sheet: no playwright (python3 -m filmkit pw)"
    (film / "review").mkdir(exist_ok=True); ts = ",".join(f"{.4 + k * (d - .8) / 11:.2f}" for k in range(12))
    r = subprocess.run(["node", str(kit / "filmkit/canvas/render.js"), "--project", str(film), "--sheet", str(film / "review/sheet.jpg"), "--times", ts],
                       capture_output=True, text=True, env=env.clean_env({"PW": str(pw)}))
    return "review/sheet.jpg" if r.returncode == 0 else f"sheet failed: {(r.stderr or r.stdout).strip()[-300:]}"

def main(a=None):
    a = sys.argv[1:] if a is None else list(a)
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    film = pathlib.Path(a[0]); voice = a[a.index("--voice") + 1] if "--voice" in a else None
    if voice and not pathlib.Path(voice).is_absolute(): voice = film / voice if (film / voice).exists() else voice
    try:
        if film.is_symlink(): raise ValueError(f"refusing a symlinked film dir: {film}")
        for sub in ("audio", "out", "review"):
            if (film / sub).is_symlink(): raise ValueError(f"refusing a symlinked {sub} dir: {film / sub}")
        story = json.loads((film / "story.json").read_text())
        words, src = timing(story["script"], voice, story)
        if "match" in story and src != "model": raise ValueError(f"match: needs model timing, not {src} (a voice is not retimed)")
        if "match" in story:
            rel = story["match"]; q = pathlib.PurePosixPath(rel) if isinstance(rel, str) else None
            root = film.resolve()
            mp = (root / rel).resolve() if q and not q.is_absolute() and ".." not in q.parts and "\\" not in rel else None
            if mp is None or root not in mp.parents: raise ValueError(f"match: path must be inside the film: {rel}")
            words = match_timing(words, json.loads(mp.read_text())["words"])
        r = resolve(story, words, src)
        def j(p, o):
            with safeio.atomic_replace(film / p) as tmp: tmp.write_text(json.dumps(o, indent=1) + "\n")
        j("timing.json", {"source": src, "voice_start_frame": V0, "words": words}); j("story_resolved.json", r)
        (film / "audio").mkdir(exist_ok=True); (film / "out").mkdir(exist_ok=True)
        evs, cues = audio_events(r, voice, film); tl = timeline(r, cues); j("audio/events.json", evs); j("timeline.json", tl)
        audio.write(master(audio.mix(tl, evs, film)), film / "out/track.wav")
        print(f"timing: {src}; {r['frames']} frames ({tl['duration']:.1f}s); {len(evs)} sound events; {sheet(film, tl['duration'])}")
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, ZeroDivisionError, subprocess.CalledProcessError) as e: sys.exit(f"build: {e}")

if __name__ == "__main__":
    main()
