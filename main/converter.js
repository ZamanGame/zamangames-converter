// CHD conversion through chdman, the official MAME tool (pinned download, SHA-256 verified).
// Converts the user's own disc images (cue/gdi/toc/bin -> createcd, iso -> createdvd).
// The source file is never modified or deleted; an existing output is never overwritten.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const CD_EXTS = ['.cue', '.gdi', '.toc', '.bin'];
const DVD_EXTS = ['.iso'];

function detectMode(file) {
  const ext = path.extname(String(file || '')).toLowerCase();
  if (CD_EXTS.includes(ext)) return 'createcd';
  if (DVD_EXTS.includes(ext)) return 'createdvd';
  return null;
}

function accept(file) { return detectMode(file) !== null; }

// Default output: next to the source, same base name; a chosen output folder keeps the base name.
// Never overwrites: "game (2).chd", "game (3).chd" and so on.
function outPathFor(input, outDir, existsFn) {
  const exists = existsFn || fs.existsSync;
  const dir = outDir || path.dirname(input);
  const base = path.basename(input, path.extname(input));
  let out = path.join(dir, base + '.chd');
  let n = 1;
  while (exists(out)) { n += 1; out = path.join(dir, `${base} (${n}).chd`); }
  return out;
}

function buildArgs(mode, input, out) {
  if (mode !== 'createcd' && mode !== 'createdvd') throw new Error('bad mode');
  return [mode, '-i', input, '-o', out];
}

// chdman prints "Compressing, 12.5% complete... (ratio=...)" while it works.
function parseProgress(line) {
  const m = /(\d+(?:\.\d+)?)%\s*complete/i.exec(String(line || ''));
  return m ? Math.min(100, Math.max(0, parseFloat(m[1]))) : null;
}

// One conversion. opts: { chdman, input, mode?, out?, onProgress(pct), signal }.
// Resolves { ok, out?, error?, reason? }. Never throws for expected failures.
function convert(opts) {
  return new Promise((resolve) => {
    const input = opts && opts.input;
    const mode = (opts && opts.mode) || detectMode(input);
    if (!opts || !opts.chdman || !fs.existsSync(opts.chdman)) return resolve({ ok: false, error: 'no_chdman' });
    if (!input || !fs.existsSync(input)) return resolve({ ok: false, error: 'no_input' });
    if (!mode) return resolve({ ok: false, error: 'bad_type' });
    const out = opts.out || outPathFor(input);
    let child;
    try {
      child = spawn(opts.chdman, buildArgs(mode, input, out), { windowsHide: true });
    } catch { return resolve({ ok: false, error: 'spawn' }); }
    let tail = '';
    const onData = (buf) => {
      const text = buf.toString('utf8');
      tail = (tail + text).slice(-4000);
      for (const ln of text.split(/\r?\n/)) {
        const pct = parseProgress(ln);
        if (pct !== null && opts.onProgress) { try { opts.onProgress(pct); } catch { /* listener */ } }
      }
    };
    child.stdout.on('data', onData);
    child.stderr.on('data', onData);
    if (opts.signal) {
      if (opts.signal.aborted) { try { child.kill(); } catch { /* gone */ } return resolve({ ok: false, error: 'cancelled' }); }
      opts.signal.addEventListener('abort', () => { try { child.kill(); } catch { /* gone */ } }, { once: true });
    }
    child.on('error', () => resolve({ ok: false, error: 'spawn' }));
    child.on('close', (code) => {
      if (opts.signal && opts.signal.aborted) { try { fs.unlinkSync(out); } catch { /* partial */ } return resolve({ ok: false, error: 'cancelled' }); }
      if (code !== 0) {
        try { fs.unlinkSync(out); } catch { /* partial */ }
        const m = /error[:\s]+(.+)/i.exec(tail);
        return resolve({ ok: false, error: 'chdman_failed', reason: (m ? m[1] : tail.trim().split('\n').pop() || '').slice(0, 300) });
      }
      if (!fs.existsSync(out) || fs.statSync(out).size === 0) return resolve({ ok: false, error: 'empty_output' });
      if (opts.onProgress) { try { opts.onProgress(100); } catch { /* listener */ } }
      resolve({ ok: true, out });
    });
  });
}

