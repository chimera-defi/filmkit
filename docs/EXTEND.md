# Extend the kit

**Every route is a small piece with one seam. Add yours at the seam; the rest of the kit does not change.**

| add | where | size | the seam |
|---|---|---|---|
| an image or video API | your own module, then `GEN_PROVIDER=module:Class` | about 30 lines | `filmkit.gen.gen.Provider` |
| a browser route (a web app on a plan) | copy `filmkit/gen/chatgpt.py` or `flow.py` | 150 lines | requests file in, one worker brief, files out of an inbox |
| a model to the router | a row in `filmkit/gen/models.json` | 1 row | `route.pick`, `route.video_plan` |
| a look | an entry in `filmkit/styles/looks.json` | 4 fields | `look: <name>` in a brief |
| a style pack (a whole film genre) | a folder in `filmkit/styles/` | a scaffold plus a build | `scaffold(dir, script, size, fps)`, one `--style` choice in `filmkit/__main__.py` |
| a judge for best-of-k | any command | any | `FILMKIT_JUDGE`: JSON in on stdin, JSON out |
| a shader material | a GLSL study | one file | `filmkit glsl add FILM <study>`, `FK.glsl` |
| a shot | a canvas script | one file | `shots/<id>.js`, `FK.*` (docs/CANVAS.md) |
| a skill for agents | `skills/<name>/SKILL.md` | about 150 lines | frontmatter `name` and `description` |

## An image or video API
```python
# my_provider.py, on PYTHONPATH
import requests
from filmkit.gen.gen import Provider, Refused, load_key

class Acme(Provider):
    name = "acme"                       # key: GEN_API_KEY, or ~/secrets/acme_api_key (mode 600)
    base = "https://api.example.com"
    def __init__(self): self.h = {"Authorization": "Bearer " + load_key(self.name)}
    def submit_image(self, model, prompt, refs, size):
        r = requests.post(self.base + "/images", headers=self.h, json={"model": model, "prompt": prompt, "size": size}, timeout=120)
        if r.status_code >= 400: raise Refused(f"HTTP {r.status_code}")   # Refused = provably not charged
        return r.json()["id"]
    def submit_video(self, model, prompt, image, seconds): raise NotImplementedError
    def poll(self, task_id):            # -> (state, result_url or None, cost or None); state is exactly one of
        d = requests.get(f"{self.base}/tasks/{task_id}", headers=self.h, timeout=60).json()   # "pending", "done", "failed"
        if d["status"] == "done": return "done", d["url"], d.get("cost")
        return ("failed" if d["status"] in ("failed", "error", "cancelled") else "pending"), None, None
```
`GEN_PROVIDER=my_provider:Acme python3 -m filmkit make FILM`.

- `poll` returns exactly `"pending"`, `"done"` or `"failed"`. Any other state ends the wait, so a "running" passed
  through would fail the job and a re-run would pay again.
- `model` is a name from `models.json` that the router picked (for example `gpt-image-2`). Set `default_image =
  "<your model id>"` on the class to send your own model instead, or map the router's names inside `submit_image`. The kit keeps the spend cap, the cost log, the
in-flight marker (a re-run never pays twice), and `make` keeps its stale-art check. Shipped providers to copy: `ApiMart` in
`filmkit/gen/gen.py`, `Gemini` in `filmkit/gen/google.py`.

## A model the router can pick
Add a row to `filmkit/gen/models.json` with `model`, `quality` (your bench score, 1-5), `cost`, `unit` (for example
`"per image"` or `"per second"`) and `secs` (seconds one call takes); for video also `cost_per_clip`, `seconds` and
`durations`. The router reads all of them. `route.table("video")` shows where it lands. Score it on your own frames first:
an unmeasured model gets `"quality": null` and is never routed to.

## A look
```json
"chalk": {"style": "chalk on a blackboard, dusty strokes, no text", "sprite": "Chalk look: dusty white strokes",
          "grade": "format=yuv444p,eq=contrast=1.1", "fx": []}
```
Then `look: chalk` in a brief. `style` goes on scene prompts, `sprite` on cut-out prompts, `grade` into
`cut/finish.sh`, `fx` are default plate effects.

## A style pack
`filmkit/styles/vox_map` is the model: `scaffold()` writes a film folder from a script (story, shots, render), `build.py`
turns the story into shots, the JS files draw them. Copy its shape, then add your name to the `--style` choices.

## A judge
`FILMKIT_JUDGE` is any command that reads `{"image": path, "questions": [...]}` and prints `{"answers": [true, ...]}`.
`filmkit/judges/cli_judge.py` is the shipped one (a vision CLI). See [IMAGE_TOOLS](IMAGE_TOOLS.md#best-of-k-keyframes-the-judge).

## A skill
Copy `skills/chatgpt-images/SKILL.md`: a `description` that says when to use it, the commands, the checks, the
safety lines and what was measured. Keep film names and machine paths out (`tests/test_generic.py`).
