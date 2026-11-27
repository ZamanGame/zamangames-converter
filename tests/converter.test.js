// CHD conversion core and queue: mode detection, output naming, progress parsing, the spawn
// wrapper and the sequential queue, using a fake chdman driven through node so the tests run
// identically on Linux and Windows. No real disc images anywhere.
const test = require('node:test'); const assert = require('node:assert');
const fs = require('fs'); const os = require('os'); const path = require('path');

const FIX = (n) => path.join(__dirname, 'fixtures', n);
const ROUTE = {}; // marker path -> fake script; convert() spawns the marker, we run the script
const cp = require('child_process');
const realSpawn = cp.spawn;
cp.spawn = (cmd, args, opts) => {
  const script = ROUTE[cmd];
  return script ? realSpawn(process.execPath, [script, ...(args || [])], opts) : realSpawn(cmd, args, opts);
};
// must be required AFTER the spawn patch: converter.js captures spawn at module load
const conv = require('../main/converter');

function fakeChdman(dir, kind) {
  const marker = path.join(dir, 'fake-chdman-' + (kind || 'ok') + '.marker');
  fs.writeFileSync(marker, kind || 'ok'); // convert() checks the tool path exists
  ROUTE[marker] = FIX(kind === 'fail' ? 'fake-chdman-fail.js' : kind === 'slow' ? 'fake-chdman-slow.js' : 'fake-chdman.js');
  return marker;
}

test('detectMode: cue/gdi/toc/bin are CD, iso is DVD, anything else rejected', () => {
  for (const f of ['a.cue', 'b.GDI', 'c.toc', 'd.bin']) assert.equal(conv.detectMode(f), 'createcd', f);
  assert.equal(conv.detectMode('e.iso'), 'createdvd');
  for (const f of ['f.chd', 'g.exe', 'h.zip', '', null]) assert.equal(conv.detectMode(f), null, String(f));
  assert.equal(conv.accept('x.cue'), true); assert.equal(conv.accept('x.chd'), false);
});

test('outPathFor: default beside the source, chosen folder honored, never overwrites', () => {
  const base = path.join('roms', 'ps2');
  const exists = new Set([path.join(base, 'game.chd'), path.join(base, 'game (2).chd')]);
  assert.equal(conv.outPathFor(path.join(base, 'game.iso'), null, (p) => exists.has(p)), path.join(base, 'game (3).chd'));
  assert.equal(conv.outPathFor(path.join(base, 'other.iso'), path.join('out'), (p) => exists.has(p)), path.join('out', 'other.chd'));
});

test('buildArgs and parseProgress', () => {
  assert.deepEqual(conv.buildArgs('createcd', path.join('in', 'a.cue'), path.join('out', 'a.chd')), ['createcd', '-i', path.join('in', 'a.cue'), '-o', path.join('out', 'a.chd')]);
  assert.throws(() => conv.buildArgs('nope', 'a', 'b'));
  assert.equal(conv.parseProgress('Compressing, 12.5% complete... (ratio=40.0%)'), 12.5);
  assert.equal(conv.parseProgress('Compressing, 99% complete...'), 99);
  assert.equal(conv.parseProgress('Input:   a.cue'), null);
  assert.equal(conv.parseProgress('Compressing, 250% complete...'), 100);
});

test('convert: success path reports progress and returns the output', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnv-'));
  const bin = fakeChdman(d);
  const input = path.join(d, 'game.cue'); fs.writeFileSync(input, 'cue');
  const pcts = [];
  const r = await conv.convert({ chdman: bin, input, onProgress: (p) => pcts.push(p) });
  assert.equal(r.ok, true);
  assert.equal(r.out, path.join(d, 'game.chd'));
  assert.ok(fs.existsSync(r.out));
  assert.deepEqual(pcts, [12.5, 87, 100]);
});

test('convert: chdman failure deletes the partial output and carries the reason', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnv-'));
  const bin = fakeChdman(d, 'fail');
  const input = path.join(d, 'bad.cue'); fs.writeFileSync(input, 'cue');
  const r = await conv.convert({ chdman: bin, input });
  assert.equal(r.ok, false); assert.equal(r.error, 'chdman_failed');
  assert.match(r.reason, /broken image/);
  assert.ok(!fs.existsSync(path.join(d, 'bad.chd')));
});

