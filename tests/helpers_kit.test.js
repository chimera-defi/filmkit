// node --test: steel_kit, look, ascii and glsl keep their canvas state, stay pure across frame order,
// and release the WebGL objects they compile (no browser needed).
const test = require('node:test'), assert = require('node:assert'), fs = require('fs');

const STATES = ['globalAlpha', 'fillStyle', 'strokeStyle', 'lineWidth', 'lineCap', 'lineJoin', 'filter',
  'font', 'textAlign', 'textBaseline', 'globalCompositeOperation'];

// minimal 2D context: properties, save/restore and the affine transform the helpers read back
function ctx() {
  const c = { calls: [], texts: [], fills: [], save() { this.stack.push({ s: { ...this.s }, m: [...this.m] }); },
    restore() { const v = this.stack.pop(); this.s = v.s; this.m = v.m; },
    translate(x, y) { this.m[4] += this.m[0] * x + this.m[2] * y; this.m[5] += this.m[1] * x + this.m[3] * y; },
    scale(x, y) { this.m[0] *= x; this.m[1] *= x; this.m[2] *= y; this.m[3] *= y; },
    rotate(a) { const co = Math.cos(a), si = Math.sin(a), [m] = [this.m];
      [m[0], m[1]] = [m[0] * co + m[2] * si, m[1] * co + m[3] * si];
      [m[2], m[3]] = [m[2] * co - m[0] * si, m[3] * co - m[1] * si]; },
    getTransform() { const [a, b, c_, d, e, f] = this.m; return { a, b, c: c_, d, e, f }; },
    setLineDash() {}, beginPath() {}, moveTo() {}, lineTo() {}, rect() {}, clip() {}, arc() {}, fill() {},
    stroke() {}, fillRect() {}, clearRect() {}, roundRect(...a) { if (a.length > 4 && [].concat(a[4]).some(r => r < 0)) throw new RangeError('negative radius'); }, drawImage() {}, setTransform() {}, transform() {},
    measureText() { return { width: 10 }; },
    createRadialGradient() { return { addColorStop() {} }; },
    createLinearGradient() { return { addColorStop() {} }; },
  };
  c.s = { globalAlpha: 1, fillStyle: '#000', strokeStyle: '#000', lineWidth: 1, lineCap: 'butt', lineJoin: 'miter',
    filter: 'none', font: '10px sans-serif', textAlign: 'start', textBaseline: 'alphabetic', globalCompositeOperation: 'source-over' };
  c.m = [1, 0, 0, 1, 0, 0]; c.stack = [];
  c.fillText = s => c.texts.push({ s, fill: c.s.fillStyle });
  for (const p of STATES) Object.defineProperty(c, p, { get() { return c.s[p]; }, set(v) { c.s[p] = v; } });
  return c;
}
function canvas(c) {
  const cv = { width: 1, height: 1 };
  cv.getContext = () => c || (cv._c = cv._c || ctx());
  return cv;
}
function load(file, FK) { global.window = { FK }; new Function(fs.readFileSync(file, 'utf8'))(); return FK; }
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

