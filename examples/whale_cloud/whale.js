// Procedural humpback for three.js: lofted body, two pectorals, dorsal fin, notched fluke. No downloaded model, no licence.
// Rest pose: nose +x, back +y, length 1. pose() bends/twists it in place; the shader gives wet skin, sun rim and cloud bounce.
import * as THREE from 'three';
const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// body half-girth along the length (u: 0 tail tip .. 1 nose), smooth via Catmull-Rom through hand-set points
const PROF = [[0, .004], [.05, .016], [.16, .034], [.34, .075], [.52, .108], [.64, .118], [.76, .108], [.88, .082], [.955, .05], [.99, .02], [1, 0]];
function girth(u) {
  let i = 0; while (i < PROF.length - 2 && u > PROF[i + 1][0]) i++;
  const p0 = PROF[Math.max(0, i - 1)][1], p1 = PROF[i][1], p2 = PROF[i + 1][1], p3 = PROF[Math.min(PROF.length - 1, i + 2)][1];
  const t = (u - PROF[i][0]) / (PROF[i + 1][0] - PROF[i][0]);
  return .5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t);
}
// generic loft: frame(u) -> {p, a, b} (centre and two unit axes), sec(u, phi) -> [da, db], col(u, phi) -> [r,g,b]
function loft(NU, NP, frame, sec, col) {
  const pos = new Float32Array(NU * NP * 3), rgb = new Float32Array(NU * NP * 3), idx = [];
  for (let i = 0; i < NU; i++) {
    const u = i / (NU - 1), f = frame(u);
    for (let j = 0; j < NP; j++) {
      const phi = j / NP * Math.PI * 2, [da, db] = sec(u, phi), o = (i * NP + j) * 3, c = col(u, phi);
      for (let k = 0; k < 3; k++) { pos[o + k] = f.p[k] + f.a[k] * da + f.b[k] * db; rgb[o + k] = c[k]; }
    }
  }
  for (let i = 0; i < NU - 1; i++) for (let j = 0; j < NP; j++) {
    const a = i * NP + j, b = i * NP + (j + 1) % NP, c = (i + 1) * NP + j, d = (i + 1) * NP + (j + 1) % NP;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(rgb, 3)); g.setIndex(idx);
  g.userData.rest = pos.slice(); return g;
}
const norm = v => { const l = Math.hypot(...v); return v.map(x => x / l); }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const DARK = [.075, .095, .125], CREAM = [.86, .8, .72];
const mix = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t);
function bodyGeo() {
  const NU = 150, NP = 96;
  const sec = (u, phi) => {
    const r = girth(u), s = Math.sin(phi), c = Math.cos(phi);
    let h = r * (s > 0 ? .9 : 1.0) * s, w = r * 1.06 * c;
    const bump = u > .82 ? .01 * r * Math.sin(u * 140 + phi * 3) * Math.sin(phi * 5 + u * 60) : 0;   // head tubercles
    if (s < -.15 && u > .3 && u < .93) h -= r * .03 * sm(.3, .4, u) * (1 - sm(.88, .93, u)) * Math.max(0, Math.cos(phi * 18)) * sm(-.15, -.6, s);   // ventral pleats
    return [h * (1 + bump * 5), w * (1 + bump * 5)];
  };
  const col = (u, phi) => {
    const s = Math.sin(phi), belly = sm(-.25, -.62, s) * sm(.3, .42, u) * (1 - sm(.93, .985, u));
    let c = mix(DARK, CREAM, belly * .92);
    if (s < -.15 && u > .3 && u < .93 && Math.cos(phi * 18) < -.55) c = mix(c, [.3, .3, .34], .22);   // pleat grooves
    const jaw = Math.exp(-Math.pow((phi - 3.4) / .09, 2)) * sm(.8, .86, u); c = mix(c, [.02, .02, .03], jaw * .8);        // mouth line
    const eye = Math.exp(-(Math.pow((u - .86) / .012, 2) + Math.pow((Math.abs(Math.cos(phi) * 1) - .85) / .12, 2) * (Math.sin(phi) > -.7 && Math.sin(phi) < -.1 ? 1 : 9)));
    return mix(c, [.01, .01, .012], Math.min(1, eye * .9));
  };
  return loft(NU, NP, u => ({ p: [u - .5, 0, 0], a: [0, 1, 0], b: [0, 0, 1] }), sec, col);
}
function flukeGeo() {                                   // horizontal, swept, trailing-edge notch
  const sec = (u, phi) => {
    const w = 2 * u - 1, aw = Math.abs(w), c = .064 * (1 - .62 * aw ** 1.2) + .006, t = .0105 * (1 - .65 * aw) + .002;
    let da = Math.cos(phi) * c; if (da < 0) da *= 1 - .5 * Math.exp(-((w / .14) ** 2));      // notch on trailing edge (x-)
    return [da, Math.sin(phi) * t];
  };
  return loft(60, 24, u => { const w = 2 * u - 1, aw = Math.abs(w); return { p: [-.5 - .02 - .07 * aw ** 1.6, .012 * aw ** 2, w * .185], a: [1, 0, 0], b: [0, 1, 0] }; }, sec,
    (u, phi) => mix(DARK, CREAM, Math.sin(phi) < 0 ? .45 : 0));
}
function dorsalGeo() {
  return loft(14, 14, u => ({ p: [-.12 - .028 * u * u, .082 + u * .036, 0], a: [1, 0, 0], b: [0, 0, 1] }),
    (u, phi) => [Math.cos(phi) * .038 * (1 - .8 * u) * (1 + .25 * u), Math.sin(phi) * .007 * (1 - .75 * u)], () => DARK);
}
function pecGeo(side, spread) {                         // long scalloped pectoral; spread 0 tucked .. 1 out
  const sp = .25 + .75 * spread, root = [.2, -.07, side * .1];
  const d = norm([-.28 * (1 - .3 * spread), -.62 * (1 - .55 * spread), side * (.55 + .9 * sp)]);
  const a0 = norm([1 - d[0] * d[0], -d[0] * d[1], -d[0] * d[2]]), b0 = norm(cross(d, a0)), L = .18;
  return loft(40, 20, u => ({ p: root.map((x, i) => x + d[i] * u * L + (i === 0 ? -.09 * u * u : i === 1 ? -.03 * u * u : 0)), a: a0, b: b0 }),
    (u, phi) => {
      const c = .046 * Math.sin(Math.min(1, u * 1.1 + .1) * Math.PI * .85) ** .7 * (1 - .45 * u), lead = Math.cos(phi) > 0 ? 1 + .12 * Math.sin(u * 40) * u : 1;
      return [Math.cos(phi) * c * lead + .01, Math.sin(phi) * .0065 * (1 - .5 * u)];
    }, (u, phi) => mix(DARK, [.42, .4, .42], Math.sin(phi) * side < 0 ? .6 : .05 + .2 * u));
}
const VERT = `varying vec3 vN, vP, vC; varying float vA; uniform float deckY, deckSoft, H;
void main(){ vec4 mv = modelViewMatrix * vec4(position,1.); vP = mv.xyz; vN = normalize(normalMatrix * normal); vC = color; gl_Position = projectionMatrix * mv;
  vA = 1.; }`;
