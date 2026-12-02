# Clay lantern (image-to-sculpt)

`make_case.py` bakes a small case for `filmkit image sculpt-stills`: the silhouette profile of the film's lantern
(heights and half-widths read off the film's 3b lantern frame) is revolved into a mesh, 12 vertical paper ribs rise on
it and a handle is drawn. 15 baked steps: body grows from the base up (0-9), ribs (10-12), handle (13-14).

```bash
KIT=/abs/path/to/film-kit; export PYTHONPATH=$KIT
python3 -m filmkit image fetch sculpt                   # pinned image-to-sculpt SHA into the cache
python3 sculpt/make_case.py build/lantern_case          # numpy only: case.json + build/steps/*.npz
python3 -m filmkit image sculpt-stills build/lantern_case art/sculpt --every 2   # step_0000.png ... step_0014.png
```

The opening uses steps 6, 10 and 14 (`opening.json`). Meshes and stills are not committed.
