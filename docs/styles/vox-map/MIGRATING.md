# Moving a finished film off its shim

Early films carried a local `shots/vox.js` that wrapped the pack (flip, captions, credit, label, end card, nohead arrows, bigger crosses, their own piece kinds) and a `build_silent.py` that patched the build. Both still work against this kit unchanged. To drop them:

1. `shots/vox.js`: keep only the drawings of the film's own piece kinds, register them, then call the kit.
   ```js
   FK.vox_.pieces.boat = [400, 300, 200, 280, g => { /* grey art, as before */ }];   // [w, h, anchor x, anchor y, draw]
   FK.vox({ extras: true });
   ```
2. `story.json`: move the build settings in as fields. `pace` is required: it switches the model on, and `hold`, `tail`, `lang` are read only with it (e.g. `"pace": {"syl": .27, "comma": .2, "stop": .5, "beat": .9}`; Spanish: `"pace": {"syl": .215}` with `lang: "es"`). Also `label_size` if the film used a smaller label, and `cross_scale: 2.4` if it scaled its crosses (the kit default is 1). Cue forms such as `"word#2+6"` now work as they are.
3. Build with the plain `python3 -m filmkit.styles.vox_map.build FILM`. Delete `build_silent.py`.
4. Check: `timing.json`, `timeline.json` and `audio/events.json` must be byte-identical to the old build; render a few stills (flip, caption, end card) with each version and diff them.

Notes: a map `label` element stays on after its cue (as before). Registered pieces draw without the pack's splash and ignore `sad`/`swap_sad`. Film-only fields not listed in EXTRAS.md are ignored by the kit.
