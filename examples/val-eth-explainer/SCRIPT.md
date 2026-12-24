# Script: "Your Validator Keys"
## Ethereum validator keys explainer — 75 s, 854×480, 10 scenes + 5 s end card
**Iris/FilmKit · 2026-12-13 · val-iris-1213**

---

### What the operator believed (and what is actually true)

> "All validators must be exited and rotated from 0x00 to 0x02 because of new issues with AI and encryption standards."

**No exit is needed.** No keys are deprecated today. AI is not the threat. Here is what is actually true, with sources.

---

## Scene-by-scene script

### SCENE 1 (0–7 s) — Title
**Visual:** Dark steel background. Full title "YOUR VALIDATOR KEYS" at frame 0 (no blank opening). Three colour-coded tags: 0x00 · 0x01 · 0x02. Tagline below.
**Caption:** "Your Validator Keys | 0x00 · 0x01 · 0x02"

---

### SCENE 2 (7–14 s) — What is an elliptic curve?
**Visual:** An elliptic curve drawn live (y²=x³−3x+3). Points P, Q, R marked. Formula panel: k·G = Public Key (easy); k from Public Key = impossible.
**Caption:** "An elliptic curve: easy forward, | impossible to reverse"
**Narration hook:** "An elliptic curve is a math puzzle. Add two points on a curve, get a third. Easy to do millions of times. Impossible to undo."

---

### SCENE 3 (14–21 s) — Two curves, two jobs
**Visual:** Two side-by-side cards. Left: BLS12-381 → Validators (signing blocks, attestations). Right: secp256k1 → Wallets (ECDSA, transactions).
**Caption:** "Ethereum uses two curves | for two different jobs"
**Key fact:** Both rest on the discrete log problem. Both are threatened by quantum Shor's algorithm. Neither is threatened by classical AI.
**Source:** consensus-specs; Ethereum Yellow Paper

---

### SCENE 4 (21–28 s) — What 0x00 / 0x01 / 0x02 actually are
**Visual:** Three cards, clearly labelled WITHDRAWAL CREDENTIAL PREFIXES.
- **0x00** (red/coral): BLS key hash. Legacy. Created before Capella (Shapella, April 2023). Can't receive withdrawals until migrated.
- **0x01** (blue): ETH execution address. Rewards auto-swept >32 ETH. Standard since Shapella.
- **0x02** (green): Compounding (Pectra, EIP-7251). Rewards compound in-place. Max effective balance 2048 ETH.
**Caption:** "0x00 / 0x01 / 0x02 are | WITHDRAWAL PREFIXES"
**Key fact:** These are NOT signing keys and NOT curves.
**Source:** ethereum.org/withdrawal-credentials; EIP-7251

---

### SCENE 5 (28–35 s) — 0x00 → 0x01: no exit
**Visual:** Flow diagram with animation: 0x00 → BLSToExecutionChange → 0x01. "NO EXIT" badge.
**Caption:** "0x00 → 0x01: one message, | no exit required"
**Key facts:**
- One signed BLSToExecutionChange message on-chain
- Signed by the BLS withdrawal key
- Validator stays active throughout
- One-way, cannot be undone
- EIP-8365 (draft, 2026-07): blocks NEW 0x00 deposits on mainnet; ~9,200 validators still on 0x00 as of Aug 2026
**Source:** ethereum.org/withdrawals-faq; EIP-8365; beaconcha.in docs

---

### SCENE 6 (35–42 s) — 0x01 → 0x02: compounding and PQ registration
**Visual:** Flow diagram: 0x01 → Consolidation Request (no exit, no reward pause) → 0x02. PQ registration call-out box.
**Caption:** "0x01 can register a PQ key too. | Switching one validator does not pause rewards."
**Key facts:**
- No exit required; switching one validator has no reward pause
- A merge (source ≠ target) exits the source and pauses that source's rewards (~27 hours)
- Max effective balance rises from 32 ETH to 2048 ETH
- **EIP-8483 (draft):** Accepts 0x01 and 0x02 validators for PQ key registration; 0x00 cannot register. 0x01 was added via consensus-specs #5975 (Dec 8); EIP-8483 followed Dec 14. Whether 0x01 registrants carry over at the fork is open.
- 0x02 is NOT itself quantum-safe — the signing key stays BLS12-381 until Izar; 0x02 adds compounding, not a PQ prerequisite.
**Source:** EIP-7251; EIP-8483 (draft); Preston Van Loon, X, 2026-12-12

