# Main window: right sidebar nav, stacked screens, painted navy background, worker bridge.
import json
import os
import threading

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QIcon, QLinearGradient, QPainter, QRadialGradient
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QMainWindow,
    QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)


def glow(widget, color=(47, 142, 240, 95), blur=26, dx=0, dy=0):
    eff = QGraphicsDropShadowEffect(widget)
    eff.setColor(QColor(*color))
    eff.setBlurRadius(blur)
    eff.setOffset(dx, dy)
    widget.setGraphicsEffect(eff)

from ..core import archives, boxart, converter, installer, queue_model, settings, tools as tools_mod
from ..i18n import tr
from . import art
from .screens import AboutScreen, ConvertScreen, QueueScreen, SettingsScreen, ToolsScreen

from ..resources import resource_path

ASSETS = resource_path(os.path.join('assets', 'brand'))
VERSION = '0.1.0'

NAV = [
    ('convert', 'nav_convert', 'convert'),
    ('queue', 'nav_queue', 'queue'),
    ('settings', 'nav_settings', 'settings'),
    ('tools', 'nav_tools', 'tools'),
    ('about', 'nav_about', 'about'),
]


class Bridge(QObject):
    changed = Signal()
    tool_pct = Signal(int)
    verify_event = Signal(dict)


class NavButton(QPushButton):
    def __init__(self, icon_name, text):
        super().__init__()
        self.setObjectName('nav')
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 6, 12, 6)
        lay.setSpacing(10)
        self.icon = QLabel()
        self.set_icon(icon_name, '#8ea9cf')
        self.text = QLabel(text)
        self.pill = QLabel('0')
        self.pill.setObjectName('navPill')
        self.pill.hide()
        lay.addWidget(self.icon)
        lay.addWidget(self.text)
        lay.addStretch(1)
        lay.addWidget(self.pill)

    def set_icon(self, name, color):
        self.icon_name = name
        self.icon.setPixmap(art.icon(name, color, 20).pixmap(20, 20))


