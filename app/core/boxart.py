# Optional box-art lookup, user-enabled only. Matches the game name against the bundled
# per-system name index, then fetches the cover from the public libretro thumbnails server
# (HTTPS, host allowlist, size cap). Saved beside the converted CHD as <name>.png.
import json
import os
import re
import urllib.parse
import urllib.request

BASE = 'https://thumbnails.libretro.com'
GITHUB_RAW = 'https://raw.githubusercontent.com/libretro-thumbnails'
HOSTS = ('thumbnails.libretro.com', 'raw.githubusercontent.com')
MAX_BYTES = 20 * 1024 * 1024

from ..resources import resource_path

_DATA = resource_path(os.path.join('data', 'cover-index'))
_cache = {}


def index_for(system_id):
    if system_id not in ('ps1', 'ps2', 'psp', 'dc'):
        return None
    if system_id not in _cache:
        try:
            with open(os.path.join(_DATA, system_id + '.json'), encoding='utf-8') as f:
                _cache[system_id] = json.load(f)
        except OSError:
            return None
    return _cache[system_id]


def norm_key(name):
    return re.sub(r'[^a-z0-9]+', '', re.sub(r'\.png$', '', str(name), flags=re.I).lower())


_ARTICLE = re.compile(r'^(The|A|An) (.+?)(\s[-:].*)?$')


def _article_last(t):
    m = _ARTICLE.match(t)
    return f'{m.group(2)}, {m.group(1)}{m.group(3) or ""}' if m else t


def candidates(base):
    b = re.sub(r'\s+', ' ', str(base or '').replace('_', ' ')).strip()
    no_tags = re.sub(r'\s*\[[^\]]*\]', '', b).strip()
    no_parens = re.sub(r'\s*\([^)]*\)', '', no_tags).strip()
    out = []
    for v in (b, no_tags, _article_last(no_tags), no_parens, _article_last(no_parens)):
        k = norm_key(v)
        if k and k not in out:
            out.append(k)
    return out


def match(system_id, base_name):
    idx = index_for(system_id)
    if not idx:
        return None
    names = idx.get('names', {})
    for k in candidates(base_name):
        if k in names:
            return names[k]
    return None


def _libretro_name(name):
    return re.sub(r'\s+', ' ', re.sub(r'[&*/:`<>?\\|"]', '_', str(name))).strip()


def urls(idx, name):
    from urllib.parse import quote
    q = lambda v: quote(v, safe="!~*'()")  # same alphabet as JS encodeURIComponent
    folder = q(idx['folder'])
    repo = q(idx['folder'].replace(' ', '_'))
    png = q(_libretro_name(name)) + '.png'
    return [
        BASE + '/' + folder + '/Named_Boxarts/' + png,
        GITHUB_RAW + '/' + repo + '/master/Named_Boxarts/' + png,
    ]


def _download(url, dest):
    host = urllib.parse.urlparse(url).hostname or ''
    if not url.startswith('https:') or host not in HOSTS:
        raise ValueError('blocked_host')
    req = urllib.request.Request(url, headers={'User-Agent': 'ZamanGamesConverter'})
    with urllib.request.urlopen(req, timeout=30) as res:
        if res.status != 200:
            raise ValueError('http_' + str(res.status))
        data = res.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError('too_big')
    with open(dest, 'wb') as f:
        f.write(data)


def fetch(system_id, base_name, dest_png):
    idx = index_for(system_id)
    if not idx:
        return {'ok': False, 'error': 'unsupported_system'}
    name = match(system_id, base_name)
    if not name:
        return {'ok': False, 'error': 'no_match'}
    for u in urls(idx, name):
        try:
            _download(u, dest_png)
            return {'ok': True, 'name': name}
        except Exception:
            continue
    return {'ok': False, 'error': 'offline'}
