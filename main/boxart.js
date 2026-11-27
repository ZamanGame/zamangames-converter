// Optional box-art lookup, user-enabled only. Matches the game name against the bundled
// per-system name index, then fetches the cover from the public libretro thumbnails server
// (HTTPS, host allowlist, size cap). Saved beside the converted CHD as <name>.png.
const fs = require('fs');
const path = require('path');

const BASE = 'https://thumbnails.libretro.com';
const GITHUB_RAW = 'https://raw.githubusercontent.com/libretro-thumbnails';
const HOSTS = [/^thumbnails\.libretro\.com$/, /^raw\.githubusercontent\.com$/];
const MAX_BYTES = 20 * 1024 * 1024;

const INDEXES = {
  ps1: () => require('../src/data/cover-index/ps1.json'),
  ps2: () => require('../src/data/cover-index/ps2.json'),
  psp: () => require('../src/data/cover-index/psp.json'),
  dc: () => require('../src/data/cover-index/dc.json'),
};
const cache = {};
function indexFor(systemId) {
  if (!INDEXES[systemId]) return null;
  if (!cache[systemId]) { try { cache[systemId] = INDEXES[systemId](); } catch { return null; } }
  return cache[systemId];
}

const normKey = (n) => String(n).toLowerCase().replace(/\.png$/i, '').replace(/[^a-z0-9]+/g, '');
const ARTICLE_RE = /^(The|A|An) (.+?)(\s[-:].*)?$/;

// Candidate lookup keys for one file base name, most specific first.
function candidates(base) {
  const b = String(base || '').replace(/_/g, ' ').trim();
  const noTags = b.replace(/\s*\[[^\]]*\]/g, '').trim();
  const noParens = noTags.replace(/\s*\([^)]*\)/g, '').trim();
  const withArticleLast = (t) => { const m = t.match(ARTICLE_RE); return m ? `${m[2]}, ${m[1]}${m[3] || ''}` : t; };
  const out = [];
  for (const v of [b, noTags, withArticleLast(noTags), noParens, withArticleLast(noParens)]) {
    const k = normKey(v);
    if (k && !out.includes(k)) out.push(k);
  }
  return out;
}

// match(systemId, baseName) -> exact libretro file name or null.
function match(systemId, baseName) {
  const idx = indexFor(systemId);
  if (!idx || !idx.names) return null;
  for (const k of candidates(baseName)) { if (idx.names[k]) return idx.names[k]; }
  return null;
}

const libretroName = (name) => String(name).replace(/[&*\/:`<>?\\|"]/g, '_').replace(/\s+/g, ' ').trim();
function urls(idx, name) {
  const f = idx.folder;
  return [
    `${BASE}/${encodeURIComponent(f)}/Named_Boxarts/${encodeURIComponent(libretroName(name))}.png`,
    `${GITHUB_RAW}/${encodeURIComponent(f.replace(/ /g, '_'))}/master/Named_Boxarts/${encodeURIComponent(libretroName(name))}.png`,
  ];
}

const hostOk = (u) => { try { const x = new URL(u); return x.protocol === 'https:' && HOSTS.some((r) => r.test(x.hostname)); } catch { return false; } };

async function download(url, dest) {
  if (!hostOk(url)) throw new Error('blocked_host');
  const res = await fetch(url, { redirect: 'manual', headers: { 'User-Agent': 'ZamanGamesConverter' } });
  if (res.status >= 300 && res.status < 400 && res.headers.get('location')) {
    const next = new URL(res.headers.get('location'), url).toString();
    return download(next, dest); // allowlisted hosts only, one hop at a time
  }
  if (!res.ok) throw new Error('http_' + res.status);
  const total = Number(res.headers.get('content-length')) || 0;
  if (total > MAX_BYTES) throw new Error('too_big');
  const buf = Buffer.from(await res.arrayBuffer());
  if (buf.length > MAX_BYTES) throw new Error('too_big');
  fs.writeFileSync(dest, buf);
  return dest;
}

// fetch(systemId, baseName, destPng) -> { ok, name?, error? }. Never throws for expected failures.
async function fetch(systemId, baseName, destPng) {
  const idx = indexFor(systemId);
  if (!idx) return { ok: false, error: 'unsupported_system' };
  const name = match(systemId, baseName);
  if (!name) return { ok: false, error: 'no_match' };
  for (const u of urls(idx, name)) {
    try { await download(u, destPng); return { ok: true, name }; }
    catch { /* try the fallback host */ }
  }
  return { ok: false, error: 'offline' };
}

module.exports = { match, candidates, fetch, urls, normKey };
