// Archive intake: extension detection and zip extraction (stored entries, hand-built container).
const test = require('node:test'); const assert = require('node:assert');
const fs = require('fs'); const os = require('os'); const path = require('path');
const arch = require('../main/archives');

// Minimal stored-method zip writer (our extractor does not check CRCs).
function makeZip(dest, entries) {
  const chunks = []; const central = []; let offset = 0;
  for (const [name, content] of entries) {
    const nb = Buffer.from(name, 'utf8'); const data = Buffer.from(content);
    const lh = Buffer.alloc(30);
    lh.writeUInt32LE(0x04034b50, 0); lh.writeUInt16LE(20, 4); lh.writeUInt16LE(0, 6); lh.writeUInt16LE(0, 8);
    lh.writeUInt16LE(0, 10); lh.writeUInt16LE(0, 12); lh.writeUInt16LE(0, 14);
    lh.writeUInt32LE(0, 16); lh.writeUInt32LE(data.length, 18); lh.writeUInt32LE(data.length, 22);
    lh.writeUInt16LE(nb.length, 26); lh.writeUInt16LE(0, 28);
    chunks.push(lh, nb, data);
    const cd = Buffer.alloc(46);
    cd.writeUInt32LE(0x02014b50, 0); cd.writeUInt16LE(20, 4); cd.writeUInt16LE(20, 6); cd.writeUInt16LE(0, 8);
    cd.writeUInt16LE(0, 10); cd.writeUInt16LE(0, 12); cd.writeUInt16LE(0, 14); cd.writeUInt16LE(0, 16);
    cd.writeUInt32LE(0, 18); cd.writeUInt32LE(data.length, 20); cd.writeUInt32LE(data.length, 24);
    cd.writeUInt16LE(nb.length, 28); cd.writeUInt16LE(0, 30); cd.writeUInt16LE(0, 32);
    cd.writeUInt16LE(0, 34); cd.writeUInt16LE(0, 36); cd.writeUInt32LE(0, 38); cd.writeUInt32LE(offset, 42);
    central.push(cd, nb);
    offset += 30 + nb.length + data.length;
  }
  const cdStart = offset;
  const cdBuf = Buffer.concat(central);
  const eocd = Buffer.alloc(22);
  eocd.writeUInt32LE(0x06054b50, 0); eocd.writeUInt16LE(entries.length, 8); eocd.writeUInt16LE(entries.length, 10);
  eocd.writeUInt32LE(cdBuf.length, 12); eocd.writeUInt32LE(cdStart, 16);
  fs.writeFileSync(dest, Buffer.concat([...chunks, cdBuf, eocd]));
}

test('isArchive: zip/7z/rar only', () => {
  for (const f of ['a.zip', 'b.7Z', 'c.rar']) assert.equal(arch.isArchive(f), true, f);
  for (const f of ['a.cue', 'b.iso', 'c', null]) assert.equal(arch.isArchive(f), false, String(f));
});

test('extract: zip yields only the disc images inside', () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'arc-'));
  const zip = path.join(d, 'games.zip');
  makeZip(zip, [['Tekken 3.cue', 'cue-bytes'], ['readme.txt', 'hi'], ['sub/Tekken 3.bin', 'bin-bytes']]);
  const r = arch.extract(zip, path.join(d, 'out'));
  assert.equal(r.ok, true);
  assert.equal(r.files.length, 2);
  assert.ok(r.files.some((f) => f.endsWith('.cue')) && r.files.some((f) => f.endsWith('.bin')));
});

test('extract: rejects a non-archive and a corrupt zip cleanly', () => {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'arc-'));
  const txt = path.join(d, 'x.txt'); fs.writeFileSync(txt, 'x');
  assert.equal(arch.extract(txt, path.join(d, 'o1')).error, 'bad_type');
  const bad = path.join(d, 'x.zip'); fs.writeFileSync(bad, 'not a zip');
  assert.equal(arch.extract(bad, path.join(d, 'o2')).error, 'extract_failed');
});