let nextId = 1;

// Sequential conversion queue: one chdman run at a time, per-item cancel.
class Queue {
  constructor() {
    this.items = [];
    this.outDir = null;
    this.running = false;
    this.onChange = null;
    this._current = null;
  }
  _emit() { if (this.onChange) { try { this.onChange(this.snapshot()); } catch { /* listener */ } } }
  snapshot() {
    return { outDir: this.outDir, running: this.running, items: this.items.map((i) => ({ ...i })) };
  }
  // entries: file paths, or { input, label?, outBase? } for files extracted from an archive
  // (label = archive name for display, outBase = the archive's folder for beside-source output).
  add(entries) {
    const added = []; const skipped = [];
    for (const e of entries || []) {
      const p = typeof e === 'string' ? e : e && e.input;
      const mode = detectMode(p);
      let exists = false; try { exists = fs.existsSync(p); } catch { /* unreadable */ }
      if (!mode || !exists) { skipped.push(p); continue; }
      if (this.items.some((i) => i.input === p && (i.status === 'queued' || i.status === 'running'))
        || added.some((i) => i.input === p)) { skipped.push(p); continue; }
      added.push({
        id: nextId++, input: p, mode, status: 'queued', pct: 0, out: null, error: null, reason: null,
        label: (typeof e === 'object' && e && e.label) || path.basename(p),
        outBase: (typeof e === 'object' && e && e.outBase) || null,
        cover: null,
      });
    }
    this.items.push(...added);
    this._emit();
    return { added: added.length, skipped: skipped.length };
  }
  cancel(id) {
    const it = this.items.find((i) => i.id === id);
    if (!it) return false;
    if (it.status === 'queued') { it.status = 'cancelled'; this._emit(); return true; }
    if (it.status === 'running' && this._current) { this._current.abort(); return true; }
    return false;
  }
  clearFinished() {
    const n = this.items.length;
    this.items = this.items.filter((i) => i.status === 'queued' || i.status === 'running');
    this._emit();
    return n - this.items.length;
  }
  setOutDir(dir) { this.outDir = dir || null; this._emit(); }
  async start(chdman) {
    if (this.running) return { ok: false, error: 'busy' };
    if (!chdman || !fs.existsSync(chdman)) return { ok: false, error: 'no_chdman' };
    if (this.outDir) { try { fs.mkdirSync(this.outDir, { recursive: true }); } catch { return { ok: false, error: 'no_outdir' }; } }
    this.running = true; this._emit();
    for (const it of this.items) {
      if (it.status !== 'queued') continue;
      const ctrl = new AbortController();
      this._current = ctrl;
      it.status = 'running'; it.pct = 0;
      it.out = outPathFor(it.input, this.outDir || it.outBase);
      this._emit();
      const r = await convert({
        chdman, input: it.input, mode: it.mode, out: it.out, signal: ctrl.signal,
        onProgress: (p) => { it.pct = p; this._emit(); },
      });
      if (r.ok) { it.status = 'done'; it.pct = 100; }
      else if (r.error === 'cancelled') { it.status = 'cancelled'; it.pct = 0; }
      else { it.status = 'error'; it.error = r.error; it.reason = r.reason || null; }
      this._emit();
      if (r.ok && this.onItemDone) { try { await this.onItemDone(it); } catch { /* hook */ } this._emit(); }
    }
    this._current = null;
    this.running = false; this._emit();
    return { ok: true };
  }
}

module.exports = { detectMode, accept, outPathFor, buildArgs, parseProgress, convert, Queue, CD_EXTS, DVD_EXTS };
