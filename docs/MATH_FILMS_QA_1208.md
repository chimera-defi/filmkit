# Math films: inventory, QA, proposals (12-08, read-only, $0 spend)

Method: `filmkit sheet` on each MP4 (390-wide), every caption/number read from frames; numbers re-derived by code. Sound not audited (no listening pass yet).

## 1. Inventory
Only one math series exists: the VibeMath **abc** work. No math film in `/home/agents/research-artifacts/` (only 2 unrelated Flow proofs). Other films (lantern, spirit-train, tools, etc.) are not math.

| Film | File | Len | Status |
|---|---|---|---|
| abc-claim (sticker wall, 4:5) | `chimericlabs-llc/research/filmkit/abc-claim.mp4` | 75 s | published on demo page |
| abc Part 0 "why care" (paper+marker) | `examples/abc_series/out/part0.mp4` | 55 s | final 1080x1350, not on demo page |
| Part 3 "how rare is c > rad" | `out/p3_draft_480.mp4` | 50 s | 480p draft |
| Part 4 Gaussian integers | `out/p4_draft_480.mp4` | 45 s | 480p draft |
| Part 5 what it would unlock | `out/p5_draft_480.mp4` | 45 s | 480p draft |
| Part 6 what could go wrong | `out/p6_draft_480.mp4` | 40 s | 480p draft |
| Parts 1 (teaser) and 2 (ELI5, 110 s) | scenes exist (`t*`, `e*`), no MP4 in `out/` | | rebuild with `make.py --part N` |

## 2. Math check (verified unless flagged)
- rad(2·9·11)=66 and 2+9=11 coprime ✓; Faltings 1983/Fields 1986 ✓; Mochizuki 2012, Scholze–Stix 2018 ✓; Goldfeld quote ✓; Miller / Shanks–Tonelli / Buchmann need GRH ✓; Vojta ⇒ abc ✓.
- Part 3 re-derived by code (`triples.py 30000`): 136,785,886 sums ✓, 234 with c>rad ✓, record 1+4374=4375 rad 210 q=1.5679 → "rad^1.57" ✓, 5+8=13 rad 130 ✓, 3+125=128 rad 30 ✓.
- Part 4: 5=(2+i)(2−i), 13=(3+2i)(3−2i), 3 and 7 stay prime ✓. "Size = height" is a simplification of the norm; fine for ELI5, not labelled as such.
- Part 5/6: Wiles already proved Fermat ✓; Goldbach/twin primes correctly "not covered" ✓; "tower of 2s" is the claim's constant, labelled claimed.
- **Flag (abc-claim s19, Part 0):** "Riemann hypothesis claimed, every field" can read as RH itself being claimed solved. Check against the vibemathlab page; if the claim is the generalized RH for number fields, caption should say so.
- **Flag (Part 0):** "ASSUMED / PROVED, IF IT HOLDS" and "WOULD firm up some" are fine; "Passwords? No link found" matches s20 of abc-claim ✓.

## 3. Craft (Iris) findings
1. **Frame 0 is blank or near-blank in Parts 3, 4, 5, 6 and Part 0** (empty outline box, empty paper, small card, caption only; draw-on starts at 0). Violates BOOT "strongest picture, title complete". abc-claim frame 0 is strong (a+b=c with key). Fix: start each draw-on scene at its end state for frame 0 or open Part with a hero card.
2. **Style conflict:** 12-08 correction asks the abc film to match the dark brushed-steel tools_v2 family, no wobbly lines or text, no pastel. Parts 0 to 6 are cream paper with wobbly marker lines (the series was rebuilt this way). abc-claim matches the correction; the series does not. Needs an operator ruling before more parts are built; ratchet against tools_v2 either way.
3. Part 3, scene "Normally rad is far bigger than c": the "130" bar label collides with "rad = 2·5·13 = 130" text.
4. Part 0, "A piece missing for most of a century": clipped "bo" fragments at both edges (enter animation).
5. Many mid-scene frames are caption-only (first 0.5 to 1 s of draw-on) in every part; nothing holds still >2.5 s except end cards. Caption sizes read at 390 (≥5% width, 2 lines).
6. End cards present and standard; Part 0 credits "Scenes and sound: Claude Sonnet 5.5, made in code" (correct, hand-coded).
7. Payoff: abc-claim ends "Not public. Not checked yet." and Part 0 "Claimed, promised. Not yet checked." both pay off the opening claim. Not yet done: Cold-Viewer check, Sound-On pass, muted-play pass.

