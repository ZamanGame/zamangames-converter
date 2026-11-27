# CHD verify through a fake chdman.
import os
import sys

from app.core import tools

FIX = os.path.join(os.path.dirname(__file__), 'fixtures')


def fake(kind):
    return [sys.executable, os.path.join(FIX, 'fake_chdman_verify.py' if kind == 'ok' else 'fake_chdman_verify_fail.py')]


def test_verify_ok(tmp_path):
    f = tmp_path / 'game.chd'; f.write_text('chd')
    pcts = []
    r = tools.verify(fake('ok'), str(f), on_pct=pcts.append)
    assert r['ok'] is True
    assert pcts == [12.5, 87.0, 100.0]


def test_verify_fail_carries_reason(tmp_path):
    f = tmp_path / 'bad.chd'; f.write_text('chd')
    r = tools.verify(fake('fail'), str(f))
    assert r['ok'] is False
    assert r['error'] == 'verify_failed'
    assert 'SHA1' in r['reason']


def test_verify_missing(tmp_path):
    f = tmp_path / 'game.chd'; f.write_text('chd')
    assert tools.verify(str(tmp_path / 'none'), str(f))['error'] == 'no_chdman'
    assert tools.verify(fake('ok'), str(tmp_path / 'none.chd'))['error'] == 'no_input'
