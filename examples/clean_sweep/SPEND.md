# Clean Sweep v2: budget and route per shot (12-05)

**Budget line (v2):** $9.00 and 40 calls (operator's pick, 12-05). Before it: v1 $1.5432 (33 calls), look probe $0.2263 (4 calls).
Every call is a row in `cost.log`.

| stage | calls | model | cost | status |
|---|---|---|---|---|
| design sheets + 21 keys (2 drone redraws: gear down) | 25 | gpt-image-2 | $0.2125 | done |
| c01 city flight | 1 | MiniMax-Hailuo-2.3-Fast | ~$0.149 | submitted before the code-first order; code fallback if it reads worse |
| c06, c07, c09 (sweep, broom drop, look up) | 3 | kling-v3 5 s | ~$0.336 each | submitted; this is the kling probe for the film |
| c11 explosion, c12 crowd chaos, c14 burning robots walk out | 3 | kling-v3 5 s | ~$1.01 | after the kling probe reads clean |
| c15 gunbot fires, c16 melt, c17 robots into fire | 3 | seedance-2.5 720p 5 s | ~$1.09 each | c15 first as the probe, then c16, c17 |
| reserve: one retake per failed shot, no seed rounds | <= 5 | as above | | |

**Why a dearer clip model:** the operator called v1 (Hailuo motion on gpt-image-2 keys) "AI slop" and picked seedance for the three
hardest deforming shots (fire on bodies, a melt, a fall); on the kit bench seedance-2.5 scores 4.5 vs Hailuo 4.17.

**Code at $0 (no clip):** drone chase and lens push (keyed sprite over the plate), ASCII view, scan HUD and targets, crane down
the tall key, console, eyes, truck LED and horns, gunbot reverse hits, news frame, basement terminal, title, credits, all sound.

Estimated v2 total: ~$5.66 of $9.00.
