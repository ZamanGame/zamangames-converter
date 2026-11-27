# CHD conversion core: mode detection, output naming, progress parsing, the process wrapper.
# Fake chdman runs through the interpreter; no real disc images anywhere.
import os
import sys
import threading

from app.core import converter

FIX = lambda n: os.path.join(os.path.dirname(__file__), 'fixtures', n)


def fake(kind='ok'):
    marker = os.path.join(os.path.dirname(__file__), 'fixtures', 'fake-' + kind + '.marker')
    open(marker, 'w').write(kind)  # convert() checks the tool path exists
    script = {'ok': 'fake_chdman.py', 'fail': 'fake_chdman_fail.py', 'slow': 'fake_chdman_slow.py'}[kind]
    return [sys.executable, FIX(script)]


def test_detect_mode():
    for f in ('a.cue', 'b.GDI', 'c.toc', 'd.bin'):
        assert converter.detect_mode(f) == 'createcd'
    assert converter.detect_mode('e.iso') == 'createdvd'
    for f in ('f.chd', 'g.exe', 'h.zip', '', None):
        assert converter.detect_mode(f) is None
    assert converter.accept('x.cue') is True
    assert converter.accept('x.chd') is False


def test_out_path_for_never_overwrites(tmp_path):
    existing = {str(tmp_path / 'game.chd'), str(tmp_path / 'game (2).chd')}
    out = converter.out_path_for(str(tmp_path / 'game.iso'), None, lambda p: p in existing)
    assert out == str(tmp_path / 'game (3).chd')
    out = converter.out_path_for(str(tmp_path / 'other.iso'), str(tmp_path / 'out'), lambda p: p in existing)
    assert out == str(tmp_path / 'out' / 'other.chd')


def test_build_args_and_progress():
    assert converter.build_args('createcd', 'a.cue', 'a.chd') == ['createcd', '-i', 'a.cue', '-o', 'a.chd']
    try:
        converter.build_args('nope', 'a', 'b')
        assert False
    except ValueError:
        pass
    assert converter.parse_progress('Compressing, 12.5% complete... (ratio=40.0%)') == 12.5
    assert converter.parse_progress('Compressing, 99% complete...') == 99.0
    assert converter.parse_progress('Input:   a.cue') is None
    assert converter.parse_progress('Compressing, 250% complete...') == 100.0


def test_convert_success(tmp_path):
    src = tmp_path / 'game.cue'
    src.write_text('cue')
    pcts = []
    r = converter.convert(fake(), str(src), on_progress=pcts.append)
    assert r['ok'] is True
    assert r['out'] == str(tmp_path / 'game.chd')
    assert os.path.exists(r['out'])
    assert pcts == [12.5, 87.0, 100.0]


def test_convert_failure_cleans_partial(tmp_path):
    src = tmp_path / 'bad.cue'
    src.write_text('cue')
    r = converter.convert(fake('fail'), str(src))
    assert r['ok'] is False
    assert r['error'] == 'chdman_failed'
    assert 'broken image' in r['reason']
    assert not os.path.exists(tmp_path / 'bad.chd')


def test_convert_cancel_kills_and_cleans(tmp_path):
    src = tmp_path / 'game.cue'
    src.write_text('cue')
    cancel = threading.Event()
    threading.Timer(0.3, cancel.set).start()
    r = converter.convert(fake('slow'), str(src), cancel=cancel)
    assert r['ok'] is False
    assert r['error'] == 'cancelled'
    assert not os.path.exists(tmp_path / 'game.chd')


def test_convert_missing_tool_or_input(tmp_path):
    src = tmp_path / 'game.cue'
    src.write_text('cue')
    assert converter.convert(str(tmp_path / 'none'), str(src))['error'] == 'no_chdman'
    assert converter.convert(fake(), str(tmp_path / 'none.cue'))['error'] == 'no_input'
    txt = tmp_path / 'game.txt'
    txt.write_text('not a disc')
    assert converter.convert(fake(), str(txt))['error'] == 'bad_type'
