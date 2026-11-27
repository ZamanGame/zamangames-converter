# Entry point. A language change restarts the window through the loop below.
import os
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from . import i18n
from .core import settings
from .ui.main_window import MainWindow
from .ui.style import QSS

RESTART = 1001


def _apply_language(app, lang):
    i18n.set_lang(lang)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft if lang == 'ar' else Qt.LayoutDirection.LeftToRight)


def main():
    os.environ.setdefault('QT_SCALE_FACTOR_ROUNDING_POLICY', 'PassThrough')
    app = QApplication(sys.argv)
    app.setApplicationName('Zaman Games Converter')
    app.setFont(QFont('Noto Kufi Arabic, Segoe UI, Tahoma', 10))
    while True:
        _apply_language(app, settings.read().get('language', 'ar'))
        app.setStyleSheet(QSS)
        win = MainWindow()
        win.show()
        code = app.exec()
        if code != RESTART:
            sys.exit(code)


if __name__ == '__main__':
    main()
