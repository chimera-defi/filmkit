# Edit notes: recommendation and use

**Use this page.** Nothing in film-kit turns a reviewer's timestamped comments into a file an
agent can apply. Existing review tools are read-only evidence for the agent: `strip.py` /
`strip.sh` make contact sheets, `pops.py`, `continuity.py`, `cues.py`, `drift.py` and `align.py`
measure the cut, `blind.py` + `reviewers.sh` run model reviewers, and `review_tmpl.txt` is a
prompt template. Remotion is documented in `docs/TOOLS.md` as ideas only (no stated licence,
React runtime); ComfyUI is an image/video generator, not a cut-feedback loop. Adding a custom
editor would duplicate `filmkit/canvas` and `filmkit/review`, so this is one static page only.

## How to use

1. Open `filmkit/review/notes.html` in a browser (file:// is enough). Pick the rendered film
   with the file field, or open `notes.html?film=relative/or/absolute/path.mp4`; when serving
   the checkout, `http://localhost:8000/filmkit/review/notes.html?film=/examples/.../out/final.mp4`
   works too.
2. Play; when something is wrong, press **Pause & add note here** (or pause, then press it),
   type, and **Save note**. The timestamp is the paused video time.
3. **Export JSON** or **Export text**. Notes are sorted by time; JSON has `film`, `duration`
   and `notes: [{t, time, text}]`; text is one `M:SS.s  note` line per note (later lines
   indented). The download is named `<film>.notes.json` / `<film>.notes.txt`.
4. Hand the exported file to the editing agent with the film directory. Each `t` points at the
   rendered second; map it to the shot via `timeline.json` (`shots[].start/end`) and edit the
   draw script or manifest the shot names, then re-render and re-check the changed seconds
   with `filmkit frames` / `strip.py`.

Notes also stay in browser localStorage per film name so a reload does not lose them; the
exported file is the handoff. The page has no dependencies, no server and no build step.
