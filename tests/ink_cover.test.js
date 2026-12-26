// node --test: render.js --audit flags a drawn shape only when it changes a real share of the text's own glyph ink (needs Playwright)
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
const audit = (src) => cp.spawnSync('node', [RENDER, '--project', project(fs.mkdtempSync(path.join(os.tmpdir(), 'fkink-')), src), '--audit', '--times', '0.5'], { encoding: 'utf8', timeout: 120000 });
const BG = `g.fillStyle='#fff';g.fillRect(0,0,FK.W,FK.H);`;
const DIGIT = `g.fillStyle='#111';g.font='100px monospace';g.textBaseline='alphabetic';g.fillText('2',200,300);`;

test('a stroke drawn across a digit is flagged', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g){ ${BG} ${DIGIT}
    g.strokeStyle='#d00';g.lineWidth=10;g.beginPath();g.moveTo(180,270);g.lineTo(285,265);g.stroke(); }});`);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /text "2" covered by a later drawing/);
});

test('a badge touching the box edge does not cover the glyphs', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g){ ${BG}
    g.fillStyle='#123';g.fillRect(100,150,300,120);
    g.fillStyle='#fff';g.font='70px monospace';g.textBaseline='alphabetic';g.fillText('7',130,240);
    g.fillStyle='#d00';g.fillRect(400,180,60,60); }});`);
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test('an ellipse around a label does not cover it', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g){ ${BG}
    g.fillStyle='#111';g.font='80px monospace';g.textAlign='center';g.textBaseline='middle';g.fillText('LABEL',400,300);
    g.strokeStyle='#d00';g.lineWidth=6;g.beginPath();g.ellipse(400,300,230,90,0,0,Math.PI*2);g.stroke(); }});`);
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test('an underline below a label does not cover it', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g){ ${BG}
    g.fillStyle='#111';g.font='90px monospace';g.textBaseline='alphabetic';g.fillText('A',200,300);
    g.strokeStyle='#d00';g.lineWidth=8;g.beginPath();g.moveTo(190,340);g.lineTo(300,340);g.stroke(); }});`);
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test('a card drawn behind its text is not treated as a cover', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g){ ${BG}
    g.fillStyle='#d00';g.font='80px monospace';g.textBaseline='alphabetic';g.fillText('card',140,200);
    g.fillStyle='#123';g.fillRect(100,110,360,130); }});`);
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test('vignette and grain after the text do not count as covers', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g){ ${BG}
    g.fillStyle='#111';g.font='100px monospace';g.textBaseline='alphabetic';g.fillText('2',200,300);
    FK.vignette(g,0.35);
    for (let i=0;i<400;i++){ g.fillStyle='rgba(255,255,255,0.08)'; g.fillRect((i*37)%1280,(i*53)%720,2,2); }
    g.globalAlpha=0.06; g.fillStyle='#000';
    for (let i=0;i<200;i++) g.fillRect((i*41)%1280,(i*29)%720,1,1);
    g.globalAlpha=1; }});`);
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test('text fading out under a translucent morph stroke is not flagged', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g,t){ ${BG}
    const a = 1 - t;
    g.save(); g.globalAlpha = a;
    g.fillStyle='#111';g.font='100px monospace';g.textBaseline='alphabetic';g.fillText('ticket',120,300);
    g.strokeStyle='#d00';g.lineWidth=10;g.beginPath();g.moveTo(100,270);g.lineTo(430,265);g.stroke();
    g.restore(); }});`);
  assert.equal(r.status, 0, r.stdout + r.stderr);
});

test('dimmed text under an opaque later stroke is still flagged', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g){ ${BG}
    g.save(); g.globalAlpha = .7;
    g.fillStyle='#111';g.font='100px monospace';g.textBaseline='alphabetic';g.fillText('2',200,300);
    g.restore();
    g.strokeStyle='#d00';g.lineWidth=10;g.beginPath();g.moveTo(180,270);g.lineTo(285,265);g.stroke(); }});`);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /text "2" covered by a later drawing/);
});

test('contrast uses the pixels under settled glyphs and the displayed type size', { skip }, () => {
  const r = audit(`FK.shot({id:'a',assets:[],draw(g,t){ ${BG}
    g.fillStyle='#f2c230';g.beginPath();g.ellipse(400,130,350,110,0,0,7);g.fill();
    g.font='100px monospace';g.fillStyle='white';g.fillText('reaction',150,160);
    g.fillStyle='#999';g.fillText('large',100,370);
    g.font='48px monospace';g.fillText('small',100,470);
    g.fillStyle='#111';g.fillRect(800,20,400,200);
    g.fillStyle='white';g.fillText('clear',850,150);
    g.fillText('invisible',850,350);
    g.fillStyle='#eee';g.globalAlpha=t;g.fillText('fade',100,550);
    g.globalAlpha=1;g.fillText('moving',100+300*t,650);
  }});`);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  assert.match(r.stdout, /"reaction" low contrast .*2\.5:1/);
  assert.match(r.stdout, /"small" low contrast .*3:1/);
  assert.match(r.stdout, /"invisible" low contrast 1:1/);
  assert.equal(r.stdout.match(/low contrast/g).length, 3);
});
