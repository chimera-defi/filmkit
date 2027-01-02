# Review: commits 57ddfab025..bf55d131fc82739c9e6e1d3cf0af8ecd78ab08cd

Branch: lane/rv-supply-film-kit-filmkit-paint-ink-py-20270102-swarm
SHA: bf55d131fc82739c9e6e1d3cf0af8ecd78ab08cd

Asked thing: bound `Ink` canvas dimensions and scale before allocation (w*ss/h*ss <= 65535 and
w*ss*h*ss <= Image.MAX_IMAGE_PIXELS), with tests. Done; no report file in range (note only).
No addresses, hosts, users or key files added.

Diff logic: both checks run after integer validation and before `Image.new`, so oversized canvases
raise ValueError with no allocation. New test cases hit both the dimension and pixel limits.

Old vs new grid (fake `Image.new` sentinel, same cases): changed answers are only
(65536,1,1), (1,65536,1), (32768,1,2), (1,1,65536), (100,100,1000) -> base attempted allocation,
new ValueError; (1,1,65535), (4730,4730,2), (10000,10000,1) -> base attempted allocation, new
ValueError (pixel limit); (0,65536,1), (0,100000,1), (100000,0,1) -> base returned empty, new
ValueError (zero-size with oversized axis; harmless edge). (0,0,2), (65535,1,1), (32767,1,2),
(4000,4000,2), (4729,4729,2), (8,8,2) unchanged. Consequence: `scene.paint_scene` supersamples via
`Ink(w,h)` at ss=2, so scene dims accepted by its own validator but whose internal canvas exceeds
the limits (e.g. 33000x1, 40000x2 on base succeeded; new raises ValueError) are now rejected.

Broken case on base (memory-capped): `Ink(65536,1,1)` returned `(65536,1)` no error;
`Ink(10000,10000,1)` and `Ink(100,100,1000)` raised MemoryError; new raises ValueError for all.
New test run on base cannot be run safely whole (would attempt a 40 GB allocation); base bug shown
by direct calls above.

Tests run: `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest tests/test_paint.py -q -p no:cacheprovider` -> 59 passed, 165 subtests passed.
Not run: full Python suite / Node suite (report-only change, no code committed); scene large-dim
renders on base were only run for 33000x1 and 40000x2.

VERDICT: land — bounds correctly reject oversized/over-pixel canvases before allocation and the whole paint test file passes.
