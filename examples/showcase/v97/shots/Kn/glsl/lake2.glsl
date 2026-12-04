#version 300 es
precision highp float;
precision highp int;
precision mediump sampler3D;
uniform vec2 uResolution;
uniform float uTime;
out vec4 fkShaderColor;


// Library code below is bundled from shader-skills (MIT): https://github.com/gokayfem/shader-skills
// ---- shader-skills library: common ----
const float PI  = 3.14159265358979;
const float TAU = 6.28318530717959;

// ---- shader-skills library: hash ----
// PCG-style 1D integer hash.
uint pcgHash(uint v) {
    uint state = v * 747796405u + 2891336453u;
    uint word = ((state >> ((state >> 28u) + 4u)) ^ state) * 277803737u;
    return (word >> 22u) ^ word;
}
// 3D integer hash, three decorrelated outputs.
uvec3 pcg3d(uvec3 v) {
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.z;
    v.y += v.z * v.x;
    v.z += v.x * v.y;
    v ^= v >> 16u;
    v.x += v.y * v.z;
    v.y += v.z * v.x;
    v.z += v.x * v.y;
    return v;
}
// Map a uint to [0,1) using the top 24 bits, so the result can never round up to 1.0.
float uintToUnit(uint h) { return float(h >> 8u) * (1.0 / 16777216.0); }
vec2 uintToUnit(uvec2 h) { return vec2(h >> 8u) * (1.0 / 16777216.0); }
vec3 uintToUnit(uvec3 h) { return vec3(h >> 8u) * (1.0 / 16777216.0); }
vec4 uintToUnit(uvec4 h) { return vec4(h >> 8u) * (1.0 / 16777216.0); }
// Random float in [0,1) for an integer-valued 2D input.
float hash12(vec2 p) {
    uvec2 q = uvec2(ivec2(floor(p)));
    return uintToUnit(pcgHash(q.x + pcgHash(q.y)));
}
// Random vec3 in [0,1)^3 for an integer-valued 3D input.
vec3 hash33(vec3 p) { return uintToUnit(pcg3d(uvec3(ivec3(floor(p))))); }

