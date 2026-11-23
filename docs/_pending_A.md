# Pending doc text (builder A), to merge into README / INDEX / CANVAS / QUICKSTART / CHANGELOG

## INDEX rows
| a film at another size or fps | `python3 -m filmkit new NAME [--seconds S] [--size 1920x1080] [--fps 30] [--kit PATH]` |
| a film dir moved or kit checkout changed | `python3 -m filmkit repoint FILM [--kit PATH]` (rewrites the kit path in render.sh, review/strip.sh, audio/make.sh) |
| reuse art from another film | `python3 -m filmkit import SRC_MANIFEST FILM_DIR [ids ...] [--all]` (`filmkit/importart.py`) |
| a still or sheet with the camera held still (breathing evidence) | `node filmkit/canvas/render.js --project DIR --still o.jpg --t 3 --lock` |

## QUICKSTART
`new` writes size and fps into timeline.json; the example shot draws in 1280x720 units and scales to FK.W x FK.H, so it
renders at any size. `--kit PATH` bakes another checkout into the scripts; `repoint FILM [--kit PATH]` changes it later
(default: this checkout).

`import` copies images and cycles of another film into FILM_DIR/art/ (relative subpaths kept, e.g. art/img/x.png) and
merges their entries into FILM_DIR/manifest.json. Source: an engine-style manifest (`ax`, `ay` in px) or a film-kit one
(`fx`, `fy`). `ax, ay` become `fx = ax / w`, `fy = ay / h`; `w`, `h` and every extra key (note, wheels, stride, faces,
fps, frames) are kept. An id that names a group imports all its members; "groups" is kept in the destination. Source
paths are relative to the source manifest; absolute paths and `..` are refused. Re-running changes nothing. Missing
source files are listed on stderr and the exit code is 1. Blur: an engine entry's `"blur": {"8": file, "24": file}`
becomes `"blur": [8, 24]`; the copies are not imported, `render.js --prep` makes them (gblur sigma) from the plate.

## CANVAS
- Manifest `"libs": ["lib/x.js", ...]`: film-local scripts, paths relative to the film dir, no `..`, no absolute path
  (the page throws "bad lib path"). Loaded in order after `helpers` and before shot scripts.
- Manifest clip entry `"vf": "<ffmpeg filter>"` (e.g. `"scale=1920:1080:flags=lanczos,unsharp=5:5:0.5:5:5:0"`) is appended
  after `fps=` at extraction. It is part of the cache stamp: change it and the clip is re-extracted.
- `FK.clip(g, id, t, o)`: frame = `o.from + floor(t * rate)`, then `o.map(n)` if given, then clamped to the take.
  `o.zoom` (>= 1), `o.fx`, `o.fy` (clamped so no edge shows), `o.dx`, `o.dy` (screen px, after the clamp). Returns the
  cover record plus `n` (source frame shown) and `el` (the frame image). `FK.clipN(id, t, o)` gives `n` without drawing.
- `render.js --lock` (with --still, --sheet or --out): sets `FK.lock = true`. `FK.camera` ignores zoom, x, y, rot and
  shake (identity); `FK.clip` ignores zoom, fx, fy, dx, dy. Use it for evidence stills of motion inside a take.

## Gen
`Gen(out=..., log=None)`: with no `log`, cost.log goes next to the film (parent of an `art` out dir), else inside `out`.
An explicit `log=` still wins.

## Tests
When Playwright is not resolvable (PW unset) browser tests skip and one line says so:
`NOTE: browser tests skipped: playwright not resolvable (set PW=/path/to/node_modules/playwright)`.
Run: `PW=<node_modules>/playwright python3 -m unittest discover tests` and `node --test`.

## CHANGELOG
new: --size/--fps/--kit, repoint, import; manifest libs and clip vf; FK.clipN, clip map/dx/dy/n/el; render --lock;
Gen log default; one-line Playwright skip note.
