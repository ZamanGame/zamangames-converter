# Small JSON settings store in the per-user config folder.
import json
import os
import sys


def config_dir():
    if sys.platform == 'win32':
        base = os.environ.get('APPDATA') or os.path.expanduser('~')
        return os.path.join(base, 'ZamanGamesConverter')
    return os.path.join(os.path.expanduser('~'), '.config', 'zamangames-converter')


def _file():
    return os.path.join(config_dir(), 'settings.json')


def read():
    try:
        with open(_file(), encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def write(cfg):
    try:
        os.makedirs(config_dir(), exist_ok=True)
        with open(_file(), 'w', encoding='utf-8') as f:
            json.dump(cfg, f)
    except OSError:
        pass
