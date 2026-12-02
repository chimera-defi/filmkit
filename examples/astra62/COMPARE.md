# The Spirit Train: code-only build vs an earlier generated-art cut

2026-12-02. The same story had been made before as a multi-agent film led by Claude Fable 5.2. That cut used generated paintings
and video clips ($1.09 of API, Sonnet builders, seven review rounds, about 4 h). The brief here reuses that film's shot
list, continuity bible and light plan. The model was not given the art, the video clips or the reference.

**The inputs differ, so this is a look, not a benchmark (n = 1 each).**

In each pair the earlier cut is on top and this film is below. The frames are taken at each shot's middle.

Shots 1-7 (reed, ride, ticket, tunnel, boy, stamp, bird leaves):
![shots 1-7, earlier cut on top](compare/side_1.jpg)

Shots 8-13 (lake, window, bell, lick, dusk boy, dusk wide):
![shots 8-13, earlier cut on top](compare/side_2.jpg)

| | earlier cut (generated art) | this film (code only) |
|---|---|---|
| Painting | Much richer: textured cliffs, wisteria, detailed clouds, painted light | A clean cel look with flat fills and soft gradients |
| Train and tunnel | A detailed train and a painted portal | A small train; the tunnel is a flat grey vault, the weakest shot |
| Characters | Painted, expressive faces | Simple faces that stay on model in every shot |
| Story beats | All present | All present: the bird turns blue on the stamp and lands on cue at 38.2 s |
| Repetition | Varied set pieces | The lake and dusk wides share one viaduct layout |
| Cost and time | $1.09 of API and about 4 h | $0 of API and one 36 min call |

The generated painting looks better. The code-only film is complete and meets the brief by its own measurements, with
the faults listed in NOTES.md.

