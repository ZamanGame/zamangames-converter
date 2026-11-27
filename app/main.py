# Entry point.
import os
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from .ui.main_window import MainWindow
from .ui.style import QSS


def main():
    os.environ.setdefault('QT_SCALE_FACTOR_ROUNDING_POLICY', 'PassThrough')
    app = QApplication(sys.argv)
    app.setApplicationName('Zaman Games Converter')
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    app.setStyleSheet(QSS)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
