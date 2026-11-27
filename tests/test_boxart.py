# Box-art matching over the bundled indexes; no network.
import json
import os

from app.core import boxart

DATA = os.path.join(os.path.dirname(__file__), '..', 'data', 'cover-index')


def _any_name(system):
    with open(os.path.join(DATA, system + '.json'), encoding='utf-8') as f:
        return json.load(f)['names']


def test_norm_key():
    assert boxart.norm_key('Tekken 3 (USA)') == 'tekken3usa'
    assert boxart.norm_key('Spyro the Dragon') == 'spyrothedragon'


def test_match_by_display_name():
    name = next(iter(_any_name('ps1').values()))
    assert boxart.match('ps1', name) == name


def test_match_handles_underscores_and_tags():
    name = next(iter(_any_name('ps1').values()))
    messy = name.replace(' ', '_') + ' [US] [v1.1]'
    assert boxart.match('ps1', messy) == name


def test_match_misses_cleanly():
    assert boxart.match('n64', 'anything') is None
    assert boxart.match('ps1', 'zz not a real game 12345') is None


def test_urls():
    import json as j
    with open(os.path.join(DATA, 'ps1.json'), encoding='utf-8') as f:
        idx = j.load(f)
    us = boxart.urls(idx, 'Tekken 3 (USA)')
    assert len(us) == 2
    assert us[0].startswith('https://thumbnails.libretro.com/')
    assert us[1].startswith('https://raw.githubusercontent.com/libretro-thumbnails/')
    assert us[0].endswith('/Named_Boxarts/Tekken%203%20(USA).png')
