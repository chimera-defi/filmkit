# Why 0.999… = 1

30-second 4:5 math short in the FilmKit dark brushed-steel (`tools_v2`) family. Code-only (`$0`, no paid APIs).

## Structure (30.0 s, 120 BPM)
- `s01` (0.0–4.5 s): Hero frame — three die-cut steel cards `1/3 + 1/3 + 1/3 = ?` with title `Why 0.999… = 1`.
- `s02` (4.5–9.0 s): `1/3 = 0.333…` with running thirds score and repeating decimal bar.
- `s03` (9.0–13.5 s): `2/3 = 0.666…` — second third adds to the running sum.
- `s04` (13.5–19.0 s): `3/3 = 0.999…` and `3/3 = 1` snap together into `0.999… = 1` with an impact boom.
- `s05` (19.0–26.0 s): Number-line ruler zoom — gap shrinks `0.1 → 0.01 → 0.001 → 0.000… = 0`, same point on the line.
- End card (26.0–30.0 s): Standard FilmKit end card.

## Build
```bash
bash build.sh                 # 720x900 (default) -> out/math_0999_720.mp4
SCALE=1 OUT=out/math_0999_1080.mp4 bash build.sh   # full 1080x1350
```
