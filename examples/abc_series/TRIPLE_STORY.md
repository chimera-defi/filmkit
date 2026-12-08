# The 1+4374=4375 triple (Part 8, 40 s, 4:5, steel, 480p v1)

Request: "Build Proposal C ('The 1+4374=4375 triple', 40 s), 480p draft first, zero paid spend." Our own count (`triples.py 30000`), the claim labelled claimed.

## 3 spines and openings
1. **The hunt (chosen).** 136,785,886 sums scroll; 234 light up; the winner drops last. Open: the finished counter over streaming dots, frame 0.
2. Duel: two cards, c vs rad, c is 20.8 times rad. Open: the two bars already apart.
3. Leaderboard of the top 5 triples. Open: the winner card.

## Beats
k01 counter hero / k02 "rad wins" rows, one exception (1+8=9) / k03 234 and 1 in 585,000 / k04 top five (q 1.568 to 1.338) / k05 winner: 4374=2·3^7, 4375=5^4·7, rad 210, 4375/210=20.8 / k06 4375 ≈ 210^1.57 / k07 OURS vs CLAIMED, "not yet checked".

## Facts (re-derived by `python3 triples.py 30000`)
136,785,886 sums; 234 with c>rad(abc); 1+4374=4375 rad 210 q 1.5679; 1+2400=2401 q 1.4557; 3+125=128 q 1.4266; 625+2048=2673 q 1.3607; 289+6272=6561 q 1.3376; 136,785,886/234 = 584,555.

## How we made it + steps to revisit
1. Spine and openings: 3 spines above, "the hunt" chosen. Revisit if you want a duel or leaderboard feel.
2. Look and palette: tools_v2 steel family via `lib/kit.js` (shared with Parts 0-6), $0.
3. Keyframes: busiest frame (k01 hero) first, then 6 scenes (Codex terra low wrote them, checked by sheet). **Revisit:** k01 frame 0 and k05 (the payoff) are the highest-leverage.
4. Animatic / 480p: `PART=8 ... SCALE=0.4444 bash build.sh` (about 10 s render). Draft is the 480p MP4.
5. Beat sync and sound: code sound at 96 bpm, a hit on every cut (+7.5 dB over the bed, loudness -15.9 LUFS, peak -3 dBFS). **Revisit:** raise cut hits to about +10 dB and add a boom on the "234" pop and the winner drop.
6. High-res render: not run. Locked scenes render with `PART=8 bash build.sh` (1080x1350), no paid media involved.
Highest-leverage steps to revisit: **3 (k01 hero and k05 payoff), 5 (hit weight)**, then 6 only after those lock.
