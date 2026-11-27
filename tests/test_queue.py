# Queue: filtering, dedupe, ordering, output placement, cancel, no-overwrite.
import os
import sys

from app.core.queue_model import Queue

FIX = os.path.join(os.path.dirname(__file__), 'fixtures')


def fake():
    return [sys.executable, os.path.join(FIX, 'fake_chdman.py')]


def test_add_filters_and_dedupes(tmp_path):
    a = tmp_path / 'a.cue'; a.write_text('cue')
    b = tmp_path / 'b.iso'; b.write_text('iso')
    bad = tmp_path / 'c.txt'; bad.write_text('txt')
    q = Queue()
    r = q.add([str(a), str(b), str(bad), str(a)])
    assert (r['added'], r['skipped']) == (2, 2)
    assert [i['status'] for i in q.items] == ['queued', 'queued']


def test_runs_in_order_beside_source(tmp_path):
    a = tmp_path / 'a.cue'; a.write_text('cue')
    b = tmp_path / 'b.iso'; b.write_text('iso')
    q = Queue()
    q.add([str(a), str(b)])
    r = q.start(fake())
    assert r['ok'] is True
    assert [i['status'] for i in q.items] == ['done', 'done']
    assert (tmp_path / 'a.chd').exists() and (tmp_path / 'b.chd').exists()


def test_out_dir_honored_and_never_overwrites(tmp_path):
    a = tmp_path / 'a.cue'; a.write_text('cue')
    out = tmp_path / 'out'
    q = Queue()
    q.set_out_dir(str(out))
    q.add([str(a)])
    q.start(fake())
    assert (out / 'a.chd').exists()
    q.clear_finished()
    q.add([str(a)])
    q.start(fake())
    assert (out / 'a (2).chd').exists()


def test_cancel_queued_keeps_it_out(tmp_path):
    a = tmp_path / 'a.cue'; a.write_text('cue')
    b = tmp_path / 'b.cue'; b.write_text('cue')
    q = Queue()
    q.add([str(a), str(b)])
    q.cancel(q.items[1]['id'])
    q.start(fake())
    assert [i['status'] for i in q.items] == ['done', 'cancelled']


def test_refuses_without_chdman(tmp_path):
    a = tmp_path / 'a.cue'; a.write_text('cue')
    q = Queue()
    q.add([str(a)])
    r = q.start(str(tmp_path / 'none'))
    assert r == {'ok': False, 'error': 'no_chdman'}
    assert q.items[0]['status'] == 'queued'
