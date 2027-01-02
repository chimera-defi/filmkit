// node --test: the static edit-notes page exports timestamped notes an agent can read
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), vm = require('vm');
const html = fs.readFileSync('filmkit/review/notes.html', 'utf8');

test('edit notes page: phone-sized static UI, pure export formatting', () => {
  assert.ok(html.split('\n').length <= 250, 'page must stay under 250 lines');
  assert.match(html, /name="viewport" content="width=device-width/);
  for (const id of ['v', 'pick', 'add', 'form', 'note', 'expJson', 'expTxt', 'list']) {
    assert.match(html, new RegExp('id="' + id + '"'), 'missing #' + id);
  }
  assert.match(html, /<video[^>]+controls/);
  assert.match(html, /v\.pause\(\)/);
  assert.doesNotMatch(html, /<script[^>]+src=/, 'no external scripts');
  assert.doesNotMatch(html, /https?:\/\//, 'no network dependencies');

  const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
  const sandbox = { window: {} };
  vm.runInNewContext(script, sandbox);
  const FN = sandbox.window.FilmNotes;
  assert.strictEqual(FN.fmt(0), '0:00.0');
  assert.strictEqual(FN.fmt(12.34), '0:12.3');
  assert.strictEqual(FN.fmt(125.06), '2:05.1');
  assert.strictEqual(FN.fmt(59.94), '0:59.9');
  assert.strictEqual(FN.fmt(59.97), '1:00.0');
  assert.strictEqual(FN.fmt(119.96), '2:00.0');

  const data = JSON.parse(JSON.stringify(FN.exportData('out/final.mp4', [
    { t: 9.4567, text: 'later note' },
    { t: 1.2, text: 'first line\nsecond line' }
  ], 30.5)));
  assert.deepStrictEqual(data.notes, [
    { t: 1.2, time: '0:01.2', text: 'first line\nsecond line' },
    { t: 9.457, time: '0:09.5', text: 'later note' }
  ]);
  assert.strictEqual(data.film, 'out/final.mp4');
  assert.strictEqual(data.duration, 30.5);
  assert.strictEqual(FN.toText(data),
    '# Edit notes: out/final.mp4\n# duration: 0:30.5\n0:01.2  first line\n        second line\n0:09.5  later note\n');
  assert.strictEqual(FN.toText({ film: '', duration: 0, notes: [] }), '# Edit notes: film\n');
});

test('edit notes page: malformed stored notes are ignored, not rendered', () => {
  const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
  const el = () => ({ addEventListener() {}, append() {}, focus() {}, click() {}, remove() {}, load() {}, pause() {}, style: {}, files: [], textContent: '', value: '', disabled: false, hidden: false, src: '' });
  const els = {};
  const document = {
    getElementById: id => els[id] || (els[id] = el()),
    createElement: () => el(),
    createTextNode: t => ({ text: t }),
    body: { append() {} }
  };
  const store = { 'film-notes:x.mp4': JSON.stringify([null, { t: 'bad', text: 'x' }, { t: -1, text: 'y' }, { t: 2, text: 'keep' }]) };
  const localStorage = { getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = v; } };
  const sandbox = { window: {}, document, localStorage, location: { search: '?film=x.mp4' }, URLSearchParams, URL: { createObjectURL: () => 'blob:x', revokeObjectURL() {} }, setTimeout, console };
  vm.runInNewContext(script, sandbox);
  assert.strictEqual(els.status.textContent, '1 note');
  const FN = sandbox.window.FilmNotes;
  assert.deepStrictEqual(JSON.parse(JSON.stringify(FN.cleanNotes([null, { t: 'bad', text: 'x' }, { t: -1, text: 'y' }, { t: 2, text: 'keep' }]))), [{ t: 2, text: 'keep' }]);
  assert.deepStrictEqual(JSON.parse(JSON.stringify(FN.exportData('f.mp4', [null, { t: 1, text: 'ok' }], 3).notes)), [{ t: 1, time: '0:01.0', text: 'ok' }]);
});
