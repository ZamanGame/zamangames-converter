# UI smoke test: the main window builds offscreen with an isolated config dir.
import pytest

pytest.importorskip('PySide6')


def test_main_window_builds(tmp_path, monkeypatch):
    monkeypatch.setenv('QT_QPA_PLATFORM', 'offscreen')
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('APPDATA', str(tmp_path))
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from app.ui.main_window import MainWindow
    win = MainWindow()
    win.show()
    app.processEvents()
    assert 'زمان' in win.windowTitle()
    win.close()
