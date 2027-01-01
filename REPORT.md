# Unmerged film-kit swarm branches (read-only accounting)

Base: origin/main at 9559beb (2026-12-23). Nothing was merged, deleted, dropped or pushed.

How each line was decided: `git cherry`, then for every file the branch adds, whether the added lines
already exist in main's current file, then `git log -S` on a distinctive line to name the main commit that
carries it. This repo lands work through rebuilt PRs (#103-#132), so "not an ancestor" is normal and a
branch is only LAND when the fixed code is genuinely absent from main.

```
lane/filmkit-frames-facts-1222-train | landed:7d40275
lane/fk-image-1222-train | landed:2a1a7c0
lane/fk-paper-theatre-1222-train | superseded-by:#118
lane/fk-port-1222-train | landed:2a6a552
lane/fk-port-rig-safeio-fix-1222-train | landed:0ca8b4f
lane/fk-safeio-1222-train | landed:fec6286
lane/hunt-film-kit-t1222c-train | landed:a2428b2
lane/iris-whale-ride-779-1222-train | landed:37ea4b9 (later ride PRs #121/#125/#131 evolved it)
lane/pass-review-film-kit-live-duet-swarm | landed:9bd45d0 (ref exists as lane/pass-review-film-kit-live-duet, no -swarm suffix)
lane/rb-film-kit-edge-film-kit-r3-cont-swarm | landed:5eb9eb6
lane/render-firefly-20261221-224649-train | void (examples/firefly REPORT.md, renders.log, checks.json only)
lane/rv-asks744-filmkit-boot-1222-swarm | landed:ecbde44 (review/BOOT_REVIEW docs are reports, not in main)
lane/rv-audit-film-kit-r2-cont-cont-swarm | landed:ac8efa7 (symlink-safe writes rebuilt; uv.lock commit is noise)
lane/rv-backlog-531-1220-swarm | void (equiv/ reports only; astra62 README/env.sh landed:f82bbe0)
lane/rv-baku-probe-film-kit-1217-swarm | void (probe/ output only)
lane/rv-baku-probe3-film-kit-1217-swarm | void (probe/ output + uv.lock only)
lane/rv-bugs-film-kit-swarm | landed:acc8201 (main's later hardening supersedes the rest)
lane/rv-edge-film-kit-r3-cont-swarm | landed:5eb9eb6
lane/rv-fk-paper-theatre-1222-retry-swarm | landed:e43a672 (then rebuilt in #118)
lane/rv-fk-paper-theatre-1222-rq1-swarm | superseded-by:#118
lane/rv-fk-port-rig-safeio-fix-1222-swarm | LAND: filmkit/canvas/fx.js - FK.blurred restores canvas state with try/finally (main leaks state if fn throws); filmkit/safeio.py - lock dir hardening (symlink/owner/mode, O_NOFOLLOW)
lane/rv-fk-rig-fx-1222-swarm | LAND: filmkit/rig/rig.js - cuts erase all earlier descendants, not only direct children (main still has q.of === i)
lane/rv-fk-safeio-1222-swarm | LAND: filmkit/safeio.py - lock dir opened without O_NOFOLLOW and unchecked for owner/mode; fix adds O_NOFOLLOW + uid/permission check and locks the umask read
lane/rv-gaps-film-kit-r2-cont-cont-cont-swarm | superseded-by:#126 (main's hardening is newer than the branch's manual temp-file code)
lane/rv-gaps-film-kit-r2-cont-cont-swarm | landed:4c1b283
lane/rv-gaps-film-kit-r2-cont-swarm | landed:4c1b283
lane/rv-gaps-film-kit-r2-swarm | landed:4c1b283
lane/rv-hunt-film-kit-r2-cont-cont-swarm | landed:f382416
lane/rv-hunt-film-kit-swarm | landed:f382416 (tip is only a merge of main; content landed earlier)
lane/rv-land-film-kit-1215-swarm | landed:581eb22
lane/rv-land-film-kit-1220-swarm | void (equivalence reports only; the one test line landed:0ac7204)
lane/rv-paper-theatre-land-1222-swarm | superseded-by:#118 (harness/baseline work not reused)
lane/rv-perf-film-kit-swarm | landed:c008e77
lane/rv-rbb-film-kit-1-32501-swarm | landed:8633e12
lane/rv-rbb-film-kit-2-32502-swarm | landed:7f32af0
lane/rv-render-firefly-20261221-224649-swarm | void (REVIEW.md + render output only)
lane/rv-sec-film-kit-r3-1221c-swarm | landed:a248057
lane/rv-sec-film-kit-t12170-swarm | landed:61cef82
lane/rv-sweep2-film-kit-1216-swarm | landed:6acd0fb
lane/rv-tests-film-kit-swarm | landed:e942a0a
lane/rv-whale-film-v3-rerender-swarm | void (RERENDER.md only)
lane/rv-whale-v4-blowhole-1215-swarm | landed:9c0eac8
lane/rv2-fk-render-sandbox-1222-swarm | LAND: filmkit/render.py - write_queue creates the sandbox queue even when FILMKIT_SWARM_DIR has no runner (no STATUS.tsv/queue), so it polls to timeout; fix raises RenderError suggesting --where host, with tests/test_render.py coverage
lane/rv2-fk-shader-glsl-1222-swarm | landed:a4f8168 (REPORT.md void; a studies() guard refactor is not in main)
lane/xq-heygen-1222-train | void (docs/ASKS_811_HEYGEN_COMPUTER_1222.md only)
```

LAND summary (4 branches, 3 distinct fixes):
- `filmkit/rig/rig.js` descendant erase (rv-fk-rig-fx).
- `filmkit/safeio.py` lock-directory hardening (rv-fk-safeio, rv-fk-port-rig-safeio-fix) plus
  `filmkit/canvas/fx.js` try/finally state restore (rv-fk-port-rig-safeio-fix).
- `filmkit/render.py` sandbox fail-fast when no runner exists (rv2-fk-render-sandbox).
