---
name: cinematic-grammar
description: Use when planning, building or reviewing the camera, cuts, focus, depth and colour of a short animated film made in code, especially when it should feel like a reference film and our version reads flat, static or like a pan over one picture.
license: MIT
compatibility: Planning and review guidance; the tools it names need Python 3.10+, ffmpeg and Node with Playwright (`python3 -m filmkit doctor`)
---

# Cinematic grammar for code-made shorts

The reference film is beautiful because of how it is shot, not because of any single effect: the camera
always travels, the picture has depth, focus is chosen per shot, and one object carries the story across
cuts. A flat plate with a slow pan and a vignette misses all four. This skill says what each quality is and
how to encode it. The code to encode it with is the `film-kit` repo: its
`INDEX.md` maps each problem to a tool, recipe or skill; camera layers by depth, plates, rigs and the renderer are in
`docs/CANVAS.md`, the film method in `recipes/method.md`; the `code-animation` skill says what to open when. The rules as a table are in `docs/CINEMATIC_GRAMMAR.md`.

## Evidence

The reference film: 38.5 s, 1920x1080 at 60 fps, 13 shots. Cuts, found with
`ffmpeg -vf "scale=480:-1,select='gt(scene,0.2)',showinfo"`: 3, 6.75, 8.4, 10.25, 13.5, 17.33, 19.3, 20.5,
24.75, 27.75, 31.5, 34.5 s. Only the reference stills and the cut times were checked directly; motion
speeds below are estimates from 0.25 s samples, and character frame rates (ones or twos) are not verified.
Extract frames with ffmpeg and look at them before claiming a number.

## 1. Flying camera

What it is: every wide shot moves (pull-back, forward dolly, parallel dolly, slow pan, tilt up) at about
5-8% of frame width per second, eased in and out. Only close inserts hold still. Shot 5 rides forward under a
wisteria arch whose pillar sweeps the whole frame in about a second; that is the "travelling to a new place"
move.

Encode:
- Give each shot a camera track in its shot script (`FK.camera(g, {x, y, zoom, t})`, or `move` on a `src`
  shot in `timeline.json`): keyframes with ease-in-out, sampled as a pure function of t. Wide shots get
  nonzero travel; inserts get drift under 1% per second.
- Name the move in the shot's plan (pull-back, dolly, pan, tilt) so a reviewer can check it is not a pan over
  a flat image.
- Start a pull-back on the full image. A fade from black hides the move that the opening is for.

## 2. Parallax and depth

What it is: the foreground (wheat, arch pillar, signal post, window frame) moves two to four times faster
than the mid plate, and far hills barely move. This is what separates a dolly from a pan.

Encode:
- Split each wide into at least three plates (foreground, mid, far) as separate alpha PNGs. Translate each by
  `camera_offset * depth`, with depth about 1 : 2 : 4 from far to near.
- A forward dolly also scales: near plates grow faster than far ones (`scale = 1 + k * depth * t`).
- A foreground piece that crosses the frame fast needs to start and end off screen, so cut it with margin.
- If only one flat image exists, a depth map (DepthFlow, licence to be read first) or hand-cut layers is the
  fix; a single-plate pan does not get there.

## 3. Rack focus and defocused inserts

What it is: inserts (ticket, stamp, paper bird, about 1.2-2 s) show the prop sharp over a background blurred
by about 20-30 px at 1080p. The next wide is fully sharp. The focus pull happens by the cut, not by animation.

Encode:
- Draw the background plate through a blur (`ctx.filter = 'blur(25px)'` or a pre-blurred copy cached per shot)
  and the prop unblurred. Warm subject on a cool blurred field.
- Use an animated blur ramp only when the subject changes inside one shot, and keep it under half a second.
- Never put two inserts in a row: alternate a 3-4 s moving wide with a short insert.

## 4. Continuity

What it is, in three layers:
- Object: one bird (or the bike) crosses each cut, so the cut is cause and effect. Ticket, stamp, bird, cyclist,
  bell, then the boy's smile at dusk. Every prop that moves is paid off later.
- Cause and effect: a held object stays in the character's hands until a beat puts it down, and an event gets a
  character's reaction in that shot or the next. `filmkit make --only plan` warns on all of these: docs/DIRECTOR_BRIEF.md,
  "Cause and effect".
- Storyline: the girl outside and the boy inside the train alternate five times, each cut handing the same
  object across.
- Light: the palette shifts once about every 8 s, between shots and never inside one: midday cyan, pink
  afternoon, ultramarine and rose, dusk violet, sunset orange. Sea blue stays saturated, blacks stay lifted,
  and each shot has one warm accent (red carriage, yellow scarf) against a cool field.

Encode:
- Keep a `PROPS.md` with plant time and payoff time per object, and check it against the cut list.
- Define one palette per story beat as a grade (lift, gamma, tint) applied per shot (`FK.grade`), with no
  per-frame grade drift.
- Check the grade with a contact sheet at 4 fps across all shots: dark brown or near-black frames mean the
  grade broke continuity.
- Keep a window frame as a sliding prop that re-frames the shot (about 15% shift in 1.5 s), not a fixed dark
  border that shrinks the picture.

### Across a cut

Where a cut is meant to read as continuous (same scene, same moment, or a match cut), review the last frame before it next to the first frame after it, at full size. Four things break there; change them across a cut only on purpose:
- Match: a match cut lands on the target at the same size, position and state (a lit object stays lit, a
  finished shape stays finished). Landing on a smaller, dimmer or half-built version reads as a miss.
- Layers: weather, haze and light overlays run through both sides of a continuous cut, or fade on a beat; a layer that vanishes at the cut reads as an error. Skin, coat and prop colour are graded to one value per character across the join unless the light changes in the story.
- Fill: a generated clip scaled to the frame fills it. A flat slab at an edge looks like unfilled frame.
- Faces: trim any frame where a face smears or turns to hair. Cut away before it, don't hold through it.

Give each key action (a hand-back, a set-down) its own shot or its own beat in one, so a cut doesn't swallow it.

## 5. One star per shot

Move one thing and hold the rest. Close-up: face held, hair and scarf stream continuously, bell bobs. Boy at the
window: held pose, breath, one arm reach, cap settle. Wide cyclist: smooth travel, spokes and a small body bob.
Birds fly arcs with flap, scaled by depth, and lead the camera.

## Review checklist (run on stills and a 4 fps sheet)

1. Does each wide show three layers moving at different speeds?
2. Are cut times within 0.1 s of the plan, with no two inserts adjacent?
3. Does each insert have a 20-30 px background blur and the next wide none?
4. Does one object cross every cut, and is every moved prop paid off?
5. Is the grade saturated and luminous in every shot, including dusk and sunset?
6. Is there anything the reference lacks? Remove it or give it a story reason.
7. At each cut, do the last and first frames agree on subject size, colour, weather and state (Across a cut)?
