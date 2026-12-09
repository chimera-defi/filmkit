# Chapter B — Effective Roth, Ridout & Subspace → Skolem ("How Close Can a Fraction Get?")

55-second, 4:5 (720×900, 30 fps, -16 LUFS) code-only math chapter in the dark brushed-steel `tools_v2` family.

## Scenes (10 × 5s + 5s end card)
1. `r01` — Frame 0 hero: zoomed number line on `√2` with convergents `3/2, 7/5, 17/12, 41/29`.
2. `r02` — Pell convergents beating `1/q²`.
3. `r03` — Roth's 1958 Fields Medal `2 + ε` wall.
4. `r04` — Ineffectiveness: "finitely many" with no stop sign.
5. `r05` — Effective Roth (`EffectiveRoth.lean`, `rothExplicitThreshold`).
6. `r06` — Ridout's twist: fixed primes drop the wall to `1 + ε`.
7. `r07` — Multi-dimensional Schmidt Subspace Theorem (`EffectiveSubspace.lean`).
8. `r08` — Skolem's Problem (`wₙ = 2wₙ₋₁ − 3wₙ₋₂ + 2wₙ₋₃` hitting zero at `n = 2, 4`).
9. `r09` — Exponential sums & Effective Subspace giving an explicit cutoff `N₀`.
10. `r10` — Lean repo status (`EffectiveRoth.lean`, `EffectiveSubspace.lean`, `Arithmetic.Roth.Subspace/SkolemProblem.lean`: claimed, proofs `sorry`).

## Build
```bash
bash build.sh
# Stitchable build without endcard:
python3 make.py --dir /tmp/ch_roth_build --no-endcard
```