test('convert: cancel kills the run and removes the partial file', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnv-'));
  const bin = fakeChdman(d, 'slow');
  const input = path.join(d, 'game.cue'); fs.writeFileSync(input, 'cue');
  const ctrl = new AbortController();
  const p = conv.convert({ chdman: bin, input, signal: ctrl.signal });
  setTimeout(() => ctrl.abort(), 100);
  const r = await p;
  assert.equal(r.ok, false); assert.equal(r.error, 'cancelled');
  assert.ok(!fs.existsSync(path.join(d, 'game.chd')));
});

test('convert: missing tool or input are clean errors, never throws', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnv-'));
  const input = path.join(d, 'game.cue'); fs.writeFileSync(input, 'cue');
  assert.equal((await conv.convert({ chdman: path.join(d, 'none'), input })).error, 'no_chdman');
  assert.equal((await conv.convert({ chdman: fakeChdman(d), input: path.join(d, 'none.cue') })).error, 'no_input');
  const txt = path.join(d, 'game.txt'); fs.writeFileSync(txt, 'not a disc');
  assert.equal((await conv.convert({ chdman: fakeChdman(d), input: txt })).error, 'bad_type');
});

test('queue: add filters bad types and dedupes, snapshot is a copy', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnvq-'));
  const a = path.join(d, 'a.cue'); fs.writeFileSync(a, 'cue');
  const b = path.join(d, 'b.iso'); fs.writeFileSync(b, 'iso');
  const bad = path.join(d, 'c.txt'); fs.writeFileSync(bad, 'txt');
  const q = new conv.Queue();
  let r = q.add([a, b, bad, a]);
  assert.equal(r.added, 2); assert.equal(r.skipped, 2);
  const snap = q.snapshot();
  assert.equal(snap.items.length, 2);
  snap.items[0].status = 'hacked';
  assert.equal(q.items[0].status, 'queued');
});

test('queue: runs items in order to done, outputs land beside the source', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnvq-'));
  const bin = fakeChdman(d);
  const a = path.join(d, 'a.cue'); fs.writeFileSync(a, 'cue');
  const b = path.join(d, 'b.iso'); fs.writeFileSync(b, 'iso');
  const q = new conv.Queue();
  q.add([a, b]);
  const r = await q.start(bin);
  assert.equal(r.ok, true);
  assert.deepEqual(q.items.map((i) => i.status), ['done', 'done']);
  assert.ok(fs.existsSync(path.join(d, 'a.chd')));
  assert.ok(fs.existsSync(path.join(d, 'b.chd')));
});

test('queue: chosen output folder is honored and never overwrites', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnvq-'));
  const bin = fakeChdman(d);
  const a = path.join(d, 'a.cue'); fs.writeFileSync(a, 'cue');
  const out = path.join(d, 'out');
  const q = new conv.Queue();
  q.setOutDir(out);
  q.add([a]);
  await q.start(bin);
  assert.ok(fs.existsSync(path.join(out, 'a.chd')));
  q.clearFinished();
  q.add([a]);
  await q.start(bin);
  assert.ok(fs.existsSync(path.join(out, 'a (2).chd')));
});

test('queue: cancel a queued item keeps it out of the run', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnvq-'));
  const bin = fakeChdman(d);
  const a = path.join(d, 'a.cue'); fs.writeFileSync(a, 'cue');
  const b = path.join(d, 'b.cue'); fs.writeFileSync(b, 'cue');
  const q = new conv.Queue();
  q.add([a, b]);
  q.cancel(q.items[1].id);
  await q.start(bin);
  assert.deepEqual(q.items.map((i) => i.status), ['done', 'cancelled']);
});

test('queue: refuses to start without chdman', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cnvq-'));
  const a = path.join(d, 'a.cue'); fs.writeFileSync(a, 'cue');
  const q = new conv.Queue();
  q.add([a]);
  const r = await q.start(path.join(d, 'none'));
  assert.equal(r.ok, false); assert.equal(r.error, 'no_chdman');
  assert.equal(q.items[0].status, 'queued');
});
