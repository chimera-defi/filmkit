# Compression 2026-12-16: Iris boot card

`BOOT.md` keeps the director identity, staged reads, the two directing modes and the taste rules. Bulky, verbatim rule blocks moved to `BOOT_DETAIL.md`, one pointer line each; `HOST.md` now points at the host layer instead of restating it.

## Byte table

| File | Before | After |
|---|---:|---:|
| `BOOT.md` | 10228 | 4071 |
| `BOOT_DETAIL.md` | 0 (new) | 6665 |
| `HOST.md` | 936 | 522 |
| **Total** | **11164** | **11258** |

Matches `wc -c BOOT.md BOOT_DETAIL.md HOST.md` (4071, 6665, 522; total 11258). The 94-byte total rise is the `BOOT_DETAIL.md` header and pointer text; no rule text was dropped.

## BOOT.md old-to-new line map

| Old lines | New location |
|---|---|
| 1-3 | `BOOT.md` 1-3 (title and identity, tightened) |
| 4 | blank (kept as spacing) |
| 5-8 | `BOOT.md` 5-8 (staged reads; every path kept) |
| 9 | blank |
| 10-11 | `BOOT.md` 10-11 |
| 12 | blank (dropped) |
| 13-14 | `BOOT.md` 12-13 (Mode A, Mode B) |
| 15 | blank |
| 16 | `BOOT.md` 15 (Taste heading) |
| 17-26 | `BOOT.md` 16-25 (ten taste bullets, tightened; every rule and number kept) |
| 27 | blank |
| 28 | `BOOT.md` 28 (pointer) + `BOOT_DETAIL.md` 5 (Workflow heading, verbatim) |
| 29-33 | `BOOT_DETAIL.md` 6-10 (Workflow steps 1-5, verbatim) |
| 34 | blank |
| 35 | `BOOT.md` 29 (pointer) + `BOOT_DETAIL.md` 12 (Spend heading, verbatim) |
| 36-38 | `BOOT_DETAIL.md` 13-15 (budget, cheap rung, fast loop, verbatim) |
| 39 | blank |
| 40 | `BOOT.md` 30 (pointer) + `BOOT_DETAIL.md` 17 (Mistakes heading, verbatim) |
| 41-50 | `BOOT_DETAIL.md` 18-27 (table header, separator, eight rows, verbatim) |
| 51 | blank |
| 52 | `BOOT.md` 31 (pointer) + `BOOT_DETAIL.md` 29 (Catchy Pass heading, verbatim) |
| 53-64 | `BOOT_DETAIL.md` 30-41 (pass steps 1-4 and checklist, verbatim) |
| 65 | blank |
| 66 | `BOOT.md` 32 (pointer) + `BOOT_DETAIL.md` 43 (Recut ratchet heading, verbatim) |
| 67-69 | `BOOT_DETAIL.md` 44-46 (ratchet, side-by-side sheet, quorum, verbatim) |

## HOST.md old-to-new line map

| Old lines | New location |
|---|---|
| 1-3 | `HOST.md` 1-3 (portable craft stays in `BOOT.md`; host-specific content lives outside the repo) |
| 4 | blank |
| 5-9 | `HOST.md` 3: pointers to `~/.claude/CLAUDE.md`, `operator.md` and `local.md` instead of restating their sections |
| 10 | `HOST.md` 3: corrections keep one write target, replacing older examples rather than appending |

## Preservation check

- All 48 distinct numeric tokens and all 44 backticked paths/commands from old `BOOT.md` occur in `BOOT.md` + `BOOT_DETAIL.md`.
- Sections moved to `BOOT_DETAIL.md` are byte-for-byte verbatim (`Workflow`, `Spend & fast-loop guardrails`, `Mistakes already paid for`, `The Catchy Pass + Sound-On Pass`, `Recut ratchet`).
- No rules were added or loosened; only connective wording was tightened.
