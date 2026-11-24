"""python -m filmkit.styles.vox_map.build FILM [--voice voice.wav]: story.json -> timing.json, story_resolved.json,
timeline.json, audio/events.json (+ out/track.wav), review/sheet.jpg. Pure data; JS (vox.js) only reads story_resolved.json.
Timing: faster-whisper word stamps, else ffmpeg silencedetect spans, else a syllable duration model (timing.json "source")."""
import json, math, pathlib, re, subprocess, sys
from ...cut import audio

TOK = json.loads((pathlib.Path(__file__).parent / "tokens.json").read_text())["sfx"]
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

def speech_spans(voice, thresh="-35dB", d=.15):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", str(voice), "-af", f"silencedetect=noise={thresh}:d={d}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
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

def timing(script, voice=None):
    if voice:
        ws = whisper_timing(voice, script)
        if ws: return ws, "faster-whisper"
        sp = speech_spans(voice)
        if sp: return span_timing(script, sp), "silencedetect"
    return model_timing(script), "model"

class Cues:
    def __init__(self, words, fps):
        self.fps, self.w = fps, words; self.fr = lambda t: V0 + round(t * fps)
        self.first = {}
        for x in words: self.first.setdefault(x["beat"], x)
        self.beats = [max(0, self.fr(self.first[b]["t0"]) - LEAD) for b in sorted(self.first)]
        self.frames = self.fr(words[-1]["t1"]) + math.ceil(TAIL * fps)
    def __call__(self, c):
        if isinstance(c, (int, float)): return round(c * self.fps)
        m = re.fullmatch(r"(.*?)([+-]\d+)?", c.strip()); ref, off = m[1].strip(), int(m[2] or 0)
        if re.fullmatch(r"beat:\d+", ref):
            k = int(ref[5:])
            if k >= len(self.beats): raise ValueError(f"cue {c!r}: beat {k} not in script ({len(self.beats)} beats)")
            return self.beats[k] + off
        w, _, n = ref.partition("#"); hits = [x for x in self.w if key(x["w"]) == key(w)]
        if not hits: raise ValueError(f"cue {c!r}: word {w!r} not in script")
        if n and not (n.isdigit() and int(n) >= 1): raise ValueError(f"cue {c!r}: occurrence must be #1, #2, ...")
        if int(n or 1) > len(hits): raise ValueError(f"cue {c!r}: word {w!r} occurs only {len(hits)}x")
        return self.fr(hits[int(n or 1) - 1]["t0"]) + off
    def next_beat(self, f):
        return next((b for b in self.beats if b > f), self.frames)

def earth(m):
    """map.natural_earth: true -> land = Natural Earth 1:110m coasts (approximate; public domain), copied every 360 deg
    so a voyage can run past the antimeridian; map.featured country names -> yellow regions (outline only, no coast)."""
    ne = json.loads((pathlib.Path(__file__).parent / "ne110.json").read_text()); lo0, la0, lo1, la1 = m["bounds"]
    def place(name, rings, **kw):
        for k in range(-2, 2):
            for i, r in enumerate(sorted(rings, key=len, reverse=True)):
                xs = [x + 360 * k for x, _ in r]
                if max(xs) > lo0 and min(xs) < lo1 and max(y for _, y in r) > la0 and min(y for _, y in r) < la1:
                    m["land"].append({"name": name if not (i or k) else f"{name}#{k}.{i}",
                                      "pts": [[x + 360 * k, y] for x, y in r], **kw})
    m.setdefault("land", [])
    if m.pop("natural_earth", False): place("land", ne["land"], featured=False)
    for n in m.pop("featured", []): place(n, ne["countries"][n], featured=True, region=True)

def resolve(story, words):
    """every cue string -> integer frame; missing `end` -> start of the next beat after `at`"""
    c = Cues(words, story.get("fps", 30)); r = json.loads(json.dumps(story)); r["fps"] = c.fps; r["frames"] = c.frames
    earth(r["map"])
    for k in r.get("camera", []): k["at"] = c(k["at"])
    for i, e in enumerate(r["elements"]):
        for f in ("at", "end", "swap_sad"):
            if f in e: e[f] = c(e[f])
        e.setdefault("end", c.next_beat(e["at"]))
        if e["end"] <= e["at"]: raise ValueError(f"element {i} ({e['type']}): end {e['end']} is not after at {e['at']}")
    r["beats"] = c.beats
    return r

