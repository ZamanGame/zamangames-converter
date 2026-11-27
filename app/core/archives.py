# Archive intake: .zip .7z .rar -> extract to a temp folder, then convert what is inside.
# zip uses the stdlib with a path-traversal guard; 7z/rar go through bsdtar
# (tar.exe ships with Windows 10+). The archive itself is never modified.
import os
import subprocess
import zipfile

from . import converter

ARCHIVE_EXTS = ('.zip', '.7z', '.rar')


def is_archive(path):
    return os.path.splitext(str(path or ''))[1].lower() in ARCHIVE_EXTS


def _tar_bin():
    sr = os.environ.get('SystemRoot')
    p = os.path.join(sr, 'System32', 'tar.exe') if sr else None
    return p if p and os.path.exists(p) else 'tar'


def _extract_tar(archive, dest):
    os.makedirs(dest, exist_ok=True)
    # bsdtar mangles non-ASCII argument paths on Windows: run with dest as cwd and an ASCII alias.
    local = os.path.join(dest, '.zgc-in.arc')
    try:
        import shutil
        shutil.copyfile(archive, local)
        subprocess.run([_tar_bin(), '-xf', '.zgc-in.arc'], cwd=dest, check=True,
                       timeout=600, capture_output=True,
                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    finally:
        try:
            os.unlink(local)
        except OSError:
            pass


def _extract_zip(archive, dest):
    os.makedirs(dest, exist_ok=True)
    root = os.path.realpath(dest)
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            name = info.filename.replace('\\', '/')
            if name.endswith('/'):
                continue
            target = os.path.realpath(os.path.join(root, name))
            if not target.startswith(root + os.sep):
                raise ValueError('unsafe path in zip: ' + name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(info) as src, open(target, 'wb') as out:
                while True:
                    chunk = src.read(1 << 20)
                    if not chunk:
                        break
                    out.write(chunk)


def extract(archive_path, dest):
    ext = os.path.splitext(str(archive_path or ''))[1].lower()
    try:
        if ext == '.zip':
            _extract_zip(archive_path, dest)
        elif ext in ARCHIVE_EXTS:
            _extract_tar(archive_path, dest)
        else:
            return {'ok': False, 'error': 'bad_type'}
    except Exception as e:
        return {'ok': False, 'error': 'extract_failed', 'reason': str(e)[:200]}
    files = []
    for base, _dirs, names in os.walk(dest):
        for n in names:
            full = os.path.join(base, n)
            if converter.accept(full):
                files.append(full)
    return {'ok': True, 'files': files}
