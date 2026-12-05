// Psychedelic lantern: paper ribs as polar slices, marbled colour flowing inside, hue cycling, pulse on the beat (96 bpm).
uniform float uHue;     // hue offset, radians
uniform float uRoll;    // slow roll, radians
uniform float uCalm;    // 0 = full warp, 1 = calm and warm
vec3 lch(float L, float C, float h) { return pow(max(oklchToLinearSrgb(vec3(L, C, h)), vec3(0.0)), vec3(0.4545)); }
vec3 marble(vec2 q, float t, float k, float hue, float L, float C) {
    vec2 w, v;
    q += 0.35 * curlNoise(q * 0.9 + t * 0.15);
    float f = warpedFbm(q + vec2(0.0, t * 0.12), k, 4, w, v);
    float h = hue + 2.4 * f + 1.6 * length(w) + 1.1 * v.x;
    float band = 0.5 + 0.5 * sin(9.0 * f + 3.0 * length(v) + t * 0.4);
    return lch(L + 0.10 * band, C * (0.8 + 0.4 * band), h);
}
void mainImage(out vec4 c, in vec2 xy) {
    vec2 p = (xy - 0.5 * uResolution) / uResolution.y;
    float ph = fract(uTime * 1.6), pulse = exp(-5.0 * ph) * (1.0 - 0.8 * uCalm);   // 15 frames per beat at 24 fps
    float cs = cos(uRoll), sn = sin(uRoll); p = mat2(cs, -sn, sn, cs) * p;
    float k = mix(2.4, 0.15, uCalm), t = uTime * mix(1.0, 0.25, uCalm), r0 = length(p);
    float tw = (1.0 - uCalm) * 0.9 * sin(uTime * 0.7);
    vec2 pt = mat2(cos(tw * r0), -sin(tw * r0), sin(tw * r0), cos(tw * r0)) * p;      // twist grows with radius
    // lantern body: an ellipse that fills the frame, a collar above and below
    float s = 1.0 + 0.035 * pulse;
    float body = sdEllipse(p / s, vec2(0.43, 0.46));
    float collar = max(abs(p.x) - 0.19 * s, abs(abs(p.y) - 0.47 * s) - 0.024);
    float d = min(body, collar);
    // outside: the marbled sky, bright but darker than the paper
    vec3 col = marble(p * 2.2 + 3.0, t * 0.7, k * 0.8, uHue + 2.2, 0.58, 0.16);
    col *= 0.85 + 0.25 * pulse;
    if (d < 0.0) {
        float n = 14.0;
        vec2 pe = pt / vec2(0.43, 0.46);                                           // polar slices of the ellipse: ribs meet at the poles
        float id = domPolarId(pt, n);
        float ang = atan(pt.y, pt.x), sec = TAU / n;
        float da = abs(mod(ang, sec) - sec * 0.5);                      // angle to the nearest slice boundary
        float rib = smoothstep(0.012, 0.0045, da * max(length(pe), 0.12) * 0.9);
        vec3 paper = marble(pt * 1.9 + id * 0.37, t, k, uHue + id * 0.22, 0.80 + 0.07 * pulse, 0.18);
        paper += 0.32 * exp(-r0 * 5.0) * (0.6 + 0.4 * pulse);                        // the flame inside
        vec3 ribc = lch(0.30, 0.09, uHue + 0.8);
        col = mix(paper, ribc, rib * 0.85);
        float edge = smoothstep(-0.010, 0.0, d);                                    // the dark paper edge
        col = mix(col, lch(0.22, 0.07, uHue + 0.6), edge);
    } else {
        col += lch(0.9, 0.12, uHue) * 0.5 * exp(-d * 14.0) * (0.5 + pulse);           // halo
    }
    col = mix(col, vec3(1.0, 0.62, 0.30) * (0.55 + 0.45 * exp(-r0 * 2.5)), uCalm * 0.45);
    c = vec4(clamp(col, 0.0, 1.0), 1.0);
}
