# Script V2: "Your Validator Keys"
## Updated with BN254 / AI-threat clarification + network-health angle
**Iris/FilmKit · 2026-12-13**

---

### What changed from V1

1. **BN254 / "AI and encryption" angle**: The operator's "AI and encryption standards" concern was likely about the EF's Dec 6 BN254 classical-attack warning (Justin Drake @drakefjustin + Antonio Sanso). BN254 is used for ZK proofs — NOT for validator signing (BLS12-381) or wallets (secp256k1). Film must clarify: different curves, different jobs, different risk levels.

2. **Signature volume = network health angle**: with PQ, BLS aggregation is lost; if all ~715k validators voted, each slot carries ~22k signatures of ~2.2 KB ≈ 49 MB. Merging is not required, but merging 64 leaves ~2.8× fewer signature bytes.

3. **PQ-Orbit proposal (EIP-8558)**: caps voters at 6,144 core seats plus 2,048 drawn at random, raises the proposed maximum to 8,192 ETH, and drops EIP-8530's attestation STARK proofs. Blocks carry signatures directly.

4. **Credits**: All named contributors credited with handles.

---

### Shot list V2 — 11 shots × 7s = 77s content + 5s endcard = 82s total

| Shot | Duration | Caption | Key point |
|---|---|---|---|
| s01 | 7s | "Your Validator Keys \| 0x00 · 0x01 · 0x02" | Title — full at frame 0 |
| s02 | 7s | "An elliptic curve: easy forward, \| impossible to reverse" | Discrete log |
| s03 | 7s | "Three curves. Three jobs. \| BN254 ≠ BLS12-381 ≠ secp256k1" | DIFFERENT CURVES for different things |
| s04 | 7s | "0x00 / 0x01 / 0x02 are \| WITHDRAWAL PREFIXES — not keys, not curves" | What they really are |
| s05 | 7s | "0x00 → 0x01: one message, \| no exit required" | BLSToExecutionChange |
| s06 | 7s | "0x01 can register a PQ key too. \| Switching one validator does not pause rewards." | Migration + PQ registration |
| s07 | 7s | "Drake Dec 3: AI-found classical attack. \| BN254 worst. BLS12-381 exposed. No CRQC yet." | The critical distinction |
| s08 | 7s | "~22k attestations × ~2.2 KB ≈ 49 MB per slot." | Signature volume |
| s09 | 7s | "ETH PQ plan: leanXMSS + EIP-8530. \| PQ Orbit caps voters, drops STARK proofs." | PQ roadmap |
| s10 | 7s | "EIP-8483 takes 0x01 and 0x02; 0x01 carry-over is open. \| EF target Hegotá Q1 2027; Izar has no set date." | PQ registration and dates |
| s11 | 7s | "Check, migrate, done. \| EF targets Q1 2027 for Hegotá; Izar has no set date." | CTA |

---

## Scene-by-scene narration (V2)

### SCENE 1 (0–7s) — Title
**Visual:** Dark steel. Full title "YOUR VALIDATOR KEYS" at frame 0. Three tags: 0x00 · 0x01 · 0x02. Tagline: "What they are. What to do."
**Caption:** "Your Validator Keys | 0x00 · 0x01 · 0x02"

---

### SCENE 2 (7–14s) — What is an elliptic curve?
**Visual:** Curve y²=x³−3x+3 drawn live. G → k·G arrows. "easy to do, impossible to undo."
**Caption:** "An elliptic curve: easy forward, | impossible to reverse"
**Narration hook:** "An elliptic curve is a math puzzle. Add a point to itself k times, get your public key. Easy to compute. Impossible to reverse on a classical computer."

---

### SCENE 3 (14–21s) — Three curves, three jobs (NEW SCENE)
**Visual:** Three cards side by side.
- BN254: "ZK proofs · Tornado Cash · alt_bn128" — RED border. "EF advisory Dec 6: classical concern."
- BLS12-381: "Validator signing keys" — GREEN border. "~123 bits classical. Shor's only."
- secp256k1: "Wallet/EOA signatures" — BLUE border. "~128 bits classical. Shor's only."
**Caption:** "Three curves. Three jobs. | BN254 ≠ BLS12-381 ≠ secp256k1"
**Key fact:** The EF's Dec 6 BN254 warning does NOT apply to your validator key (BLS12-381) or wallet (secp256k1). Different curves.
**Sources:** EF blog Dec 6 2026 (@drakefjustin, Antonio Sanso); @VitalikButerin Dec 6; @P3b7_ (Charles Guillemet) Dec 6; chainscorelabs.com