---

### SCENE 7 (42–49 s) — Quantum: Shor's algorithm, not AI
**Visual:** Stylised quantum processor (rings of qubits). Panel: Shor's Algorithm breaks BLS12-381 and secp256k1. Classical AI does not.
**Caption:** "Shor's algorithm breaks both curves. | Classical AI does not."
**Key facts:**
- A large quantum computer running Shor's algorithm would break the discrete log problem on both curves
- No CRQC (cryptographically relevant quantum computer) exists today
- Classical AI does not threaten either curve
- Google Quantum AI + EF researchers (March 2026): ~1,200 logical qubits estimated to break 256-bit EC
**Source:** ethereum.org/quantum-resistance; arxiv 2606.14484 (2026); NIST deprecation timeline

---

### SCENE 8 (49–56 s) — ETH post-quantum plan
**Visual:** Timeline: 2026 (EF PQ team formed) → 2027 (devnets) → 2028 (prototype) → 2029 (target: hash-based sigs).
**Caption:** "ETH post-quantum plan: | leanXMSS + EIP-8530 (drafts)"
**Key facts:**
- EF Post-Quantum team formed January 2026 (pq.ethereum.org)
- Plan: replace BLS with leanXMSS (hash-based signatures) for consensus
- EIP-8530 (draft, created 2026-12-03): BLS replaced by leanXMSS with leanVM proofs; needs hard fork
- Validators still on 0x00 at the PQ fork: "no withdrawal address" → funds may be locked
- Unregistered validators exit at fork and face a long withdrawal queue
- Target ~2029 (planning target, may shift)
- Hash-based signatures: quantum safe because hash functions are weakened, not broken, by quantum computers
**Source:** pq.ethereum.org; EIP-8530 (draft); The Quantum Insider, 2026-11-27

---

### SCENE 9 (56–63 s) — ETH's PQ plan and PQ Orbit
**Visual:** Three cards: leanXMSS, EIP-8530 (draft), PQ-Orbit (EIP-8558). PQ Orbit caps voters at 6,144 core plus 2,048 random and drops the STARK proofs.
**Caption:** "ETH PQ plan: leanXMSS + EIP-8530. | PQ Orbit caps voters, drops STARK proofs."
**Key facts:**
- 0x02 uses the SAME BLS12-381 signing key as 0x01 and 0x00
- Draft EIP-8483 accepts 0x01 and 0x02 for PQ registration; whether 0x01 registrants carry over at the fork is open
- 0x00 validators cannot register; at the PQ fork their funds lock
- PQ Orbit (EIP-8558) drops EIP-8530's attestation STARK proofs, caps voters at 6,144 core seats plus 2,048 drawn at random, and carries signatures directly in blocks
- **EF target for Hegotá: Q1 2027. Izar has no set date.** No emergency in days; these are drafts.
**Source:** EIP-8483; EIP-8530; EIP-8558 (drafts, eips.ethereum.org); pq.ethereum.org

---

### SCENE 10 (63–70 s) — What to do (read-only first)
**Visual:** Three-step action list with number badges.
**Caption:** "Check, migrate, done. | EF targets Q1 2027 for Hegotá; Izar has no set date."

**Step 1 — Check your prefix (read-only)**
- beaconcha.in → validator index → Deposits tab → see "withdrawal_credentials"
- Or: beacon API `GET /eth/v1/beacon/states/head/validators/{index}`
- 0x00 prefix = starts with `0x0000...`; 0x01 = `0x0100...`; 0x02 = `0x0200...`

