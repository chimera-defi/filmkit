# Lessons: what each film and each outside source taught the kit

**The short version:** paint keyframes first and look before paying for video; let code own anything rigid; review
strips, not the playing film; judge blind against a hidden copy of the last cut. The kit's films now win on continuity
and polish but still lose to the hand-built film on depth.

**Contents:** [Six rules](#six-rules) · [The hand-built film, cuts 9 to 14](#the-hand-built-film-cuts-9-to-14) ·
[Cold starts](#cold-starts-a-fresh-agent-with-only-the-kit) · [Two leads on one film](#two-leads-on-one-film-cut-11-ab) ·
[Outside sources](#outside-sources) · [Still open](#still-open)

## Six rules

| # | rule | where it came from |
|---|---|---|
| 1 | **Keyframes first, cheaply.** Look at each one at full size before any video spend. | cut 9: identity held "by construction" once the character sheet went in as a reference |
| 2 | **Code owns rigid objects.** Video models morph trains, cars and props; generate only what deforms. | cut 10: three veo probes ($0.42) all morphed the train; a coded train over a $0.03 empty plate won every judge |
| 3 | **Review strips, not the playing video.** Check every cut boundary against the reference before any reviewer sees it. | cut 9: rounds 3 to 5 spent reviewer time on a grade jump and a one-frame pop that `continuity.py` and `pops.py` now flag |
| 4 | **Judge blind, with a hidden twin of the old cut.** A judge who cannot tell the old cut from its twin is noise. | cut 11 A/B, cuts 13 and 14 |
| 5 | **Block only on faults that are new or worse.** A fresh "list every fault" pass never comes back clean. | cut 14: three full-size passes found 10 medium, then 1 high, then 2 high and 17 medium faults, mostly in untouched shots |
| 6 | **Prove a port before improving it.** No visual change first, measured; then change shots one at a time. | cut 11 port; cut 12 renders bit-exact from the kit |

## The hand-built film, cuts 9 to 14

One 44 s film, rebuilt six times on the same engine. About 90 % of the picture is code: camera, parallax, shadows, the
train, overlays and timing. Painted keyframes come from an image model; a few video clips cover hair, cloth and faces.

| cut | what changed | what it taught |
|---|---|---|
| 9 | 43.8 s, $1.09 of generation (4 keyframes $0.39, 5 veo takes $0.70, 3 used); review rounds 1 to 5 failed, 6 and 7 passed | the whole method: [recipes/cut9-method.md](../recipes/cut9-method.md) |
| 10 | the train coded in fitted perspective over an empty plate | rule 2: [recipes/rigid-vehicle.md](../recipes/rigid-vehicle.md) |
| 11 | all 13 shots ported onto the kit, each within 3/255 of the old engine; two leads built it at once | rule 6 and the A/B lessons below; [recipes/port-old-film.md](../recipes/port-old-film.md) |
| 12 | renders bit-exact from the kit (1314 of 1314 frames identical) | the bar every cold start is judged against |
| 13 | fixed ten small faults in cut 12; failed the blind gate twice | judges split on one matter of taste: how big the bird is when it enters a shot |
| 14 | the bird enters at 1.5x its perched size, fully in frame; three full-size fault passes, each fault fixed or left with a reason; $0.10 of new images | rule 5, and the ship rule below |

The cut 13 and 14 figures come from the film's own fault and gate notes, which are not in this repo.

**Cut 14's gate, honestly.** Opus and Fable put cut 14 first on all four criteria, Sonnet on two, and Haiku tied all three
versions. The strict scorer said FAIL (3 of 4 criteria for only 1 of 3 counted judges). It shipped under a looser rule
the maintainer set: no judge ranks it below the hidden twin of the previous cut, and at full size it is not below that
cut. No judge did.

Two judge traps from these rounds:
- Haiku as a sheet judge tends to call versions identical. Check with a pixel diff before trusting a tie (on three
  sheets the cut 14 vs cut 12 difference was 1.5 to 3.5, against 0.9 to 1.3 between cut 12 and its twin).
- Judges spot a twin made of identical files. Re-encode it, and for a hard control also crop, shift colour and offset
  time (rule: git history).

## Cold starts: a fresh agent with only the kit

A fresh agent got a fresh clone, a short brief and a $1 cap. Every gate is blind and against cut 12. Full runs and
scores: see git history.

| version | turns, time, generation | depth | motion | continuity, polish | result |
|---|---|---|---|---|---|
| v0.2 | 25 turns, 10.7 min, $0.28 | 5-7 | 3-5 | 4-6 | beat the earlier fox film 3 of 3; below cut 12 |
| v0.3 | 25 turns, 19.7 min, $0.59 | 6-7 (cut 12: 8-9) | 5-6 (cut 12: 4-7) | 6-9 (cut 12: 5-6) | **failed** the cut 12 gate, panel and final judge |

What moved the scores:
- **Motion** rose when `make` learned gaits (walk and run verbs become pose-sheet cycles) and acting clips (`(act: ...)`).
  Held close-ups between clips still read as still.
- **Depth** did not move enough. See [Still open](#still-open).

## Two leads on one film (cut 11 A/B)

Two leads rebuilt the same film on the kit at once. A neutral blind rank put cut 10 first, the Opus-led cut 11 second,
and the Fable-led cut 11 third (richest beats, fidelity 8, but a flat wolf head layered into the bike, an off-model dusk
boy and a semi-transparent wolf).

| kind | lesson |
|---|---|
| added | a pass limit per check, written before the work; three checks were then reported FAIL, not as bare numbers |
| added | a hidden twin of the old cut in one blind round; judges spotted it by identical files, so re-encode its strips |
| added | new material ($0.1655: one veo take, three images) removed a pose swap, but the new boy read off-model |
| hurt | restaging the ride away from the reference: one own judge put the cut last on fidelity in all three rounds |
| hurt | judging on a pack you built: the own judges all said best overall; the neutral rank said third |
| hurt | shots the own judges liked were not re-opened (wolf head behind the bike, see-through wolf); both were named |
| hurt | about 3 h and 4 renders against 2 h and 3, and duplicate kit tools that took two merges and a cull |
| keep | prove a port or a kit change with `review.same`, and save its output as a log when it runs |
| keep | before deleting a duplicate tool, move it into the film that uses it and re-prove the film (16 stills, 0.000) |
| next | one lead owns the kit branch; the blind pack is agreed, and built by neither lead, before the films are |

## Outside sources

Ideas only, never code or text. Credits and licences: [PRIOR_ART.md](PRIOR_ART.md).

| source | what we learned | what the kit does with it |
|---|---|---|
| fofr.ai, "Painting 1990s anime scenes in Python" | paint each plane flat and warp it through one metric camera; one sun vector; depth bands with tapered ink; gouache dabs; a 35mm finish; audit 1:1 crops | `filmkit.paint`, `image paint-scene`, `image finish`, `image crop-review` ([code painting](IMAGE_TOOLS.md#code-painting)) |
| The Last Page (unlicensed: read, never copied) | a 65 s film painted entirely in code keeps one look on every frame; brushwork should follow the form; a per-frame CPU budget; a colour script and a "must not look like" list per film | stroke repaint, `palette:` and `avoid:` brief lines, timed beats; it costs about 19,600 lines for one film, which the kit avoids ([LEARNINGS_LAST_PAGE.md](LEARNINGS_LAST_PAGE.md)) |
| A public Vox-style map explainer brief | one map is one shot, so continuity is free; ink drawn in screen space; cues tied to words | the vox-map style pack, with the brief's gaps fixed ([notes](styles/vox-map/NOTES.md)) |
| sand3d (Apache-2.0) | 3D pays where occlusion matters: a hand-projected box carriage got the face order wrong | **wrap, rigid props only**: optional `filmkit.model3d`; anything that deforms stays generated ([assessment](SAND3D_ASSESSMENT.md)) |
| Hertzmann, SIGGRAPH 1998 | coarse-to-fine curved strokes placed where the canvas differs from the guide | `filmkit.paint.strokes.repaint` |

Render speed, measured against The Last Page's budget: a code-painted 2048x1152 frame costs about 1.9 s of CPU, inside
its 2.5 s cap, but throughput stops growing at 4 workers (memory-bound), so 65 s takes about 16 minutes on 12 cores.

## Still open

**Depth.** Cut 12 gets its depth from hand-placed layers that overlap: foreground leaves crossing a character, hands and
props in front of faces, clips with parallax baked in. The kit's plates are one painting with one keyed subject and one
soft foreground strip. Closing the gap needs per-shot depth planning (a mid-ground layer, overlap between subject and
foreground, a camera move that shows the parallax), not more cycles.

**Motion in held shots.** Walk cycles read as motion; held close-ups between clips do not, for two of four judges.

## Builders and paid calls
- Headless `agy` denies shell commands and reads outside its working directory: give it a workable sandbox first.
- Every builder lane (Sonnet, Neon) shipped defects an independent review caught; none was merge-ready unreviewed.
- Free an in-flight marker only on a provable refusal (4xx, no task id, connect failure); a timeout after the POST may still be billed.
- A plan-hash approval file is ceremony when the agent that writes the plan can also write the approval; a pre-spend table and cap do the work.
