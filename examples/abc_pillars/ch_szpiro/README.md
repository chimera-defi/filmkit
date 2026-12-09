# Chapter A — Elliptic Curves & Szpiro's Conjecture ("The Geometric Twin of abc")

55-second, 4:5 (720×900, 30 fps, -16 LUFS) code-only math chapter in the dark brushed-steel `tools_v2` family.

## Scenes (10 × 5s + 5s end card)
1. `s01` — Frame 0 hero: Frey curve `y² = x(x − a)(x + b)` & `a + b = c`.
2. `s02` — Frey's recipe on `1 + 8 = 9` (`roots −8, 0, +1`).
3. `s03` — Discriminant `Δ = 16(abc)²` (`82,944` for `1 + 8 = 9`).
4. `s04` — Conductor `N`: primes where the curve pinches (`mod 2, mod 3`).
5. `s05` — Scale shock: `1 + 4374 = 4375` (`rad = 210` vs `Δ ≈ 5.86 × 10¹⁵`).
6. `s06` — Szpiro's Conjecture: `|Δ| ≤ C(ε) · N^(6+ε)`.
7. `s07` — 6th root bridge: Szpiro is `abc` in geometric clothes.
8. `s08` — Second route to Fermat (`Aⁿ + Bⁿ = Cⁿ`).
9. `s09` — Bridge map: elliptic curves ↔ integer sums.
10. `s10` — Lean repo status (`SzpiroConjecture.lean`, `SzpiroConjectureSharp.lean`: claimed, proofs `sorry`).

## Build
```bash
bash build.sh
# Stitchable build without endcard:
python3 make.py --dir /tmp/ch_szpiro_build --no-endcard
```
