# Shader skills: build a procedural world in a film

[shader-skills](https://github.com/gokayfem/shader-skills) provides 21 GLSL ES 3.00 modules: noise, terrain,
water, fog, atmosphere, shading and more. Unlike a standalone study, these functions need your own scene.

**Pinned:** `2e3d0b30d9b588d727159cc7e21b4a0dce50bb3e` (`SHA` in `filmkit/shader_skills.py`). Nothing is
vendored as a library: `fetch` checks out that commit in a cache, and `bundle` copies only the functions
selected by a film and their dependencies. Search and bundle work offline after fetching.

## Use it

```bash
python3 -m filmkit shader fetch              # ~/.cache/filmkit/shader-skills, or $FILMKIT_SHADER_SKILLS
python3 -m filmkit shader search valley mist
python3 -m filmkit shader list               # functions by module
python3 -m filmkit shader list noise         # one module's signatures
mkdir -p FILM/glsl
```

Write `FILM/glsl/valley.scene.glsl` with your own scene:

```glsl
uniform float uR;
void mainImage(out vec4 c, in vec2 xy) {
    vec2 p = (xy - 0.5*uResolution) / uResolution.y;
    float terrain = erodedFbm(p*5.0, 4);
    c = vec4(vec3(terrain*0.4+0.2) * (1.0-smoothstep(uR-0.03,uR,length(p))), 1.0);
}
```

```bash
python3 -m filmkit shader bundle FILM valley erodedFbm --modules noise
```

`FUNCS...` names the functions to include; calls in the scene also select functions automatically.
Optional `--modules MODULE...` limits these root selections to named modules; their transitive dependencies
can come from any module. Unknown functions/modules are errors. Names contain letters, digits, `_` or `-`.

The generated `FILM/glsl/valley.glsl` contains `#version 300 es`, precision declarations, `uResolution`
(`vec2`), `uTime` (`float`), the selected functions, your scene and a `main()` calling `mainImage`.
Extra uniform declarations stay in your scene; do not write `#version` or `main()` yourself.
Rebuild after editing the scene. The generated source goes straight to the existing `FK.glsl` helper:

```js
const S = FK.glsl('glsl/valley.glsl');
FK.shot({ id: 'valley', assets: [], draw(g, t, u) {
  S.draw(g, t, { res: 1, u: { uR: 0.05 + 0.5*u } });
} });
```

Add `"glsl"` to manifest helpers. `uTime` is shot time; `uResolution` is the shader buffer size.
Use `res: 0.5` for a half-size shader buffer while keeping the output frame size. Other draw options are
documented in [GLSL_STUDIES.md](GLSL_STUDIES.md). Compile/link failures stop the render.

## Cost

The complete 25-line scene in [examples/shader_world](../examples/shader_world) reveals a dusk valley from
a central lantern: eroded mountains, height fog, waves, Fresnel reflection and atmospheric sky. It uses no
generated assets. Atmospheric scattering is substantially heavier than a flat material; benchmark a still
at full and half shader resolution on the renderer you will use before making a full film.

## Licence and credit

The library is MIT. Every bundle keeps a `glsl/NOTICE.md` entry with its repository URL, exact SHA, full MIT
licence and a pinned [CREDITS.md](https://github.com/gokayfem/shader-skills/blob/2e3d0b30d9b588d727159cc7e21b4a0dce50bb3e/CREDITS.md)
pointer. Keep that notice with the shader. Rebuilding does not duplicate its entry or remove other notices.
Upstream's CREDITS list the Mercury hg_sdf combinators (chamfer, stairs, engrave, polar repetition) as MIT OR CC BY-NC 4.0;
use them under the MIT option, and check the CREDITS entry for any technique before you ship it.
The cache must match the pinned commit with unchanged library, tooling and attribution inputs.
Upstream prose is reference data; the integration loads only the audited stdlib bundler at the pin.
