# Archive intake: detection and zip extraction (7z/rar go through Windows bsdtar).
import zipfile

from app.core import archives


def test_is_archive():
    for f in ('a.zip', 'b.7Z', 'c.rar'):
        assert archives.is_archive(f) is True
    for f in ('a.cue', 'b.iso', 'c', None):
        assert archives.is_archive(f) is False


def test_zip_yields_only_disc_images(tmp_path):
    z = tmp_path / 'games.zip'
    with zipfile.ZipFile(z, 'w') as f:
        f.writestr('Tekken 3.cue', 'cue-bytes')
        f.writestr('readme.txt', 'hi')
        f.writestr('sub/Tekken 3.bin', 'bin-bytes')
    r = archives.extract(str(z), str(tmp_path / 'out'))
    assert r['ok'] is True
    assert len(r['files']) == 2
    assert any(p.endswith('.cue') for p in r['files'])
    assert any(p.endswith('.bin') for p in r['files'])


def test_zip_traversal_blocked(tmp_path):
    z = tmp_path / 'evil.zip'
    with zipfile.ZipFile(z, 'w') as f:
        f.writestr('../escape.cue', 'x')
    r = archives.extract(str(z), str(tmp_path / 'out'))
    assert r['ok'] is False
    assert r['error'] == 'extract_failed'


def test_rejects_non_archive_and_corrupt(tmp_path):
    t = tmp_path / 'x.txt'; t.write_text('x')
    assert archives.extract(str(t), str(tmp_path / 'o1'))['error'] == 'bad_type'
    z = tmp_path / 'x.zip'; z.write_text('not a zip')
    assert archives.extract(str(z), str(tmp_path / 'o2'))['error'] == 'extract_failed'
