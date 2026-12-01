---
name: map-explainer
description: Use when asked for a map-and-collage explainer video (an engraved paper map, marker-ink routes, cut-out halftone pieces, typewriter titles, typed captions) about history, geography, trade, a voyage or a conflict, timed to a script, or the same film in another language with the same timing; costs $0 because everything is drawn in code.
license: MIT
compatibility: Python 3.10+ with Pillow and numpy, ffmpeg, Node 18+ with Playwright and Chrome or Chromium (`python3 -m filmkit doctor` checks)
---

# Map explainers in code ($0)

**A script becomes a timed map film: one sentence per beat, every piece drawn in code, music made in code.**
A fresh agent with only the repo made a 15 s film in about 10 minutes, with no paid calls.

## Run it
`K` is your film-kit checkout.
1. `$K/bin/filmkit new strait --style vox-map --script script.txt` (one sentence per line; each line is a beat).
2. Edit `strait/story.json`. The new film holds a **sample story** (a sea voyage): replace its `title`, map `bounds`,
   `land`, `labels`, `camera` and every element, or they stay in your film. Every field: `docs/styles/vox-map/STORY.md`.
3. `PYTHONPATH=$K python3 -m filmkit.styles.vox_map.build strait`, then open `strait/review/sheet.jpg`.
4. `FILMKIT_HOME=$K bash strait/render.sh` (the frame count is checked).
5. `PYTHONPATH=$K python3 -m filmkit.cut.music strait --mux` adds a code-made music bed under the effects:
   `strait/out/final.mp4`.

## Options worth knowing
- Captions, credit, end card, your own pieces and element types: `docs/styles/vox-map/EXTRAS.md`.
- No voice: `pace`, `hold`, `tail` time the beats from syllables. With a voice: `build ... --voice voice.wav`.
- Another language, same timing: `python3 -m filmkit.styles.vox_map.translate story.json tr.json OUT.json`, and
  `"match"` refits the beats onto the first film's `timing.json`.
- Real coastlines: `map.natural_earth: true` (Natural Earth 1:110m, public domain; approximate, so cite your facts).
- Music sections: `"music": {"bpm": 96, "sections": [[0, "calm"], [4, "tense"]]}`.

## Check before you call it done
- Read `review/sheet.jpg` beat by beat: does each beat show what its sentence says?
- Captions must stay inside the frame. Long ones wrap onto two strips.
- Watch the final film once with sound: the mix keeps peaks under 0 dBFS, but the music should sit under the effects.
- Every number the film shows needs a source in the film's folder.
