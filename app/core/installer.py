# Pinned chdman install: one official MAME release artifact, HTTPS only, host allowlist,
# SHA-256 checked against data/pins.json before anything is extracted, size-capped.
# Windows 10+ ships bsdtar as tar.exe, which unpacks the 7z self-extract archive.
import hashlib
import json
import os
import shutil
import subprocess
import time
import urllib.parse
import urllib.request

from ..resources import resource_path

_DATA = resource_path(os.path.join('data', 'pins.json'))
try:
    with open(_DATA, encoding='utf-8') as f:
        PIN = json.load(f).get('chdman')
except OSError:
    PIN = None

HOSTS = ('github.com', 'objects.githubusercontent.com', 'release-assets.githubusercontent.com')


def _host_ok(url):
    try:
        p = urllib.parse.urlparse(url)
        return p.scheme == 'https' and (p.hostname or '') in HOSTS
    except Exception:
        return False


def _download_once(url, dest, max_bytes, on_pct):
    cur = url
    for _hop in range(5):
        if not _host_ok(cur):
            raise ValueError('blocked_host')
        req = urllib.request.Request(cur, headers={'User-Agent': 'ZamanGamesConverter'})
        with urllib.request.urlopen(req, timeout=60) as res:
            if res.status in (301, 302, 303, 307, 308) and res.headers.get('Location'):
                cur = urllib.parse.urljoin(cur, res.headers['Location'])
                continue
            if res.status != 200:
                raise ValueError('http_' + str(res.status))
            total = int(res.headers.get('Content-Length') or 0)
            if total > max_bytes:
                raise ValueError('too_big')
            h = hashlib.sha256()
            got = 0
            with open(dest, 'wb') as out:
                while True:
                    chunk = res.read(1 << 18)
                    if not chunk:
                        break
                    got += len(chunk)
                    if got > max_bytes:
                        raise ValueError('too_big')
                    h.update(chunk)
                    out.write(chunk)
                    if total and on_pct:
                        on_pct(min(99, got * 100 // total))
            if total and got != total:
                raise ValueError('incomplete')
            return h.hexdigest(), got
    raise ValueError('too_many_redirects')


def _tar_bin():
    sr = os.environ.get('SystemRoot')
    p = os.path.join(sr, 'System32', 'tar.exe') if sr else None
    return p if p and os.path.exists(p) else 'tar'


def _extract_7z(archive, dest):
    os.makedirs(dest, exist_ok=True)
    local = os.path.join(dest, '.zgc-in.7z')
    try:
        shutil.copyfile(archive, local)
        subprocess.run([_tar_bin(), '-xf', '.zgc-in.7z'], cwd=dest, check=True,
                       timeout=300, capture_output=True,
                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    finally:
        try:
            os.unlink(local)
        except OSError:
            pass


def find_exe(folder, name_re=r'^chdman\.exe$', depth=3):
    import re as _re
    rx = _re.compile(name_re, _re.I)
    try:
        ents = list(os.scandir(folder))
    except OSError:
        return None
    for e in ents:
        if e.is_file() and rx.match(e.name):
            return e.path
    if depth > 0:
        for e in ents:
            if e.is_dir():
                r = find_exe(e.path, name_re, depth - 1)
                if r:
                    return r
    return None


_NET = ('URLError', 'TimeoutError', 'ConnectionError', 'OSError')


def install(dest_dir, on_pct=None):
    if not PIN or not PIN.get('parts'):
        return {'ok': False, 'error': 'no_pin'}
    part = PIN['parts'][0]
    tmp = os.path.join(dest_dir, '.zgc-dl.tmp')
    os.makedirs(dest_dir, exist_ok=True)
    last = 'failed'
    for attempt in range(1, 4):
        try:
            sha, _n = _download_once(part['url'], tmp, part['bytes'] + 1024, on_pct)
            if sha != part['sha256']:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
                return {'ok': False, 'error': 'hash_mismatch'}
            _extract_7z(tmp, dest_dir)
            try:
                os.unlink(tmp)
            except OSError:
                pass
            exe = find_exe(dest_dir, PIN.get('exe', r'^chdman\.exe$'))
            if not exe:
                return {'ok': False, 'error': 'exe_missing'}
            if on_pct:
                on_pct(100)
            return {'ok': True, 'exe': exe}
        except ValueError as e:
            last = str(e)
            break  # safety stops (blocked host, too big, incomplete) never retry
        except Exception as e:
            last = 'offline' if any(isinstance(e, getattr(__import__('urllib.error', fromlist=['x']), n, OSError)) for n in ('URLError',)) else str(e)[:80]
            try:
                os.unlink(tmp)
            except OSError:
                pass
            if attempt == 3:
                break
            time.sleep(0.25 * attempt)
    return {'ok': False, 'error': last}