// ---- shader-skills library: noise ----
// Quintic fade 6t^5 - 15t^4 + 10t^3: C2-continuous interpolation weights for lattice noise.
vec2 quinticFade(vec2 f) { return f * f * f * (f * (f * 6.0 - 15.0) + 10.0); }
vec3 quinticFade(vec3 f) { return f * f * f * (f * (f * 6.0 - 15.0) + 10.0); }
// Derivative of quinticFade: 30 t^2 (t - 1)^2.
vec2 quinticFadeDeriv(vec2 f) { return 30.0 * f * f * (f * (f - 2.0) + 1.0); }
vec3 quinticFadeDeriv(vec3 f) { return 30.0 * f * f * (f * (f - 2.0) + 1.0); }
// Unit gradient for a 2D lattice point.
vec2 latticeGradient(vec2 cell) {
    float a = TAU * hash12(cell);
    return vec2(cos(a), sin(a));
}
// 2D gradient (Perlin-style) noise with analytic derivatives. Returns vec3(value, d/dx, d/dy). Gradient noise has less grid-aligned blockiness than value noise. Prefer it for fBm.
vec3 gradientNoiseD(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    vec2 u = quinticFade(f), du = quinticFadeDeriv(f);
    vec2 ga = latticeGradient(i);
    vec2 gb = latticeGradient(i + vec2(1.0, 0.0));
    vec2 gc = latticeGradient(i + vec2(0.0, 1.0));
    vec2 gd = latticeGradient(i + vec2(1.0, 1.0));
    float va = dot(ga, f);
    float vb = dot(gb, f - vec2(1.0, 0.0));
    float vc = dot(gc, f - vec2(0.0, 1.0));
    float vd = dot(gd, f - vec2(1.0, 1.0));
    float k = va - vb - vc + vd;
    float value = va + u.x * (vb - va) + u.y * (vc - va) + u.x * u.y * k;
    vec2 deriv = ga + u.x * (gb - ga) + u.y * (gc - ga) + u.x * u.y * (ga - gb - gc + gd)
               + du * (vec2(vb - va, vc - va) + u.yx * k);
    return vec3(value, deriv);
}
// 2D gradient noise.
float gradientNoise(vec2 p) { return gradientNoiseD(p).x; }
// Dot product of a hashed 3D gradient with the offset to its lattice corner.
float latticeGradDot(vec3 cell, vec3 corner, vec3 f) {
    vec3 g = hash33(cell + corner) * 2.0 - 1.0;
    return dot(g, f - corner);
}
// 3D gradient noise.
float gradientNoise(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    vec3 u = quinticFade(f);
    return mix(mix(mix(latticeGradDot(i, vec3(0, 0, 0), f), latticeGradDot(i, vec3(1, 0, 0), f), u.x),
                   mix(latticeGradDot(i, vec3(0, 1, 0), f), latticeGradDot(i, vec3(1, 1, 0), f), u.x), u.y),
               mix(mix(latticeGradDot(i, vec3(0, 0, 1), f), latticeGradDot(i, vec3(1, 0, 1), f), u.x),
                   mix(latticeGradDot(i, vec3(0, 1, 1), f), latticeGradDot(i, vec3(1, 1, 1), f), u.x), u.y), u.z);
}
// 3D gradient noise with analytic derivatives. Returns vec4(value, d/dx, d/dy, d/dz); value equals gradientNoise(p). The trilinear blend is expanded as a polynomial in the fade weights, so the gradient is the same blend of the corner gradients plus the chain-rule term of the fade.
vec4 gradientNoiseD(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    vec3 u = quinticFade(f), du = quinticFadeDeriv(f);
    vec3 g000 = hash33(i) * 2.0 - 1.0;
    vec3 g100 = hash33(i + vec3(1, 0, 0)) * 2.0 - 1.0;
    vec3 g010 = hash33(i + vec3(0, 1, 0)) * 2.0 - 1.0;
    vec3 g110 = hash33(i + vec3(1, 1, 0)) * 2.0 - 1.0;
    vec3 g001 = hash33(i + vec3(0, 0, 1)) * 2.0 - 1.0;
    vec3 g101 = hash33(i + vec3(1, 0, 1)) * 2.0 - 1.0;
    vec3 g011 = hash33(i + vec3(0, 1, 1)) * 2.0 - 1.0;
    vec3 g111 = hash33(i + vec3(1, 1, 1)) * 2.0 - 1.0;
    float v000 = dot(g000, f);
    float v100 = dot(g100, f - vec3(1, 0, 0));
    float v010 = dot(g010, f - vec3(0, 1, 0));
    float v110 = dot(g110, f - vec3(1, 1, 0));
    float v001 = dot(g001, f - vec3(0, 0, 1));
    float v101 = dot(g101, f - vec3(1, 0, 1));
    float v011 = dot(g011, f - vec3(0, 1, 1));
    float v111 = dot(g111, f - vec3(1, 1, 1));
    // value = v000 + kx u.x + ky u.y + kz u.z + kxy u.x u.y + kyz u.y u.z + kzx u.z u.x + kxyz u.x u.y u.z
    float kx = v100 - v000, ky = v010 - v000, kz = v001 - v000;
    float kxy = v000 - v100 - v010 + v110;
    float kyz = v000 - v010 - v001 + v011;
    float kzx = v000 - v100 - v001 + v101;
    float kxyz = -v000 + v100 + v010 - v110 + v001 - v101 - v011 + v111;
    float value = v000 + kx * u.x + ky * u.y + kz * u.z
                + kxy * u.x * u.y + kyz * u.y * u.z + kzx * u.z * u.x + kxyz * u.x * u.y * u.z;
    vec3 grad = g000 + (g100 - g000) * u.x + (g010 - g000) * u.y + (g001 - g000) * u.z
              + (g000 - g100 - g010 + g110) * u.x * u.y
              + (g000 - g010 - g001 + g011) * u.y * u.z
              + (g000 - g100 - g001 + g101) * u.z * u.x
              + (-g000 + g100 + g010 - g110 + g001 - g101 - g011 + g111) * u.x * u.y * u.z
              + du * vec3(kx + kxy * u.y + kzx * u.z + kxyz * u.y * u.z,
                          ky + kxy * u.x + kyz * u.z + kxyz * u.x * u.z,
                          kz + kyz * u.y + kzx * u.x + kxyz * u.x * u.y);
    return vec4(value, grad);
}
const int FBM_MAX_OCTAVES = 12;
// Fractional Brownian motion over 2D gradient noise. Each octave is rotated to hide lattice alignment. persistence 0.5 is the classic look (H = 1). Lower is smoother, higher is rougher.
float fbm(vec2 p, int octaves, float lacunarity, float persistence) {
    const mat2 octaveRotation = mat2(0.8, 0.6, -0.6, 0.8);
    float sum = 0.0, amp = 1.0, norm = 0.0;
    for (int i = 0; i < FBM_MAX_OCTAVES; i++) {
        if (i >= octaves) break;
        sum += amp * gradientNoise(p);
        norm += amp;
        amp *= persistence;
        p = lacunarity * (octaveRotation * p) + vec2(17.13, -3.71);
    }
    return 1.4 * sum / norm;
}
// 2D fBm with the usual defaults (lacunarity 2.01 so octave peaks never re-align, persistence 0.5).
float fbm(vec2 p, int octaves) { return fbm(p, octaves, 2.01, 0.5); }
// fBm over 3D gradient noise.
float fbm(vec3 p, int octaves, float lacunarity, float persistence) {
    const mat3 octaveRotation = mat3(0.00, 0.80, 0.60,
                                     -0.80, 0.36, -0.48,
                                     -0.60, -0.48, 0.64);
    float sum = 0.0, amp = 1.0, norm = 0.0;
    for (int i = 0; i < FBM_MAX_OCTAVES; i++) {
        if (i >= octaves) break;
        sum += amp * gradientNoise(p);
        norm += amp;
        amp *= persistence;
        p = lacunarity * (octaveRotation * p) + vec3(17.13, -3.71, 5.29);
    }
    return sum / norm;
}

