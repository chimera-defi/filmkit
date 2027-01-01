"""vox-map style pack: `python -m filmkit new NAME --style vox-map [--script script.txt]`, then
`python -m filmkit.styles.vox_map.build NAME [--voice voice.wav]`. Source brief summarised in docs/styles/vox-map/SOURCE.md."""
import json, pathlib, re
from ...safeio import atomic_replace

SCRIPT = ["In 1519, five ships left Seville.", "They sailed west to find a route to the spice islands.",
          "The Atlantic took months to cross.", "Storms, hunger and mutiny cut the fleet down.",
          "One ship made it home.", "Only eighteen men were left."]
SEV, STRAIT = [-6, 37.4], [-68, -53]
LAND = [("Iberia", True, [[-9, 37], [-9, 43.5], [-1.5, 43.5], [3, 42.5], [3, 39], [-0.5, 37.5], [-5.5, 36]]),
        ("Europe", False, [[-9, 43.5], [-9, 62], [15, 62], [15, 38], [3, 39], [3, 42.5], [-1.5, 43.5]]),
        ("Africa", False, [[-17, 15], [-17, 21], [-10, 30], [-6, 35.8], [15, 37], [15, -40], [10, -40], [12, -17],
                           [9, -1], [5, 5], [-8, 4.5], [-13, 8]]),
        ("South America", False, [[-81, -5], [-78, 8], [-60, 10], [-35, -5], [-39, -15], [-48, -26], [-58, -38],
                                  [-65, -52], [-70, -55], [-74, -40], [-71, -20]])]

def story(script, size=(1920, 1080), fps=30):
    """A small drawable template (a true voyage); cues are beat numbers so any script fits."""
    if not isinstance(script, (list, tuple)) or not script or any(not isinstance(s, str) or not s.strip() for s in script):
        raise ValueError("script must be a non-empty list of strings")
    if not (isinstance(size, (tuple, list)) and len(size) == 2 and all(isinstance(x, int) and not isinstance(x, bool) and x > 0 for x in size)):
        raise ValueError("size must be two positive integers")
    if not (isinstance(fps, int) and not isinstance(fps, bool) and fps > 0):
        raise ValueError("fps must be a positive integer")
    n = len(script); b = lambda k, o=0: f"beat:{k}" + (f"{o:+d}" if o else "")
    live = lambda e: int(e["at"].split(":")[1].split("+")[0].split("-")[0]) < n      # beats the script lacks drop their elements
    return {"title": "Five ships west", "fig": 1, "size": f"{size[0]}x{size[1]}", "fps": fps, "captions": True, "script": script,
            "map": {"bounds": [-85, -55, 15, 62], "width": 7200,
                    "land": [{"name": a, "pts": p, "featured": f} for a, f, p in LAND],
                    "borders": [[[-1.8, 43.3], [3, 42.4]]], "compass": [-75, 45],
                    "labels": [{"text": "ATLANTIC OCEAN", "lon": -38, "lat": 30, "size": 90, "italic": True},
                               {"text": "SPAIN", "lon": -4, "lat": 40, "size": 70}, {"text": "AFRICA", "lon": 0, "lat": 12, "size": 80},
                               {"text": "SOUTH AMERICA", "lon": -60, "lat": -12, "size": 80}]},
            "camera": [k for k in [{"at": b(0), "lon": -6, "lat": 38, "zoom": .55, "dur": 1}, {"at": b(1), "lon": -28, "lat": 14, "zoom": .3, "dur": 40},
                       {"at": b(3), "lon": -60, "lat": -25, "zoom": .45, "dur": 45}, {"at": b(4), "lon": -6, "lat": 38, "zoom": .5, "dur": 50}] if live(k)],
            "elements": [e for e in [
                {"type": "reveal", "region": "Iberia", "at": b(0, 10)},
                {"type": "title", "lines": ["Five ships", "west for spice"], "date": "1519", "at": b(0)},
                {"type": "tag", "text": "SEVILLE 1519", "lon": SEV[0], "lat": SEV[1], "dx": 0, "dy": -50, "at": b(0, 20), **({"end": b(2)} if n > 2 else {})},
                {"type": "piece", "kind": "ship", "lon": SEV[0], "lat": SEV[1], "dx": 50, "dy": 50, "at": b(0, 30)},
                {"type": "ransom", "text": "5", "lon": SEV[0], "lat": SEV[1], "dx": 120, "dy": -130, "at": b(0, 40)},
                {"type": "piece", "kind": "king", "lon": -4, "lat": 40.5, "at": b(1)},
                {"type": "arrow", "pts": [SEV, [-20, 30], [-38, 10], [-50, -13], STRAIT], "at": b(1, 10), "mover": "ship"},
                {"type": "note", "text": "months at sea", "lon": -35, "lat": 14, "dx": 0, "dy": 0, "size": 70, "at": b(2)},
                {"type": "x", "lon": STRAIT[0], "lat": STRAIT[1], "tag": "STRAIT", "at": b(3)},
                {"type": "piece", "kind": "sailor", "lon": -60, "lat": -40, "at": b(3), "swap_sad": b(3, 20)},
                {"type": "trail", "pts": [STRAIT, [-30, 0], SEV], "at": b(4), "mover": "ship"},
                {"type": "circle", "lon": SEV[0], "lat": SEV[1], "r": 60, "at": b(4, 40)},
                {"type": "sheet", "line": "Only one ship made it back", "word": "eighteen", "at": b(5)},
                {"type": "highlight", "target": "sheet", "at": b(5, 15)}] if live(e)]}

