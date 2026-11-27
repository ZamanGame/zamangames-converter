// CHD integrity check through chdman verify: same spawn discipline as conversion.
const { spawn } = require('child_process');
const fs = require('fs');

// verify({ chdman, input, onPct, signal }) -> { ok, error?, reason? }
function verify(opts) {
  return new Promise((resolve) => {
    if (!opts || !opts.chdman || !fs.existsSync(opts.chdman)) return resolve({ ok: false, error: 'no_chdman' });
    if (!opts.input || !fs.existsSync(opts.input)) return resolve({ ok: false, error: 'no_input' });
    let child;
    try { child = spawn(opts.chdman, ['verify', '-i', opts.input], { windowsHide: true }); }
    catch { return resolve({ ok: false, error: 'spawn' }); }
    let tail = '';
    const onData = (buf) => {
      const text = buf.toString('utf8');
      tail = (tail + text).slice(-4000);
      for (const ln of text.split(/\r?\n/)) {
        const m = /(\d+(?:\.\d+)?)%\s*complete/i.exec(ln);
        if (m && opts.onPct) { try { opts.onPct(Math.min(100, parseFloat(m[1]))); } catch { /* listener */ } }
      }
    };
    child.stdout.on('data', onData);
    child.stderr.on('data', onData);
    child.on('error', () => resolve({ ok: false, error: 'spawn' }));
    child.on('close', (code) => {
      if (code === 0) { if (opts.onPct) { try { opts.onPct(100); } catch { /* listener */ } } return resolve({ ok: true }); }
      const m = /error[:\s]+(.+)/i.exec(tail);
      resolve({ ok: false, error: 'verify_failed', reason: (m ? m[1] : tail.trim().split('\n').pop() || '').slice(0, 300) });
    });
  });
}

module.exports = { verify };
