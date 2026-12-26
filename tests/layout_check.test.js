// node --test: render.js --audit blind spots — vertical overrun, draw-order-free card window, loud bad --times (needs Playwright)
const test = require('node:test'), assert = require('node:assert');
const fs = require('fs'), os = require('os'), path = require('path'), cp = require('child_process');
if (!process.env.PW) { try { const p = fs.readFileSync(path.join(os.homedir(), '.cache/filmkit/pw'), 'utf8').trim();
  if (fs.existsSync(path.join(p, 'package.json'))) process.env.PW = p; } catch {} }
let skip = false; try { cp.execFileSync('node', ['-e', "require(process.env.PW||'playwright')"], { stdio: 'ignore' }); } catch { skip = 'no Playwright (set PW)'; }
const RENDER = path.join(__dirname, '..', 'filmkit', 'canvas', 'render.js');
const project = (d, src) => { fs.mkdirSync(path.join(d, 'shots'), { recursive: true });
  fs.writeFileSync(path.join(d, 'timeline.json'), JSON.stringify({ fps: 30, w: 1280, h: 720, duration: 2,
    shots: [{ id: 'a', start: 0, end: 2, draw: 'shots/a.js' }] }));
  fs.writeFileSync(path.join(d, 'shots', 'a.js'), src); return d; };
const audit = (d, extra) => cp.spawnSync('node', [RENDER, '--project', d, '--audit', ...extra], { encoding: 'utf8', timeout: 120000 });
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'fkchk-'));

test('a text taller than its card is flagged, one that fits is not', { skip }, () => {
  const bad = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#123';g.fillRect(100,100,200,40);
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('tall',110,115);}});`);
  const r = audit(bad, ['--times', '0.5']);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /taller than its box/);
  const ok = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#123';g.fillRect(100,100,200,80);
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('tall',110,140);}});`);
  const c = audit(ok, ['--times', '0.5']);
  assert.equal(c.status, 0, c.stdout + c.stderr);
});

test('title ink touching or crossing the inner card edge is flagged even inside a border', { skip }, t => {
  const d = tmp();
  t.after(() => fs.rmSync(d, { recursive: true, force: true }));
  project(d, `FK.shot({id:'a',assets:[],draw(g){
    g.font='40px monospace';g.textAlign='center';g.textBaseline='alphabetic';
    for (const [x,label,gap] of [[200,'TOUCH',0],[600,'CROSS',-3],[1000,'CLEAR',5]]) {
      g.fillStyle='#eee';g.fillRect(x-160,90,320,120);
      g.fillStyle='#123';g.beginPath();g.roundRect(x-150,100,300,100,12);g.fill();
      g.fillStyle='#fff';g.fillText(label,x,100+g.measureText(label).actualBoundingBoxAscent+gap);
    }}});`);
  const r = audit(d, ['--times', '0.5']);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /"TOUCH" touches or crosses its box edge/);
  assert.match(r.stdout, /"CROSS" touches or crosses its box edge/);
  assert.doesNotMatch(r.stdout, /CLEAR/);
});

test('card matching ignores draw order: many fills between, or text drawn before its card', { skip }, () => {
  const busy = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#123';g.fillRect(100,100,200,80);
    g.fillStyle='#eee';for (let i=0;i<13;i++) g.fillRect(10+i*3,10,2,2);
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('this line is far too wide for its card',110,150);}});`);
  const r1 = audit(busy, ['--times', '0.5']);
  assert.equal(r1.status, 1, r1.stdout + r1.stderr);
  assert.match(r1.stdout, /wider than its box/);
  const late = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('this line is far too wide for its card',110,150);
    g.fillStyle='#123';g.fillRect(100,100,200,80);}});`);
  const r2 = audit(late, ['--times', '0.5']);
  assert.equal(r2.status, 1, r2.stdout + r2.stderr);
  assert.match(r2.stdout, /wider than its box/);
  const fits = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#fff';g.font='70px monospace';g.textBaseline='alphabetic';
    g.fillText('short line',120,200);
    g.fillStyle='#123';g.fillRect(100,100,600,160);}});`);
  const c = audit(fits, ['--times', '0.5']);
  assert.equal(c.status, 0, c.stdout + c.stderr);
});

test('a bad --times value fails loudly instead of passing silently', { skip }, () => {
  const d = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#123';g.fillRect(100,100,200,80);
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('this line is far too wide for its card',110,150);}});`);
  for (const bad of [['banana'], ['999'], ['-1'], ['0.5,banana'], ['1,,2'], ['']]) {
    const r = audit(d, ['--times', ...bad]);
    assert.notEqual(r.status, 0, bad.join() + ' passed: ' + r.stdout);
    assert.match(r.stdout + r.stderr, /bad --times/);
  }
  const good = audit(d, ['--times', '0.5']);
  assert.equal(good.status, 1, good.stdout + good.stderr);
  assert.match(good.stdout, /wider than its box/);
});

