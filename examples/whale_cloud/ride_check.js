// End-to-end ride-mode proof. Run: PW=<playwright module> node examples/whale_cloud/ride_check.js
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto'), cp = require('child_process');
const HERE = __dirname, THREE = path.join(HERE, '../tools16/proj/lib/three'), PROOFS = path.join(HERE, 'proofs');
const mime = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript' };
const BASELINE = {
  orbit: 'de31e6e81d743907cc2a21a51019df47d07b4987506320aae72d8ecfed2cc096',
  sun: 'cc8869373543fbe98706dce57c46d67f3b6fbcf846ef73f8aa2e4c9d2e7d9f83',
  fly: 'edc47f10424a398d64bb08d3f74daf1c9ae0a9ffce1034142d5394c120b2f0ed',
  film: ['d4a8f2f716e20d839d5325d70911c9fda557382552960588ab5835ef0fedcf5a', 'b0bddf595645f6c88aec7def7c92eb1b7b485e67b92c164d709757ed90986d41', '04e9e028ba75558073d2680d85917e3d848c5907fd3331d530f813dc034a5d87'],
};
function assert(ok, message) { if (!ok) throw new Error(message); }
function serve() {
  return new Promise(resolve => {
    const srv = http.createServer((q, r) => {
      const u = decodeURIComponent(q.url.split('?')[0]);
      const [root, rel] = u.startsWith('/three/') ? [THREE, u.slice(7)] : [HERE, u === '/' ? 'index.html' : u];
      const f = path.resolve(root, '.' + path.sep + rel);
      if (!f.startsWith(path.resolve(root) + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f));
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}
const controlClock = () => {
  window.__now = 0; window.__raf = null;
  Object.defineProperty(performance, 'now', { value: () => window.__now });
  window.requestAnimationFrame = cb => { window.__raf = cb; return 1; };
  window.cancelAnimationFrame = () => { window.__raf = null; };
  window.__step = (n = 1, dt = 1000 / 60) => {
    for (let i = 0; i < n; i++) { const cb = window.__raf; window.__raf = null; window.__now += dt; if (cb) cb(window.__now); }
  };
};
async function openPage(browser, url, width, height, mobile = false) {
  const page = await browser.newPage({ viewport: { width, height }, isMobile: mobile, hasTouch: mobile });
  page.on('pageerror', e => { throw e; });
  await page.addInitScript(controlClock);
  await page.goto(url);
  await page.waitForFunction('window.ready && !document.getElementById("ui").hidden', null, { timeout: 180000, polling: 100 });
  return page;
}
const pngHash = data => crypto.createHash('sha256').update(Buffer.from(data, 'base64')).digest('hex');
const savePng = (file, data) => fs.writeFileSync(file, Buffer.from(data, 'base64'));

async function regression(browser, url) {
  const grab = async page => pngHash(await page.evaluate(() => {
    document.getElementById('ui').style.display = 'none'; document.querySelector('header').style.display = 'none';
    __step(2); return document.getElementById('out').toDataURL('image/png').slice(22);
  }));
  const clean = async page => { await page.close(); };
  let p = await openPage(browser, url, 96, 54);
  await p.evaluate(() => { document.getElementById('ui').style.display='none'; document.querySelector('header').style.display='none'; live.setT(3.5); live.setPlay(false); });
  await p.mouse.move(48, 27); await p.mouse.down(); await p.mouse.move(61, 21, { steps: 4 }); await p.mouse.up();
  const orbit = await grab(p); await clean(p);
  p = await openPage(browser, url, 96, 54);
  await p.evaluate(() => { document.getElementById('ui').style.display='none'; document.querySelector('header').style.display='none'; live.setT(3.5); document.getElementById('sun').click(); });
  await p.mouse.move(48, 27); await p.mouse.down(); await p.mouse.move(61, 21, { steps: 4 }); await p.mouse.up();
  const sun = await grab(p); await clean(p);
  p = await openPage(browser, url, 96, 54);
  await p.evaluate(() => { live.setT(3.5); document.getElementById('fly').click(); live.setPlay(true); __step(24); live.setPlay(false); });
  const fly = await grab(p); await clean(p);
  p = await openPage(browser, url, 96, 54);
  await p.evaluate(() => { document.getElementById('ride').click(); __step(30); document.getElementById('orbit').click(); document.getElementById('ui').style.display='none'; document.querySelector('header').style.display='none'; live.setT(3.5); live.setPlay(false); });
  await p.mouse.move(48, 27); await p.mouse.down(); await p.mouse.move(61, 21, { steps: 4 }); await p.mouse.up();
  const back = await grab(p); await clean(p);
  // Ride starts near the end of the loop, so cloud drift counts one wrap: compare with a page that looped the same way without riding.
  p = await openPage(browser, url, 96, 54);
  await p.evaluate(() => { live.setT(8.8); __step(2); document.getElementById('ui').style.display='none'; document.querySelector('header').style.display='none'; live.setT(3.5); live.setPlay(false); });
  await p.mouse.move(48, 27); await p.mouse.down(); await p.mouse.move(61, 21, { steps: 4 }); await p.mouse.up();
  const looped = await grab(p); await clean(p);
  assert(back === looped, `orbit after ride differs: ${back} vs ${looped}`);
  assert(orbit === BASELINE.orbit, `orbit changed: ${orbit}`);
  assert(sun === BASELINE.sun, `sun changed: ${sun}`);
  assert(fly === BASELINE.fly, `fly changed: ${fly}`);

  p = await browser.newPage({ viewport: { width: 96, height: 54 } });
  await p.goto(url + '?film=1&w=96&h=54&spp=1');
  await p.waitForFunction('window.ready', null, { timeout: 180000, polling: 100 });
  const film = await p.evaluate(() => [0.2, 4, 8].map(t => window.drawAt(t, 'png')));
  await p.close();
  film.forEach((s, i) => assert(pngHash(s) === BASELINE.film[i], `film still ${i} changed`));
  return { orbit, sun, fly, film: film.map(pngHash) };
}

async function functional(browser, url) {
  const p = await openPage(browser, url, 480, 270);
  const result = await p.evaluate(() => {
    const ride = live.ride, wrap = x => Math.atan2(Math.sin(x), Math.cos(x));
    function steer() {
      const st = ride.state();
      if (st.target) {
        const dx = st.target[0] - st.pos[0], dz = st.target[2] - st.pos[2], a = wrap(Math.atan2(-dz, dx) - st.yaw);
        ride.setInput('left', a > .035); ride.setInput('right', a < -.035);
        ride.setInput('up', st.distance > 1.1); ride.setInput('down', st.distance < .65);
      }
    }
    function run(doJump, maxFrames, stay = 240) {
      if (live.params.cam !== 'ride') live.update({ cam: 'ride' }); else ride.enter();
      for (const k of ['left', 'right', 'up', 'down']) ride.setInput(k, false);   // the last run's keys must not steer this one
      let landedAt = 0, ridingFrames = 0, minC = 1e9, maxC = 0, minD = 1e9, maxTurn = 0, maxFov = 0, view = null, fov = null;
      for (let i = 0; i < maxFrames; i++) {
        steer();
        const before = ride.state();
        if (doJump && before.hot && before.mode === 'cruise') ride.jump();
        ride.tick(1 / 60);
        const st = ride.state();
        if (view) maxTurn = Math.max(maxTurn, Math.acos(Math.min(1, view.reduce((s, v, k) => s + v * st.view[k], 0))));
        view = st.view;
        if (fov !== null) maxFov = Math.max(maxFov, Math.abs(st.fov - fov));
        fov = st.fov;
        minD = Math.min(minD, st.distance ?? 1e9);
        if (st.mode === 'ride') {
          if (!landedAt) landedAt = i;
          ridingFrames++; minC = Math.min(minC, st.clearance); maxC = Math.max(maxC, st.clearance);
        }
        if (landedAt && ridingFrames >= stay) break;
      }
      return { ...ride.state(), landedAt, ridingFrames, minC, maxC, minD, maxTurn };
    }
    // Right must move the board toward forward x up, both on the clouds and on the whale.
    const rightShift = () => {
      const a = ride.state(), fx = Math.cos(a.yaw), fz = -Math.sin(a.yaw);
      ride.setInput('right', true); for (let i = 0; i < 40; i++) ride.tick(1 / 60); ride.setInput('right', false);
      const b = ride.state(); return (b.pos[0] - a.pos[0]) * -fz + (b.pos[2] - a.pos[2]) * fx;
    };
    if (live.params.cam !== 'ride') live.update({ cam: 'ride' }); else ride.enter();
    const steerRight = rightShift();
    live.update({ cam: 'orbit' });
    const jumped = run(true, 1800);
    // Same for sliding across the whale's back: compare a right-held run with a hands-off one.
    const slide = hold => {
      run(true, 1800, 40);
      for (const k of ['left', 'right', 'up', 'down']) ride.setInput(k, false);
      ride.setInput(hold, true); for (let i = 0; i < 90; i++) ride.tick(1 / 60); ride.setInput(hold, false);
      return ride.state();
    };
    const off = slide('left'), on = slide('right');
    const whaleRight = on.mode === 'ride' && off.mode === 'ride' ? off.viewRight.reduce((s, v, k) => s + v * (on.pos[k] - off.pos[k]), 0) : NaN;
    ride.jump(); for (let i = 0; i < 30; i++) ride.tick(1 / 60);
    const leftWhale = ride.state().mode !== 'ride';
    const noJump = run(false, 900);
    document.getElementById('orbit').click();
    const leftMode = !ride.active;
    document.getElementById('ride').click();
    const retry = ride.active && ride.state().mode === 'cruise' && Math.abs(ride.state().whaleT - 8.8) < 1e-9 && ride.state().yaw === .68 && ride.state().speed === 2.9;
    return { jumped, noJump, leftWhale, leftMode, retry, steerRight, whaleRight };
  });
  await p.close();
  // Dragging during a ride leaves the orbit view alone; Escape closes the panel before leaving the ride.
  const q = await openPage(browser, url, 480, 270);
  await q.evaluate(() => { document.getElementById('ride').click(); });
  const home = await q.evaluate(() => JSON.stringify(live.view));
  await q.mouse.move(240, 100); await q.mouse.down(); await q.mouse.move(300, 70, { steps: 4 }); await q.mouse.up(); await q.mouse.wheel(0, 300);
  assert(await q.evaluate(() => JSON.stringify(live.view)) === home, 'drag during ride moved the orbit view');
  await q.click('#more'); await q.keyboard.press('Escape');
  assert(await q.evaluate(() => live.ride.active && document.getElementById('panel').hidden), 'Escape did not just close the panel');
  assert(await q.evaluate(() => document.getElementById('time').disabled), 'time slider is live during a ride');
  await q.close();
  assert(result.steerRight > .05, `right input does not steer right: ${result.steerRight}`);
  assert(result.whaleRight > .05, `right input slides left on the whale: ${result.whaleRight}`);
  const j = result.jumped, n = result.noJump;
  assert(j.landedAt > 0 && j.mode === 'ride' && j.ridingFrames >= 240, `scripted jump did not stay on whale: ${JSON.stringify(j)}`);
  assert(!n.landed && n.mode !== 'ride', 'no-jump control run unexpectedly landed');
  assert(j.minC >= .04 && j.maxC <= .14, `clearance out of bounds: ${j.minC}..${j.maxC}`);
  assert(result.leftWhale && result.leftMode && result.retry, `cannot leave ride and retry: ${JSON.stringify({ leftWhale: result.leftWhale, leftMode: result.leftMode, retry: result.retry })}`);
  assert(j.maxTurn < .14, `camera snaps: ${j.maxTurn} rad in one frame`);
  assert(j.occludesClouds === true, 'board is not in the scene used for cloud depth occlusion');
  return result;
}

// Play it as a person does: real key events through the page's own frame loop, reacting half a second late.
async function people(browser, url) {
  const run = async (w, h) => {
    const p = await openPage(browser, url, w, h);
    const out = await p.evaluate(() => {
      const ride = live.ride, hint = document.getElementById('ridehint'), out = { hints: [] };
      const key = (type, k, el = document.body) => el.dispatchEvent(new KeyboardEvent(type, { key: k, bubbles: true }));
      live.setLevel(0);
      const fov0 = ride.state().fov;
      live.setT(2);   // scrubbed, so paused
      document.getElementById('ride').click();
      const from = ride.state().pos.join();
      __step(10);
      out.moves = live.playing && ride.state().pos.join() !== from;
      key('keydown', ' ', document.getElementById('more'));
      __step(2);
      out.buttonSpaceIgnored = ride.state().mode === 'cruise';
      key('keydown', 'w'); window.dispatchEvent(new Event('blur'));
      out.blurReleases = !ride.inputs.up;
      const seen = [];
      for (let i = 0; i < 2400; i++) {
        __step(1);
        const st = ride.state(); seen.push(st);
        if (!out.hints.includes(hint.textContent)) out.hints.push(hint.textContent);
        if (st.mode === 'ride') { out.landedAt = i; break; }
        const was = seen[seen.length - 2];
        if (st.mode === 'air' && was.mode === 'air' && st.target.join() === was.target.join()) out.ringFrozen = true;
        const old = seen[seen.length - 31];
        if (old && old.hot && old.mode === 'cruise' && st.mode === 'cruise') { key('keydown', ' '); key('keyup', ' '); }
      }
      __step(60);
      out.riding = ride.state().mode === 'ride'; out.fov = ride.state().fov; out.ridingHint = hint.textContent;
      for (const id of ['orbit', 'ride', 'sun', 'fly', 'ride', 'ride', 'orbit']) { document.getElementById(id).click(); __step(2); }
      out.restored = !ride.active && hint.hidden && Math.abs(ride.state().fov - fov0) < .01;
      // Whoever misses one, two or three breaches still gets the whole ride on a later one.
      out.late = [1, 2, 3].map(skip => {
        document.getElementById('orbit').click(); document.getElementById('ride').click();
        const past = []; let breach = -1, was = ride.state().whaleT, frames = 0;
        for (let i = 0; i < 6000 && ride.state().mode !== 'ride'; i++) {
          ride.tick(1 / 60);
          const st = ride.state(); past.push(st);
          if (st.whaleT < was - 5) breach++;
          was = st.whaleT;
          const old = past[past.length - 31];
          if (old && old.hot && old.mode === 'cruise' && st.mode === 'cruise' && breach >= skip) { key('keydown', ' '); key('keyup', ' '); }
        }
        while (ride.state().mode === 'ride' && frames < 1200) { ride.tick(1 / 60); frames++; }
        return { skip, breach, seconds: frames / 60 };
      });
      return out;
    });
    await p.close();
    assert(out.moves, 'ride entered from a paused page is frozen');
    assert(out.blurReleases, 'a key stays held after the page loses focus');
    assert(out.hints.includes('Hang on…'), `no airborne hint: ${JSON.stringify(out.hints)}`);
    assert(out.buttonSpaceIgnored, 'Space on a focused button also jumped');
    assert(out.landedAt > 0 && out.riding, `a slow player with only Space did not land: ${JSON.stringify(out)}`);
    assert(!out.ringFrozen, 'the landing ring hangs in the air while the whale climbs');
    assert(out.hints.includes('Jump now!') && out.ridingHint.startsWith('Riding!'), `hints wrong: ${JSON.stringify(out.hints)}`);
    assert(out.restored, 'leaving the ride did not restore the view');
    for (const l of out.late) assert(l.breach === l.skip && l.seconds > 5, `missed breaches spoil the ride: ${JSON.stringify(out.late)}`);
    return out;
  };
  // Tiny pages keep this fast under software rendering; they get the touch wording.
  const wide = await run(192, 108), tall = await run(108, 234);
  assert(tall.fov > 76 && wide.fov < 76, `riding fov: tall ${tall.fov}, wide ${wide.fov}`);
  return { landedAt: [wide.landedAt, tall.landedAt] };
}

async function touchAndWide(browser, url) {
  const mobile = await openPage(browser, url, 390, 844, true);
  await mobile.evaluate(() => { live.setLevel(0); document.getElementById('ride').click(); });
  const touch = await mobile.evaluate(() => {
    const box = document.getElementById('touch').getBoundingClientRect();
    return { visible: box.width > 0 && getComputedStyle(document.getElementById('touch')).display !== 'none' };
  });
  assert(touch.visible, 'touch controls are not visible at 390px');
  await mobile.locator('#tleft').dispatchEvent('pointerdown', { pointerId: 9, pointerType: 'touch' });
  let input = await mobile.evaluate(() => ({ ...live.ride.inputs }));
  assert(input.left, 'left touch control did not set steering input');
  await mobile.locator('#tleft').dispatchEvent('pointerup', { pointerId: 9, pointerType: 'touch' });
  await mobile.locator('#tjump').dispatchEvent('pointerdown', { pointerId: 10, pointerType: 'touch' });
  const air = await mobile.evaluate(() => live.ride.state().mode);
  assert(air === 'air', 'touch jump did not launch the board');
  await mobile.evaluate(() => __step(2));
  await mobile.screenshot({ path: path.join(PROOFS, 'ride_390.png') });
  input = await mobile.evaluate(() => ({ ...live.ride.inputs }));
  assert(!input.left, 'left touch control did not release');
  await mobile.close();

  const wide = await openPage(browser, url, 1280, 720);
  await wide.evaluate(() => {
    live.setLevel(0); document.getElementById('ride').click();
    for (let i = 0; i < 80; i++) live.ride.tick(1 / 60);
    live.setPlay(false); __step(2);
  });
  await wide.screenshot({ path: path.join(PROOFS, 'ride_1280.png') });
  await wide.close();
}

async function sheet(browser, url) {
  const p = await openPage(browser, url, 640, 360);
  const got = await p.evaluate(() => {
    const ride = live.ride, wrap = x => Math.atan2(Math.sin(x), Math.cos(x)), frames = [], labels = [];
    live.setLevel(0); document.getElementById('ride').click();
    function steer() {
      const st = ride.state();
      if (st.target) {
        const dx = st.target[0] - st.pos[0], dz = st.target[2] - st.pos[2], a = wrap(Math.atan2(-dz, dx) - st.yaw);
        ride.setInput('left', a > .035); ride.setInput('right', a < -.035);
        ride.setInput('up', st.distance > 1.1); ride.setInput('down', st.distance < .65);
      }
    }
    function snap(label) {
      live.setPlay(false); __step(1);
      frames.push(document.getElementById('out').toDataURL('image/png').slice(22)); labels.push(label);
    }
    let jumped = false, airFrames = 0, rideFrames = 0, cueDone = false, airDone = false, landDone = false, climbDone = false;
    for (let i = 0; i < 1500 && frames.length < 6; i++) {
      steer();
      const st = ride.state();
      if (!jumped && st.hot && st.mode === 'cruise') { ride.jump(); jumped = true; }
      ride.tick(1 / 60);
      const now = ride.state();
      if (i === 12) snap('cruise');
      if (!cueDone && now.cueOn) { snap('cue'); cueDone = true; }
      if (jumped && now.mode === 'air') {
        airFrames++;
        if (!airDone && airFrames >= 8) { snap('air'); airDone = true; }
      }
      if (now.mode === 'ride') {
        rideFrames++;
        if (!landDone) { snap('landing'); landDone = true; }
        else if (!climbDone && rideFrames >= 75) { snap('climb'); climbDone = true; }
        else if (rideFrames >= 175) snap('sky');
      }
    }
    return { frames, labels, state: ride.state() };
  });
  await p.close();
  assert(got.frames.length === 6, `captured ${got.frames.length}/6 run frames`);
  got.frames.forEach((data, i) => savePng(path.join(PROOFS, `run_${i + 1}.png`), data));
  cp.execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '1', '-start_number', '1', '-i', 'run_%d.png', '-vf', 'tile=2x3', '-frames:v', '1', 'ride_sheet.png'], { cwd: PROOFS });
  got.frames.forEach((_, i) => fs.unlinkSync(path.join(PROOFS, `run_${i + 1}.png`)));
  return got;
}

(async () => {
  fs.mkdirSync(PROOFS, { recursive: true });
  const srv = await serve(), url = `http://127.0.0.1:${srv.address().port}/`;
  const { chromium } = require(process.env.PW || 'playwright');
  const browser = await chromium.launch({ executablePath: process.env.CHROME || (fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined), args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  try {
    if (process.env.ONLY === 'sheet') { await sheet(browser, url); return console.log('sheet written'); }
    const logic = await functional(browser, url);
    const pixels = await regression(browser, url);
    await touchAndWide(browser, url);
    const played = await people(browser, url);
    const run = await sheet(browser, url);
    console.log(JSON.stringify({ verdict: 'PASS', landedAt: logic.jumped.landedAt, ridingFrames: logic.jumped.ridingFrames, clearance: [logic.jumped.minC, logic.jumped.maxC], maxCameraTurnPerFrame: logic.jumped.maxTurn, steerRight: logic.steerRight, whaleRight: logic.whaleRight, noJumpLanded: logic.noJump.landed, slowPlayerLandedAt: played.landedAt, retry: logic.retry, regression: pixels, sheet: 'proofs/ride_sheet.png', screenshots: ['proofs/ride_390.png', 'proofs/ride_1280.png'], sheetLabels: run.labels }, null, 2));
  } finally { await browser.close(); srv.close(); }
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });
