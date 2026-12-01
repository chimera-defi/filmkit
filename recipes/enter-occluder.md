# Something goes INTO an opening in a painted plate (tunnel, door, cave, gate)

Problem: a code-drawn prop (a train, a cart, a person) must go into an opening painted on a still plate. If you
slide a flat sprite along a hand-measured line and fade its nose out across a hand-drawn polygon, it has no depth
relation to the opening. It keeps one size, fades on the stone beside the arch, and reads as passing *behind* the
tunnel. A reviewer catches it at once. The steps below fix it at $0, with no new art.

## Steps

1. **Segment the opening from the plate; don't trace it.**
   - Key the opening's pixels by what they are. A lit interior is warm and saturated; a dark one has low value.
     Stone, wood and foliage are not.
   - Flood-fill from a seed inside the mouth, then fill holes (lamps, specks) and close with a 5 px square.
   - Drop any column where the region does not rise above the jamb foot (where the opening's side wall meets the ground). This removes the lit floor that leaks
     out along the deck.
   - Write an alpha matte (`open.png`).
   - Also write an "over" image: the plate's own pixels, with alpha set to everything that must stay in front of
     the prop. That is the stone ring (pale, unsaturated pixels within about 18 px of the opening) and near
     foliage keyed by hue.
   - The kit has no script for this; it is about 50 lines of numpy + scipy you write for your plate.
   - Check the matte as an overlay at 2-3x out to the plate edge before using it. Hue keys catch hedges behind the
     track too.
2. **Put the prop on the plate's perspective, measured from the plate.**
   - Measure the contact line the prop rests on with a gradient scan every 20 px (e.g. the top of a parapet's
     coping). Measure a reference height along it, such as fence height, at several columns.
   - For a straight track through a pinhole, depth is linear in `z = 1 / (x - VX)`, where `VX` is the track's
     vanishing column.
   - Constant speed in `z` gives the true slow-down into the opening. Scale is proportional to `x - VX`.
   - Painted plates disagree with themselves: on one plate, pier spacing and fence heights put `VX` over 200 px
     apart. Split the difference and say so.
   - Draw the side sprite as 4 px column strips. Each strip sits at its own depth and is placed by an affine
     transform: x from `z`, scale from the column, bottom on the car's wheel chord.
   - Each car's wheel line is the chord between its two bogies on the measured line (`FK.rail(...).yAt`), so cars
     stay rigid and bend only at the joints.
   - Overlap strips by 1 sprite px, or hairline seams show.
3. **Split at the opening's plane, not at its outline.**
   - Choose the plane's column at the outer foot of the jamb. Columns past it go to an "inside" layer; the rest go
     to an "outside" layer.
   - Inside layer: darken by depth with a `source-atop` ramp over about 1.5 car heights, warm near the plane and
     near black deep in. Then apply `destination-in` with `open.png`.
   - Never fade with alpha. An alpha fade is what makes the ghost.
   - Outside layer: cut away everything below the contact line (the parapet hides the wheels). Add a short
     pre-shade ramp just before the plane, where the portal shades the track.
   - Composite back to front: inside, outside, the "over" image (ring and near foliage), then any fence or railing
     key on top.
4. **Choose the crossing column by rendering it.** Render a 6-frame sheet for each candidate plane column and pick
   by eye. Time the crossing to the shot's cue: the nose crosses the plane on the beat where the prop should enter.
5. **Accept on numbers, not on a glance.**
   - At the crossing, the prop's roof-to-wheel extent is inside the opening.
   - A real part of the prop is visible inside the opening for several consecutive frames.
   - On the inside side of the plane, no prop pixel lies over stone. This holds by construction, because the
     inside layer is multiplied by the matte; check it with a frame diff against a prop-free frame.
   - Run `python3 -m filmkit.review.align` on the contact, with the wheel box against the coping box and
     `normal` 90. Slip should be under 1.5 px. Caveat: align.py loses a fast prop crossing a periodic texture.
     One moving train read 43-83 px. For a moving prop, accept on construction instead (clipped at the
     measured line, on a kink-free chord) and use align.py only on held or slow contacts.
   - Check the over-matte covers every occluder the prop passes, not only those near the opening. One film
     redrew the foliage at the portal but left the far foliage under the train's rear cars.
6. **Strip review.** Render every frame for 2 s around the entry at full size, before and after, and keep both
   sheets.

## Lessons from blind review
- Gate a local fix with sheets dense on its moment. A full-size blind A/B found this recipe better at the entry, but
  whole-film sheet judges could not tell it from the control: at sheet size, a train going into the mouth reads as the
  train vanishing.

With native-size crop sheets, judges still scored the first attempt below the hidden twin. What they saw:
- A darker remade mouth interior, pasted only through the segmented opening so nothing measured outside changes, was
  the one change a judge credited. Another judge read the same in-tunnel cars as "see-through shapes": cars inside a
  dark mouth must recede in perspective, not sit as a flat dark row.
- At 1:1, judges catch matte gaps that sheets hide. A car joint against the foliage showed a dark gap or a pale line.
  The cause was not diagnosed: a seam between per-column car strips, or a hole-filled foliage matte pasting plate
  pixels over the train. Check your own 1:1 crops for seams before judging.

## What it replaced

| before | this recipe |
|---|---|
| hand polygon `open` and `ring` | segmented `open.png` and `over.png` |
| constant sprite scale, rotated to the local rail slope | per-column perspective scale and spacing |
| alpha fade over 34 px beside the arch | inside layer, matte-clipped and shade-ramped |
| tail faded in by 6 alpha strips behind foliage | foliage keyed by hue and redrawn over the train |