test('caption or label text under 11 px on a 390 px wide screen is flagged, readable text is not', { skip }, () => {
  const small = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#000';g.font='20px monospace';g.textBaseline='alphabetic';
    g.fillText('tiny caption',120,160);}});`);
  const r = audit(small, ['--times', '0.5']);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /under 11 px on a 390 px wide screen/);
  const big = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#000';g.font='60px monospace';g.textBaseline='alphabetic';
    g.fillText('reads fine',120,160);}});`);
  const c = audit(big, ['--times', '0.5']);
  assert.equal(c.status, 0, c.stdout + c.stderr);
});

test('clip() is tracked: text clipped out is ignored and a clipped shadow fillRect is not a card', { skip }, () => {
  const hidden = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.save();g.beginPath();g.rect(0,0,100,100);g.clip();
    g.fillStyle='#000';g.font='60px monospace';g.textBaseline='alphabetic';
    g.fillText('hidden one',500,200);g.fillText('hidden two',500,200);
    g.restore();
    g.fillStyle='#000';g.font='60px monospace';g.textBaseline='alphabetic';
    g.fillText('visible',100,300);}});`);
  const h = audit(hidden, ['--times', '0.5']);
  assert.equal(h.status, 0, h.stdout + h.stderr);
  const shadow = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.save();g.beginPath();g.rect(100,100,200,100);g.clip();
    g.fillStyle='#123';g.fillRect(50,50,300,200);g.restore();
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('this line is far too wide for its card',110,150);}});`);
  const s = audit(shadow, ['--times', '0.5']);
  assert.equal(s.status, 0, s.stdout + s.stderr);
  const real = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.save();g.beginPath();g.rect(0,0,FK.W,FK.H);g.clip();
    g.fillStyle='#123';g.fillRect(100,100,200,80);g.restore();
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('this line is far too wide for its card',110,150);}});`);
  const r = audit(real, ['--times', '0.5']);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /wider than its box/);
});

test('a drop-shadow rect behind its card does not replace the card in matching', { skip }, () => {
  const ok = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#000';g.fillRect(107,109,200,80);
    g.fillStyle='#123';g.fillRect(100,100,200,80);
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('fit',110,133);}});`);
  const r = audit(ok, ['--times', '0.5']);
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test('default audit samples a long shot at least every 2 s', { skip }, () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'fkchk-'));
  fs.mkdirSync(path.join(d, 'shots'), { recursive: true });
  fs.writeFileSync(path.join(d, 'timeline.json'), JSON.stringify({ fps: 30, w: 1280, h: 720, duration: 20,
    shots: [{ id: 'a', start: 0, end: 20, draw: 'shots/a.js' }] }));
  fs.writeFileSync(path.join(d, 'shots', 'a.js'), `FK.shot({id:'a',assets:[],draw(g,t){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#123';g.fillRect(100,100,200,80);
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText(t>10.9&&t<11.1?'far too wide for its card at eleven':'fit',110,133);}});`);
  const r = audit(d, []);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /wider than its box/);
  assert.match(r.stdout, /@11\.00s/);
  const skipOne = audit(d, ['--times', '0.5']);
  assert.equal(skipOne.status, 0, skipOne.stdout + skipOne.stderr);
});

test('a rect card under a circle clip whose box contains the card keeps its box', { skip }, () => {
  const ok = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.save();g.beginPath();g.arc(200,200,150,0,Math.PI*2);g.clip();
    g.fillStyle='#123';g.fillRect(60,60,120,100);
    g.fillStyle='#eee';g.fillRect(90,130,30,40);
    g.fillStyle='#fff';g.font='40px monospace';g.textBaseline='alphabetic';
    g.fillText('fit',100,160);g.restore();}});`);
  const r = audit(ok, ['--times', '0.5']);
  assert.equal(r.status, 0, r.stdout + r.stderr);
  assert.doesNotMatch(r.stdout, /wider than its box/);
});