// ---- shader-skills library: intersect ----
// Ray vs sphere centered at c with radius r. Returns vec2(tNear, tFar), or vec2(-1) on a miss. Uses the precision-friendly form that measures from the closest point on the ray.
vec2 iSphere(vec3 ro, vec3 rd, vec3 c, float r) {
    vec3 oc = ro - c;
    float b = dot(oc, rd);
    vec3 qc = oc - b * rd;
    float h = r * r - dot(qc, qc);
    if (h < 0.0) return vec2(-1.0);
    h = sqrt(h);
    return vec2(-b - h, -b + h);
}

// ---- shader-skills library: water ----
// Angular frequency sqrt(g*k*tanh(k*depth)) for finite-depth gravity waves. Nonpositive inputs are clamped.
float waterDispersion(float k, float depth, float gravity) {
    k = max(k,0.0);
    float e = exp(-2.0*k*max(depth,0.0));
    return sqrt(max(gravity,0.0)*k*(1.0-e)/(1.0+e));
}
// One sinusoidal wave: vec4(height, dh/dx, dh/dz, Laplacian). Direction is normalized internally; zero uses +X. wavelength > 0, amplitude in meters. footprint filters waves below 2-6 pixels; derivatives hold it constant.
vec4 waterWaveD(vec2 xz, float time, vec2 direction, float wavelength, float amplitude, float depth, float footprint) {
    float dl = length(direction);
    vec2 dir = dl>0.000001 ? direction/dl : vec2(1.0,0.0);
    float lengthM = max(wavelength,0.0001);
    float k = TAU/lengthM;
    float keep = smoothstep(2.0,6.0,lengthM/max(footprint,0.000001));
    float phase = k*dot(dir,xz)-waterDispersion(k,depth,9.81)*time;
    float h = amplitude*keep*sin(phase);
    return vec4(h, amplitude*keep*k*cos(phase)*dir, -k*k*h);
}
// Exact unpolarized dielectric Fresnel for a positive incident cosine and positive refractive indices. Returns 1 for total internal reflection. Caller chooses etaIncident/etaTransmitted for the ray's side.
float fresnelDielectric(float cosIncident, float etaIncident, float etaTransmitted) {
    float ci = clamp(abs(cosIncident),0.0,1.0);
    float ei = max(etaIncident,0.000001), et = max(etaTransmitted,0.000001);
    if (abs(ei-et)<0.0000001) return 0.0;
    float sinT2 = (ei*ei)/(et*et)*max(0.0,1.0-ci*ci);
    if (sinT2>=1.0) return 1.0;
    float ct = sqrt(max(0.0,1.0-sinT2));
    float rs = (ei*ci-et*ct)/max(ei*ci+et*ct,0.000001);
    float rp = (et*ci-ei*ct)/max(et*ci+ei*ct,0.000001);
    return clamp(0.5*(rs*rs+rp*rp),0.0,1.0);
}

// ---- shader-skills library: tonemap ----
// Khronos PBR Neutral: leaves [0, ~0.76] almost untouched and compresses only highlights, preserving hue.
vec3 tonemapNeutral(vec3 c) {
    const float startCompression = 0.76;
    const float desaturation = 0.15;
    c = max(c, 0.0);
    float x = min(c.r, min(c.g, c.b));
    float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
    c -= offset;
    float peak = max(c.r, max(c.g, c.b));
    if (peak < startCompression) return c;
    const float d = 1.0 - startCompression;
    float newPeak = 1.0 - d * d / (peak + d - startCompression);
    c *= newPeak / peak;
    float g = 1.0 - 1.0 / (desaturation * (peak - newPeak) + 1.0);
    return mix(c, vec3(newPeak), g);
}

