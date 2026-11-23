# film-kit

Make short, good-looking videos cheaply by mixing code motion, image models and (only where needed) video models.
Built from the 2026-11 Ghibli Claude film (cut 9); the film's art and story stay in its own repo.
Design and model routing: [docs/DESIGN.md](docs/DESIGN.md). Compositor API: [docs/CANVAS.md](docs/CANVAS.md).
New film in six steps: [QUICKSTART.md](QUICKSTART.md) (`python3 -m filmkit new NAME`). Problem -> tool: [INDEX.md](INDEX.md).
Full method: [recipes/cut9-method.md](recipes/cut9-method.md).

## Quickstart
Run from this repo's root, or from another dir with `export PYTHONPATH=<this repo>` (imports are `filmkit...`). Canvas needs Playwright:
find one with `find ~ -maxdepth 6 -type d -path '*node_modules/playwright'` and `export PW=<that dir>`; without it the Playwright tests skip.
```bash
python3 -c 'import requests, PIL' || sudo apt install python3-requests python3-pil   # or pip in a venv; plus ffmpeg
# canvas also needs node, playwright and chrome
python3 -m unittest discover tests && node --test              # offline; renders the 3 s canvas demo if playwright resolves
python3 -c "from filmkit.gen import route; print(route.pick('image')['model'], route.pick('video')['model'])"
python3 -c "from filmkit.gen import Gen; Gen(out='keys').image('a', 'hand-painted meadow, 16:9')"   # ~$0.01, key below
python3 examples/canvas_demo/make_assets.py      # procedural art + a small mp4 clip, into examples/canvas_demo/assets
python3 -m filmkit.timeline examples/canvas_demo/timeline.json            # validate: gaps, overlaps, files, cues
bash filmkit/canvas/render.sh examples/canvas_demo demo.mp4 3             # 3 parallel chunks, frame-count checked
node filmkit/canvas/render.js --project examples/canvas_demo --sheet sheet.jpg --from 0.2 --to 2.9 --n 6 --cols 3
bash filmkit/cut/finish.sh demo.mp4 "" final.mp4                          # film look; pass a track.wav to mux sound
python3 -m filmkit.review.strip demo.mp4 final.mp4 compare.jpg            # before | after; a reference film goes first
```
Key for generation: `GEN_API_KEY`, else `~/secrets/apimart_api_key` (mode 600; never printed or logged).
Costs append to `cost.log`; an existing output is never regenerated. Set `PW` to a Playwright install and `CHROME`
to a browser binary if they are not found on their own.

## What to use for what
[INDEX.md](INDEX.md): one table, problem -> tool, recipe or skill. Changes: [CHANGELOG.md](CHANGELOG.md).
The `code-animation` skill (`skills/code-animation`) is linked into `~/.claude/skills` by the agent-skills repo's
`install.sh`; `cinematic-grammar` lives in agent-skills itself.

## Working here
Several sessions share this repo. Build in your own `git worktree`; never switch branches in `~/workspace/film-kit`.
Land with `git merge --no-ff` from a temporary worktree on main, add a line to `CHANGELOG.md`, then refresh the
checkout the installed skill reads: `git -C ~/workspace/film-kit-live checkout -q --detach main`.
