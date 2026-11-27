// CHD verify through a fake chdman (spawn patch pattern, no real images).
const test = require('node:test'); const assert = require('node:assert');
const fs = require('fs'); const os = require('os'); const path = require('path');

const ROUTE = {};
const cp = require('child_process');
const realSpawn = cp.spawn;
cp.spawn = (cmd, args, opts) => {
  const script = ROUTE[cmd];
  return script ? realSpawn(process.execPath, [script, ...(args || [])], opts) : realSpawn(cmd, args, opts);
};
const tools = require('../main/tools');

function fake(dir, kind) {
  const marker = path.join(dir, 'fake-' + kind + '.marker');
  fs.writeFileSync(marker, kind);
  ROUTE[marker] = path.join(__dirname, 'fixtures', kind === 'ok' ? 'fake-chdman-verify.js' : 'fake-chdman-verify-fail.js');
  return marker;
}

test('verify: healthy file reports progress and ok', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'vfy-'));
  const f = path.join(d, 'game.chd'); fs.writeFileSync(f, 'chd');
  const pcts = [];
  const r = await tools.verify({ chdman: fake(d, 'ok'), input: f, onPct: (p) => pcts.push(p) });
  assert.equal(r.ok, true);
  assert.deepEqual(pcts, [12.5, 87, 100]);
});

test('verify: corrupt file carries the reason', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'vfy-'));
  const f = path.join(d, 'bad.chd'); fs.writeFileSync(f, 'chd');
  const r = await tools.verify({ chdman: fake(d, 'fail'), input: f });
  assert.equal(r.ok, false); assert.equal(r.error, 'verify_failed');
  assert.match(r.reason, /SHA1/);
});

test('verify: missing tool or input are clean errors', async () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'vfy-'));
  const f = path.join(d, 'game.chd'); fs.writeFileSync(f, 'chd');
  assert.equal((await tools.verify({ chdman: path.join(d, 'none'), input: f })).error, 'no_chdman');
  assert.equal((await tools.verify({ chdman: fake(d, 'ok'), input: path.join(d, 'none.chd') })).error, 'no_input');
});