**Step 2 — If 0x00: sign BLSToExecutionChange**
- No exit. Use the Ethereum Staking Launchpad (launchpad.ethereum.org)
- Signed by the BLS withdrawal key
- Do NOT sign anything until you have verified the message on-screen matches your validator

**Step 3 — If 0x01: consolidate to 0x02 (optional)**
- No exit, no reward pause; switching one validator keeps earning
- Use launchpad.ethereum.org or staking tool for your client
- 0x01 can also register a PQ key under draft EIP-8483; 0x02 adds compounding
- Preston Van Loon (Prysm, 2026-12-12): "now the incentive is PQ threat"

**What NOT to do:**
- Do NOT exit validators to migrate — no exit is needed
- Do NOT confuse withdrawal credentials with signing keys
- Do NOT treat 0x02 as a quantum fix — it isn't

**No keys deprecated today. EF target for Hegotá: Q1 2027; Izar has no set date. No emergency in days.**

---

## End card (70–75 s)
"Ethereum Validator Keys — Iris/FilmKit"
"Facts: ethereum.org, EIP-7251, EIP-8483, EIP-8530, pq.ethereum.org"

---

## Fact verification table

| Claim | Verified | Source | Date |
|---|---|---|---|
| 0x00/0x01/0x02 are withdrawal credential prefixes | ✅ | ethereum.org/withdrawal-credentials | — |
| 0x00 = BLS key hash, pre-Capella | ✅ | ethereum.org | — |
| 0x01 = ETH execution address, auto-sweep >32 ETH | ✅ | ethereum.org | — |
| 0x02 = compounding, max 2048 ETH (EIP-7251), Pectra | ✅ | ethereum.org, EIP-7251 | — |
| 0x00→0x01 via BLSToExecutionChange, no exit | ✅ | ethereum.org/withdrawals-faq | — |
| 0x01→0x02 via consolidation request, no exit, no reward pause for a switch (a merge pauses the source) | ✅ | EIP-7251, pq.ethereum.org | — |
| BLS12-381 (validators), secp256k1 (wallets) | ✅ | consensus-specs, yellow paper | — |
| Shor's algorithm breaks both curves | ✅ | ethereum.org/quantum-resistance | — |
| Classical AI does not threaten either curve | ✅ | ethereum.org/quantum-resistance | — |
| No CRQC exists today | ✅ | ethereum.org, arxiv 2606.14484 | 2026 |
| EF PQ team formed Jan 2026, pq.ethereum.org | ✅ | pq.ethereum.org | 2026 |
| leanXMSS / hash-based sigs target ~2029 | ✅ | pq.ethereum.org, Quantum Insider | 2026-11-27 |
| EIP-8483: accepts 0x01 and 0x02 for PQ key registration; 0x01 carry-over at fork open | ✅ | EIP-8483 (DRAFT); consensus-specs #5975; pq.ethereum.org | 2026-12-14 |
| EIP-8530: BLS → leanXMSS, 0x00 funds locked at fork; EIP-8558 PQ Orbit drops STARK proofs and caps voters | ✅ | EIP-8530, EIP-8558 (DRAFTS) | 2026-12-03 |
| EIP-8365: new 0x00 deposits blocked | ✅ | EIP-8365 (DRAFT) | 2026-07-18 |
| ~9,200 mainnet 0x00 validators (Aug 2026 snapshot) | ✅ | EIP-8365 reference | Aug 2026 |
| No deprecation date for BLS12-381 or secp256k1 | ✅ | No EIP sets one | — |
| EF target for Hegotá Q1 2027; Izar has no set date | ✅ | pq.ethereum.org plan; EIP-8081 | — |

**EIPs 8365, 8483, 8530 and 8558 are DRAFTS. The EF targets Hegotá for Q1 2027; Izar has no set date.**

---

## Film output
- File: `examples/val-eth-explainer/out/val-eth-explainer-480p.mp4`
- Worktree: `examples/val-eth-explainer`
- Format: H.264, 854×480, 30 fps, 75 s, no audio
- Check: duration ✅, video ✅, frame0 ✅ (mean=34.5), no flash ✅, no stills ✅
