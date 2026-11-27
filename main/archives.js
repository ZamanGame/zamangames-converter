// Archive intake: .zip .7z .rar -> extract to a temp folder, then convert what is inside.
// zip uses the dependency-free extractor; 7z/rar go through bsdtar (tar.exe ships with Windows 10+).
// Extracted paths are validated to stay inside the destination. The archive itself is never modified.
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const { extractZip } = require('../src/lib/zipExtract.cjs');
const conv = require('./converter');

const ARCHIVE_EXTS = ['.zip', '.7z', '.rar'];
const isArchive = (file) => ARCHIVE_EXTS.includes(path.extname(String(file || '')).toLowerCase());

function tarBin() {
  const sr = process.env.SystemRoot; const p = sr && path.join(sr, 'System32', 'tar.exe');
  return p && fs.existsSync(p) ? p : 'tar';
}

// bsdtar runs with the destination as cwd and a plain ASCII archive name inside it,
// because it mangles non-ASCII argument paths on Windows.
function extractTar(archive, dest) {
  fs.mkdirSync(dest, { recursive: true });
  const local = path.join(dest, '.zgc-in.arc');
  fs.copyFileSync(archive, local);
  try { cp.execFileSync(tarBin(), ['-xf', '.zgc-in.arc'], { cwd: dest, windowsHide: true, timeout: 600000, stdio: 'ignore' }); }
  finally { try { fs.rmSync(local, { force: true }); } catch { /* ignore */ } }
}

function* walk(dir) {
  let ents; try { ents = fs.readdirSync(dir, { withFileTypes: true }); } catch { return; }
  for (const e of ents) {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) yield* walk(full);
    else if (e.isFile()) yield full;
  }
}

// extract(archivePath, destDir) -> { ok, files?, error? }. Only disc images are picked up.
function extract(archivePath, destDir) {
  const ext = path.extname(String(archivePath || '')).toLowerCase();
  try {
    if (ext === '.zip') extractZip(archivePath, destDir);
    else if (ARCHIVE_EXTS.includes(ext)) extractTar(archivePath, destDir);
    else return { ok: false, error: 'bad_type' };
  } catch (e) {
    return { ok: false, error: 'extract_failed', reason: String((e && e.message) || e).slice(0, 200) };
  }
  const files = [...walk(destDir)].filter((f) => conv.accept(f));
  return { ok: true, files };
}

module.exports = { isArchive, extract, ARCHIVE_EXTS };
