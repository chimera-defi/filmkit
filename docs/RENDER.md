# Rendering a film

`filmkit render` is the one render driver for every film. A film is a directory with
`timeline.json`, its data (`manifest.json`, `plan.json`, `audio/`) and the draw/model code
those files point at. The driver owns capture, audio, finish, verification and the report.

## CLI contract

```
filmkit render FILM [--preset draft|final] [--where host|sandbox]
                    [--res 960x540|1080p] [--jobs N] [--engine auto|canvas|script]
```

- `FILM` is a film directory containing a valid `timeline.json`; the driver validates the
  timeline, chooses an engine (`canvas` when any shot uses `draw`, else `script` for a
  legacy `render.sh` adapter), and writes outputs under `FILM/out/`.
- Exit codes: `0` all checks passed, `1` render/check/sandbox failure, `2` bad arguments,
  timeline or preflight.
- `--jobs N` sets the canvas capture pool size (default: capped at the CPU count, at most 3).
  `--engine` overrides auto detection and is only needed for diagnostics or legacy `render.sh` films.
- One render at a time host-wide: the driver holds an exclusive render lock (the flock helper in
  `filmkit/safeio.py`, lock file `${TMPDIR:-/tmp}/filmkit-render-<uid>.lock`) across prep -> render -> finish ->
  checks, and `filmkit/canvas/render.sh` takes the same lock around prep+render, so parallel agents
  queue instead of multiplying Chromium contexts. A waiter prints `waiting for render lock (pid N)`;
  `FK_RENDER_LOCK_HELD=1` (set by the driver for its children) skips it, `FK_RENDER_LOCK=off` disables it.
  Renderers run at nice 10.
- `filmkit clean FILM [--apply]` lists regenerable caches (`.fk_cache/`, `art/rejected/`), raw outputs
  (`out/draft/`, raw `out/film.mp4` + `out/track.wav` when `out/final.mp4` is present and newer) and gate
  artifacts (`review/gate/`, `review/reader/`) with sizes; dry run by default, `--apply` deletes only those
  and refuses a directory with no `timeline.json`, `manifest.json` or `plan.json`.

## Presets

| Preset | Size | Output | Finish |
|---|---|---|---|
| `draft` | 540p by default (`960x540` unless `--res` changes it) | `out/draft/draft.mp4`, report `out/draft/REPORT.md` | fast encode (`crf20`), fast remux/conform, no look or poster |
| `final` | source height by default, or `--res 1080p` / `960x540` | `out/final.mp4`, `out/final_720p.mp4`, `out/poster.jpg`, report `REPORT.md` | `crf16` master, look grade, two-pass loudnorm (-16 LUFS / TP -1.5), AAC 192k, checks, poster |

`--res` is an output height selector: `960x540` or `1080p` (width follows the timeline
aspect ratio, rounded to even pixels); portrait and other aspects are supported. Every
render verifies duration, codec/pixel format, dimensions, frame rate, frame count and
audio, and writes per-film history to `out/renders.log` (or `out/draft/renders.log`).

## Host vs sandbox

- `--where host` (default) renders on this machine. Preflight requires `ffmpeg`,
  `ffprobe`, a JS runtime, Playwright, Chrome (or Playwright Chromium) and the Python
  image/audio dependencies.
- `--where sandbox` does not render locally. It writes a queue brief
  `render-<film>-<stamp>.md` in the swarm queue (the swarm directory is `FILMKIT_SWARM_DIR`,
  default `~/.filmkit/swarm`) with `lane: devin`, `where: sandbox`, `paths:` (git
  pathspecs: film plus kit code, excluding mp4/video/audio, `out/` and large art so the
  gzipped tarball stays under 3 MB), `run:` (when `ffprobe` is missing, installs ffmpeg via
  apt-get non-interactively with stdin from `/dev/null` and a timeout per apt step, logging to
  `/tmp/filmkit-ffmpeg-install.log` and printing that log if `ffprobe` is still missing;
  installs Playwright into `/tmp/pw`, exports
  `PW` and `CHROME` from `command -v google-chrome`, falls back to
  `npx playwright install --with-deps chromium`, then runs
  `filmkit render <film> --preset <p> [--res <r>] --where host` plus `--jobs`/`--engine` inside the
  sandbox) and
  `collect:` (the rendered mp4, poster/720p/checks when present, and the report).
  It then polls `STATUS.tsv` for the job id until `ok` or `fail` and copies
  `out/<id>.files/` into `<film>/out/`. A sandbox failure never falls back to the host:
  the driver prints the log path and exits nonzero. `FILMKIT_SWARM_DIR` selects the fake
  or real swarm directory. A swarm directory with neither `STATUS.tsv` nor `queue/` has
  no runner: the command stops at once, writes no brief and names `--where host`.

## Film file layout

Keep each film small: `timeline.json`, `manifest.json`/`plan.json` (models and data
references), draw/model modules under `shots/` or `lib/`, and audio data under `audio/`.
Generated media, caches and renders stay out of git (`.fk_cache/`, `out/`, `*.mp4`, and
large art are excluded from the sandbox tarball).

**Rule:** new model or new film = new timeline and data only; extend `filmkit render`,
never write a new render script. Add fields to the timeline/manifest or a small reusable
module under `filmkit/` instead of a per-film `render.sh`/`render.py`; the legacy
`script` engine exists only to keep old films renderable.

**Canvas text layout check.** `node filmkit/canvas/render.js --project FILM --audit [--times a,b]` renders sampled frames (at least eight evenly spaced per shot and no more than 2 s apart, plus timeline cues by default, or the listed `--times`) and instruments the main canvas: it measures each `fillText`/`strokeText` with the browser's real font metrics, transforms and `maxWidth`, reports text whose box leaves the frame, extends past the filled rect/rounded-rect card it was drawn on horizontally or vertically, renders under 11 px on a 390 px wide screen, or overlaps another text (the text anchor must sit in a solid card filled in the same frame, whatever the draw order, so text over scene art is checked only for the frame). The covered-by-a-later-drawing check replays each text's glyph pixels without later overlapping drawing ops and flags the text when they change a real share of its ink, skipping text caught in a transition (such as a fade or morph) under matching translucent drawing and applying the same settled-only rule as the layout checks. It exits `1` if anything is flagged, `0` otherwise; a `--times` value that is not a usable time fails loudly instead of passing silently. Scratch/offscreen canvases and gradient or pattern fills are ignored; run it on a film with its assets present (or after `make_assets.py` / the film's `make.py`).
