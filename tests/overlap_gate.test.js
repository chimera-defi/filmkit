// node --test: the audit gate must fail overlapping text, not just text outside box/frame (needs Playwright)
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
const tmp = () => fs.mkdtempSync(path.join(os.tmpdir(), 'fkov-'));

test('overlapping texts fail the audit with a named reason', { skip }, () => {
  const bad = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#123';g.fillRect(100,100,300,60);
    g.fillStyle='#fff';g.font='40px monospace';
    g.fillText('OVERLAP ONE',120,130);
    g.fillText('OVERLAP TWO',120,130);}});`);
  const r = audit(bad, ['--times', '0.5']);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /overlaps another text/);
  const ok = project(tmp(), `FK.shot({id:'a',assets:[],draw(g){
    g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);
    g.fillStyle='#fff';g.font='40px monospace';
    g.fillText('ONE LINE',120,130);
    g.fillText('SECOND LINE',120,170);}});`);
  const c = audit(ok, ['--times', '0.5']);
  assert.equal(c.status, 0, c.stdout + c.stderr);
});
