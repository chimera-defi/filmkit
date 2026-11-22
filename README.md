# lib9

Small library for cheap, good-looking videos: code motion + image models + (only where needed) video
models. Design and routing table: [DESIGN.md](DESIGN.md).

## Quickstart
```bash
pip install requests            # plus ffmpeg on PATH
echo YOUR_KEY > ~/secrets/apimart_api_key && chmod 600 ~/secrets/apimart_api_key   # or export GEN_API_KEY
python3 -c "from lib9 import route; print(route.pick('image')['model'], route.pick('video')['model'])"
python3 -c "from lib9.gen import Gen; Gen(out='keys').image('a', 'hand-painted meadow, 16:9')"   # ~\$0.01
python3 -m lib9.timeline examples/timeline.json      # validate (needs keys/a.png b.png beside it)
python3 -m lib9.render examples/timeline.json cut.mp4
python3 -m lib9.strip reference.mp4 cut.mp4 sheet.jpg   # compare, then look at sheet.jpg
python3 -m unittest discover tests                   # offline smoke test
```
Costs append to `cost.log`; existing outputs are never regenerated.
Size: run `wc -l lib9/*.py lib9/canvas/*`. Also: `lib9.audio` (cue-locked wav), `lib9.canvas` (optional, needs Playwright; untested live).