---

### SCENE 4 (21–28s) — What 0x00 / 0x01 / 0x02 actually are
**Visual:** Three cards. "WITHDRAWAL CREDENTIAL PREFIXES" label prominent.
- 0x00: BLS key hash. Legacy. ~9,290 validators remaining (Aug 2026). EIP-8365 blocked new deposits.
- 0x01: ETH address. Auto-sweep. ~687k validators.
- 0x02: Compounding. Max 2048 ETH. ~28k validators but more active stake than 0x01 (donnoh_eth, Dec 12).
**Caption:** "0x00 / 0x01 / 0x02 are | WITHDRAWAL PREFIXES — not keys, not curves"

---

### SCENE 5 (28–35s) — 0x00 → 0x01: no exit
**Visual:** Animated flow. 0x00 → BLSToExecutionChange → 0x01. "NO EXIT" badge.
**Caption:** "0x00 → 0x01: one message, | no exit required"
**Key facts:** One signed BLSToExecutionChange. Signed by BLS withdrawal key. Validator stays active. One-way.

---

### SCENE 6 (35–42s) — 0x01 → 0x02: compounding and PQ registration
**Visual:** Flow: 0x01 → Consolidation → 0x02. PQ call-out: "Draft EIP-8483 accepts 0x01 and 0x02."
**Caption:** "0x01 can register a PQ key too. | Switching one validator does not pause rewards."
**Key fact:** Self-consolidation (switch to compounding, source == target): **NO EXIT. NO REWARD PAUSE.** A merge (source ≠ target) exits the source and pauses that source's rewards for ~256 epochs — that's what Preston means by "paused briefly."
**Quote (primary — full text read Dec 13):** "I think the incentives weren't there... It costs time and there was a short outage where the ETH was not earning rewards during the consolidation. Now the incentive is PQ threat." — Preston Van Loon @preston_vanloon, Dec 12 2026
**#5975 note:** 0x01 was added on Dec 8 via specs PR #5975; EIP-8483 followed on Dec 14. It accepts 0x01 and 0x02; 0x00 cannot register. Whether 0x01 registrants carry over at the fork is open.

---

