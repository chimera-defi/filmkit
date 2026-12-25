# Canvas text layout audit (2026-12-25)

Check: `node filmkit/canvas/render.js --project DIR --audit` (default eight samples per shot),
built first with the film's `make.py` where needed.

## Ran clean (exit 0, no flags)
- `examples/tools_v2` (`make.py` -> `v169`, `v916`): no findings in either aspect.
- `examples/showcase`: no top-level timeline; its canvas films `seg4` and `endmark` both had no findings.
- `examples/shader_world`: no text drawn, no findings.

## Flags
- `examples/instant_showcase`, built to `v169`: at 37.13 s (also around beat wipes) the caption
  `"Then it breathes."` is reported wider/taller than a 296x182 box at (62,122). False positive:
  the text is at x=90, y=150 in a 1920x1080 frame (about 90..890 x 76..150), fully on frame and over
  no card. The matched box is the audit seeing a cloud blob's clipped shadow `fillRect` (clip paths are
  not tracked); at beat wipes the previous scene is drawn clipped, hence the extra caption hits there.

## Could not run
- `examples/sealdrop_journey`: not committed (gitignored) and `make.py` needs the external
  `sealdrop-work/journey-kit` source art (default `/tmp/sealdrop-work/journey-kit`, absent), so it fails
  with `KeyError: 'us-mug'` before writing `timeline.json`.
- `examples/match_cut`: asset folder only, no `timeline.json`.
- `examples/whale_cloud`: custom WebGL `render.js` page, no filmkit canvas `timeline.json`.

## Fixed
Nothing: no real defect flagged in any auditable folder.

## Test
`node --test tests/*.test.js` with `PW=/tmp/opencode/pw/node_modules/playwright`:
117 pass, 0 fail, 0 skipped.
