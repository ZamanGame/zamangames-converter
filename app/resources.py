# Bundle-aware resource paths: sys._MEIPASS when frozen by PyInstaller, repo root otherwise.
import os
import sys


def resource_path(rel):
    base = getattr(sys, '_MEIPASS', None) or os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    return os.path.join(base, rel)
