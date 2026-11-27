# The five screens: convert, queue, settings, tools, about. All strings through i18n.tr().
import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QFrame, QGraphicsDropShadowEffect,
    QHBoxLayout, QLabel, QProgressBar, QPushButton, QScrollArea, QSizePolicy,
    QVBoxLayout, QWidget,
)
from PySide6.QtGui import QColor


def _shadow(widget, blur=30, alpha=70, dy=8):
    eff = QGraphicsDropShadowEffect(widget)
    eff.setColor(QColor(0, 0, 0, alpha))
    eff.setBlurRadius(blur)
    eff.setOffset(0, dy)
    widget.setGraphicsEffect(eff)


def _glow(widget, color=(77, 155, 245, 95), blur=30):
    eff = QGraphicsDropShadowEffect(widget)
    eff.setColor(QColor(*color))
    eff.setBlurRadius(blur)
    eff.setOffset(0, 0)
    widget.setGraphicsEffect(eff)

from ..core import converter
from ..i18n import tr
from ..resources import resource_path
from . import art

ASSETS = resource_path(os.path.join('assets', 'brand'))
CHIPS = ['.cue', '.bin', '.gdi', '.toc', '.iso', '.zip', '.7z', '.rar']
SYSTEMS = [('auto', 'sys_auto'), ('ps1', 'sys_ps1'), ('ps2', 'sys_ps2'), ('psp', 'sys_psp'), ('dc', 'sys_dc')]


class DropZone(QFrame):
    dropped = Signal(list)

    def __init__(self):
        super().__init__()
        self.setObjectName('drop')
        self.setAcceptDrops(True)
        self.setProperty('over', False)
        self._art = None

    def set_art(self, label):
        self._art = label
        label.lower()
        self._place_art()

    def _place_art(self):
        if self._art is not None:
            self._art.move(14, max(0, self.height() - self._art.height() - 8))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._place_art()

    def _set_over(self, on):
        self.setProperty('over', on)
        self.style().unpolish(self)
        self.style().polish(self)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
            self._set_over(True)

    def dragLeaveEvent(self, e):
        self._set_over(False)

    def dropEvent(self, e):
        self._set_over(False)
        paths = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
        if paths:
            self.dropped.emit(paths)
        e.acceptProposedAction()


def _card(label_text, combo, hint_text):
    card = QFrame()
    card.setObjectName('card')
    lay = QVBoxLayout(card)
    lay.setContentsMargins(20, 16, 20, 16)
    lay.setSpacing(10)
    lab = QLabel(label_text)
    lab.setObjectName('cardLabel')
    hint = QLabel(hint_text)
    hint.setObjectName('cardHint')
    hint.setWordWrap(True)
    lay.addWidget(lab)
    lay.addWidget(combo)
    lay.addWidget(hint)
    _shadow(card)
    return card


