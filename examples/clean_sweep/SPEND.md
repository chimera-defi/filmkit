# Clean Sweep v2: budget and route per shot (12-05)

**Budget line (v2):** $9.00 and 40 calls (operator's pick, 12-05). Before it: v1 $1.5432 (33 calls), look probe $0.2263 (4 calls).
Every call is a row in `cost.log`.

| stage | calls | model | cost (cost.log) |
|---|---|---|---|
| design sheets + 21 keys (2 drone redraws: gear down) | 25 | gpt-image-2 | $0.2125 |
| k19b (basement emptied of people), k12b (robots from behind) | 2 | gpt-image-2 | $0.0170 |
| c01 city flight, c11 explosion | 2 | MiniMax-Hailuo-2.3-Fast 6 s | $0.2976 |
| c06, c07, c09 (kling probe), c12, c14, c12b (retake: robots faced the wrong way) | 6 | kling-v3 5 s | $2.0160 |
| c15 gunbot fires (seedance probe), c16 melt, c17 robots into fire | 3 | seedance-2.5 720p 5 s | $3.2670 |
| **v2 total** | **38** | | **$5.8101** of $9.00 |

c12 (kling, $0.336) is unused: its robots walk toward camera, away from the fire. Film total with v1 and the probe: $7.5796, 75 calls.
**Reconciled** 12-05 15:15 against `GET /v1/usage` (group_by=model,date): seedance, kling, Hailuo and flare match cost.log to the
cent; gpt-image-2 shows 54 calls / $0.459 against 53 / $0.4505 logged (gap $0.0085, 0.1 %). Other models on the key are other
sessions.

**Why a dearer clip model:** the operator called v1 (Hailuo motion on gpt-image-2 keys) "AI slop" and picked seedance for the three
hardest deforming shots (fire on bodies, a melt, a fall); on the kit bench seedance-2.5 scores 4.5 vs Hailuo 4.17.

**Code at $0 (no clip):** drone chase and lens push (keyed sprite over the plate), ASCII view, scan HUD and targets, crane down
the tall key, console, eyes, truck LED and horns, gunbot reverse hits, news frame, basement terminal, title, credits, all sound.

