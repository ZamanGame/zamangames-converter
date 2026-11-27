// Pinned chdman install: one official MAME release artifact, HTTPS only, host allowlist,
// SHA-256 checked against data/pins.json before anything is extracted, size-capped.
// Windows 10+ ships bsdtar as tar.exe, which unpacks the 7z self-extract archive.
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const { createHash } = require('crypto');

const PIN = (() => { try { return require('../data/pins.json').chdman; } catch { return null; } })();
const HOSTS = [/^github\.com$/, /^objects\.githubusercontent\.com$/, /^release-assets\.githubusercontent\.com$/];
const hostOk = (u) => { try { const x = new URL(u); return x.protocol === 'https:' && HOSTS.some((r) => r.test(x.hostname)); } catch { return false; } };

const NET_CODES = ['ECONNRESET', 'ECONNREFUSED', 'ENOTFOUND', 'EAI_AGAIN', 'ETIMEDOUT', 'EPIPE', 'UND_ERR_SOCKET'];
const isNetErr = (e) => e && (e.name === 'TypeError' || NET_CODES.includes(e.code) || !!(e.cause && NET_CODES.includes(e.cause.code)));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function downloadOnce(url, dest, maxBytes, onPct, signal) {
  let cur = url;
  for (let hop = 0; hop < 5; hop++) {
    if (signal && signal.aborted) throw new Error('cancelled');
    if (!hostOk(cur)) throw new Error('blocked_host');
    const res = await fetch(cur, { redirect: 'manual', headers: { 'User-Agent': 'ZamanGamesConverter' } });
    if (res.status >= 300 && res.status < 400 && res.headers.get('location')) { cur = new URL(res.headers.get('location'), cur).toString(); continue; }
    if (!res.ok) throw new Error('http_' + res.status);
    const total = Number(res.headers.get('content-length')) || 0;
    if (total > maxBytes) throw new Error('too_big');
    const hash = createHash('sha256');
    const out = fs.createWriteStream(dest);
    let got = 0;
    const reader = res.body.getReader();
    const onAbort = () => { try { reader.cancel(); } catch { /* none */ } };
    if (signal) signal.addEventListener('abort', onAbort);
    try {
      for (;;) {
        const { done, value } = await reader.read(); if (done) break;
        got += value.length; if (got > maxBytes) { out.destroy(); throw new Error('too_big'); }
        hash.update(value);
        if (!out.write(value)) await new Promise((r) => out.once('drain', r));
        if (total) onPct(Math.min(99, Math.floor(got * 100 / total)));
      }
    } catch (e) {
      await new Promise((r) => { if (out.closed) return r(); out.once('close', r); out.destroy(); });
      throw e;
    } finally { if (signal) signal.removeEventListener('abort', onAbort); }
    await new Promise((r, j) => { out.on('close', r); out.on('error', j); out.end(); });
    if (signal && signal.aborted) throw new Error('cancelled');
    if (total && got !== total) throw new Error('incomplete');
    return { sha256: hash.digest('hex'), bytes: got };
  }
  throw new Error('too_many_redirects');
}

function tarBin() {
  const sr = process.env.SystemRoot; const p = sr && path.join(sr, 'System32', 'tar.exe');
  return p && fs.existsSync(p) ? p : 'tar';
}

// bsdtar on Windows mangles non-ASCII paths given as arguments (an Arabic user name is common),
// so it runs with the destination as cwd and a plain ASCII archive name inside it.
function extract7z(archive, dest) {
  fs.mkdirSync(dest, { recursive: true });
  const local = path.join(dest, '.zgc-in.7z');
  fs.copyFileSync(archive, local);
  try { cp.execFileSync(tarBin(), ['-xf', '.zgc-in.7z'], { cwd: dest, windowsHide: true, timeout: 300000, stdio: 'ignore' }); }
  finally { try { fs.rmSync(local, { force: true }); } catch { /* ignore */ } }
}

function findExe(dir, re, depth = 3) {
  let ents; try { ents = fs.readdirSync(dir, { withFileTypes: true }); } catch { return null; }
  for (const e of ents) if (e.isFile() && re.test(e.name)) return path.join(dir, e.name);
  if (depth > 0) for (const e of ents) if (e.isDirectory()) { const r = findExe(path.join(dir, e.name), re, depth - 1); if (r) return r; }
  return null;
}

// install(destDir, onPct, signal) -> { ok, exe?, error? }
async function install(destDir, onPct, signal) {
  if (!PIN || !PIN.parts || !PIN.parts.length) return { ok: false, error: 'no_pin' };
  const part = PIN.parts[0];
  const tmp = path.join(destDir, '.zgc-dl.tmp');
  fs.mkdirSync(destDir, { recursive: true });
  let last = null;
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      const r = await downloadOnce(part.url, tmp, part.bytes + 1024, onPct, signal);
      if (r.sha256 !== part.sha256) { try { fs.unlinkSync(tmp); } catch { /* none */ } return { ok: false, error: 'hash_mismatch' }; }
      extract7z(tmp, destDir);
      try { fs.unlinkSync(tmp); } catch { /* none */ }
      const exe = findExe(destDir, new RegExp(PIN.exe, 'i'));
      if (!exe) return { ok: false, error: 'exe_missing' };
      if (onPct) onPct(100);
      return { ok: true, exe };
    } catch (e) {
      last = (signal && signal.aborted) ? 'cancelled' : (isNetErr(e) ? 'offline' : String((e && e.message) || e));
      try { fs.unlinkSync(tmp); } catch { /* none */ }
      if (last === 'cancelled' || last === 'blocked_host' || last === 'too_big' || attempt === 3) return { ok: false, error: last };
      await sleep(250 * attempt);
    }
  }
  return { ok: false, error: last || 'failed' };
}

module.exports = { install, findExe, PIN };