class ConvertScreen(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(18)

        # chdman install banner
        self.banner = QFrame()
        self.banner.setObjectName('toolBanner')
        bl = QHBoxLayout(self.banner)
        bl.setContentsMargins(20, 15, 20, 15)
        bt = QVBoxLayout()
        b1 = QLabel(tr('banner_title'))
        b1.setObjectName('bannerText')
        b2 = QLabel(tr('banner_sub'))
        b2.setObjectName('bannerSub')
        bt.addWidget(b1)
        bt.addWidget(b2)
        bl.addLayout(bt, 1)
        self.dl_bar = QProgressBar()
        self.dl_bar.setRange(0, 100)
        self.dl_bar.setFixedWidth(220)
        self.dl_bar.hide()
        self.btn_install = QPushButton(tr('banner_btn'))
        self.btn_install.setObjectName('primary')
        self.btn_install.clicked.connect(app.install_tool)
        bl.addWidget(self.dl_bar)
        bl.addWidget(self.btn_install)
        root.addWidget(self.banner)

        # system + format cards
        cards = QHBoxLayout()
        cards.setSpacing(18)
        self.sel_system = QComboBox()
        for sid, key in SYSTEMS:
            self.sel_system.addItem(tr(key), sid)
        self.sel_system.currentIndexChanged.connect(lambda _i: app.set_pref('system', self.sel_system.currentData()))
        cards.addWidget(_card(tr('card_system'), self.sel_system, tr('card_system_hint')))
        self.sel_format = QComboBox()
        self.sel_format.addItem(tr('fmt_auto'), 'auto')
        self.sel_format.addItem(tr('fmt_chd'), 'chd')
        cards.addWidget(_card(tr('card_format'), self.sel_format, tr('card_format_hint')))
        root.addLayout(cards)

        # chips
        chips = QHBoxLayout()
        chips.setSpacing(9)
        cl = QLabel(tr('chips_label'))
        cl.setObjectName('chipsLabel')
        chips.addWidget(cl)
        for c in CHIPS:
            lab = QLabel(c)
            lab.setObjectName('chip')
            chips.addWidget(lab)
        chips.addStretch(1)
        root.addLayout(chips)

        # drop zone
        self.drop = DropZone()
        self.drop.setMinimumHeight(250)
        _shadow(self.drop, blur=36, alpha=80, dy=10)
        self.drop.dropped.connect(app.enqueue)
        dl = QVBoxLayout(self.drop)
        dl.setContentsMargins(28, 30, 28, 24)
        dl.setSpacing(7)
        up = QLabel()
        up.setPixmap(art.icon('folder-plus', '#7dbcff', 46).pixmap(46, 46))
        up.setAlignment(Qt.AlignmentFlag.AlignCenter)
        t = QLabel(tr('drop_title'))
        t.setObjectName('dropTitle')
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h = QLabel(tr('drop_hint'))
        h.setObjectName('dropHint')
        h.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        self.btn_files = QPushButton(art.icon('folder', '#ffffff', 17), tr('browse_files'))
        self.btn_files.setObjectName('browse')
        self.btn_files.clicked.connect(self._pick)
        btn_row.addWidget(self.btn_files)
        btn_row.addStretch(1)
        dl.addStretch(1)
        dl.addWidget(up)
        dl.addWidget(t)
        dl.addWidget(h)
        dl.addSpacing(12)
        dl.addLayout(btn_row)
        dl.addStretch(1)
        art_pix = art.gamepad_pixmap(360, faint=True)
        art_lab = QLabel(self.drop)
        art_lab.setPixmap(art_pix)
        art_lab.setFixedSize(art_pix.width(), art_pix.height())
        art_lab.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.drop.set_art(art_lab)
        root.addWidget(self.drop, 1)

        # output row
        out = QHBoxLayout()
        out.setSpacing(10)
        ol = QLabel(tr('out_folder'))
        ol.setObjectName('outLabel')
        self.out_path = QLabel(tr('out_beside'))
        self.out_path.setObjectName('outPath')
        self.btn_out = QPushButton(art.icon('folder', '#8ea9cf', 15), tr('browse'))
        self.btn_out.clicked.connect(self._pick_out)
        self.btn_out_reset = QPushButton(tr('set_out_beside'))
        self.btn_out_reset.setObjectName('ghost')
        self.btn_out_reset.clicked.connect(lambda: self.app.set_out_dir(None))
        out.addWidget(ol)
        out.addWidget(self.out_path, 1)
        out.addWidget(self.btn_out_reset)
        out.addWidget(self.btn_out)
        root.addLayout(out)

        # box art checkbox
        chk_row = QHBoxLayout()
        chk_row.setSpacing(8)
        self.chk_boxart = QCheckBox(tr('boxart_chk'))
        self.chk_boxart.toggled.connect(lambda on: app.set_pref('boxart', on))
        info = QLabel('!')
        info.setObjectName('infoDot')
        info.setToolTip(tr('boxart_tip'))
        chk_row.addWidget(self.chk_boxart)
        chk_row.addWidget(info)
        chk_row.addStretch(1)
        root.addLayout(chk_row)

        # bottom bar
        bottom = QFrame()
        bottom.setObjectName('bottomBar')
        bb = QHBoxLayout(bottom)
        bb.setContentsMargins(22, 16, 22, 16)
        st_icon = QLabel()
        st_icon.setPixmap(art.icon('convert', '#7dbcff', 26).pixmap(26, 26))
        bb.addWidget(st_icon, 0, Qt.AlignmentFlag.AlignTop)
        st = QVBoxLayout()
        st.setSpacing(3)
        self.bstat_title = QLabel(tr('ready_title'))
        self.bstat_title.setObjectName('bstatTitle')
        self.bstat_sub = QLabel(tr('ready_sub_empty'))
        self.bstat_sub.setObjectName('bstatSub')
        st.addWidget(self.bstat_title)
        st.addWidget(self.bstat_sub)
        bb.addSpacing(10)
        bb.addLayout(st, 1)
        self.btn_start = QPushButton(art.icon('convert', '#ffffff', 21), tr('convert_btn'))
        self.btn_start.setObjectName('convertBtn')
        _glow(self.btn_start, (77, 155, 245, 100), 34)
        self.btn_start.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.btn_start.clicked.connect(app.start_queue)
        bb.addWidget(self.btn_start)
        _shadow(bottom)
        root.addWidget(bottom)

    def _pick(self):
        files, _ = QFileDialog.getOpenFileNames(self, tr('dlg_pick_files'), '', tr('dlg_files_filter'))
        if files:
            self.app.enqueue(files)

    def _pick_out(self):
        d = QFileDialog.getExistingDirectory(self, tr('dlg_pick_out'))
        if d:
            self.app.set_out_dir(d)

    def refresh(self):
        s = self.app
        self.banner.setVisible(not s.chdman_path())
        self.btn_out_reset.setVisible(bool(s.queue.out_dir))
        self.out_path.setText(s.queue.out_dir or tr('out_beside'))
        self.out_path.setLayoutDirection(Qt.LayoutDirection.LeftToRight if s.queue.out_dir
                                         else Qt.LayoutDirection.RightToLeft)
        idx = self.sel_system.findData(s.cfg.get('system', 'auto'))
        if idx >= 0 and idx != self.sel_system.currentIndex():
            self.sel_system.blockSignals(True)
            self.sel_system.setCurrentIndex(idx)
            self.sel_system.blockSignals(False)
        if self.chk_boxart.isChecked() != bool(s.cfg.get('boxart')):
            self.chk_boxart.blockSignals(True)
            self.chk_boxart.setChecked(bool(s.cfg.get('boxart')))
            self.chk_boxart.blockSignals(False)
        queued = sum(1 for i in s.queue.items if i['status'] == 'queued')
        running = s.queue.running
        has_tool = bool(s.chdman_path())
        self.btn_start.setEnabled(bool(queued) and not running and has_tool)
        self.btn_start.setText(tr('convert_btn_running') if running else tr('convert_btn'))
        if running:
            self.bstat_title.setText(tr('running_title'))
            self.bstat_sub.setText(tr('running_sub'))
        elif not has_tool:
            self.bstat_title.setText(tr('notool_title'))
            self.bstat_sub.setText(tr('notool_sub'))
        elif not queued:
            self.bstat_title.setText(tr('ready_title'))
            self.bstat_sub.setText(tr('ready_sub_empty'))
        else:
            self.bstat_title.setText(tr('ready_title'))
            self.bstat_sub.setText(tr('ready_sub_one') if queued == 1 else tr('ready_sub_many', n=queued))


class QueueItem(QFrame):
    def __init__(self, app, it):
        super().__init__()
        self.setObjectName('qItem')
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 11, 16, 11)
        lay.setSpacing(10)
        name = QLabel(it['label'])
        name.setObjectName('qName')
        name.setToolTip(it['input'])
        lay.addWidget(name, 1)
        badge = QLabel(tr('kind_' + it['mode']))
        badge.setObjectName('qBadge')
        lay.addWidget(badge)
        if it.get('cover'):
            cb = QLabel(tr('cover_' + it['cover']))
            cb.setObjectName('coverBadge')
            cb.setProperty('found', it['cover'] == 'found')
            lay.addWidget(cb)
        mid = QVBoxLayout()
        mid.setSpacing(4)
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(int(it['pct']))
        bar.setFixedWidth(180)
        bar.setProperty('ok', it['status'] == 'done')
        bar.setProperty('err', it['status'] == 'error')
        st = QLabel()
        st.setObjectName('qStatus')
        st.setProperty('state', it['status'] if it['status'] in ('done', 'error') else '')
        txt = tr('st_' + it['status'])
        if it['status'] == 'running':
            txt += ' ' + tr('pct_fmt', pct=int(it['pct']))
        if it['status'] == 'error':
            txt = tr('err_' + (it['error'] or 'chdman_failed')) + ((': ' + it['reason']) if it.get('reason') else '')
        st.setText(txt)
        mid.addWidget(bar)
        mid.addWidget(st)
        lay.addLayout(mid)
        if it['status'] in ('queued', 'running'):
            x = QPushButton(tr('cancel_btn'))
            x.setObjectName('qCancel')
            x.clicked.connect(lambda: app.cancel_item(it['id']))
            lay.addWidget(x)
        elif it['status'] == 'done':
            f = QPushButton(tr('open_folder_btn'))
            f.setObjectName('ghost')
            f.clicked.connect(lambda: app.show_out(it))
            lay.addWidget(f)


