// Shot K: a calm dusk lake opened by the lantern's light. Horizon fixed at 37.1% from the top (matches art r5a).
uniform vec2 uC;        // lantern centre, frame units (height = 1, origin centre, y up)
uniform float uOpen;    // 0..1 clouds parting
uniform float uRain;    // 1..0 rain density
uniform float uDolly;   // metres travelled forward
uniform float uLit;     // lantern light strength
uniform float uTail;    // 0..1 settle toward the plate
const float HOR = 0.129;     // horizon height above frame centre (0.5 - 0.371)
const float CAMH = 1.2;
float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float cloudDensity(vec3 q, float cover) {
    float d = fbm(q.xz * 0.22, 5);
    d = d * 0.5 + 0.5;
    return smoothstep(cover, cover + 0.30, d);
}
// sky colour for a view ray: atmosphere scatter plus a cloud slab marched with volumeStep
vec3 skyCol(vec3 rd, vec3 sunDir, int steps, float open) {
    vec3 base = atmosphereSky(rd, sunDir, 0.1, 26.0);
    base = max(base, vec3(0.0));
    float up = max(rd.y, 0.012);
    // dusk warmth: pink horizon, violet zenith
    vec3 warm = mix(vec3(1.0, 0.40, 0.16), vec3(0.42, 0.13, 0.28), smoothstep(0.0, 0.40, rd.y));
    warm = mix(warm, vec3(0.035, 0.03, 0.15), smoothstep(0.22, 0.85, rd.y));
    base = base * 0.05 + warm * 0.95;
    vec3 rad = vec3(0.0), T = vec3(1.0);
    float y0 = 1.6, y1 = 2.6;
    float t0 = y0 / up, t1 = y1 / up, ds = (t1 - t0) / float(steps);
    for (int i = 0; i < 12; i++) {
        if (i >= steps) break;
        float t = t0 + (float(i) + 0.5) * ds;
        vec3 q = rd * t + vec3(uDolly * 0.0, 0.0, uDolly * 0.12 + uTime * 0.05);
        // parting: a clear gap above the lantern grows with uOpen
        float gap = smoothstep(0.28 + 0.38 * open, 0.0, length(vec2(rd.x * 1.5 - uC.x, rd.y - 0.35)) * 1.0);
        float cover = 0.36 + 0.20 * (1.0 - open) - 0.34 * gap * open;
        float dens = cloudDensity(q, cover);
        float hh = (float(i) + 0.5) / float(steps);
        vec3 lit = mix(vec3(0.10, 0.06, 0.20), vec3(1.0, 0.45, 0.28), hh * hh) * (0.7 + 1.5 * phaseHG(dot(rd, sunDir), 0.6) * 3.0);
        volumeStep(rad, T, vec3(dens * 2.6), lit * dens * 2.6, 0.5);
    }
    // aurora ribbons, seen through the parting (and in the reflection)
    float hh2 = rd.y / max(rd.z, 0.2), ax = rd.x / max(rd.z, 0.2) * 1.3;
    float cur = fbm(vec2(ax * 1.1 + uTime * 0.06, 3.0), 3) * 0.5 + 0.5;
    float ctr = 0.15 + 0.04 * sin(ax * 2.2 + uTime * 0.35) + 0.07 * cur;
    float rib = exp(-pow((hh2 - ctr) / 0.060, 2.0));
    float rays = pow(fbm(vec2(ax * 13.0, uTime * 0.12), 3) * 0.5 + 0.5, 2.0);
    vec3 au = mix(vec3(0.10, 0.95, 0.55), vec3(0.80, 0.28, 0.95), smoothstep(0.10, 0.26, hh2));
    base = mix(base, au * 0.85, clamp(rib * (0.30 + 0.9 * rays) * 0.62 * smoothstep(0.1, 0.9, open), 0.0, 0.7) * T.g);
    return base * T + rad;
}

