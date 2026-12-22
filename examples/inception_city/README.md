# Inception City demo

A 10 s, 1280×720, 30 fps folding-city demo drawn in code by the opt-in `inception` render helper
(`filmkit/helpers/inception.js`). The helper ports the fold algebra of
[msavastano/Inception-City](https://github.com/msavastano/Inception-City) (MIT, © 2026 msavastano) and draws
a procedural Paris-like sheet city through nested hinges: a boulevard curls overhead while side districts
fold up and down and the whole street sheet swings past vertical, with lit windows, a glowing underside and crease lines. A code-made wind bed, fold whooshes
and a kick thud (`audio/events.json`) sync to the timeline cues. No art, no generation spend.

```bash
bash filmkit/canvas/render.sh examples/inception_city out.mp4 2
# or the canonical host headless path:
python3 -m filmkit render examples/inception_city --preset final --where host   # writes out/final.mp4
```

Use it in a film with `"helpers": ["inception"]` in `manifest.json`:

```js
FK.inception.city(g, t, {
  seed: 527,
  folds: [{ hx: 0, hz: 126, nx: 0, nz: 1, angle: 2.4, radius: 64 }],   // or t => [...]
  cam: { pos: [0, 50, -140], target: [0, 60, 130], fov: 52, roll: 0 },
  look: 'dusk',                                                       // or 'night'
});
```

`FK.inception.foldPoint(folds, fx, fz, p, basis)` and `sortFolds(folds)` are the pure fold algebra (a JS
port of the MIT source); `tests/inception.test.js` pins its continuity, isometry, nesting and crossing-cut
behaviour. Licence and full MIT notice: [NOTICE.md](NOTICE.md).
