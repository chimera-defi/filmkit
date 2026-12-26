// node --test: the audit reports a text only while it is still wrong once settled, never a mid-entrance pop-in (needs Playwright)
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
const audit = (d, extra) => cp.spawnSync('node', [RENDER, '--project', d, '--audit', ...(extra || [])], { encoding: 'utf8', timeout: 120000 });
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'fkset-'));

test('a text caught mid-entrance that reads fine once settled is ignored', { skip }, () => {
  const d = project(tmp(), `FK.shot({id:'a',assets:[],draw(g,t){
    const s = t < .6 ? t / .6 : 1;
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#123';g.fillRect(100,100,600,120);
    g.fillStyle='#fff';g.font=(40*s)+'px monospace';g.textBaseline='alphabetic';
    g.fillText('pop in',120,180);}});`);
  const r = audit(d, ['--times', '0.05,0.15,0.3,0.7,1.2']);
  assert.equal(r.status, 0, r.stdout + r.stderr);
  assert.doesNotMatch(r.stdout, /pop in/);
});

test('text still wrong once settled, 6 px on a 390 px screen, is reported', { skip }, () => {
  const d = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#123';g.fillRect(100,100,400,80);
    g.fillStyle='#fff';g.font='20px monospace';g.textBaseline='alphabetic';
    g.fillText('settled six',120,150);}});`);
  const r = audit(d);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /settled six.*under 11 px on a 390 px wide screen/);
});

test('text small for its whole short life, right up to the shot last sample, is reported', { skip }, () => {
  const d = project(tmp(), `FK.shot({id:'a',assets:[],draw(g,t){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    if (t > 1.6) { g.fillStyle='#000';g.font='15px monospace';g.textBaseline='alphabetic';
      g.fillText('late small',120,300); }
    if (t >= 1.5 && t < 1.8) { g.fillStyle='#123';g.fillRect(100,400,120,40);
      g.fillStyle='#fff';g.font='60px monospace';g.textBaseline='alphabetic';
      g.fillText('brief wide line here',110,430); }}});`);
  const r = audit(d);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /late small.*under 11 px/);
  assert.match(r.stdout, /brief wide line here.*wider than its box/);
});