void mainImage(out vec4 c, in vec2 xy) {
    vec2 p = (xy - 0.5 * uResolution) / uResolution.y;
    float focal = 1.0;
    vec3 rd = normalize(vec3(p.x, p.y - HOR, focal));
    vec3 sunDir = normalize(vec3(0.0, 0.03, 1.0));
    vec3 col;
    if (p.y >= HOR) {
        col = skyCol(rd, sunDir, 10, uOpen);
        // far hills along the horizon, fixed in frame
        float ridge = 0.020 + 0.030 * (fbm(vec2(p.x * 2.2 + 3.0, 1.0), 4) * 0.5 + 0.5) + 0.02 * smoothstep(0.3, 0.9, abs(p.x));
        float hm = smoothstep(ridge + 0.003, ridge - 0.003, p.y - HOR);
        col = mix(col, vec3(0.10, 0.10, 0.20) + col * 0.15, hm);
    } else {
        float tw = CAMH / max(-rd.y, 0.002);                 // distance along the ray to the water plane
        vec3 pos = rd * tw; pos.z += uDolly;
        float fp = tw * (1.0 / 1350.0) * 1.2;                // footprint of one pixel on the water
        vec2 xz = pos.xz;
        vec4 w = vec4(0.0);
        w += waterWaveD(xz, uTime, vec2(0.3, 1.0), 2.2, 0.030, 4.0, fp);
        w += waterWaveD(xz, uTime, vec2(-0.5, 1.0), 1.3, 0.016, 4.0, fp);
        w += waterWaveD(xz, uTime, vec2(0.9, 0.6), 0.7, 0.005, 4.0, fp);
        w += waterWaveD(xz, uTime, vec2(-0.8, -0.4), 0.38, 0.0025, 4.0, fp);
        float dz = CAMH / max(-(uC.y - HOR), 0.002);
        vec3 L = vec3(uC.x * dz, 0.28, dz + uDolly);
        // ripples spreading from the lantern, rain rings, both as extra slope
        vec2 dv = pos.xz - L.xz; float dd = length(dv) + 1e-3;
        float rp = 0.010 * exp(-dd * 0.28) * smoothstep(0.0, 0.5, dd);
        vec2 gr = dv / dd * rp * 13.0 * cos(dd * 13.0 - uTime * 4.2);
        float ringHi = 0.0;
        for (int k = 0; k < 3; k++) {
            float sc = k == 0 ? 0.8 : (k == 1 ? 1.5 : 2.7);
            vec2 q = pos.xz * sc + float(k) * 7.3, cell = floor(q), f = fract(q) - 0.5;
            float h1 = h21(cell + float(k)), ph = fract(uTime * (0.45 + 0.4 * h1) + h21(cell.yx));
            vec2 ctr = (vec2(h21(cell + 3.1), h21(cell + 9.7)) - 0.5) * 0.5;
            vec2 df = f - ctr; float dr = length(df) + 1e-3, rad = ph * 0.42;
            float live = step(h1, 0.35 + 0.65 * uRain) * (1.0 - ph) * smoothstep(120.0, 25.0, tw);
            float rg = exp(-pow((dr - rad) * 26.0, 2.0)) * live;
            gr += df / dr * rg * 0.55 * (0.4 + 0.6 * uRain);
            ringHi += rg;
        }
        vec3 n = normalize(vec3(-w.y + gr.x, 1.0, -w.z + gr.y));
        vec3 R = reflect(rd, n); R.y = abs(R.y);
        vec3 refl = skyCol(R, sunDir, 5, uOpen);
        float fr = fresnelDielectric(clamp(dot(n, -rd), 0.0, 1.0), 1.0, 1.333);
        vec3 deep = vec3(0.03, 0.06, 0.11), shallow = vec3(0.06, 0.13, 0.19);
        vec3 body = mix(deep, shallow, 0.5 + 6.0 * w.x);
        col = mix(body, refl, clamp(fr * 0.9 + 0.04, 0.0, 1.0));
        // lantern light on the water: it sits at (uC) on the surface; glint = reflected ray toward a point light just above it
        vec3 toL = L - pos; float dl = length(toL); toL /= dl;
        float spec = pow(max(dot(reflect(rd, n), toL), 0.0), 900.0 + 400.0 * tw);
        col += vec3(1.0, 0.58, 0.22) * spec * 9.0 * uLit / (1.0 + 0.01 * dl * dl);
        // wide warm pool, softer than a streak and broken by the ripples
        float pool = exp(-length(vec2(pos.x - L.x, (pos.z - L.z) * 0.55)) * 0.55);
        col += vec3(1.0, 0.50, 0.18) * pool * max(0.25, 0.8 + 14.0 * w.x) * 0.38 * uLit;
        // refraction: warm light under the surface, bent by the slope; caustic net on top
        vec3 rr = refract(rd, n, 1.0 / 1.333);
        vec2 rq = pos.xz + rr.xz * 0.9;
        float under = exp(-length(vec2(rq.x - L.x, (rq.y - L.z) * 0.6)) * 0.55);
        col += vec3(1.0, 0.45, 0.14) * under * (1.0 - fr) * 0.18 * uLit;
        vec2 cq = pos.xz * 1.1;
        for (int i = 0; i < 3; i++) cq += vec2(sin(cq.y * 1.7 + uTime * 0.8 + float(i)), cos(cq.x * 1.4 - uTime * 0.6)) * 0.55;
        float cau = exp(-abs(sin(cq.x * 1.6) + sin(cq.y * 1.6)) * 2.6);
        col += vec3(1.0, 0.72, 0.38) * cau * pool * 0.30 * uLit;
        col += vec3(0.9, 0.95, 1.0) * ringHi * 0.28 * (0.4 + uRain);
        // haze toward the horizon
        col = mix(col, vec3(0.80, 0.50, 0.58) * 0.9, (1.0 - exp(-tw * 0.020)) * 0.40);
    }
    // volumetric glow: analytic in-scatter of a point light along the view ray, broken up by drifting mist
    {
        float dzv = CAMH / max(-(uC.y - HOR), 0.002);
        vec3 Lc = vec3(uC.x * dzv, -CAMH + 0.45, dzv);
        float tc = dot(Lc, rd), dm = max(length(Lc - rd * tc), 0.05);
        float sc2 = (atan((60.0 - tc) / dm) + atan(tc / dm)) / dm;
        float mist = 0.65 + 0.7 * (fbm(vec2(p.x * 3.0 + uTime * 0.08, p.y * 3.0 - uTime * 0.05), 3) * 0.5 + 0.5);
        col += vec3(1.0, 0.52, 0.18) * sc2 * 0.007 * mist * uLit * (0.8 + 0.2 * phaseHG(dot(rd, normalize(Lc)), 0.5) * 4.0);
        // god-rays fanning from the lantern through the gap
        vec2 dp = p - uC - vec2(0.0, 0.06); float rr2 = length(dp), an = atan(dp.y, dp.x);
        float rays = pow(fbm(vec2(an * 6.0, uTime * 0.07), 3) * 0.5 + 0.5, 3.0);
        col += vec3(1.0, 0.62, 0.30) * rays * exp(-rr2 * 2.2) * 0.14 * uLit * smoothstep(0.0, 0.5, uOpen + 0.3);
    }
    // glow of the lantern in the air
    float r = length(p - uC);
    col += vec3(1.0, 0.55, 0.2) * uLit * (0.30 * exp(-r * 5.0) + 0.12 * exp(-r * 1.6)) * (0.94 + 0.06 * sin(uTime * 7.0) * sin(uTime * 3.1));
    // rain, thinning out
    float rn = 0.0;
    for (int k = 0; k < 2; k++) {
        float sc = k == 0 ? 1.0 : 1.7;
        vec2 q = vec2(p.x * 70.0 * sc, p.y * 10.0 * sc + uTime * 22.0 * sc);
        q.x += q.y * 0.10;
        vec2 cell = floor(q), f = fract(q);
        float hh = h21(cell + float(k) * 17.0);
        float on = step(hh, uRain * 0.20) * smoothstep(0.1, 0.0, abs(f.x - fract(hh * 7.31))) * smoothstep(0.0, 0.5, f.y) * (1.0 - f.y);
        rn += on;
    }
    col += vec3(0.75, 0.78, 0.9) * rn * 0.35 * (0.5 + uRain);
    col *= mix(1.0, 0.82, uRain * 0.5);
    col = tonemapNeutral(col * 1.1);
    col = pow(max(col, vec3(0.0)), vec3(0.4545));
    c = vec4(col, 1.0);
}
