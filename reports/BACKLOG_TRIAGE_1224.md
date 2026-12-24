# Backlog triage — film-kit lane branches (2026-12-24)

Read-only audit against main (28176e9 = origin/main). All 22 named branches were present.
Counts: LANDED 11, DROPPED 2, OBSOLETE 9, WORTH 0, MISSING 0.

- lane/iris-fk-leftovers-1223-swarm — DROPPED: LAND_REPORT records operator drop; all four fixes are already on main via review-fixed landings a8e7ba8/caa1214/4961da0 (fx/safeio equal, rig/render newer on main).
- lane/iris-whale-ride-779-1222-swarm — LANDED: main has ride mode evolved from this tip b2c1ecf (37ea4b9; later PRs #121/#125/#131).
- lane/iris-whale-ride-779-1222-train — LANDED: same tip b2c1ecf as -swarm; hoverboard/ride/proofs evolved on main.
- lane/land-film-kit-12221648-retry-swarm — OBSOLETE: report-only b0d80ec for 3 already-landed branches; stale against main's newer LAND_REPORT.md.
- lane/land-film-kit-12221648-train — OBSOLETE: same report-only commit b0d80ec as -retry-swarm.
- lane/land-fresh-film-kit-1221-train — DROPPED: main out/report.log records original land-fresh-1221 dropped and redone as -again; 6cf99cd is its stale blocked report.
- lane/land-ready-film-kit-1223-swarm — LANDED: git cherry prints only '-' for 45fcf67; main has 2673847 (merge #140).
- lane/pass-review-film-kit-live-duet — LANDED: fadeAlpha inferred-duration fix on main 9bd45d0 (with dur>0 guard/test; branch residue would regress).
- lane/rb-film-kit-edge-film-kit-r3-cont-swarm — LANDED: main 5eb9eb6 plus later hardening is a superset; branch b1c34cf is older.
- lane/rb-film-kit-fk-paper-theatre-1222-cont-swarm — OBSOLETE: b367b59 WIP "box run failed"; older paper.js/tests superseded by main's newer #118 paper theatre work.
- lane/rb-filmkit51-1222-swarm — LANDED: content on main (in-main per ledger; only tests/test_media.py is newer on main).
- lane/rbb-film-kit-1-32501-swarm — LANDED: main has rebuilt fixes 8633e12 and later hardening; branch 08c8ae4 is older.
- lane/rbb-film-kit-2-32502-swarm — LANDED: main has rebuilt fixes 7f32af0 and later hardening; branch bc21298 is older.
- lane/render-astra62-sbx4-1216-swarm — OBSOLETE: 6c6643b adds only uv.lock (same harness boot artifact; no code/film changes).
- lane/render-firefly-20261221-224649-cont-swarm — OBSOLETE: e4416cb is per-run render outputs plus REPORT/checks/strip only; source already on main.
- lane/render-firefly-20261221-224649-train — OBSOLETE: same render-artifact/report commit e4416cb as -cont-swarm.
- lane/sec-film-kit-t12170-swarm — LANDED: 1176deb/5e6df8d/551840e are cherry-equal; c948c82->8146d39, 0fd40e0->61cef82, 5b8d24a->6ab97e4/76e5f45.
- lane/slim-film-kit-t12170-swarm — LANDED: slim series landed on main via PR #78 (aaa6911/042cdc0/af30ea9/96d9ee1/343c116/5b9f7d6/eae763e); only uv.lock noise differs.
- lane/slim-rebase-film-kit-1217-swarm — LANDED: older duplicate rebase of the same slim series; content is on main via PR #78.
- lane/sweeph-film-kit-1223-swarm — OBSOLETE: old landing-ledger snapshot; its 4 merges are already on main and merging would revert newer REPORT.md/render/paper work (equiv dropped on main 70df570).
- lane/xq-heygen-1222-swarm — OBSOLETE: docs-only b4dded2 (HeyGen verdict "no"); its proposed render lock/jobs cap/clean are already implemented on main (safeio.render_lock, capped jobs/nice, clean.py).
- lane/xq-heygen-1222-train — OBSOLETE: same docs-only commit b4dded2 as -swarm.
