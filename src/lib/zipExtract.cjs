// Dependency-free zip extractor (stored + deflate). Rejects paths that escape the destination.
const fs = require('fs');
const path = require('path');
const { inflateRawSync } = require('zlib');
function extractZip(zipPath, destDir) {
  const buf = fs.readFileSync(zipPath);
  let eocd = -1;
  for (let i = buf.length - 22; i >= Math.max(0, buf.length - 65558); i--) if (buf.readUInt32LE(i) === 0x06054b50) { eocd = i; break; }
  if (eocd < 0) throw new Error('not a zip file');
  const count = buf.readUInt16LE(eocd + 10); let offset = buf.readUInt32LE(eocd + 16);
  const root = path.resolve(destDir); const out = [];
  for (let n = 0; n < count; n++) {
    if (buf.readUInt32LE(offset) !== 0x02014b50) throw new Error('bad central directory');
    const method = buf.readUInt16LE(offset + 10), compSize = buf.readUInt32LE(offset + 20);
    const nameLen = buf.readUInt16LE(offset + 28), extraLen = buf.readUInt16LE(offset + 30), commentLen = buf.readUInt16LE(offset + 32);
    const localOffset = buf.readUInt32LE(offset + 42);
    const name = buf.toString('utf8', offset + 46, offset + 46 + nameLen).replace(/\\/g, '/');
    offset += 46 + nameLen + extraLen + commentLen;
    if (name.endsWith('/')) continue;
    const target = path.resolve(root, name);
    if (!target.startsWith(root + path.sep)) throw new Error('unsafe path in zip: ' + name);
    const dataStart = localOffset + 30 + buf.readUInt16LE(localOffset + 26) + buf.readUInt16LE(localOffset + 28);
    const data = buf.subarray(dataStart, dataStart + compSize);
    const content = method === 0 ? data : method === 8 ? inflateRawSync(data) : null;
    if (content === null) throw new Error('unsupported zip method ' + method);
    fs.mkdirSync(path.dirname(target), { recursive: true }); fs.writeFileSync(target, content); out.push(target);
  }
  return out;
}
module.exports = { extractZip };