def scaffold(d, script=None, size=(1920, 1080), fps=30, script_text=None):
    """Add the vox-map files to an already-copied template film dir d."""
    from .paper import paper
    d = pathlib.Path(d); sents = SCRIPT
    if d.is_symlink(): raise ValueError(f"{d}: refusing to write through a symlinked film dir")
    for sub in ("shots", "art"):
        if (d / sub).is_symlink(): raise ValueError(f"{d / sub}: refusing to write through a symlinked directory")
    if script_text is not None:
        if not isinstance(script_text, str): raise ValueError("script_text must be a string")
        t = script_text.strip()
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", t) if s.strip()] or SCRIPT
    elif script is not None:
        try: t = pathlib.Path(script).read_text().strip()
        except (OSError, UnicodeError, ValueError, TypeError) as e: raise ValueError(f"cannot read script {script}: {e}")
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", t) if s.strip()] or SCRIPT
    with atomic_replace(d / "story.json") as tmp: tmp.write_text(json.dumps(story(sents, size, fps), indent=1) + "\n")
    with atomic_replace(d / "script.txt") as tmp: tmp.write_text("\n".join(sents) + "\n")
    with atomic_replace(d / "manifest.json") as tmp:
        tmp.write_text(json.dumps({"helpers": ["styles/vox_map/vox"], "images": {"paper": {"file": "art/paper.png"}},
                                   "cycles": {}, "clips": {}}, indent=1) + "\n")
    for sub in ("shots", "art"):
        (d / sub).mkdir(exist_ok=True)
    with atomic_replace(d / "shots/vox.js") as tmp:
        tmp.write_text("// the whole film: one engraved map, see story.json; extras: flip, captions, credit, label, endcard, cross_scale (docs/styles/vox-map)\nFK.vox({ extras: true });\n")
    with atomic_replace(d / "art/paper.png") as tmp: paper().save(tmp, format="PNG")
    kit = pathlib.Path(__file__).resolve().parents[3]; d = d.resolve()
    with atomic_replace(d / "README.txt") as tmp: tmp.write_text(f"""vox-map film. story.json holds a sample story: replace its title, map, labels, camera and elements with yours; script.txt is the narration.
 1. PYTHONPATH={kit} python3 -m filmkit.styles.vox_map.build {d} [--voice voice.wav]   timing, story_resolved.json, timeline.json, audio + out/track.wav, review/sheet.jpg
 2. bash {d}/render.sh                                            out/film.mp4 (parallel chunks)
 3. bash {d}/review/strip.sh                                      timestamped strip
 4. PYTHONPATH={kit} python3 -m filmkit.cut.music {d} --mux      out/music.wav, out/mix.wav, out/final.mp4 (not finish.sh: its grade shifts the palette)
Story fields, cues, zoom: docs/styles/vox-map/STORY.md and EXTRAS.md in the kit ({kit}).
Cues in story.json: "word", "word#2", "beat:3", seconds, each with an optional +N/-N frames.
""")
