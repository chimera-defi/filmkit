# firefly: a 24 s story film from a short brief, $0

A fresh agent with no FilmKit history made this film from `brief.md` (two characters, five beats, `look: papercut`)
on the free route: no key, no generated art. It is the worked example for "the free route with a brief of your own".

What the free route does and does not do: `new --brief` writes `plan.json`, `timeline.json` and placeholder shots.
Placeholders are plates only. The characters and the action come from `shots/s1.js`, about 180 lines of canvas
code that draws all five shots (`FK.shot` per scene). `s2.js` to `s5.js` are one-line stubs with no marker line, so
`make` does not regenerate them over `s1.js`.

```bash
KIT=/abs/path/to/film-kit; FK=$KIT/bin/filmkit
cp -r "$KIT/examples/firefly" "${TMPDIR:-/tmp}/firefly" && cd "${TMPDIR:-/tmp}"
$FK make firefly --only plan       # cause-and-effect lint: no warnings
$FK blocking firefly               # 0 errors, 0 warnings
$FK make firefly --only sheet      # review/sheet.jpg (included here)
$FK render firefly                 # 720 frames, 1920x1080: out/film.mp4 (picture), out/final.mp4 (finished)
$FK make firefly --only audio && $FK make firefly --only review && $FK make firefly --only report
```

`--only review` reports `pops` FAIL on this film; that is the known rough spot below.

Review on the original run: frames, duration, black frames, continuity, spend ($0) and loudness (-17.4 LUFS) PASS.
Known rough spots, left in on purpose as a first-run baseline:
- `pops` flags 2 frames at 15.63 s, the fox's switch from creep to pounce. One easing pass did not clear it.
- In the last shot the fox's "sit" pose reads as lying down.
- The firefly lives only in beat text, not as a prop, so the lint does not track its state.