class QueueScreen(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(14)
        head = QHBoxLayout()
        t = QLabel(tr('queue_header'))
        t.setObjectName('screenTitle')
        self.count = QLabel('')
        self.count.setObjectName('cardHint')
        btn_clear = QPushButton(tr('queue_clear'))
        btn_clear.setObjectName('ghost')
        btn_clear.clicked.connect(app.clear_finished)
        head.addWidget(t)
        head.addWidget(self.count, 1)
        head.addWidget(btn_clear)
        root.addLayout(head)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.body = QWidget()
        self.body.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.body.setStyleSheet('background: transparent;')
        self.scroll.viewport().setAutoFillBackground(False)
        self.list = QVBoxLayout(self.body)
        self.list.setContentsMargins(0, 0, 4, 0)
        self.list.setSpacing(10)
        self.list.addStretch(1)
        self.scroll.setWidget(self.body)
        root.addWidget(self.scroll, 1)
        self.empty = QLabel(tr('queue_empty'))
        self.empty.setObjectName('queueEmpty')
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.empty)

    def refresh(self):
        while self.list.count() > 1:
            w = self.list.takeAt(0).widget()
            if w:
                w.deleteLater()
        items = self.app.queue.items
        for it in items:
            self.list.insertWidget(self.list.count() - 1, QueueItem(self.app, it))
        self.empty.setVisible(not items)
        self.count.setText(tr('queue_count', n=len(items)) if items else '')


