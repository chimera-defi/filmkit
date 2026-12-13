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

### SCENE 6 (35–42 s) — 0x01 → 0x02: compounding AND PQ prerequisite
**Visual:** Flow diagram: 0x01 → Consolidation Request (brief reward pause) → 0x02. PQ prerequisite call-out box.
**Caption:** "0x01 → 0x02: compounding rewards | AND prerequisite for PQ keys (EIP-8483)"
**Key facts:**
- No exit required
- Brief reward pause during consolidation (not a loss, rewards resume)
- Max effective balance rises from 32 ETH to 2048 ETH
- **EIP-8483 (draft, created 2026-11-02):** Only 0x02 validators can register post-quantum key material before the migration fork. 0x00 must do BLSToExecutionChange first; 0x01 must consolidate to 0x02.
- 0x02 is NOT itself quantum-safe — it is the PREREQUISITE for PQ registration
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
**Caption:** "ETH post-quantum plan: | leanXMSS + EIP-8530 (drafts, ~2029)"
**Key facts:**
- EF Post-Quantum team formed January 2026 (pq.ethereum.org)
- Plan: replace BLS with leanXMSS (hash-based signatures) for consensus
- EIP-8530 (draft, created 2026-12-03): BLS replaced by XMSS + STARKs; needs hard fork
- Validators still on 0x00 at the PQ fork: "no withdrawal address" → funds may be locked
- Unregistered validators exit at fork and face a long withdrawal queue
- Target ~2029 (planning target, may shift)
- Hash-based signatures: quantum safe because hash functions are weakened, not broken, by quantum computers
**Source:** pq.ethereum.org; EIP-8530 (draft); The Quantum Insider, 2026-11-27

---

### SCENE 9 (56–63 s) — 0x02 is the prerequisite, not the fix
**Visual:** Four-step ladder: 0x01 → 0x02 → Register PQ key (EIP-8483) → PQ fork (EIP-8530). Key fact box: 0x00 at the PQ fork = withdrawal address not set, funds may be locked.
**Caption:** "0x02 = prerequisite for PQ registration, | not a fix by itself"
**Key facts:**
- 0x02 uses the SAME BLS12-381 signing key as 0x01 and 0x00
- Switching to 0x02 does not make you quantum-safe today
- But EIP-8483 requires 0x02 to register PQ key material before the migration fork
- 0x00 validators at the PQ fork: withdrawal address not set → funds may be locked
- **No fork date yet.** No emergency in days. These are drafts.
**Source:** EIP-8483; EIP-8530 (both drafts, eips.ethereum.org)

---

### SCENE 10 (63–70 s) — What to do (read-only first)
**Visual:** Three-step action list with number badges.
**Caption:** "No emergency. No fork date. | Check, migrate, done."

**Step 1 — Check your prefix (read-only)**
- beaconcha.in → validator index → Deposits tab → see "withdrawal_credentials"
- Or: beacon API `GET /eth/v1/beacon/states/head/validators/{index}`
- 0x00 prefix = starts with `0x0000...`; 0x01 = `0x0100...`; 0x02 = `0x0200...`

**Step 2 — If 0x00: sign BLSToExecutionChange**
- No exit. Use the Ethereum Staking Launchpad (launchpad.ethereum.org)
- Signed by the BLS withdrawal key
- Do NOT sign anything until you have verified the message on-screen matches your validator

**Step 3 — If 0x01: consolidate to 0x02 (optional but recommended)**
- Brief reward pause; no exit; no loss of stake
- Use launchpad.ethereum.org or staking tool for your client
- Needed as prerequisite for PQ key registration when EIP-8483 activates
- Preston Van Loon (Prysm, 2026-12-12): "now the incentive is PQ threat"

**What NOT to do:**
- Do NOT exit validators to migrate — no exit is needed
- Do NOT confuse withdrawal credentials with signing keys
- Do NOT treat 0x02 as a quantum fix — it isn't

**No keys deprecated today. No fork date. No emergency in days.**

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
| 0x01→0x02 via consolidation request, no exit, brief reward pause | ✅ | EIP-7251, beaconcha.in docs | — |
| BLS12-381 (validators), secp256k1 (wallets) | ✅ | consensus-specs, yellow paper | — |
| Shor's algorithm breaks both curves | ✅ | ethereum.org/quantum-resistance | — |
| Classical AI does not threaten either curve | ✅ | ethereum.org/quantum-resistance | — |
| No CRQC exists today | ✅ | ethereum.org, arxiv 2606.14484 | 2026 |
| EF PQ team formed Jan 2026, pq.ethereum.org | ✅ | pq.ethereum.org | 2026 |
| leanXMSS / hash-based sigs target ~2029 | ✅ | pq.ethereum.org, Quantum Insider | 2026-11-27 |
| EIP-8483: 0x02 required for PQ key registration | ✅ | EIP-8483 (DRAFT) | 2026-11-02 |
| EIP-8530: BLS → XMSS + STARKs, 0x00 funds locked at fork | ✅ | EIP-8530 (DRAFT) | 2026-12-03 |
| EIP-8365: new 0x00 deposits blocked | ✅ | EIP-8365 (DRAFT) | 2026-07-18 |
| ~9,200 mainnet 0x00 validators (Aug 2026 snapshot) | ✅ | EIP-8365 reference | Aug 2026 |
| No deprecation date for BLS12-381 or secp256k1 | ✅ | No EIP sets one | — |
| No PQ migration fork date | ✅ | EIP-8530 says "hard fork, no date" | — |

**All three EIPs (8365, 8483, 8530) are DRAFTS. None names a fork or activation date.**

---

## Film output
- File: `examples/val-eth-explainer/out/val-eth-explainer-480p.mp4`
- Worktree: `/home/agents/.claude/worktrees/val-iris-1213`
- Format: H.264, 854×480, 30 fps, 75 s, no audio
- Check: duration ✅, video ✅, frame0 ✅ (mean=34.5), no flash ✅, no stills ✅
