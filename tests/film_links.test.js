// A build dir that links to its film's own folders renders; a link that leaves the film does not.
const test = require('node:test'), assert = require('node:assert');
const fs = require('fs'), os = require('os'), path = require('path');
const { spawnSync } = require('child_process');

const prep = (file, from = 'build') => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'fk-links-'));
  try {
    const film = path.join(d, 'film'), build = path.join(film, 'build');
    fs.mkdirSync(path.join(film, 'assets'), { recursive: true });
    fs.mkdirSync(build);
    const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64');
    fs.writeFileSync(path.join(film, 'assets/a.png'), png);
    fs.writeFileSync(path.join(d, 'a.png'), png);
    fs.symlinkSync('../assets', path.join(build, 'assets'));
    fs.symlinkSync('..', path.join(film, 'lib'));
    fs.writeFileSync(path.join(build, 'a.png'), png);
    fs.symlinkSync('../..', path.join(build, 'out'));
    fs.writeFileSync(path.join(build, 'timeline.json'), JSON.stringify({ fps: 24, w: 16, h: 16, duration: 1, shots: [] }));
    for (const dir of [build, film]) {
      if (dir === film) fs.copyFileSync(path.join(build, 'timeline.json'), path.join(film, 'timeline.json'));
      fs.writeFileSync(path.join(dir, 'manifest.json'), JSON.stringify({ images: { p: { file, blur: [8] } } }));
    }
    return spawnSync('node', [path.join(__dirname, '../filmkit/canvas/render.js'), '--project', from === 'build' ? build : film, '--prep'], { encoding: 'utf8' });
  } finally { fs.rmSync(d, { recursive: true, force: true }); }
};

test('linked film folder is allowed', () => assert.doesNotMatch(prep('assets/a.png').stderr, /escapes the film/));
test('link out of the film is refused', () => assert.match(prep('out/a.png').stderr, /escapes the film/));
test('a film folder linking to its neighbour is refused', () => {
  assert.match(prep('lib/a.png', 'film').stderr, /escapes the film/);
});
