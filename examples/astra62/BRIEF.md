<!-- The brief as given to the model, with host paths made generic. Paths under film/ refer to the build folder; in this example they live at the top level. -->
# Brief: "The Spirit Train", a 45 s hand-painted anime short, built in code on FilmKit

You are the builder and the director's hands for this film. Build it end to end in this folder.

## Rules
- Work only inside this folder. FilmKit is at `$FILMKIT_HOME`: read it and run its tools, never edit it. Read nothing
  else on the machine.
- Before running kit tools: `export FILMKIT_HOME=<path to the kit>` and `export PYTHONPATH=$FILMKIT_HOME`.
  CLI: `$FILMKIT_HOME/bin/filmkit`.
- Code only, $0: draw everything with the FilmKit canvas compositor (`FK.*` helpers) and your own film-local JS.
  No image or video generation, no network, no API keys.
- Delete only literal full paths (`rm -rf /abs/path`); no globs, no variables as rm targets.
- Do not commit; the director commits.

## Read first (in the kit)
`QUICKSTART.md` (section 6, by hand), `recipes/method.md`, `docs/CANVAS.md`, `recipes/walk-cycle.md`,
`recipes/rigid-vehicle.md`, `skills/code-animation/SKILL.md`, `skills/cinematic-grammar/SKILL.md`,
`examples/code_only` and `examples/layers` (if present) for what a code-only shot can draw.

## Film settings
- 1920x1080, 30 fps, **45.0 s**, 13 shots, music and effects track. Hand-painted anime background look: painterly
  clouds, saturated azure and green, warm accents, soft haze, parallax layers. Not flat vector art.
- Make the film dir with `$FILMKIT_HOME/bin/filmkit new film --seconds 45` (or by hand), then build shots, timeline
  and audio there.

## Story (one line)
A girl on a bike and a spirit wolf race a little red train across a lakeside town; a boy in a window stamps a paper
bird she sent him, and at dusk the bird comes back to her.

## Shot list (times in seconds; total 45.0)
| # | shot | time | what we see |
|---|---|---|---|
| 1 | reed | 0-3.4 | Close on a reed swaying by a lake, a beetle on it; rack focus to a small red-and-cream train crossing on a rail far off; camera pulls back. |
| 2 | ride | 3.4-7.2 | A girl rides her bike from the far left toward camera along a path, grows from small (<= 15 % frame height) to large (>= 35 %), passes and goes on up the path. Legs pedal, hair and scarf stream. |
| 3 | ticket | 7.2-10.4 | Her hand holds a white paper ticket; it folds itself into a white paper bird and flies; rack focus; the train enters a tunnel portal. |
| 4 | tunnel | 10.4-13.8 | The train runs through the tunnel in perspective; light from the far mouth; the pantograph stays dark inside (no grey glow). |
| 5 | boy | 13.8-17.0 | Interior: a boy at a window sill, the white bird lands on his palm. A grey tabby sleeps on the sill beside a navy cap, breathing. |
| 6 | stamp | 17.0-20.2 | Close on the sill: a stamp presses the bird; it turns blue with a cream seal and refolds. Cat still breathing. |
| 7 | boy_b | 20.2-22.0 | The blue bird rises from the sill (starts >= 250 px from his palm), flies out of the window. |
| 8 | lake | 22.0-25.4 | Wide lake, azure sky without banding; the train runs on its rail; doves rise; splashes in the water. |
| 9 | window | 25.4-29.6 | Wide street through a window frame: the girl rides (>= 170 px tall, legs readable) and the white spirit wolf runs beside her. |
| 10 | bell | 29.6-34.6 | Close on the girl: hair and scarf in the wind, she rings the brass bell; the wolf playfully bites the scarf tail. |
| 11 | lick | 34.6-37.0 | The wolf's face fills the frame; it licks her cheek; dissolve to rose and violet first dusk. |
| 12 | duskboy | 37.0-40.0 | Dusk, the boy at the window, his smile falls, then the blue bird lands back (wing lands at 38.2 s). |
| 13 | duskwide | 40.0-45.0 | Wide at dusk: the train crosses a bridge, doves, three clear splashes (rings >= 60 px), the girl (>= 90 px) and the wolf; a far bell; end. |

## Continuity bible
| item | canon |
|---|---|
| Boy | red cap with a black band and a gold button on the right, dark curls, white sailor shirt with a navy collar and one white stripe, rolled white sleeves |
| Girl | black bob blown back, yellow scarf (the accent), white short-sleeved blouse, dark shorts, brown bike with a brass bell |
| Cat | grey tabby asleep on the sill beside a navy cap, breathing in every shot it is in (boy, stamp, boy_b, duskboy) |
| Wolf | white spirit wolf, red face markings, amber eyes; head height 2.0-2.8 x the girl's head at the same depth |
| Bird | white paper bird until the stamp, then blue with a cream seal; never white after the stamp |
| Train | red lower body, cream upper, grey roof, two round lamps, pantograph |

Light: shots 1-4 noon, sun upper left, azure and green with lilac wisteria and cream stone; 5-7 noon interior, warm
mahogany and brass; 8 early afternoon azure and white; 9-10 afternoon, yellow scarf the accent; 11 dissolves to rose
and violet; 12-13 dusk, low sun at the horizon left of centre, violet, rose and orange, lamps lit. Palette changes at a
cut, never inside a shot (except the lick dissolve). One warm accent per shot.

## Sound
A light score plus cue-locked effects (bell, stamp hit, splashes, train, doves, wolf). Use the kit's audio tools if
they fit; otherwise synthesise in Python. Every effect onset within 0.1 s of its picture cue. Loudness about -16 LUFS.

## Work loop
1. Timeline and all 13 shots rough first, so a full 45 s render exists early. Then improve the weakest shots.
2. Check your own work with stills and contact sheets (`node $FILMKIT_HOME/filmkit/canvas/render.js --project film
   --still s.jpg --t T`, `--sheet`, `--shot ID`), looking at them, not only at numbers.
3. Render with `bash film/render.sh`, mux with the kit's finish step, final file `film/out/astra62.mp4`.

## Done
- `film/out/astra62.mp4` (1920x1080, 30 fps, 45.0 s, with audio).
- `film/out/sheet.jpg`: a contact sheet, one frame every 2 s.
- `NOTES.md` in this folder: what you built shot by shot, which checks above you measured and their numbers, known
  faults, and how long it took.