class Central(QWidget):
    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        g = QLinearGradient(0, 0, w * 0.7, h)
        g.setColorAt(0, QColor('#0a1730'))
        g.setColorAt(0.55, QColor('#081226'))
        g.setColorAt(1, QColor('#050b1a'))
        p.fillRect(0, 0, w, h, QBrush(g))
        for cx, cy, r, alpha in ((w * 0.42, -60, w * 0.8, 60), (w * 1.02, h * 0.5, w * 0.55, 30), (-40, h * 0.85, w * 0.45, 26)):
            rg = QRadialGradient(cx, cy, r)
            rg.setColorAt(0, QColor(47, 142, 240, alpha))
            rg.setColorAt(1, QColor(47, 142, 240, 0))
            p.fillRect(0, 0, w, h, QBrush(rg))
        sp = art.swoosh_pixmap(420)
        p.setOpacity(0.55)
        p.drawPixmap(w - sp.width() + 40, 10, sp)
        p.end()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.version = VERSION
        self.setWindowTitle(tr('app_title'))
        self.setWindowIcon(QIcon(os.path.join(ASSETS, 'icon.png')))
        self.resize(1350, 850)

        self.cfg = settings.read()
        self.queue = queue_model.Queue()
        self.queue.out_dir = self.cfg.get('out_dir') or None
        self.queue.on_change = lambda: self.bridge.changed.emit()
        self.queue.on_item_done = self._after_done
        self.bridge = Bridge()
        self.bridge.changed.connect(self.refresh)
        self.bridge.tool_pct.connect(self._on_tool_pct)
        self.pin_data = self._pin()

        central = Central()
        self.setCentralWidget(central)
        h = QHBoxLayout(central)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        # sidebar (rightmost in RTL)
        side = QFrame()
        side.setObjectName('side')
        side.setFixedWidth(240)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 18, 14, 14)
        sl.setSpacing(4)
        logo = QSvgWidget(os.path.join(ASSETS, 'logo-mark.svg'))
        logo.setFixedSize(62, 62)
        sl.addWidget(logo, 0, Qt.AlignmentFlag.AlignCenter)
        name = QLabel(tr('brand_name'))
        name.setObjectName('brandName')
        name.setWordWrap(True)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub = QLabel(tr('brand_sub'))
        sub.setObjectName('brandSub')
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sl.addWidget(name)
        sl.addWidget(sub)
        sl.addSpacing(26)
        self.nav_buttons = {}
        for key, label_key, ic in NAV:
            b = NavButton(ic, tr(label_key))
            b.clicked.connect(lambda _c=False, k=key: self._nav(k))
            self.nav_buttons[key] = b
            sl.addWidget(b)
        sl.addStretch(1)
        deco = QLabel()
        deco.setPixmap(art.sidebar_art_pixmap(205))
        deco.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sl.addWidget(deco)
        foot = QLabel(tr('footer'))
        foot.setObjectName('sideFoot')
        foot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sl.addWidget(foot)
        h.addWidget(side)

        # content
        content = QVBoxLayout()
        content.setContentsMargins(26, 22, 26, 20)
        content.setSpacing(6)
        head = QHBoxLayout()
        head.setSpacing(16)
        tile = QLabel()
        tile.setPixmap(art.header_tile_pixmap(58))
        tile.setFixedSize(58, 58)
        glow(tile, (88, 170, 255, 90), 26)
        head.addWidget(tile, 0, Qt.AlignmentFlag.AlignTop)
        head_text = QVBoxLayout()
        head_text.setSpacing(3)
        self.page_title = QLabel()
        self.page_title.setObjectName('pageTitle')
        self.page_sub = QLabel()
        self.page_sub.setObjectName('pageSub')
        head_text.addWidget(self.page_title)
        head_text.addWidget(self.page_sub)
        head.addLayout(head_text)
        head.addStretch(1)
        content.addLayout(head)
        content.addSpacing(16)
        self.stack = QStackedWidget()
        self.screens = {
            'convert': ConvertScreen(self),
            'queue': QueueScreen(self),
            'settings': SettingsScreen(self),
            'tools': ToolsScreen(self),
            'about': AboutScreen(self),
        }
        for key, _label, _ic in NAV:
            self.stack.addWidget(self.screens[key])
        content.addWidget(self.stack, 1)
        h.addLayout(content, 1)

        self.titles = {
            'convert': ('t_convert_title', 't_convert_sub'),
            'queue': ('t_queue_title', 't_queue_sub'),
            'settings': ('t_settings_title', 't_settings_sub'),
            'tools': ('t_tools_title', 't_tools_sub'),
            'about': ('t_about_title', ''),
        }
        self._nav('convert')
        self.refresh()

    # ---- navigation ----
    def _nav(self, key):
        self.stack.setCurrentWidget(self.screens[key])
        title_key, sub_key = self.titles[key]
        self.page_title.setText(tr(title_key))
        self.page_sub.setText(tr(sub_key) if sub_key else '')
        self.page_sub.setVisible(bool(sub_key))
        for k, b in self.nav_buttons.items():
            b.setChecked(k == key)
            b.set_icon(b.icon_name, '#ffffff' if k == key else '#8ea9cf')
            b.setGraphicsEffect(None)
            if k == key:
                glow(b, (77, 155, 245, 110), 28)

    # ---- state ----
    def _pin(self):
        try:
            with open(resource_path(os.path.join('data', 'pins.json')), encoding='utf-8') as f:
                return json.load(f)
        except OSError:
            return {'version': '؟'}

    def pin_version(self):
        return self.pin_data.get('version', '')

    def tool_dir(self):
        return os.path.join(settings.config_dir(), 'tools')

    def chdman_path(self):
        return installer.find_exe(self.tool_dir())

    def set_language(self, lang):
        if lang == self.cfg.get('language', 'ar'):
            return
        self.cfg['language'] = lang
        settings.write(self.cfg)
        from PySide6.QtWidgets import QApplication
        QApplication.exit(1001)

    def set_pref(self, key, value):
        self.cfg[key] = value
        settings.write(self.cfg)
        self.bridge.changed.emit()

    def set_out_dir(self, d):
        self.queue.set_out_dir(d)
        self.cfg['out_dir'] = d
        settings.write(self.cfg)
        self.bridge.changed.emit()

    def _expand(self, paths):
        entries = []
        for p in paths or []:
            if os.path.isdir(p):
                for base, _dirs, names in os.walk(p):
                    for n in names:
                        full = os.path.join(base, n)
                        if converter.accept(full):
                            entries.append(full)
            elif archives.is_archive(p):
                import time
                dest = os.path.join(settings.config_dir(), 'extracted', str(int(time.time() * 1000)))
                r = archives.extract(p, dest)
                if r.get('ok'):
                    out_base = os.path.dirname(p) or None
                    for f in r['files']:
                        entries.append({'input': f, 'label': os.path.basename(f),
                                        'out_base': out_base})
            elif converter.accept(p):
                entries.append(p)
        return entries

    def enqueue(self, paths):
        self.queue.add(self._expand(paths))

    def start_queue(self):
        exe = self.chdman_path()
        if not exe or self.queue.running:
            return
        threading.Thread(target=self.queue.start, args=(exe,), daemon=True).start()

    def _after_done(self, it):
        if not self.cfg.get('boxart'):
            return
        sys_id = self.cfg.get('system', 'auto')
        if sys_id == 'auto':
            it['cover'] = 'skipped'
            return
        base = os.path.splitext(os.path.basename(it['out']))[0]
        dest = os.path.join(os.path.dirname(it['out']), base + '.png')
        r = boxart.fetch(sys_id, base, dest)
        it['cover'] = 'found' if r['ok'] else 'missing'

    def cancel_item(self, item_id):
        self.queue.cancel(item_id)

    def clear_finished(self):
        self.queue.clear_finished()

    def show_out(self, it):
        out = it.get('out')
        if out and os.path.exists(out):
            QGuiApplication.clipboard()
            os.startfile(os.path.dirname(out))

    def open_tool_dir(self):
        os.makedirs(self.tool_dir(), exist_ok=True)
        os.startfile(self.tool_dir())

    # ---- workers ----
    def install_tool(self):
        if getattr(self, '_installing', False):
            return
        self._installing = True
        self.screens['convert'].btn_install.setEnabled(False)
        self.screens['convert'].dl_bar.show()

        def work():
            try:
                installer.install(self.tool_dir(), on_pct=lambda p: self.bridge.tool_pct.emit(int(p)))
            except OSError:
                pass
            finally:
                self._installing = False
                self.bridge.changed.emit()

        threading.Thread(target=work, daemon=True).start()

    def _on_tool_pct(self, p):
        self.screens['convert'].dl_bar.setValue(p)

    def verify(self, path):
        exe = self.chdman_path()
        if not exe:
            self.bridge.verify_event.emit({'state': 'err', 'reason': tr('verify_no_tool')})
            return

        screen = self.screens['tools']
        try:
            self.bridge.verify_event.disconnect(screen.on_verify)
        except RuntimeError:
            pass
        self.bridge.verify_event.connect(screen.on_verify)
        self.bridge.verify_event.emit({'state': 'running', 'pct': 0})

        def work():
            r = tools_mod.verify(exe, path, on_pct=lambda p: self.bridge.verify_event.emit({'state': 'running', 'pct': p}))
            if r.get('ok'):
                self.bridge.verify_event.emit({'state': 'ok'})
            else:
                self.bridge.verify_event.emit({'state': 'err', 'reason': r.get('reason') or r.get('error') or ''})

        threading.Thread(target=work, daemon=True).start()

    # ---- refresh ----
    def refresh(self):
        for s in self.screens.values():
            s.refresh()
        btn = self.nav_buttons['queue']
        active = sum(1 for i in self.queue.items if i['status'] in ('queued', 'running'))
        btn.pill.setText(str(active))
        btn.pill.setVisible(active > 0)
        c = self.screens['convert']
        c.btn_install.setEnabled(not getattr(self, '_installing', False))
        if not getattr(self, '_installing', False):
            c.dl_bar.hide()
            c.dl_bar.setValue(0)
