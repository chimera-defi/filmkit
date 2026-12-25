# Math Short B: "Every whole number above 1 is made of primes"

35-second, 4:5 (720×900, 30 fps, -16 LUFS) code-only math short in the dark brushed-steel `tools_v2` family — an on-ramp into the `abc_series`.

## Spine (Proposal B, Pick 2)
1. **Frame 0 / Hook (`p01`):** Big `60` steel card splitting into `2 · 2 · 3 · 5` (`60 = 2² × 3 × 5`).
2. **Prime fingerprints (`p02`):** Fundamental Theorem of Arithmetic (`60 = 2² × 3 × 5`, `84 = 2² × 3 × 7`, `100 = 2² × 5²`).
3. **Drop the repeats (`p03`):** `rad(60) = 2 × 3 × 5 = 30` (distinct primes only).
4. **Why repeats shrink `rad` (`p04`):** `30` (no repeats → `rad = 30`) vs `100` (`2² × 5²` → `rad = 10`, `10×` smaller).
5. **Typical vs collapse (`p05`):** `5 + 8 = 13` (`rad = 130`) vs `1 + 4374 = 4375` (`4374 = 2 × 3⁷`, `4375 = 5⁴ × 7`, `rad = 210`).
6. **The abc hook (`p06`):** Bar showdown — `rad = 210` vs `c = 4375` (`21×` smaller, `4375 / 210 = 20.8`).
7. **End card (5 s):** Standard FilmKit end card.

## Build
```bash
bash build.sh
```
Outputs `out/math_primes_720.mp4`.