def sfx(r):
    """[(frame, kind)] before merging; see the schedule in docs"""
    ev, cam = [], r.get("camera", [])
    for e in r["elements"]:
        t, a = e["type"], e["at"]
        if t in ("piece", "tag", "sheet"): ev.append((a, "slap"))
        if t == "piece" and "swap_sad" in e: ev.append((e["swap_sad"], "slap"))
        if t == "title": ev += [(a, "slap")] + [(a + j, "tick") for j in range(len("".join(e["lines"])))]
        if t == "ransom": ev += [(a + round(j * 3.5), "slap") for j in range(len(e["text"].replace(" ", "")))]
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
    fps, ev = r["fps"], sfx(r); cues = {f"e{i}": min(f / fps, r["frames"] / fps) for i, (f, k) in enumerate(ev)}
    evs = [{"cue": f"e{i}", "kind": k, "gain": 1, "dur": DUR[k]} for i, (f, k) in enumerate(ev)]
    tl = {"duration": r["frames"] / fps, "cues": cues, "shots": []}
    vp = 0
    if voice:
        cues["voice"] = V0 / fps; v44 = pathlib.Path(base) / "audio/voice44.wav"; v44.parent.mkdir(exist_ok=True)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(voice), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(v44)], check=True)
        vp = max(map(abs, audio.read_wav(v44)), default=1)
    pk = max(map(abs, audio.mix(tl, evs, base)), default=1) or 1
    g = REL * vp / pk if voice else 10 ** (PEAK / 20) / pk
    for e in evs: e["gain"] = round(g, 4)
    if voice: evs.append({"cue": "voice", "kind": "wav", "file": "audio/voice44.wav", "gain": 1})
    return evs, cues

def timeline(r, cues):
    w, h = map(int, r["size"].split("x")); d = r["frames"] / r["fps"]
    cues = {**cues, **{f"beat{k}": b / r["fps"] for k, b in enumerate(r["beats"])}}
    return {"fps": r["fps"], "w": w, "h": h, "duration": d, "cues": cues,
            "shots": [{"id": "vox", "start": 0, "end": d, "draw": "shots/vox.js"}]}

def sheet(film, d):
    from ... import env
    pw, kit = env.playwright(), env.kit()
    if not (kit / "filmkit/styles/vox_map/vox.js").is_file(): return "skipped sheet: filmkit/styles/vox_map/vox.js not there yet"
    if not pw: return "skipped sheet: no playwright (python3 -m filmkit pw)"
    (film / "review").mkdir(exist_ok=True); ts = ",".join(f"{.4 + k * (d - .8) / 11:.2f}" for k in range(12))
    r = subprocess.run(["node", str(kit / "filmkit/canvas/render.js"), "--project", str(film), "--sheet", str(film / "review/sheet.jpg"), "--times", ts],
                       capture_output=True, text=True, env={**__import__("os").environ, "PW": str(pw)})
    return "review/sheet.jpg" if r.returncode == 0 else f"sheet failed: {(r.stderr or r.stdout).strip()[-300:]}"

def main(a=None):
    a = sys.argv[1:] if a is None else list(a)
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    film = pathlib.Path(a[0]); voice = a[a.index("--voice") + 1] if "--voice" in a else None
    if voice and not pathlib.Path(voice).is_absolute(): voice = film / voice if (film / voice).exists() else voice
    story = json.loads((film / "story.json").read_text())
    try:
        words, src = timing(story["script"], voice); r = resolve(story, words)
    except ValueError as e: sys.exit(f"build: {e}")
    j = lambda p, o: (film / p).write_text(json.dumps(o, indent=1) + "\n")
    j("timing.json", {"source": src, "voice_start_frame": V0, "words": words}); j("story_resolved.json", r)
    (film / "audio").mkdir(exist_ok=True); (film / "out").mkdir(exist_ok=True)
    evs, cues = audio_events(r, voice, film); tl = timeline(r, cues); j("audio/events.json", evs); j("timeline.json", tl)
    audio.write(audio.mix(tl, evs, film), film / "out/track.wav")
    print(f"timing: {src}; {r['frames']} frames ({tl['duration']:.1f}s); {len(evs)} sound events; {sheet(film, tl['duration'])}")

if __name__ == "__main__":
    main()