## 4. Proposals (3 spines + openings each)
Look for all: tools_v2 steel family (flat saturated die-cut cards, heavy type) unless the operator confirms paper. Draft: code, 480p, $0.

**A. "Why 0.999… = 1" (30 s, 4:5).** Gap: nothing evergreen; high share rate.
1. Race: a runner stops 0.1, 0.01, … short; the gap card shrinks to nothing. Open: "0.999… ≠ 1?" a vote bar splits.
2. 1/3 + 1/3 + 1/3: ten-thirds-dots fill the card, "1/3 = 0.333…" three times, third time the sum snaps to 1. Open: the three cards already adding.
3. Ruler: zoom in; no number fits between them. Open: two dots overlapping, the label "different?"
Pick 2 (threes, running score).

**B. "Count the primes" / a prime grid reveal (35 s).** Ties to abc audience.
1. Sieve race: striking multiples, primes pop with a boom each; counter. Open: all numbers 2–100 on screen, 2 starts striking.
2. "Every number is made of these": 60 shatters into 2·2·3·5 cards; then the abc rad idea in one beat (rad(60)=30). Open: 60 splits at frame 0.
3. Prime spiral (Ulam): ordered mess turns into diagonals. Open: dots in a spiral, lines appear.
Pick 2 (feeds the abc series as an on-ramp).

**C. "The 1+4374=4375 triple" (40 s), a data film from Part 3.**
1. Hunt: 136 million sums scroll past, 234 light up, the best card (4375, rad 210) drops last. Open: counter at 136,785,886 spinning.
2. Duel: two cards "c" vs "rad", c wins by 21×; shows the claimed bound is tight for small ranges. Open: the two bars already apart.
3. Leaderboard of top 5 triples (verified by `triples.py`). Open: the winner card.
Pick 1 (real numbers, reproducible, no new claim).

Budget: none needed for drafts (code only). Ask before any paid media.

## 5. Next steps / asks
1. Operator: confirm style (steel vs paper) for abc Parts 1 to 6.
2. Fix frame 0 on Parts 0, 3 to 6; fix items 3 and 4; verify the RH wording.
3. Run Sound-On and Cold-Viewer on Part 0, then ratchet vs tools_v2 sheet.
4. Build proposal A or C as a 480p draft with the 6-step "How we made it".

## Outcome, 12-08 (Proposal C built, steel series re-skinned)
- **Film:** "The 1+4374=4375 triple", 40 s, 4:5. Files: `examples/abc_series/out/p8_draft_480.mp4`, `p8_720.mp4`, `p8_1080.mp4` (1080x1350, 30 fps, -16 LUFS). Cost $0, no paid calls.
- **Steel series:** Parts 0-6 re-skinned with `lib/kit.js` (old look kept as `lib/kit_paper.js`). Part 3 "130" label fixed (`f02.js`); Part 0 clipped pieces fixed (`z09.js`); Part 3 formula text on yellow fixed (`f07.js`). `shots/film.js` now holds frame 0 on a finished frame for every Part.
- **Polish:** hook frame is the full "1 + 4374 = 4375" card with a slow push; booms on the hook, "234" pop and winner landing measure +10.5 and +9.6 dB over the bed (cut hits +5 to +6 dB).
- **Checks:** cold viewer (Haiku, sheets only): hook 7, clarity 5, polish 6, fixed after: "Only 234 have c bigger than rad", search domain "coprime, c up to 30,000" on screen, k04 heading overlap, "no outside check". Ratchet vs tools_v2: same steel family. Codex gpt-6.1-sol: FAIL with 4 items, 3 fixed (domain, k04 heading, f07 text); the 4th (SURF ignores canvas transforms) hits `z08.js`, which no Part uses. Sonnet 5.5 review: PASS; math re-derived (136,785,886 sums; 234 with c>rad; top five; 4375/210=20.8).
- **Not done:** Parts 1-6 at 720p/1080p, Part 7 draft, a listening pass (levels measured only).
