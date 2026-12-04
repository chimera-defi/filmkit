// storm wall: warped fbm density, light from a gap low in the frame (forward scatter), beer-powder on the dark side
float dens(vec2 p) {
    vec2 q, r;
    float w = warpedFbm(p, 1.2, 5, q, r) * 0.5 + 0.5;
    float b = fbm(p * 0.7 + 3.0, 4) * 0.5 + 0.5;
    return clamp((w * 0.7 + b * 0.4 - 0.35) * 2.0, 0.0, 1.0);
}
void mainImage(out vec4 c, in vec2 xy) {
    vec2 uv = xy / uResolution;            // y up: uv.y = 0 is the bottom of the storm region (the seam)
    vec2 p = vec2(uv.x * 1.3, uv.y * 1.6) * 2.6;
    float d = dens(p);
    float d2 = dens(p + vec2(0.1, -0.35));          // light comes from below the wall: lit rims face down
    float optical = max(d2 - d, 0.0) * 5.0 + d * 0.8;
    float lit = beerPowder(optical) * 0.7 + phaseHG(0.6, 0.6) * 0.6 * (1.0 - d);
    float top = smoothstep(0.1, 1.0, uv.y);
    float v = (0.16 + 0.55 * clamp(lit, 0.0, 1.0)) * (0.35 + 0.9 * d) * mix(1.0, 0.5, top);
    c = vec4(vec3(clamp(v, 0.0, 1.0)), 1.0);
}
