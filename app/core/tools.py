# CHD integrity check through chdman verify: same spawn discipline as conversion.
import os
import re
import subprocess
import threading

_PCT = re.compile(r'(\d+(?:\.\d+)?)%\s*complete', re.I)


def verify(chdman, input_path, on_pct=None):
    argv0 = [chdman] if isinstance(chdman, str) else list(chdman or [])
    if not argv0 or (isinstance(chdman, str) and not os.path.exists(chdman)):
        return {'ok': False, 'error': 'no_chdman'}
    if not input_path or not os.path.exists(input_path):
        return {'ok': False, 'error': 'no_input'}
    try:
        proc = subprocess.Popen(argv0 + ['verify', '-i', input_path],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors='replace',
                                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except OSError:
        return {'ok': False, 'error': 'spawn'}
    tail = []
    for line in proc.stdout:
        tail.append(line)
        m = _PCT.search(line)
        if m and on_pct:
            try:
                on_pct(min(100.0, float(m.group(1))))
            except Exception:
                pass
    proc.wait()
    if proc.returncode == 0:
        if on_pct:
            try:
                on_pct(100.0)
            except Exception:
                pass
        return {'ok': True}
    text = ''.join(tail[-40:])
    m = re.search(r'error[:\s]+(.+)', text, re.I)
    reason = (m.group(1) if m else (text.strip().splitlines() or [''])[-1]).strip()[:300]
    return {'ok': False, 'error': 'verify_failed', 'reason': reason}