### SCENE 7 (42–49s) — Curve risk table (THE CRITICAL SCENE — addresses operator's premise)
**Visual:** Three-row table. Animated rows appearing.
| Curve | Use | Classical threat | Quantum threat |
|---|---|---|---|
| BN254 | ZK proofs | ⚠ EF Dec 6: insecure | Yes (Shor's) |
| BLS12-381 | Validator keys | ⚠ Drake: "even more exposed" | Yes (Shor's, no CRQC) |
| secp256k1 | Wallets | ⚠ Drake: "significant hit" | Yes (Shor's, no CRQC) |
**Caption:** "Drake Dec 3: AI-found classical attack. | BN254 worst. BLS12-381 exposed. No CRQC yet."
**Key fact (UPDATE 6):** Drake's Dec 3 claim IS about an AI-found improved classical attack on EC discrete log — the operator's "AI" framing was correct. His caveats: "speculative best guesses," "do not panic, do not rush," under $10M no action needed. No published paper has confirmed a break. The EF Dec 6 blog formally warned only on BN254. BLS12-381 and secp256k1: Drake says "even more exposed" and "no longer unconditionally safe" — but no attack code is public.
**Sources:** Drake Dec 3 post (primary, operator's Chrome Dec 13); EF blog Dec 6 (BN254); Vitalik Dec 6 via press (BLS12-381 safety margin)

---

### SCENE 8 (49–56s) — Signature volume = network health (NEW ANGLE)
**Visual:** Two columns: BLS (~715k validators → 96 bytes per committee) vs PQ/XMSS (~22k attestations × ~2.2 KB ≈ 49 MB per slot, no aggregation).
**Caption:** "~22k attestations × ~2.2 KB ≈ 49 MB per slot."
**Key facts:**
- BLS aggregation: N validators → 96 bytes. The magic that makes beacon blocks small.
- leanXMSS has NO native aggregation. About 22k attest per slot at ~2.2 KB each = roughly 49 MB per slot (2.2 KB is 23 × 96 bytes; EIP-8558 gives 1,894 bytes, about 20×).
- PQ Orbit (EIP-8558) drops the STARK proofs and caps voters; leanVM proofs under EIP-8530 are not ready.
- **Merging is not required.** Merging 23 breaks even; merging 64 leaves ~2.8× fewer signature bytes.
- @jchaskin22 (Ethereum researcher), Dec 12: "large stakers should accelerate consolidations ... hundreds of thousands of redundant validator signatures become a real problem for people running a node at home."
- @donnoh_eth Dec 12: "0x02 stake just passed 0x01 in active stake with only 28k validators vs 687k"
**Sources:** pq.ethereum.org; EIP-8530, EIP-8558 (drafts); @jchaskin22 X Dec 12; @donnoh_eth X Dec 12

---

### SCENE 9 (56–63s) — ETH PQ roadmap
**Visual:** Three cards: leanXMSS, EIP-8530 (Izar fork, no set date), PQ-Orbit (EIP-8558, caps voters, drops STARK proofs).
**Caption:** "ETH PQ plan: leanXMSS + EIP-8530. | PQ Orbit caps voters, drops STARK proofs."
**Key facts:**
- EF PQ team: Jan 2026, led by Thomas Coratger
- Hegotá: EF target Q1 2027; EIP-8365 and EIP-8483 scheduled. Izar has no set date.
- Izar fork: EIP-8530 (BLS → leanXMSS; leanVM proofs not ready), no set date
- PQ-Orbit (EIP-8558): caps voters at 6,144 core seats plus 2,048 drawn at random; drops the STARK proofs; proposes an 8,192 ETH maximum; chosen as Izar headliner on Dec 22
- Validators on 0x00 at the PQ fork: no withdrawal address set → funds may be locked (EIP-8530)

---

### SCENE 10 (63–70s) — Who can register a PQ key (in flux)
**Visual:** Two panels: 0x00 cannot register; 0x01 and 0x02 can register under draft EIP-8483. Key fact box: "0x00 at the PQ fork = exited + funds LOCKED. 0x01/0x02 unregistered = exited but withdrawable."
**Caption:** "EIP-8483 takes 0x01 and 0x02; 0x01 carry-over is open. | EF target Hegotá Q1 2027; Izar has no set date."
**Key facts:**
- 0x00 cannot register PQ keys; at PQ fork = exited + LOCKED
- Draft EIP-8483 accepts 0x01 and 0x02 (0x01 added Dec 8 via specs PR #5975; EIP-8483 followed Dec 14)
- Whether 0x01 registrants carry over at the fork is open
- 0x01/0x02 unregistered at PQ fork: exited but WITHDRAWABLE (not locked)
- Registered validators: continue with their PQ key, no exit
- EF target for Hegotá: Q1 2027; Izar has no set date; no emergency in days
- consensus-specs #5987 (open, Dec 11): combined registration + consolidation in one request

---

### SCENE 11 (70–77s) — What to do
**Visual:** Three-step list.
1. Check prefix (beaconcha.in, read-only)
2. If 0x00: BLSToExecutionChange (no exit, use launchpad)
3. If 0x01: consolidate to 0x02 (recommended before PQ fork, whenever it comes)
**Footer:** "EF targets Q1 2027 for Hegotá; Izar has no set date. No keys deprecated today."
**Caption:** "Check, migrate, done. | EF targets Q1 2027 for Hegotá; Izar has no set date."

---

## End card (77–82s)
"Ethereum Validator Keys — Iris/FilmKit"
"Facts: ethereum.org, EIP-7251, EIP-8483, EIP-8530, pq.ethereum.org"
"Credits: Justin Drake @drakefjustin (Dec 3 post x.com/drakefjustin/status/2128545577956782355) · Preston Van Loon @preston_vanloon · @jchaskin22 · @donnoh_eth · @P3b7_ · @VitalikButerin · jtraglia (specs #5975) · potuz (specs #5987)"

---

## Fact verification table (V2)

| Claim | Verified | Source | Date |
|---|---|---|---|
| BN254 "should be treated as insecure, classical + quantum" | ✅ web-corroborated | EF blog; forklog, techtimes, etc. | 2026-12-06 |
| Justin Drake handle @drakefjustin | ✅ primary | Operator's Chrome Dec 13; CoinDesk Jan 2026 | 2026-01, 2026-12-13 |
| Drake Dec 3: "Do not panic. Do not rush." Under $10M no action needed | ✅ primary | Operator's Chrome Dec 13 | 2026-12-13 |
| Drake Dec 3: AI-found improved classical attack on EC DL, speculative figures | ✅ primary | Operator's Chrome Dec 13 | 2026-12-13 |
| "8–12 weeks" = Drake's personal advocacy, not EF policy | ✅ primary | Operator's Chrome Dec 13 | 2026-12-13 |
| Drake + Antonio Sanso co-authored BN254 advisory | ✅ web-corroborated | Multiple news sources | 2026-12-06 |
| Vitalik: BN254 ~78 bits, security could fall to ~60 bits | ✅ corroborated | tokenpost.com | 2026-12-06 |
| BLS12-381: ~123 bits classical security | ✅ | chainscorelabs.com; arxiv 2509.10051 | — |
| secp256k1: ~128 bits classical security | ✅ | Anza cryptography tracker | — |
| BN254 used for ZK proofs / NOT for validator or wallet signing | ✅ | ethereum.org; @P3b7_ noted this explicitly | — |
| leanXMSS signature: ~2.2 KB per attestation (23 × 96 bytes); ~22k attestations per slot ≈ 49 MB | ✅ | pq.ethereum.org; jchaskin22 Dec 12 | — |
| PQ Orbit (EIP-8558) drops STARK proofs and caps voters at 6,144 core + 2,048 random | ✅ | pq.ethereum.org; EIP-8558 (DRAFT) | 2026-12-22 |
| jchaskin22: "23×" signature explosion claim | ✅ opener read | primary Dec 13 (opener); Ethlabs/pq-orbit paper; ~32× from leanXMSS paper at different parameters | 2026-12-12 |
| donnoh_eth: 0x02 (28k validators) passed 0x01 (687k) in active stake | ✅ primary | primary Dec 13 | 2026-12-12 |
| Preston Van Loon: "Now the incentive is PQ threat" (full text) | ✅ primary | primary Dec 13 | 2026-12-12 |
| PQ-Orbit (EIP-8558): caps voters at 6,144 core + 2,048 random, proposes 8,192 ETH max, drops STARK proofs | ✅ | pq.ethereum.org; EIP-8558 (DRAFT) | 2026-12-22 |
| EIP-8483: 0x01 or 0x02 can register PQ keys; 0x00 cannot; 0x01 carry-over at fork is open | ✅ | EIP-8483 (DRAFT); consensus-specs #5975; pq.ethereum.org | 2026-12-14 |
| EIP-8530: BLS → leanXMSS; leanVM proofs not ready; 0x00 funds locked at fork | ✅ | EIP-8530 (DRAFT); pq.ethereum.org | 2026-12-03 |
| EIP-8365: new 0x00 deposits blocked; ~9,200 validators remain | ✅ | EIP-8365 (DRAFT) | 2026-07-18 |
| No CRQC exists today | ✅ | ethereum.org/quantum-resistance | — |
| EF target for Hegotá Q1 2027; Izar has no set date | ✅ | pq.ethereum.org plan; EIP-8081 | — |

**Verified (primary source, operator's Chrome Dec 13):**
- @drakefjustin Dec 3 post: "Do not panic. Do not rush." AI-found improved classical attack on EC DL. Under $10M: no action needed. 8–12 weeks = Drake's personal advocacy. Speculative figures.

**Posts read at primary source (Dec 13 2026):**
- @drakefjustin Dec 3 (full) ✅
- @preston_vanloon Dec 12 (full) ✅
- @donnoh_eth Dec 12 ✅
- @jchaskin22 Dec 12 (opener) ✅ — thread tail not read
- @VitalikButerin Dec 6 (opener: "No one with direct knowledge is yet willing to come out and say useful things directly") ✅ — thread tail not read
- @P3b7_ Dec 6 (opener: "BN254 isn't the curve that secures Bitcoin or Ethereum accounts"; "a practical attack with limited resources in the short term looks very unlikely") ✅
- EF BN254 Dec 6 (opener) ✅
- @Lighter_xyz Dec 11 migration: not read

---

## Deliverables

- **Explainer HTML**: `examples/val-eth-explainer/explainer.html` — ADHD-style page, all sections, credits block, BN254 clarification, PQ-Orbit, sources
- **Film V1 (already rendered)**: `examples/val-eth-explainer/out/val-eth-explainer-480p.mp4` — 75s, 10 scenes, checks pass
- **This script V2**: `examples/val-eth-explainer/SCRIPT-V2.md` — 11-scene updated shot list; re-render needed to incorporate BN254 scene and signature explosion scene
