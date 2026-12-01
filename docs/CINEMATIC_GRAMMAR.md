# Cinematic grammar for code-made shorts

**A film reads as cinema when the camera travels, the picture has depth, focus is chosen per shot, and one object
carries the story across each cut.** A flat plate with a slow pan and a vignette misses all four. Each rule below says
what to do and which kit tool does it.

These rules come from reading a 38.5 s reference short frame by frame (13 shots), and from six cuts of our own film.
Measured: the cut times. Estimated from 0.25 s samples: the speeds. Extract frames and look before you quote a number.

## The five rules

| # | rule | do this | kit tool |
|---|---|---|---|
| 1 | **The camera always travels** | every wide shot moves (pull-back, dolly, pan, tilt) at about 5-8 % of frame width per second, eased in and out; only close inserts hold, with drift under 1 % per second | `FK.camera` keyframes in the shot; `cut/camera.py` for ffmpeg-only cuts; `filmkit/review/camcheck.py` checks it moved |
| 2 | **Depth, not a pan** | split each wide into 3+ layers (far, mid, near) moving 1 : 2 : 4; a forward dolly also scales near layers faster | `cam.layer(depth, ...)`; `image paint-scene --layers`; `FK.auto` adds a foreground layer |
| 3 | **Focus by the cut** | a short insert (1.2-2 s) shows the prop sharp over a background blurred about 20-30 px at 1080p; the next wide is sharp | manifest `"blur"` + `FK.plate({blur})` (pre-blurred plate copies); `FK.blurred` for a drawn group |
| 4 | **Continuity across cuts** | one object crosses each cut (cause and effect); every moved prop is paid off later (see DIRECTOR_BRIEF.md "Setup and payoff"; `filmkit make --only plan` warns); the palette shifts between shots, never inside one; one warm accent per shot on a cool field | a props list with plant and payoff times; a grade per shot (`FK.grade`), not a drift inside one; `filmkit.review.continuity` |
| 5 | **One star per shot** | move one thing and hold the rest: a face held while hair streams; a cyclist travels while spokes turn | `FK.rig.*`, helpers `wheel`, `flight`, `puppet`; a video clip only for the organic star |

## Details that matter

1. **Start a pull-back on the full image.** A fade from black hides the move the opening exists for.
2. **Name the move** in the shot's plan (pull-back, dolly, pan, tilt), so a reviewer can check it is not a pan over one picture.
3. **A foreground piece that crosses the frame fast** must start and end off screen: cut it with margin.
4. **Never two inserts in a row.** Alternate a 3-4 s moving wide with a short insert.
5. **Blur ramps** only when the subject changes inside one shot, and under half a second.
6. **A window frame is a sliding prop** that re-frames the shot (about 15 % shift in 1.5 s), not a fixed dark border.
7. **One flat image only?** Hand-cut layers or a depth map. A single-plate pan does not get there.

## Blocking lint (staging checks before any paid call)

`filmkit/blocking.py` runs inside the plan lint (`make --only plan`, `estimate`) and as `python -m filmkit blocking FILM` (exit 1 on errors). Each is deterministic and free.

1. **Occlusion (error, warn when nothing moves):** a beat, subject or prop prompt with an entering verb (enters, into, through, behind, under, past, emerges) within three words of an enterable occluder (tunnel, cave, door, gate, arch, fence, tree, wall, bridge) needs an `fg` layer that names the occluder, or a `clip`. One film drew a train over the tunnel; docs/CANVAS.md:119.
2. **Support (warn):** a train, cart, car, boat, wagon or sled prop needs `motion` still or drift-left/right and `y` 0.55 to 0.95; a train once floated this way.
3. **Direction (warn):** neighbouring shots on the same plate must not reverse a pan or a walk `dir` (180-degree rule) unless the later shot has `cutaway`.
4. **Focal (warn):** push then pull on the same subject with amounts over 2x apart changes the lens feel.
5. **Muted test (warn):** every shot needs a camera move, a moving subject or prop, an fx or a clip, or it is a dead shot.

Override: `lint_ok: "reason"` on the shot clears all five, and the reason is printed. Negation ("no tunnel", "without a gate") is ignored. Ideas from JBORRAi and studio-motion-director-skill, credited in PRIOR_ART.md.

## Review checklist

Run it on stills and a 4 fps sheet (`filmkit/review/strip.sh`).

1. Does each wide show three layers moving at different speeds?
2. Are cut times within 0.1 s of the plan, with no two inserts adjacent?
3. Does each insert have a 20-30 px background blur, and the next wide none?
4. Does one object cross every cut, and is every moved prop paid off?
5. Is the grade saturated and luminous in every shot, including dusk? Dark brown or near-black frames on the sheet mean the grade broke continuity.
6. Is there anything the reference lacks? Remove it or give it a story reason.

Where the kit still falls short on rule 2: [LESSONS.md](LESSONS.md#still-open).
