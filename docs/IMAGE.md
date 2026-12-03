# Images into films

Three free routes turn existing images or baked geometry into film layers:

| Route | Input → output | Use in a film |
|---|---|---|
| Dot portrait | Photo → tone map → animated canvas layer | `filmkit image dots PHOTO FILM/art/portrait.map.txt` and the opt-in `ascii` helper |
| Clay sculpt | Baked case → clay step stills + turntable PNGs | `filmkit image sculpt-stills CASE_DIR FILM/art/sculpt [--every N]`; sequence or cut the PNGs as plates |
| Shader stills | Image → shader treatments | See [SHADER_SKILLS.md](SHADER_SKILLS.md) |

For image generation, keying, painting and finishing, see [IMAGE_TOOLS.md](IMAGE_TOOLS.md).

## Dot portraits

```bash
filmkit image fetch ascii-art
filmkit image dots photo.png film/art/portrait.map.txt --rows 48
```

Fetch checks out [ascii-art](https://github.com/0xSero/ascii-art) at
`0968699a97e1807b54e7b7db2603c351490adaed` into `~/.cache/filmkit/ascii-art`
(or `FILMKIT_ASCII_ART`). Nothing is bundled in FilmKit. Subsequent `dots` runs
are offline: the audited `scripts/photo_dots.py` uses numpy, scipy and Pillow to
sample a bright subject on a dark background into `#` (bright), `.` (dim) and
spaces. `--rows` controls detail; upstream `BLUR`, `MIX` and `ISO` environment
settings still apply. An empty foreground cannot be sampled.

The upstream full-page route is photo → map → scene JSON → HTML canvas
(`assets/engine.js`, exposing `render(tt)`) → frames. FilmKit instead draws the
map directly in its canvas, using a small independent helper. Add `"ascii"` to
`manifest.json`'s `helpers`, then use it in a shot:

```js
(() => {
  const portrait = FK.ascii('art/portrait.map.txt');
  FK.shot({id: 'portrait', assets: [], draw(g, t) {
    portrait.draw(g, t, {u: Math.min(1, t / 2), loop: 8,
      x: 100, y: 40, w: 600, h: 640});
  }});
})();
```

`u` is a clamped 0–1 reveal; 0 draws nothing and 1 shows the whole portrait.
With `u: 1`, motion repeats every `loop` seconds and is pure in `t`, including
out-of-order frame requests. The layer is transparent and respects the canvas
opacity; `alpha` optionally multiplies it. Map characters `@`, `r` and `q` add
highlight, red and dim red dots.

`ring: {cx, cy, r, w, gain}` sweeps a band over the dots: centre `cx, cy` in
0–1 of the map, radius `r` and half-width `w` in map widths. Dots under it swell
and brighten (never past the layer alpha). Animate `r` with `t` for a shockwave
on a beat or a scan across the face; leave it out for no effect.

Render with the normal [canvas workflow](CANVAS.md).

The map's folder gets a NOTICE with repository URL, pinned SHA and the upstream
MIT text. `assets/lattice.json` is fetched only: it is a third-party grid with
no stated licence, so it is never copied into FilmKit or the film. The helper
uses its own grid and needs only the map. No upstream engine is copied or run.
No command opens a viewer or writes into Downloads.

## Baked sculpt stills

```bash
filmkit image fetch sculpt
filmkit image sculpt-stills case film/art/sculpt --every 5
```

Fetch checks out [image-to-sculpt](https://github.com/gokayfem/image-to-sculpt) at
`454381c13f2506b12d392e9286a8d32fc9549566` into
`~/.cache/filmkit/sculpt` (or `FILMKIT_IMAGE_TO_SCULPT`). Stills run offline with
numpy, scipy and Pillow. Only the pinned `geom.py` is loaded; Blender, fal and
upstream generation modules are never imported or called. This command renders
already baked geometry; it does not reconstruct a mesh from a photograph.

The case must contain `case.json` with `work.size: [W,H]`,
`front.K: [fx,fy,cx,cy]` and `front.center: [x,y,z]`, plus
`build/steps/*.npz` containing `verts` (N×3) and integer `faces` (M×3).
Meshes use upstream's frame: camera at the origin looking along +Y, +Z up.
The output must be outside the case; the case stays unchanged.

The upstream z-buffer rasterizer, vertex normals and `clay_shade` produce
`step_0000.png`, then every Nth baked step in filename order, always including
the final step. `turntable/0000.png` through `0035.png` show the final step at
10° increments, without a duplicated endpoint. The turntable uses a centered,
slightly elevated orbit. Output resolution comes from the case. A NOTICE carries
the repository URL, SHA and full MIT text; no source or input assets are copied.

Run commands require clean pinned files and never fetch automatically. To use
a different cache, set the corresponding environment variable before fetching.
