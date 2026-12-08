# Neon vs Sonnet builder, blind A/B (12-08, sealdrop journey film)
Piece: the sticker-wall layout function (same brief, same harness; 70 items, rules + burst order). Judge: Opus, blind, on one side-by-side image.
- Neon (`gemini-4-neon-medium` via agy): 174 s, 20.4k output tokens (16.2k thinking), rule violations 0, fill 0.823, **A, won** (judge: denser, no holes; weakness: upright rows).
- Sonnet `builder`: 31 s, 40k tokens, rule violations 0, fill 0.811, B (more tilt and size variety, but clumps and edge gaps).
- Gemini quota: weekly 70% before, 69% after (about 1 point for this call); Claude pool unchanged by Neon.
- Verdict: n=1, a near tie on the metrics; Neon looked tidier, Sonnet was 5.6x faster. Neon fits bounded layout/build pieces when time is free; Sonnet when latency matters. Not enough to say Neon beats Claude.
- Caveat: the winning layout was not shipped; the film uses its own burst-from-centre layout in make.py.