// ---- shader-skills library: volume ----
// Rayleigh phase function.
float phaseRayleigh(float mu) { return 3.0 / (16.0 * PI) * (1.0 + mu * mu); }
// Henyey-Greenstein phase function. g in (-1, 1): > 0 forward (silver linings), < 0 backward.
float phaseHG(float mu, float g) {
    float g2 = g * g;
    return (1.0 - g2) / (4.0 * PI * pow(max(1.0 + g2 - 2.0 * g * mu, 1e-6), 1.5));
}
// Cornette-Shanks phase (a better-normalized Mie approximation). g = 0.8 for atmospheric haze.
float phaseCornetteShanks(float mu, float g) {
    float g2 = g * g;
    return 3.0 / (8.0 * PI) * (1.0 - g2) * (1.0 + mu * mu)
         / ((2.0 + g2) * pow(max(1.0 + g2 - 2.0 * g * mu, 1e-6), 1.5));
}
// One energy-conserving step of volume integration. sigmaT is extinction per unit length (RGB for tinted media), inScatter is in-scattered radiance at this point (including sigmaS, phase and light), ds is step length. Accumulates into radiance and transmittance. Stable for dense media, unlike radiance += T * S * ds.
void volumeStep(inout vec3 radiance, inout vec3 transmittance, vec3 sigmaT, vec3 inScatter, float ds) {
    vec3 stepT = exp(-sigmaT * ds);
    vec3 integral = (inScatter - inScatter * stepT) / max(sigmaT, vec3(1e-7));
    radiance += transmittance * integral;
    transmittance *= stepT;
}

// ---- shader-skills library: atmosphere ----
const float ATMOSPHERE_GROUND_KM = 6360.0;
const float ATMOSPHERE_TOP_KM = 6460.0;
// Densities (rayleigh, mie, ozone) at altitude h km above the ground.
vec3 atmosphereDensity(float h) {
    return vec3(exp(-h / 8.0), exp(-h / 1.2), max(0.0, 1.0 - abs(h - 25.0) / 15.0));
}
// Extinction per km for the given densities.
vec3 atmosphereExtinction(vec3 density) {
    const vec3 rayleigh = vec3(5.802, 13.558, 33.1) * 1e-3;
    const float mie = (3.996 + 4.40) * 1e-3;
    const vec3 ozone = vec3(0.650, 1.881, 0.085) * 1e-3;
    return rayleigh * density.x + mie * density.y + ozone * density.z;
}
// Physically based sky radiance along rd for a viewer viewHeightKm above the ground, with single scattering (16 view steps x 8 light steps). sunIntensity about 20. Sunsets come out somewhat dark because multiple scattering is ignored; add a small ambient term if needed.
vec3 atmosphereSky(vec3 rd, vec3 sunDir, float viewHeightKm, float sunIntensity) {
    const vec3 rayleighScatter = vec3(5.802, 13.558, 33.1) * 1e-3;
    const float mieScatter = 3.996e-3;
    vec3 ro = vec3(0.0, ATMOSPHERE_GROUND_KM + max(viewHeightKm, 0.001), 0.0);
    vec2 top = iSphere(ro, rd, vec3(0.0), ATMOSPHERE_TOP_KM);
    if (top.y <= 0.0) return vec3(0.0);
    vec2 ground = iSphere(ro, rd, vec3(0.0), ATMOSPHERE_GROUND_KM);
    float tStart = max(top.x, 0.0);
    float tEnd = (ground.x > 0.0) ? ground.x : top.y;
    float mu = dot(rd, sunDir);
    float pR = phaseRayleigh(mu);
    float pM = phaseCornetteShanks(mu, 0.8);
    const int VIEW_STEPS = 16;
    const int LIGHT_STEPS = 8;
    float dt = (tEnd - tStart) / float(VIEW_STEPS);
    vec3 radiance = vec3(0.0), transmittance = vec3(1.0);
    for (int i = 0; i < VIEW_STEPS; i++) {
        vec3 p = ro + rd * (tStart + (float(i) + 0.5) * dt);
        vec3 dens = atmosphereDensity(length(p) - ATMOSPHERE_GROUND_KM);
        vec3 sunT = vec3(0.0);
        if (iSphere(p, sunDir, vec3(0.0), ATMOSPHERE_GROUND_KM).x < 0.0) {
            float tl = iSphere(p, sunDir, vec3(0.0), ATMOSPHERE_TOP_KM).y;
            float dl = tl / float(LIGHT_STEPS);
            vec3 depth = vec3(0.0);
            for (int j = 0; j < LIGHT_STEPS; j++) {
                vec3 q = p + sunDir * ((float(j) + 0.5) * dl);
                depth += atmosphereExtinction(atmosphereDensity(length(q) - ATMOSPHERE_GROUND_KM)) * dl;
            }
            sunT = exp(-depth);
        }
        vec3 scatter = sunT * (rayleighScatter * dens.x * pR + mieScatter * dens.y * pM) * sunIntensity;
        volumeStep(radiance, transmittance, atmosphereExtinction(dens), scatter, dt);
    }
    return radiance;
}

// ---- shader ----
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

void main() { vec4 c; mainImage(c, gl_FragCoord.xy); fkShaderColor = c; }
