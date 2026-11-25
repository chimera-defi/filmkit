# Rigid vehicle in a generated scene (cut 10 train; the winner cost $0.03)

Problem: a video model asked to bring a train (car, boat) toward the camera morphs it. Nose, lamps and car count change, and the perspective
swims (cut 9 `tunnel`, one veo3.1-fast take from one keyframe). Fix it by coding the rigid object and keeping generation for what deforms.
Code: the kit ports the train as helper `rigid` (`FK.rigid`, see [docs/PORTING.md](../docs/PORTING.md)). The cut 10 shot and its plate and mask tools (`mkmask.py`, `align.py`, `stab.py` below) stay with that film and are not in this repo.

What we tried, cheapest first (strips judged blind by Fable, Opus and Haiku; cut 10's notes):
- A, more keyframes + short veo spans: 4 keyframes of the same train by image edit with refs ($0.35), mostly consistent, though two of
  them landed at nearly the same place on the track. veo3.1-fast first+last-frame mode always renders 8 s, so a 2 s span is not
  possible. Three probes ($0.42), all morphs. Far key to mid key: a different locomotive, a second train in the tunnel and a pass-by,
  reaching the end key only at 8 s. Mid to mid and mid to near: within 0.7 s the take jumps to a new wide framing with the train back in
  the mouth and re-runs the approach. So no short span between two keys exists to retime. Do not use FL mode to fill short gaps.
- B, code train over a still plate: won (Fable, Opus and Haiku all ranked it first). One rigid train; perspective comes from a camera fitted to the rails.
- C, code train over a veo take of the empty scene: wisteria sways, but the take reframed its start image (0.88x zoom-out plus a shift),
  crept in about 1.5 %/s, and painted large floating petals. Usable only after alignment + stabilisation (below).

Steps (B):
1. Empty plate: an image edit of the keyframe, "remove the train, keep everything else identical" (gpt-image-2.6-flare, $0.03). Check by
   flicker-diffing against the keyframe.
2. Pinhole camera from the plate: the horizon row, the track vanishing x, and the two rails at one row. The 1.435 m gauge gives the camera
   height; then the track angle, `proj(X,Y,Z)`, and the tunnel portal distance (the row where the ground meets the mouth).
3. Sprite: one painted 3/4-front image of the vehicle on transparency. Measure the columns of the front face and the side, the car gaps,
   and per column three rows: rail, body bottom, belt line. Draw it as 5 px column strips, each pinned to a 3D line on the vehicle and
   stretched between its projected anchors. Repeat a middle car for length. Nothing per frame is generated, so nothing can morph.
4. Occlusion: columns past the portal go to an "inside" layer, darkened and clipped to the opening polygon. The foreground (arch,
   pillar, near foliage) is a mask keyed from the plate (colour keys + polygons, `mkmask.py`), drawn over the train.
5. Life: constant speed (perspective makes the approach accelerate), headlamp glows from the sprite's lamp points, contact shadow,
   car rock, camera shake near the end, code petals blown by the train's wind. Motion blur as a zoom about the vanishing point
   (n scaled copies, eps = half-shutter change of 1/Z at the nose). Straight 3-sample time blur double-printed the lamps and pantograph.
6. Time the start and end frames to the cuts around the shot (here the nose starts just out of the mouth and ends large, as before).

Video plate (C) when the scene must sway: generate the empty plate as a clip. Fit a similarity from the still to frame 1 with a scale
search plus phase correlation (`align.py`; there was no OpenCV). Track static patches against frame 1 (`stab.py`; chained integer shifts
lose a slow creep), warp every frame back, re-key the foreground mask from the aligned frame, then check that the residual is under 1 px.
