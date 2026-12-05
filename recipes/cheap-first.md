# Cheap first: find out a shot fails before you pay for it twice

Video costs 8 to 14 times a still per shot (`skills/code-animation/SKILL.md`), so a clip or a model tried again at full price after it
already failed once is the expensive mistake. Order every shot so the failure shows up on the cheapest rung.

## 1. Route each shot by what it is (stop at the first rung that passes the same frame check)
| shot is | route | cost |
|---|---|---|
| text, titles, charts, maps, UI, glass, light sweeps, particles, camera moves, anything rigid (trains, cars, boats, props that turn) | code: canvas compositor, HyperFrames with Three.js (`skills/hyperframes`, deterministic frame seek), `filmkit.paint`, `recipes/rigid-vehicle.md` | $0 |
| a place or a pose that holds still while the camera moves | one `media still` (`gpt-image-2`) + push, parallax, motes in code | $0.0085 |
| a character acting, a face, hands, cloth, water, fire, an animal moving | a clip: where the route has a cheap tier, test at 360p first (`media clip`, $0.019 a second; Flow's Veo Lite has none), then the final | $0.057 per 3 s at 360p, $0.168 at 720p |
| a clip the cheap model failed twice | a dearer model or Flow plan credits, with a plan line saying what failed | `models.json` / `media-route.md` |

A shot moves down the table only when it passes the same check as the dearer version (frame at 390 wide, the shot's one feeling, the
catchy pass). Cheaper that looks worse is not cheaper. Not yet measured: Three.js against a clip on the same shot; the first
film that tries it records both looks side by side.

## 2. Fail faster
- **Animatic before any clip.** Stills on a timeline with captions, camera moves and a scratch track cost almost nothing. Look at it, fix the story and timing there, then pay for motion.
- **n=1, look, then the batch.** The first call of a new prompt, model or shot type is one call. Read the file (frame strip for a clip) before the batch. Intentional extra seeds of the same request need `--fresh` (and a new `--name`), or the cache returns the first one.
- **A batch stops at its first miss of the same kind.** The same defect twice (morphing, wrong aspect, wrong size, wrong look) means change the route or the prompt, not the seed. Finalists get at most 2 seeds.
- **A 360p clip tests the prompt and the motion; it is not a preview of the 720p file.** They are separate generations, so ship the 360p only if it is good enough at the film's frame size.
- **One probe before each clip batch:** read the billed cost and the look. A price jump found on call 1 costs one call (`veo3.1-fast` went from $0.14 to $0.60 a clip on 11-26 and the kit's table was stale for a day).
- **New or swapped model:** run the same one-shot test you used for the old one, compare look and cost, and write both lines in the plan before using it on a film.

## 3. Never pay twice for the same thing (`filmkit.gen.media`, since 12-05)
- The same call (kind, model, prompt, size, length, resolution, first-frame bytes) in the same `DIR` returns `CACHED` and copies the file; `--fresh` pays again on purpose. The record is `DIR/media.cache`.
- `DIR/BUDGET` (`dollars=6 calls=40`) is required for a paid call. Over it, the call is refused before it is sent (the dollar check is an estimate with a 2% margin against the measured rate; dollars come from `cost.log`, calls count `media` calls; one session per folder). A call sent but not delivered counts as pending; a delivery with no billed cost blocks the next call until its task id has a `cost.log` row. The line comes from the brief or the operator; a session does not edit it.
- Keep accepted stills and clips in the film folder under their shot name; a redraw of an accepted shot needs a stated reason in the plan.