test('steel_kit: a light card under a transform does not darken text drawn elsewhere', () => {
  const log = [];
  const FK = { W: 1080, H: 1350, hash: (i, s = 0) => ((i * 37 + s * 71) % 97) / 97,
    mk: (w, h) => { const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/steel_kit.js', FK);
  const K = FK.steel, g = ctx(), before = { s: { ...g.s }, m: [...g.m] };
  g.save(); g.translate(700, 500); g.scale(1, 1);
  K.note(g, 0, 0, 380, 640, K.C.white, { border: 8 });
  K.txt(g, 'in the card', 0, 150, 52, K.C.ink);
  g.restore();
  K.txt(g, 'does this', 70, 230, 52, K.C.ink);   // world (70, 230), far from the card at (700, 500)
  assert.strictEqual(g.texts.at(-1).fill, K.C.ink);     // stays cream on the steel background
  assert.strictEqual(g.texts.at(-2).fill, K.C.dark);    // inside the card it flips to ink
  assert.deepStrictEqual(g.s, before.s); assert.deepStrictEqual(g.m, before.m);
});

test('steel_kit: a rotated light card darkens text drawn on it', () => {
  const FK = { W: 1080, H: 1350, hash: () => 0.5, mk: (w, h) => { const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/steel_kit.js', FK);
  const K = FK.steel, g = ctx();
  K.note(g, 500, 500, 800, 100, K.C.white, { rot: Math.PI / 4 });
  K.txt(g, 'on the tilted card', 747, 747, 40, K.C.ink);
  assert.strictEqual(g.texts.at(-1).fill, K.C.dark);
});

test('steel_kit: text outside the rounded corners of a light card stays ink off the card', () => {
  const FK = { W: 1080, H: 1350, hash: () => 0.5, mk: (w, h) => { const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/steel_kit.js', FK);
  const K = FK.steel, g = ctx();
  K.note(g, 500, 500, 200, 200, K.C.white, { border: 0, r: 22 });
  K.txt(g, 'corner gap', 596, 608, 40, K.C.ink);     // sample point (596,596) is outside the rounded fill, inside its bounding rect
  assert.strictEqual(g.texts.at(-1).fill, K.C.ink);
  K.txt(g, 'on the card', 580, 592, 40, K.C.ink);     // sample point (580,580) is inside the rounded rect near the corner
  assert.strictEqual(g.texts.at(-1).fill, K.C.dark);
  K.txt(g, 'middle', 500, 500, 40, K.C.ink);
  assert.strictEqual(g.texts.at(-1).fill, K.C.dark);
});

test('steel_kit: malformed options, points and negative radii do not throw', () => {
  const FK = { W: 1080, H: 1350, hash: () => 0.5, mk: (w, h) => { const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/steel_kit.js', FK);
  const K = FK.steel, g = ctx();
  K.stroke(g, null, 4, K.C.ink);
  K.stroke(g, [[0, 0]], 4, K.C.ink);
  K.stroke(g, [[0, 0], null], 4, K.C.ink);
  K.stroke(g, [[0, 0], [NaN, 5]], 4, K.C.ink);
  K.note(g, 0, 0, 100, 60, K.C.white, null);
  K.note(g, 0, 0, 100, 60, K.C.white, { r: -5, border: -50 });
  K.txt(g, 'x', 0, 0, 20, K.C.ink, null);
  K.tag(g, 'x', 0, 0, 100, 60, K.C.white, 20, null);
  K.pill(g, 'x', 0, 0, K.C.white, 20, null);
  assert.ok(g.texts.length >= 3);
  assert.deepStrictEqual(g.m, [1, 0, 0, 1, 0, 0]);
});

test('look: dapple reuses one layer canvas and draws the same calls every time', () => {
  let made = 0;
  const FK = { W: 200, H: 100, hash: () => 0.5, noise: () => 0, rgb: () => [1, 2, 3],
    mk: (w, h) => { made++; const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/look.js', FK);
  const run = (t, rect, o) => { const g = ctx(); FK.dapple(g, t, rect, o); return g.calls.concat(g.texts); };
  const a = run(1, [0, 0, 200, 100], { seed: 1 });
  assert.deepStrictEqual(run(1, [0, 0, 200, 100], { seed: 1 }), a);
  for (let i = 0; i < 40; i++) FK.dapple(ctx(), i / 10, [0, 0, 100 + i, 80 + i], { seed: 7 });
  assert.ok(made <= 3, `one blot plus one layer canvas, made ${made}`);
  assert.deepStrictEqual(run(1, [0, 0, 200, 100], { seed: 1 }), a);   // other sizes did not poison it
});

test('look: form shadow mirrors with negative sx as well as flip', () => {
  let made = 0;
  const FK = { W: 100, H: 100, rgb: () => [1, 2, 3], place() {},
    mk: (w, h) => { made++; const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/look.js', FK);
  const g = ctx(), el = { width: 10, height: 10 };
  const sh = o => FK.formOverlay(g, 's', el, 0, 0, 0, 0, o, FK.LIGHT.day);
  sh({}); const plain = made;
  sh({ sx: -1 }); assert.strictEqual(made, plain + 1);          // mirrored by sx uses the opposite light
  sh({ flip: true }); assert.strictEqual(made, plain + 1);      // same shadow as flip
  sh({ flip: true, sx: -1 }); assert.strictEqual(made, plain + 1); // double mirror matches plain
});

test('look: malformed options, lights and rects fall back instead of throwing or sizing a canvas badly', () => {
  const made = [];
  const FK = { W: 200, H: 100, hash: () => 0.5, noise: () => 0, rgb: () => [1, 2, 3], place() {},
    mk: (w, h) => { made.push([w, h]); const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/look.js', FK);
  const g = ctx();
  FK.haze(g, null);
  FK.shafts(g, 0, null);
  FK.dapple(g, 0, [0, 0, 10, 10], null);
  FK.dapple(g, 0, [0, 0, -10, 10], {});
  FK.dapple(g, 0, [0, 0, NaN, 10], {});
  FK.formOverlay(g, 'k', { width: 4, height: 4 }, 0, 0, 0, 0, null, {});
  assert.deepStrictEqual(made.every(([w, h]) => w > 0 && h > 0), true);
  assert.ok(g.m.every(Number.isFinite));
});

test('look: malformed haze, shafts and dapple colours and numbers fall back to finite values', () => {
  const FK = { W: 200, H: 100, hash: () => 0.5, noise: () => 0, rgb: c => [1, 2, 3],
    mk: (w, h) => { const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/look.js', FK);
  const stops = [], alphas = [];
  const g = ctx();
  g.createLinearGradient = () => ({ addColorStop(p, c) { stops.push(c); } });
  g.fillRect = function () { alphas.push(this.globalAlpha); };
  g.drawImage = function () { alphas.push(this.globalAlpha); };
  for (const o of [{ c: null }, { c: 5 }, { a: NaN, t: Infinity }, { a: Infinity, t: NaN, angle: Infinity }]) {
    FK.haze(g, { y: 0, h: 20, ...o });
    FK.shafts(g, Infinity, { ...o, rect: [0, 0, 200, 100] });
  }
  FK.dapple(g, NaN, [0, 0, 50, 50], { c: 5, a: Infinity, seed: NaN });
  assert.ok(stops.length && stops.every(s => /^rgba\(\d+,\d+,\d+,[\d.e+-]+\)$/.test(s)), JSON.stringify(stops.slice(0, 5)));
  assert.ok(alphas.length && alphas.every(Number.isFinite), JSON.stringify(alphas));
  assert.ok(g.m.every(Number.isFinite));
});

test('look: non-finite placement options and bad sprite sizes fall back instead of poisoning the shadow transform', () => {
  const made = [];
  const FK = { W: 100, H: 100, rgb: () => [1, 2, 3],
    place(g, x, y, o = {}) { g.translate(x, y); if (o.rot) g.rotate(o.rot); g.scale((o.flip ? -1 : 1) * (o.sx ?? o.s ?? 1), o.sy ?? o.s ?? 1); },
    mk: (w, h) => { made.push([w, h]); const c = canvas(); c.width = w; c.height = h; return c; } };
  load('filmkit/helpers/look.js', FK);
  const el = { width: 10, height: 10 };
  for (const so of [{ rot: 'bad' }, { rot: Infinity }, { sx: NaN }, { sx: Infinity }, { sy: NaN }, { blur: Infinity, a: NaN }]) {
    const g = ctx(), seen = [];
    g.drawImage = () => seen.push({ m: [...g.m], a: g.globalAlpha, f: g.filter });
    FK.formOverlay(g, 'k' + JSON.stringify(so), el, 0, 0, 0, 0, so, FK.LIGHT.day);
    assert.ok(seen.length && seen.every(({ m, a, f }) => m.every(Number.isFinite) && Number.isFinite(a) && !/Infinity|NaN/.test(f)),
      `bad shadow state for ${JSON.stringify(so)}: ${JSON.stringify(seen)}`);
  }
  FK.formOverlay(ctx(), 'bad-el', { width: NaN, height: 10 }, 0, 0, 0, 0, {}, FK.LIGHT.day);
  FK.formOverlay(ctx(), 'bad-el2', { width: -10, height: 10 }, 0, 0, 0, 0, {}, FK.LIGHT.day);
  assert.deepStrictEqual(made.every(([w, h]) => w > 0 && h > 0 && Number.isFinite(w) && Number.isFinite(h)), true);
});

test('look: form shadow mirrors vertically for negative sy and s', () => {
  let shift;
  const FK = { W: 100, H: 100, rgb: () => [1, 2, 3], place() {},
    mk: (w, h) => ({ width: w, height: h, getContext: () => ({ drawImage(im, x, y) { if (x || y) shift = [x, y]; },
      set filter(v) {}, set globalCompositeOperation(v) {}, set fillStyle(v) {}, fillRect() {} }) }) };
  load('filmkit/helpers/look.js', FK);
  const g = { save() {}, restore() {}, drawImage() {} }, el = { width: 10, height: 10 };
  const draw = so => { shift = null; FK.formOverlay(g, 'k' + JSON.stringify(so), el, 0, 0, 0, 0, so, FK.LIGHT.day); return shift; };
  const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-6, `${a} != ${b}`);
  const [px, py] = draw({}); near(px, -17.6); near(py, -13.2);
  const [yx, yy] = draw({ sy: -1 }); near(yx, px); near(yy, -py);      // vertical mirror flips the shadow's y offset
  const [sx2, sy2] = draw({ s: -1 }); near(sx2, -px); near(sy2, -py);   // negative s mirrors both axes
});

test('look: shafts with a non-finite or huge n is bounded, not an endless loop', () => {
  const FK = { W: 200, H: 100, hash: () => 0.5, noise: () => 0, rgb: () => [1, 2, 3], mk: () => canvas() };
  load('filmkit/helpers/look.js', FK);
  const shafts = n => { let fills = 0; const g = { save() {}, restore() {}, beginPath() {}, rect() {}, clip() {}, translate() {}, transform() {},
    fillRect() { fills++; }, createLinearGradient() { return { addColorStop() {} }; }, set globalCompositeOperation(v) {}, set fillStyle(v) {} };
    FK.shafts(g, 0, { n, rect: [0, 0, 200, 100] }); return fills; };
  assert.strictEqual(shafts(Infinity), 2);   // non-finite falls back to the default, as elsewhere in look
  assert.ok(shafts(1e9) <= 64);              // a finite but huge count is clamped
});

test('glsl: compiles once, deletes its shader objects, and deletes the program on a link error', () => {
  const gl = { VERTEX_SHADER: 1, FRAGMENT_SHADER: 2, COMPILE_STATUS: 3, LINK_STATUS: 4, ACTIVE_UNIFORMS: 5,
    FLOAT: 10, FLOAT_VEC2: 11, FLOAT_VEC3: 12, FLOAT_VEC4: 13, INT: 14, BOOL: 15, INT_VEC2: 16, INT_VEC3: 17,
    TRIANGLES: 18, made: { shader: 0, program: 0, vao: 0 }, gone: { shader: [], program: 0 }, link: true };
  let frag = true;
  Object.assign(gl, {
    createShader: t => ({ t }), shaderSource() {}, compileShader() {}, getShaderInfoLog: () => 'bad',
    getShaderParameter: s => s.t !== gl.FRAGMENT_SHADER || frag,
    createProgram: () => ({}), attachShader() {}, linkProgram() {}, getProgramInfoLog: () => 'bad link',
    getProgramParameter: (p, k) => (k === gl.ACTIVE_UNIFORMS ? 0 : gl.link),
    getActiveUniform() {}, getUniformLocation() {}, useProgram() {}, createVertexArray: () => (gl.made.vao++, {}),
    bindVertexArray() {}, viewport() {},
    drawArrays() {}, deleteShader: s => gl.gone.shader.push(s.t), deleteProgram: () => gl.gone.program++,
  });
  const old = { shader: gl.createShader, program: gl.createProgram };
  gl.createShader = t => { gl.made.shader++; return old.shader(t); };
  gl.createProgram = () => { gl.made.program++; return old.program(); };
  const FK = { W: 100, H: 50, mk: () => { const c = canvas(); c.getContext = () => gl; return c; } };
  global.XMLHttpRequest = class { open(m, u, a) { this.url = u; } send() { this.status = 200; this.responseText = 'shader'; } };
  load('filmkit/helpers/glsl.js', FK);
  const g = ctx();
  const S = FK.glsl('a.glsl');
  for (let i = 0; i < 5; i++) S.draw(g, i);
  assert.deepStrictEqual(gl.made, { shader: 2, program: 1, vao: 1 });
  assert.deepStrictEqual(gl.gone.shader, [gl.VERTEX_SHADER, gl.FRAGMENT_SHADER]);
  gl.link = false;
  const S2 = FK.glsl('b.glsl');
  assert.throws(() => S2.draw(g, 0), /does not link/);
  assert.strictEqual(gl.gone.program, 1);
  frag = false; gl.link = true;
  assert.throws(() => FK.glsl('c.glsl').draw(g, 0), /does not compile/);
  assert.strictEqual(gl.gone.shader.at(-1), gl.VERTEX_SHADER);   // the vertex shader that did compile is released
});

test('glsl: malformed options stay finite, oversized buffers are bounded, and shader paths stay on the project', () => {
  const gl = { VERTEX_SHADER: 1, FRAGMENT_SHADER: 2, COMPILE_STATUS: 3, LINK_STATUS: 4, ACTIVE_UNIFORMS: 5,
    TRIANGLES: 18, createShader: t => ({ t }), shaderSource() {}, compileShader() {}, getShaderParameter: () => true,
    getShaderInfoLog: () => '', createProgram: () => ({}), attachShader() {}, linkProgram() {}, getProgramParameter: (p, k) => k === 5 ? 0 : true,
    getProgramInfoLog: () => '', getActiveUniform() {}, getUniformLocation() {}, useProgram() {},
    createVertexArray: () => ({}), bindVertexArray() {}, viewport() {}, drawArrays() {}, deleteShader() {}, deleteProgram() {} };
  const cvs = [], asked = [];
  const FK = { W: 100, H: 50, mk: () => { const cv = { width: 1, height: 1, getContext: () => gl }; cvs.push(cv); return cv; } };
  global.XMLHttpRequest = class { open(m, u) { asked.push(u); } send() { this.status = 200; this.responseText = 'shader'; } };
  load('filmkit/helpers/glsl.js', FK);
  const S = FK.glsl('//example.test/x.glsl');
  assert.strictEqual(asked[0], '/example.test/x.glsl');
  assert.throws(() => FK.glsl('../secret.glsl'), /invalid shader path/);
  for (const bad of ['glsl/%2e%2e/secret.glsl', 'glsl/..%2f..%2fsecret.glsl', 'glsl/.\t./secret.glsl', 'glsl/%5c..%5csecret.glsl', 'glsl/%zz.glsl'])
    assert.throws(() => FK.glsl(bad), /invalid shader path/);
  assert.throws(() => FK.glsl(''), /non-empty string/);
  const g = ctx();
  S.draw(g, 0, null);
  S.draw(g, 0, { res: NaN, w: NaN, h: Infinity, alpha: 'bad', x: NaN });
  assert.ok(cvs[0].width >= 1 && cvs[0].width <= 8192 && Number.isFinite(cvs[0].width));
  assert.ok(cvs[0].height >= 1 && cvs[0].height <= 8192 && Number.isFinite(cvs[0].height));
  S.draw(g, 0, { u: { constructor: 1, toString: 2 } });   // inherited Object keys are not uniforms
  S.draw(g, 0, { res: 1e9 });
  assert.strictEqual(cvs[0].width, 8192);
  assert.strictEqual(cvs[0].height, 8192);
  assert.deepStrictEqual(g.m, [1, 0, 0, 1, 0, 0]);
});

test('ascii: state restored and the same frame twice is byte-identical', () => {
  global.XMLHttpRequest = class { open() {} send() { this.status = 200; this.responseText = '###\n#.#\n...\n'; } };
  const FK = { W: 200, H: 100 };
  load('filmkit/helpers/ascii.js', FK);
  const L = FK.ascii('map'), run = t => { const g = ctx(); L.draw(g, t, { loop: 4 }); return g.calls.concat(g.texts); };
  const g = ctx(), before = { s: { ...g.s }, m: [...g.m] };
  L.draw(g, 1); assert.deepStrictEqual(g.s, before.s); assert.deepStrictEqual(g.m, before.m);
  assert.deepStrictEqual(run(4.5), run(0.5));
  assert.deepStrictEqual(run(-3.5), run(0.5));
});
