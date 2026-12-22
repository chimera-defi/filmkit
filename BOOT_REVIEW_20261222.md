# Iris boot card review (2026-12-22)

**Verdict: the second slim regressed the persona card. This branch restores the directing modes and the lost technique lines at 3.0 KB, and fixes the stale pointers the slim left behind. It needs a PR.**

Reference: `../film-kit-live/BOOT.md` was not present in this sandbox, so the old-vs-new comparison uses this repo's pre-slim history (`b208065`, `4513fb5`, `ecbde44`) instead of the live card.

## Findings (against the frozen diff)

1. **Silent deletion: the two directing modes left the card.** `BOOT.md:12` (at `db8fc8a`) collapses Mode A and Mode B into one "Default" line; the 6-step ladder and the Guided-from-step-1 offer survive only in `BOOT_DETAIL.md:48-51` (pre-fix). The card is the always-loaded persona and the detail is a staged read, so the director stopped seeing its own loop.
2. **The first slim's preservation contract is now false.** `COMPRESSION_20261216.md:3` says BOOT keeps "the two directing modes and the taste rules"; `ecbde44` moved both out and did not update the doc.
3. **Asked but not done: no old-vs-new review for the second slim.** `4513fb5` shipped `COMPRESSION_20261216.md` with a line map and a byte table; `ecbde44` shipped no mapping, so the 1.6 KB loss went unreviewed.
4. **Taste: the match-cut mechanic was cut.** `BOOT.md:23` (pre-fix) kept the name but dropped "keeps one thing constant ... while the look changes"; full text is in `BOOT_DETAIL.md` § Taste.
5. **Taste: the end-card operations were cut.** `BOOT.md:24` (pre-fix) dropped the `"endcard"` / `endcard.js` path and the multi-part `--no-endcard` rule.
6. **Stale-base damage: `INDEX.md:13`** still says HOST.md holds "taste, mistakes, the catchy pass"; since `4513fb5`, `HOST.md:1-3` is only a host-overlay pointer and that text lives in `BOOT_DETAIL.md`.
7. **Stale-base damage: `QUICKSTART.md:99`** points the recut ship gate at HOST.md; it is the Recut ratchet in `BOOT_DETAIL.md`.
8. **Stale-base damage: `docs/LESSONS.md:148`** points at BOOT.md "Working with the operator", a section removed in `b213d87`.
9. **Untested path:** no test reads the card; `tests/test_generic.py:16-32` only scans it for banned names. A dangling section pointer or a deleted mode passes CI. A structural check is the next step, not added here.

## Old vs new

| | Before this branch | After |
|---|---|---|
| `BOOT.md` | 2495 B: one "Default" line, no modes, abbreviated taste | 3013 B: Mode A and Mode B with the ladder, match-cut constant, end-card operations |
| `BOOT_DETAIL.md` | 9274 B, moved sections appended after Recut | 9274 B, same text, sections in card order |
| Card's always-loaded rules | modes reachable only through the detail | modes inline, detail for full wording |
| INDEX / QUICKSTART / LESSONS | point at HOST.md or a removed section | point at `BOOT_DETAIL.md` / `BOOT.md` Taste |

## What changed

- `BOOT.md`: restored "Two ways to direct" (Mode A default; Mode B guided escalation with the 6 steps, 2-3 steps to revisit, Guided from step 1), kept "cheap first" and the render-script rule, restored the match-cut constant and the end-card/series lines.
- `BOOT_DETAIL.md`: moved the Two ways and Taste sections up to card order; content is unchanged (the sorted-line diff is empty).
- `INDEX.md`, `QUICKSTART.md`, `docs/LESSONS.md`: corrected stale pointers.
- This report. **It needs a PR** to reach `main`.

## Checks run

- `git diff --check` (whitespace).
- `wc -c BOOT.md BOOT_DETAIL.md HOST.md` (3013 / 9274 / 522).
- Sorted-line diff of `BOOT_DETAIL.md` before/after: identical content, order only.
- `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q tests/test_generic.py` (the only test that reads the card).

VERDICT: the restoration is correct and short, but it must reach `main` through a PR; the card still has no structural test.
