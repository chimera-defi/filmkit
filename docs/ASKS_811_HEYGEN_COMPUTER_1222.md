# ASKS 811 — HeyGen Computer and the render-host problem (2026-12-22)

Audit/report only: nothing was deleted, no signups, no spend, no wallet/credential use, no posting, no push.
All sizes are `du -sh` on this host during the audit; paths are exact. Quoted X text was treated as data.

## 1. HeyGen Computer: what it is, price, access, verdict

### What it does
- Product page: <https://www.heygen.com/heygen-computer> — "Give your agent a computer to make videos".
  It is a hosted agent workspace/connector, not a local library or renderer: an agent (ChatGPT, Claude, Codex,
  Cursor, Muse, or any MCP agent) connects to `https://mcp.heygen.com/mcp/v1` (OAuth, no API key) and gets
  HeyGen's video tools, files, memory, avatars/voices, brand kit, projects and reusable skills
  (e.g. `/animated-short`, `/claymation`, `/explainer`, `/music-video`).
- Models offered: Seedance 2.6, Kling 4.5, Muse Video 2, MAGI-2, HappyWan, Veo 3.1, HeyGen Video 1, Avatar 6.
- Built-in editing: HyperFrames (cut footage, B-roll, title cards, captions, music, export) runs on HeyGen's side.
- Videos and source files live in HeyGen "Projects"; the job can be saved as a skill for reuse.

