# Review: 48004b867f..6c29cb21297ac16e5cc95faa1406fba5ef905e90

Branch: lane/rv-supply-film-kit-filmkit-paint-strokes-py-20270102-swarm
Reviewed commit: 6c29cb21297ac16e5cc95faa1406fba5ef905e90
Verdict: land — asked fix is correct and tested.

- Asked: clamp stroke sampling spacing to one pixel so tiny radii do not explode the grid.
  Done in filmkit/paint/strokes.py:91 (`sp = max(1.0, ...)`). Only affects r < 2/3 where 1.5r < 1; r >= 8 and larger radii unchanged.
- New test tests/test_paint.py::PaintDefects::test_tiny_repaint_radius_keeps_grid_bounded exercises repaint(radii=(1e-6,)) on 16x16 and asserts shape/dtype/finite/0..1. It does not cover tiny radii with labels, masks, or non-square images.
- Ran whole test file: `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest tests/test_paint.py -q -p no:cacheprovider` -> 58 passed, 161 subtests passed.
- Bug on base confirmed: base strokes.py repaint(16x16, radii=(1e-6,)) under 2GB ulimit raises `_ArrayMemoryError: Unable to allocate 828. TiB for an array with shape (10666667, 10666667)`. Fixed code returns bounded output (test above).
- Diff adds no addresses, hosts, users, or key files.
- Not run: full suite (no code committed; report only).