const FRAG = `varying vec3 vN, vP, vC; varying float vA; uniform vec3 sunDir, sunCol, skyCol, bounceCol, hazeCol; uniform float thin, deckY, deckSoft, H;
void main(){
  vec3 N = normalize(vN); if(!gl_FrontFacing) N = -N; vec3 V = normalize(-vP), L = normalize(sunDir);
  float ndl = dot(N,L), ndv = max(dot(N,V),0.), fres = pow(1.-ndv, 1.9);
  float up = N.y*.5+.5;
  vec3 amb = mix(bounceCol, skyCol, up) * (.55 + .45*ndv*.5);
  vec3 key = sunCol * (max(ndl,0.)*.9 + max(ndl+.35,0.)*.25);
  vec3 rim = sunCol * fres * (.3 + 2.2*smoothstep(-.4,.6,ndl)) * 2.1;
  vec3 H2 = normalize(L+V); float spec = pow(max(dot(N,H2),0.), 70.) * smoothstep(-.2,.5,ndl) * .9;
  vec3 glowT = sunCol * thin * pow(max(dot(-N,L)*.5+.5,0.),2.) * .2 * (1.-ndv*.6);
  vec3 c = vC * (amb*1.15 + key*.95) + rim * (.6 + vC*1.1) + spec*sunCol + glowT*(.5+vC);
  c = mix(c, hazeCol, .07);
  float below = gl_FragCoord.y;                            // screen px from bottom; whale dissolves into the cloud deck
  float a = smoothstep(H - deckY - deckSoft, H - deckY + deckSoft, below);
  gl_FragColor = vec4(c, a);
}`;
export function makeWhale(uniforms) {
  const mat = (thin) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, vertexColors: true, side: THREE.DoubleSide, transparent: true, uniforms: { ...uniforms, thin: { value: thin } } });
  const body = bodyGeo(), fluke = flukeGeo(), dorsal = dorsalGeo(), pecs = [pecGeo(1, .5), pecGeo(-1, .5)];
  const mB = mat(0), mT = mat(1), root = new THREE.Group();
  const parts = [[body, mB], [fluke, mT], [dorsal, mB], [pecs[0], mT], [pecs[1], mT]].map(([g, m]) => { const me = new THREE.Mesh(g, m); me.frustumCulled = false; root.add(me); return me; });
  function bend(P, o, r, q) {                          // rest point -> posed point (twist about the body axis, arch in the plane, lateral sway)
    const x = r[o], rho = q.roll + q.tau * x, cs = Math.cos(rho), sn = Math.sin(rho);
    let y = r[o + 1] * cs - r[o + 2] * sn, z = r[o + 1] * sn + r[o + 2] * cs;
    z += q.lat * (x + .5) * (x + .5);
    const k = Math.abs(q.kappa) < 1e-3 ? 1e-3 : q.kappa, R = 1 / k, al = k * x;
    P[o] = (R - y) * Math.sin(al); P[o + 1] = R - (R - y) * Math.cos(al); P[o + 2] = z;
  }
  function apply(geo, q, restOverride) {
    const r = restOverride || geo.userData.rest, p = geo.attributes.position.array;
    for (let o = 0; o < r.length; o += 3) bend(p, o, r, q);
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
  }
  // q: kappa (arch, neg = nose down), roll, tau (twist per length), lat, flap (fluke), finL/finR spread 0..1
  function pose(q) {
    apply(body, q); apply(dorsal, q);
    const fr = fluke.userData.rest.slice(), c = Math.cos(q.flap), s = Math.sin(q.flap);       // fluke pitches about its root
    for (let o = 0; o < fr.length; o += 3) { const dx = fr[o] + .5, dy = fr[o + 1]; fr[o] = -.5 + dx * c - dy * s; fr[o + 1] = dx * s + dy * c; }
    apply(fluke, q, fr);
    for (const [i, side, sp] of [[0, 1, q.finR], [1, -1, q.finL]]) {
      const g = pecGeo(side, sp), m = parts[3 + i]; m.geometry.attributes.position.array.set(g.attributes.position.array); m.geometry.userData.rest = g.userData.rest;
      apply(m.geometry, q); g.dispose();
    }
  }
  return { root, pose, meshes: parts, uniforms };
}