class SettingsScreen(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(14)
        t = QLabel(tr('settings_title'))
        t.setObjectName('screenTitle')
        root.addWidget(t)

        def row(title, sub):
            f = QFrame()
            f.setObjectName('setRow')
            lay = QHBoxLayout(f)
            lay.setContentsMargins(20, 16, 20, 16)
            v = QVBoxLayout()
            v.setSpacing(3)
            a = QLabel(title)
            a.setObjectName('setTitle')
            b = QLabel(sub)
            b.setObjectName('setSub')
            v.addWidget(a)
            v.addWidget(b)
            lay.addLayout(v, 1)
            root.addWidget(f)
            return lay, b

        r, _ = row(tr('set_lang_title'), tr('set_lang_sub'))
        self.lang_ar = QPushButton('العربية')
        self.lang_ar.setObjectName('toggle')
        self.lang_ar.clicked.connect(lambda: app.set_language('ar'))
        self.lang_en = QPushButton('English')
        self.lang_en.setObjectName('toggle')
        self.lang_en.clicked.connect(lambda: app.set_language('en'))
        r.addWidget(self.lang_ar)
        r.addWidget(self.lang_en)

        r, _ = row(tr('set_out_title'), tr('set_out_sub'))
        self.set_beside = QPushButton(tr('set_out_beside'))
        self.set_beside.setObjectName('toggle')
        self.set_beside.clicked.connect(lambda: app.set_out_dir(None))
        self.set_dir = QPushButton(tr('set_out_dir'))
        self.set_dir.setObjectName('toggle')
        self.set_dir.clicked.connect(self._pick)
        r.addWidget(self.set_beside)
        r.addWidget(self.set_dir)

        r, _ = row(tr('set_boxart_title'), tr('set_boxart_sub'))
        self.set_boxart = QCheckBox(tr('set_boxart_on'))
        self.set_boxart.toggled.connect(lambda on: app.set_pref('boxart', on))
        r.addWidget(self.set_boxart)

        r, self.tool_info = row(tr('set_tool_title'), '')
        btn_re = QPushButton(tr('tool_dl'))
        btn_re.clicked.connect(app.install_tool)
        btn_dir = QPushButton(tr('tool_open'))
        btn_dir.setObjectName('ghost')
        btn_dir.clicked.connect(app.open_tool_dir)
        r.addWidget(btn_re)
        r.addWidget(btn_dir)
        root.addStretch(1)

    def _pick(self):
        d = QFileDialog.getExistingDirectory(self, tr('dlg_pick_out'))
        if d:
            self.app.set_out_dir(d)

    def refresh(self):
        lang = self.app.cfg.get('language', 'ar')
        for code, w in (('ar', self.lang_ar), ('en', self.lang_en)):
            w.setProperty('on', lang == code)
            w.style().unpolish(w)
            w.style().polish(w)
        has = self.app.chdman_path()
        self.tool_info.setText(tr('tool_ok', v=self.app.pin_version()) if has else tr('tool_missing'))
        self.set_beside.setProperty('on', not self.app.queue.out_dir)
        self.set_dir.setProperty('on', bool(self.app.queue.out_dir))
        for w in (self.set_beside, self.set_dir):
            w.style().unpolish(w)
            w.style().polish(w)
        if self.set_boxart.isChecked() != bool(self.app.cfg.get('boxart')):
            self.set_boxart.blockSignals(True)
            self.set_boxart.setChecked(bool(self.app.cfg.get('boxart')))
            self.set_boxart.blockSignals(False)


class ToolsScreen(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(14)
        t = QLabel(tr('tools_title'))
        t.setObjectName('screenTitle')
        root.addWidget(t)
        f = QFrame()
        f.setObjectName('setRow')
        lay = QHBoxLayout(f)
        lay.setContentsMargins(20, 16, 20, 16)
        v = QVBoxLayout()
        v.setSpacing(3)
        a = QLabel(tr('verify_title'))
        a.setObjectName('setTitle')
        b = QLabel(tr('verify_sub'))
        b.setObjectName('setSub')
        v.addWidget(a)
        v.addWidget(b)
        lay.addLayout(v, 1)
        btn = QPushButton(tr('verify_pick'))
        btn.setObjectName('primary')
        btn.clicked.connect(self._pick)
        lay.addWidget(btn)
        root.addWidget(f)
        self.box = QFrame()
        self.box.setObjectName('verifyBox')
        vb = QHBoxLayout(self.box)
        vb.setContentsMargins(20, 16, 20, 16)
        self.v_bar = QProgressBar()
        self.v_bar.setRange(0, 100)
        self.v_status = QLabel('')
        vb.addWidget(self.v_bar, 1)
        vb.addWidget(self.v_status)
        self.box.hide()
        root.addWidget(self.box)
        root.addStretch(1)

    def _pick(self):
        f, _ = QFileDialog.getOpenFileName(self, tr('dlg_pick_chd'), '', 'CHD (*.chd)')
        if f:
            self.v_bar.setProperty('ok', False)
            self.v_bar.setProperty('err', False)
            self.v_bar.setValue(0)
            self.app.verify(f)

    def refresh(self):
        pass

    def on_verify(self, ev):
        self.box.show()
        if ev['state'] == 'running':
            self.v_bar.setValue(int(ev.get('pct') or 0))
            self.v_status.setText(tr('verify_running', pct=tr('pct_fmt', pct=int(ev.get('pct') or 0))))
        elif ev['state'] == 'ok':
            self.v_bar.setValue(100)
            self.v_bar.setProperty('ok', True)
            self.v_status.setText(tr('verify_ok'))
        else:
            self.v_bar.setProperty('err', True)
            self.v_status.setText(tr('verify_err', reason=ev.get('reason') or ''))
        self.v_bar.style().unpolish(self.v_bar)
        self.v_bar.style().polish(self.v_bar)


class AboutScreen(QWidget):
    def __init__(self, app):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)
        root.addStretch(1)
        logo = QSvgWidget(os.path.join(ASSETS, 'logo-mark.svg'))
        logo.setFixedSize(96, 96)
        root.addWidget(logo, 0, Qt.AlignmentFlag.AlignCenter)
        t = QLabel(tr('brand_name'))
        t.setObjectName('aboutTitle')
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(t)
        en = QLabel(tr('brand_sub'))
        en.setObjectName('aboutEn')
        en.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(en)
        ver = QLabel(tr('about_ver', v=app.version))
        ver.setObjectName('aboutMuted')
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(ver)
        legal = QLabel(tr('about_legal'))
        legal.setObjectName('aboutLegal')
        legal.setWordWrap(True)
        legal.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addSpacing(14)
        root.addWidget(legal)
        m1 = QLabel(tr('about_m1'))
        m1.setObjectName('aboutMuted')
        m1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(m1)
        m2 = QLabel(tr('about_m2'))
        m2.setObjectName('aboutMuted')
        m2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(m2)
        root.addStretch(1)

    def refresh(self):
        pass
