# vox-map: the source brief, summarised

The vox-map pack started from a public post: a long prompt for a "Vox-style" map explainer, by an author who did not
sign it. It carried no licence, so we do not ship it. This page says in our words what it asked for. The post's link
was not recorded when the pack was built; if you know it, add it here.

What the brief asked for:

| part | the ask |
|---|---|
| set-up | ask for the voiceover and its script; with none, pitch three map stories and write a 25-35 s script, one sentence per beat; show the beat list and camera plan before rendering |
| look | one engraved paper map for the whole film, with collage pieces pinned to real places: halftone cut-outs, yellow paint, marker ink, paper tags and ransom-note letters |
| palette | four colours (paper board, ink, one yellow accent, beige sheets) and never a dark background |
| map | coast-parallel sea lines, hatched land, a cross-hatched featured region painted yellow on the word that names it, dashed borders, a graticule, one compass rose, engraved labels |
| motion | everything on twos; paper pieces boil every 8 frames and arrive with a slap, never a fade; nothing ever fully still |
| type | a typed title card with a figure tag, marker notes, typewriter tags, ransom letters; text only on paper |
| story shape | home region, pull out wide to both sides, causes as arrows, zoom to the event city with the big true number, a reaction beat, the next city, consequences as ink X marks, a final wide payoff |
| build | word timestamps from the voice (or silence detection), an equirectangular map with smoothed coasts and mip levels, a smoothstep camera stepped on twos, ink drawn in screen space, a paper texture over every frame, synthesised paper and marker sounds |
| rules | no invented facts, no real person's likeness, no logos or burned-in subtitles; say coastlines are approximate |

What we kept, what we think is wrong in it, and what the kit does instead: [NOTES.md](NOTES.md). The numbers the pack
uses (palette, line widths, timings) live in `filmkit/styles/vox_map/tokens.json`.
