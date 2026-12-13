"""One 120 bpm part. Each 12-beat scene cuts to its diagram on beat eight."""
import argparse
import json
from os.path import relpath
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--part", type=int, choices=[1], default=1)
part = parser.parse_args().part
project = Path(__file__).resolve().parent / f"p{part}"
project.mkdir(exist_ok=True)
for name in ("shots", "lib", "scenes", "assets"):
    if not (project / name).is_symlink():
        (project / name).symlink_to(relpath(project.parent / name, project))

captions = [
    "5 is a point on a line.|What if the line is a shadow?",
    "A shadow keeps some of|the shape. Never all of it.",
    "Add i (i*i = -1):|whole numbers become a grid.",
    "5 and 13 split up.|3 and 7 stay whole.",
    "5 = 1 + 4. 13 = 4 + 9.|7 and 3: never.",
    "Manifold: curved overall,|flat up close.",
    "Penrose tiles:|a slice of a 5D grid.",
    "A 5th dimension was once|tried for gravity plus light.",
    "Equation y² = x³ - 2: whole-number|solutions: just (3, 5) and (3, -5).",
    "Alpoge, 2014: on average, a bounded|number of whole-number points.",
    "Not easy.|That's the picture.",
]
shots = [dict(id=f"s{i+1:02}", s=i*6, e=i*6+6, cap=c) for i, c in enumerate(captions)]
end = shots[-1]["e"]
data = dict(shots=shots, bpm=120, dur=end+3, end=end, turn=3.5, part=part)
timeline = dict(fps=30, w=1080, h=1350, duration=data["dur"], cues={},
                shots=[{"id": "film", "start": 0, "end": data["dur"],
                        "draw": "shots/film.js", "in": {"type": "cut"}}],
                endcard=False)  # The film draws the returning ant and exact credit in shots/film.js.
manifest = dict(images={"ant": {"file": "assets/ant.png"}}, helpers=[], cycles={}, clips={},
                libs=["data.js", "lib/kit.js", "lib/shapes.js", "lib/credits.js"] +
                     [f"scenes/{sh['id']}.js" for sh in shots])
for name, obj in (("timeline", timeline), ("manifest", manifest), ("schedule", data)):
    (project / f"{name}.json").write_text(json.dumps(obj, indent=2))
(project / "data.js").write_text("window.FILM = " + json.dumps(data) + ";\n")
