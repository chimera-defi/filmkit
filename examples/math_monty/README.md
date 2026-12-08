# Why switching doubles your odds

30-second 4:5 math short (Monty Hall) in the FilmKit dark brushed-steel (`tools_v2`) family. Code-only (`$0`, no paid APIs).

## Structure (30.0 s, 120 BPM)
- `s01` (0.0–4.5 s): Hero frame — three steel doors `1`, `2`, `3` with `1/3` on Door 1 and `2/3` bracket over Doors 2+3; title `Why switching doubles your odds`.
- `s02` (4.5–10.5 s): Host opens Door 3 (goat) — `2/3` probability collapses onto Door 2 (`Stay: 1/3` vs `Switch: 2/3`).
- `s03` (10.5–16.5 s): 100-door intuition — `1/100` on yours, `99/100` on the other 99; host opens 98 goat doors (`99%` vs `1%`).
- `s04` (16.5–20.5 s): All 3 equally likely cases — switching wins 2 of 3.
- `s05` (20.5–25.0 s): Payoff card — `Stay = 33.3%` vs `Switch = 66.7%` (`2× odds`).
- End card (25.0–30.0 s): Standard FilmKit end card (5 s).

## Verify & Build
```bash
python3 verify_math.py        # exact enumeration + 100k Monte Carlo check
bash build.sh                 # 720x900 (default) -> out/math_monty_720.mp4
SCALE=1 OUT=out/math_monty_1080.mp4 bash build.sh   # full 1080x1350
```