### Price (public pages, fetched 2026-12-22)
- Web plans (<https://www.heygen.com/pricing>):
  - Free $0/mo: 3 videos/month, watermarked, up to 1 minute, select models.
  - Creator $29/mo: 600 credits, 1080p, up to 30 min.
  - Pro $49/mo: 1,000 credits, 4K, up to 30 min.
  - Business $149/mo: 1,500 credits, up to 60 min, 2x concurrency, 5 avatars (+$20/seat/mo).
  - Enterprise: contact sales.
- Credits: one currency across HeyGen; monthly unused credits roll over one month. The Computer cost dial showed
  Seedance 2.6 at **61 credits for a 5 s clip** (720p/1080p selector; the fetched text did not name the active
  resolution) and estimated Creator 600 credits = 9 clips, Pro 1,000 = 16 clips at that tier.
- API (<https://developers.heygen.com>, <https://help.heygen.com/en/articles/10060327-heygen-api-pricing-explained>):
  pay-as-you-go API credits, **$5 minimum**, separate balance from web plan credits, expire 12 months;
  no free monthly API credits (only 3 free HeyGen Voice Turbo TTS generations); failed/cancelled/refused calls
  are not charged. Exact per-model USD rates are in a table/image in the help article and behind the logged-in
  API pricing page; not visible in the public fetched text.
- Concurrency/limits: API allows **10 concurrent videos** on pay-as-you-go, 20 on Enterprise; writes 10/s,
  reads 300/min, status polling 500/min. API v1/v2 support ended 2026-10-31; use v3.

### API / agent access
- REST: `https://api.heygen.com`, header `x-api-key`. Example: `POST /v3/models/videos` with
  `model: "heygen-video-1"`, `mode: text_to_video | image_to_video | reference_to_video`, `prompt`,
  `duration` 5–30 s (explicit), `resolution` 480p/768p/1080p/2k (1080p/2k bill at 3x the 768p rate),
  `aspect_ratio`, optional `seed`/`callback_url`; poll `GET /v3/models/videos/{video_id}`.
  Other v3 routes cover avatars, Video Agent, translation, lipsync, batches, TTS, assets, templates.
- CLI: `heygen` binary, same `HEYGEN_API_KEY`; `heygen auth login --oauth` for plan billing.
- Remote MCP: OAuth `https://mcp.heygen.com/mcp/v1/`, billed to plan credits; docs say remote MCP sign-in is for
  the user's own supported agent, while apps/automation/gateways must use the API key.
- Agent-facing docs: `developers.heygen.com/llms.txt`, `docs/for-ai-agents`, official `heygen-com/skills` repo.

### Verdict for film-kit: **no**
Film-kit already covers the same jobs locally and has the seams for any model worth adding:
- Code-first deterministic canvas renderer + shaders (`filmkit/canvas/`, `filmkit/styles/`), review loop and
  blind gate (`filmkit/loop.py`, `filmkit/review/`), cost caps/logs (`filmkit/gen/gen.py`).
- Video models already routed by a measured bench table (`filmkit/gen/models.json`, `filmkit/gen/route.py`):
  veo3.1-fast/quality, kling-v3, kling-v4-flash, seedance-2.0/2.5, Hailuo, wan; plus Google Flow browser route
  (`filmkit/gen/flow.py`, `recipes/google-flow.md`).
- HyperFrames is already an optional documented lane (`recipes/hyperframes.md`, `examples/hyperframes_demo`),
  and `docs/PRIOR_ART.md` already assessed it.
- Host offload already exists: `filmkit render --where sandbox` (`filmkit/render.py:1023`, `--where` at 1053)
  queues a render for the swarm sandbox instead of this host.
- HeyGen Computer is a chat/account workspace over largely the same video models; it adds a paid HeyGen account
  or a separate API balance, OAuth/agent-host coupling, and vendor-side projects, while not touching film-kit's
  local render load or junk files. Avatar 6/voice cloning does not fit the kit's code-first look.
- Only thing worth revisiting later: HeyGen Video 1 (native sound, 5–30 s, reference-to-video) or Seedance 2.6
  as a **bench row** in `models.json` if a bench shows a quality/price gain. The seam is one row + a ~30-line
  `Provider` (`docs/EXTEND.md`); no evidence yet and it needs paid API credits.

## 2. The operator's actual problem: render overload and leftover junk

### Host baseline (measured during audit)
- `nproc` = **2 cores**; 62 GiB RAM, 31 GiB swap (5.3 GiB swap used); `/` 2.8T, 1.1T used (41%).
- Load average **12.67 / 11.06 / 11.52** while many swarm/opencode agents were running; no `ffmpeg`/`render.js`
  was running at that instant, so any render adds on top of an already CPU-starved 2-core host.
- CPU is the bottleneck, not RAM or disk.

### What makes renders overload the host (with code locations)
1. **Every render defaults to 3 parallel Chromium contexts + one ffmpeg encoder.**
   - `filmkit/render.py:127-128` (`jobs = 3`), `filmkit/canvas/render.sh:4` (`JOBS=${3:-3}`),
     `filmkit/template/render.sh:8` (default `3`), and `filmkit/make.py:869` (hard-coded `3` in `s_render`).
   - `filmkit/canvas/render.js:155` runs `Promise.allSettled(Array.from({length: jobs}, ...))`, each worker a
     browser context/page; `render.js:141` launches Chromium with `--disable-gpu` (software canvas), and
     `render.js:112-130` feeds one x264 encoder. On 2 cores, 3 renderers + encoder already oversubscribe.
   - `filmkit/make.py:788` also uses `ThreadPoolExecutor(4)` for key generation/keying (network + PIL CPU).
2. **No host-wide render lock or slot.** `render.py:1048-1100` (main), `canvas/render.sh`, `make.s_render` and
   direct `render.sh` have no cross-process lock. The only locks are per-directory budget/media locks
   (`filmkit/gen/media.py:27-36`, `filmkit/importart.py:36-51`) and `safeio.append_text` sidecars
   (`filmkit/safeio.py:50-78`). Multiple agents/worktrees can render at once, each starting 3 contexts, so
   load multiplies. Same-film concurrent `prep`/render can also race on `.fk_cache`.
3. **Frame spill through `/tmp`.** `filmkit/canvas/render.js:150-163` writes every rendered frame as a JPEG
   into `os.tmpdir()/fkr-<random>/`, then reads them all back into ffmpeg (`render.js:170`). Cleanup is only
   in `finally` (`render.js:179`); a killed/timed-out render leaves the frame directory behind.
4. **Post-render checks decode the whole film several times sequentially.** `render.py:548-670`:
   `check.check_mp4` (569), `blackdetect` (596), `pops.analyse` (610), `continuity.seg_stats_many` (636),
   `scan.scan` (652), `strip.sh` (662). Not parallel, but each is a full CPU decode on the 2-core host.

### What leaves junk behind (measured paths/sizes; nothing deleted)
| path | size | what it is / why it stays |
|---|---|---|
| `/home/agents/workspace/kit-film5/film` | **611M** | one iteration-heavy film dir (below) |
| `…/kit-film5/film/art` | **250M** | keyframes/sprites/clips; candidates `_c1/_c2` kept |
| `…/kit-film5/film/art/rejected` | **73M** (44 files) | `stale.archive` moves old/rejected art to `rejected/<stem>_<n>` (`filmkit/stale.py:45-58`, called by `loop.py:158-169`, `make.py:746,753,769`); no cap/rotation |
| `…/kit-film5/film/.fk_cache` | **141M** (486 files) | `render.js:44-83` extracts every clip to JPEG frames (5 clip dirs × 96 frames × 24–31M) and blur copies; old clip ids/blur files are never GC'd |
| `…/kit-film5/film/out` | **134M** | `film.mp4` raw **70M** kept after `final.mp4` **48M** (+720p 12M, poster, `track.wav` ~3.9M); `render.py:223-228`, `make.py:860-902` never unlink raw/track |
| `…/kit-film5/film/review` | **87M** | `review/gate` **75M** (`ref_twin.mp4` **57M** + 3 judge dirs 6M each, 137 files; `loop.py:404-433`); `strip.jpg` 5.2M, `mid.png` 4.2M, `sheet.jpg` 1.5M, crops/keys/picks ~1.4M |
| `/home/agents/workspace/film-astra62/film` | **215M** | `out` 140M + `.fk_cache` 71M (`shots`) + `review` 5.1M |
| `/home/agents/.sessions/film-v3-1130` | **1.7G** | two cuts/versions: `v3/out` **849M**, `v3_es/out` **848M** |
| `/home/agents/workspace/film-kit-live` | **1.02G** | live checkout; `examples` 810M |
| `…/film-kit-live/examples/*/out` | **567M** (6 dirs) | generated, gitignored: `abc_series/out` 319M, `tools_v2/out` 103M, `instant_showcase/out` 85M, `tools16/out` 24M, `math_primes/out` 21M, `math_0999/out` 19M; no clean command |
| `…/film-kit-live/examples/canvas_demo/.fk_cache` | 1.5M | same clip-frame cache |
| `/home/agents/workspace/film-kit` | **1.6G** | `.git` 748M, `examples` 658M, `.venv` 190M |
| film-kit worktrees | **267M / 265M / 268M** | `xq-heygen-1222`, `land-fresh-film-kit-1221`, `train-film-kit`; each checks out **264M** tracked files (1,181 files, 116 media files incl. `examples/tools16/out/tools16.mp4` 24M) |
| `/tmp/filmkit-locks-1000` | **36K, 491 files** | zero-byte per-directory lock sidecars from `safeio.py:50-57,68-78`; never removed |
| `/tmp/fkr-*` | 0 now | only left by killed `render.js:150` frame dirs; risk grows with frame count |
| `/tmp/filmkit-check` | **893M** | full scratch checkout left from an earlier check run (not renderer output) |
| `/tmp/tmp*` | **2.5G** (12,444 dirs) | shared with other repos; film-kit tests leak via `mkdtemp()` without cleanup: `tests/test_canvas.py:54,244`, `tests/test_cells_ground.py:8`, `tests/test_estimate.py:198`, `tests/test_looks.py:28`, `tests/test_port_helpers.py:11`, `tests/test_review.py:9`, `tests/test_review_tools.py:29,202`, `tests/test_smoke.py:21`, `tests/test_vox.py:57` |
| `/tmp/pytest-of-agents` | **27G** | shared pytest temp root across repos; not attributed to film-kit |
| `~/.cache/filmkit` | **208M** | `glsl-studies` 123M, `shader-skills` 84M, `sculpt` 1.3M, `pw` 4K; fetched source caches, not per-render |
| `/home/agents/backups/film-cleanup-1201` | **12G** | old cleanup backup tarballs/bundles (prior operator/cleanup archive; not renderer output) |

Per-film removable-without-losing-final in `kit-film5`: `.fk_cache` 141M + `art/rejected` 73M + `review/gate` 75M
+ raw `out/film.mp4` 70M + `out/track.wav` 3.9M ≈ **363M of 611M (59%)**; keep `art/` (177M), `final.mp4` 48M,
720p 12M, review strips (~12M).

### Smallest fix, reusing what exists
1. **One host render lock (biggest win).** Reuse the `fcntl.flock` pattern already in `filmkit/safeio.py:50-78`
   (also `importart.py:36-51`, `gen/media.py:27-36`). One lock file per user, e.g.
   `${TMPDIR:-/tmp}/filmkit-render-<uid>.lock`; acquire exclusive around `prep → render → finish → checks`
   in `filmkit/render.py:main`, and around prep+render in `filmkit/canvas/render.sh` (covers `make.py`,
   `template/render.sh`, and direct calls). Set `FK_RENDER_LOCK_HELD=1` when `render.py` spawns `render.sh` so
   the child does not deadlock; print one line "waiting for render lock (pid N)"; allow `FK_RENDER_LOCK=off`
   for tests. Serialising one render at a time is the smallest thing that stops cross-agent multiplication.
2. **Load cap.** Default canvas jobs to `min(3, max(1, os.cpu_count() or 1))` (→ **2** here) in
   `render.py:127-128`, `canvas/render.sh:4`, `template/render.sh:8`, and remove the hard-coded `3` in
   `make.py:869` (pass no jobs or the same computed value). Keep `--jobs`/`FK_JOBS` as an explicit override.
   Add `nice -n 10` around the render/ffmpeg step (already the documented practice in `RERENDER.md`), and cap
   `make.py:788` `ThreadPoolExecutor(min(4, cpu_count))`. For long/parallel work use the existing
   `filmkit render --where sandbox` (`render.py:1023`) instead of adding another host render.
3. **Cleanup step.** Add `filmkit clean FILM [--dry-run]` (dry-run default, `--yes` to remove) that only touches
   regenerable paths, refusing symlinked dirs via `render._symlink_component` (`render.py:253`): `.fk_cache/`
   (rebuilt by prep), `art/rejected/`, `review/gate/`, `review/reader/`, `out/draft/` when a final exists, and
   `out/film.mp4` + `out/track.wav` when `out/final.mp4` is present and newer. Print bytes reclaimed per path.
   Also have `render.js:prep` prune `.fk_cache/clip_*` and `.fk_cache/blur/*` entries no longer referenced by
   `clips.json`/`manifest.json`. Keep `art/`, `final*.mp4`, `poster.jpg`, review strips.
4. **Small lock-file/leak cleanup.** Replace the per-inode sidecar files in `safeio.py` with one per-uid lock
   file plus `fcntl.lockf` byte-range locking keyed by `(st_dev, st_ino)` (no accumulating `/tmp` files), or
   prune old unlocked sidecars. In tests, replace bare `tempfile.mkdtemp()` with `TemporaryDirectory`/`addCleanup`
   at the lines listed above.

### Ready-to-queue BUILD brief for the fix (if the operator wants it)
- cwd: `/home/agents/workspace/film-kit-live` (worktree on a `lane/render-host-*` branch)
- task: implement items 1–3 above (one-render flock, cpu-count jobs cap + nice, `filmkit clean` dry-run/`--yes`
  and stale `.fk_cache` pruning); add tests for lock serialization, jobs default on a 2-core host, clean refusing
  symlinks and preserving `art/`/`final*.mp4`; update `docs/RENDER.md`; no changes to HeyGen routes.
- check: `uv run --no-project --with pillow --with numpy --with scipy --with requests --with pytest --with pytest-xdist --with pip --with setuptools python -m pytest -q -n auto --dist=loadscope tests/` and `node --test tests/*.test.js`
