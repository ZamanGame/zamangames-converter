# CHD conversion through chdman, the official MAME tool (pinned download, SHA-256 verified).
# Converts the user's own disc images (cue/gdi/toc/bin -> createcd, iso -> createdvd).
# The source file is never modified or deleted; an existing output is never overwritten.
import os
import re
import subprocess
import threading

CD_EXTS = ('.cue', '.gdi', '.toc', '.bin')
DVD_EXTS = ('.iso',)
ARCHIVE_EXTS = ('.zip', '.7z', '.rar')


def detect_mode(path):
    ext = os.path.splitext(str(path or ''))[1].lower()
    if ext in CD_EXTS:
        return 'createcd'
    if ext in DVD_EXTS:
        return 'createdvd'
    return None


def accept(path):
    return detect_mode(path) is not None


def out_path_for(input_path, out_dir=None, exists=os.path.exists):
    folder = out_dir or os.path.dirname(input_path)
    base = os.path.splitext(os.path.basename(input_path))[0]
    out = os.path.join(folder, base + '.chd')
    n = 1
    while exists(out):
        n += 1
        out = os.path.join(folder, f'{base} ({n}).chd')
    return out


def build_args(mode, input_path, out):
    if mode not in ('createcd', 'createdvd'):
        raise ValueError('bad mode')
    return [mode, '-i', input_path, '-o', out]


_PCT = re.compile(r'(\d+(?:\.\d+)?)%\s*complete', re.I)


def parse_progress(line):
    m = _PCT.search(str(line or ''))
    return min(100.0, max(0.0, float(m.group(1)))) if m else None


# One conversion. chdman: path, or argv list (tests run the fake through the interpreter).
# cancel: threading.Event. on_progress(pct). Returns a dict; never raises for expected failures.
def convert(chdman, input_path, mode=None, out=None, on_progress=None, cancel=None):
    argv0 = [chdman] if isinstance(chdman, str) else list(chdman or [])
    mode = mode or detect_mode(input_path)
    if not argv0 or (isinstance(chdman, str) and not os.path.exists(chdman)):
        return {'ok': False, 'error': 'no_chdman'}
    if not input_path or not os.path.exists(input_path):
        return {'ok': False, 'error': 'no_input'}
    if not mode:
        return {'ok': False, 'error': 'bad_type'}
    out = out or out_path_for(input_path)
    try:
        proc = subprocess.Popen(argv0 + build_args(mode, input_path, out),
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors='replace',
                                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except OSError:
        return {'ok': False, 'error': 'spawn'}

    tail = []

    def reader():
        for line in proc.stdout:
            tail.append(line)
            pct = parse_progress(line)
            if pct is not None and on_progress:
                try:
                    on_progress(pct)
                except Exception:
                    pass

    t = threading.Thread(target=reader, daemon=True)
    t.start()
    if cancel is not None:
        def watch():
            cancel.wait()
            try:
                proc.kill()
            except OSError:
                pass
        threading.Thread(target=watch, daemon=True).start()
    proc.wait()
    t.join(timeout=5)
    text = ''.join(tail[-40:])
    if cancel is not None and cancel.is_set():
        try:
            os.unlink(out)
        except OSError:
            pass
        return {'ok': False, 'error': 'cancelled'}
    if proc.returncode != 0:
        try:
            os.unlink(out)
        except OSError:
            pass
        m = re.search(r'error[:\s]+(.+)', text, re.I)
        reason = (m.group(1) if m else (text.strip().splitlines() or [''])[-1]).strip()[:300]
        return {'ok': False, 'error': 'chdman_failed', 'reason': reason}
    if not os.path.exists(out) or os.path.getsize(out) == 0:
        return {'ok': False, 'error': 'empty_output'}
    if on_progress:
        try:
            on_progress(100.0)
        except Exception:
            pass
    return {'ok': True, 'out': out}
