# Port an older film onto filmkit (and prove nothing moved)

Use this when a film was built on its own engine (an older canvas engine: `L.*`, `SHOTS.register`) and the next cut should be
built on the kit. One film did it for 13 shots in one pass. The rule: port first with no visual change and prove it with a
number, then improve shots one at a time. A port that also "fixes a few things" cannot be checked.

## Steps
1. New film dir at the old film's size: `python3 -m filmkit new FILM --size 1920x1080 --fps 30 --seconds 45`.
   Copy the old `timeline.json` over the scaffold's (same schema: shots, cues, `end_fade`).
2. Art: `python3 -m filmkit import OLD/manifest.json FILM --shots OLD/shots` copies only the art the shots name and
   merges `manifest.json`. Pixel anchors (`ax`, `ay`) become fractions (`fx`, `fy`), which is what `FK.sprite`
   reads. `--keep` refuses to replace art already in the film that differs.
3. Shots: `python3 -m filmkit.port OLD/shots/*.js --into FILM/shots`. It is a rename table (`filmkit/port.py` `RULES`)
   and prints, per file, the names the kit does not define. Those are film-only helpers.
4. Film-only code goes in `FILM/lib/*.js` (port with `--lib`), listed in the manifest as `"libs": [...]`; kit helpers
   the shots use go in `"helpers": [...]`. A per-shot grade or overlay the old engine applied after every shot becomes
   `FK.afterShot = (g, shot, t) => ...` in a lib file.
5. Clips: an old film usually has its takes as mp4 files plus an ffmpeg filter. Put them in the manifest as
   `"clips": {"id": {"file", "from", "to", "vf"}}`; the renderer extracts and caches the frames.
6. Parity gate, before any change: compare the same instants of the old film and the port,
   `python3 -m filmkit.review.same OLD.mp4 NEW.mp4 --times 1.0,2.5,... [--map "20.4:20.0"] [--tol 2.0]` (mean absolute
   RGB difference on 0..255; stills work too; exit 1 over `--tol`). Three instants per shot (12 %, 50 %, 88 % of the
   shot) catch a wrong anchor, a missing layer and a wrong clip frame. 13 shots, 0.147 to 0.433 against stills
   from the old engine at 38 of 39 instants; the 39th sat in the tail of a shot that had been made longer, so it had no
   counterpart (4.6 against the old shot's last frames). Keep the old timeline until the gate passes, and save the
   gate's output as a log. Fix until every shot is under 1.
7. Only now change shots. Re-run the gate on the shots you did not touch after every kit change.

## What the rename cannot know (each cost time in the first port)
| trap | what you see | fix |
|---|---|---|
| old plates were not clamped to the frame | a plate stops at the frame edge | `FK.plate(.., {free: true})` (tool adds it) |
| old motes were soft blobs | hard dots where there was haze | `FK.motes(.., {soft: true})` (added by the tool) |
| `L.rig.part` is not the kit's `FK.rig.part` | a limb in the wrong place | the tool maps it to `FK.rig.cut` |
| anchors in pixels of the source image | every sprite offset by a constant | `filmkit import` writes `fx`, `fy` |
| a 24 fps take in a 30 fps film | wrong speed, late cues | `FK.clip(.., {rate: 0, map})`: code picks the frame |
| top-level names shared across shot files | the later file silently wins | one IIFE per shot file |
| a shot got longer in the new timeline | the gate compares different instants | `same --map "new:old,..."` |

## After the port: the checks that found real defects
- `review.pops FILM.mp4 --timeline T --k 1.7 --floor 3 --near 0.2` finds a take that moves "on threes" under a moving camera (a pose
  swap) and a camera law that does all its travel in a few frames. The default `k 3` misses both. Run it on the older
  cut first as a control: it must flag the defect you already know.
- `cut.seam` (flow in-betweens, `--hard` box for eyes, `--hold` for a detail the take dissolves) replaces the stepped
  frames of a take. It ghosts an eye that closes between two keys for two frames; look at a 30 fps crop. (A second
  tool, `cut.tween`, blended inside one box; it ghosted about as much on a noon landing and was dropped.)
- `--lock` stills (camera moves off) are the only way to measure small motion such as breathing.
