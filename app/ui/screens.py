# The five screens: convert, queue, settings, tools, about.
import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QProgressBar,
    QPushButton, QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from ..core import converter
from . import art

STATUS = {'queued': 'مستني', 'running': 'بيحوّل', 'done': 'تم', 'cancelled': 'اتلغى', 'error': 'فشل'}
KIND = {'createcd': 'سي دي', 'createdvd': 'دي في دي'}
ERR = {
    'no_chdman': 'أداة التحويل مش موجودة', 'no_input': 'الملف مش موجود', 'bad_type': 'نوع الملف مش مدعوم',
    'chdman_failed': 'التحويل فشل', 'cancelled': 'اتلغى', 'empty_output': 'الملف الناتج فاضي',
    'busy': 'التحويل شغال', 'no_outdir': 'فولدر الحفظ مش متاح',
}
COVER = {'found': 'الغلاف اتوجد', 'missing': 'مفيش غلاف مطابق', 'skipped': 'اختار نظام عشان الغلاف'}
SYSTEMS = [('auto', 'تحديد تلقائي'), ('ps1', 'بلايستيشن 1'), ('ps2', 'بلايستيشن 2'), ('psp', 'بلايستيشن بورتبل (PSP)'), ('dc', 'دريم كاست')]
CHIPS = ['.cue', '.bin', '.gdi', '.toc', '.iso', '.zip', '.7z', '.rar']

from ..resources import resource_path

ASSETS = resource_path(os.path.join('assets', 'brand'))


class DropZone(QFrame):
    dropped = Signal(list)

    def __init__(self):
        super().__init__()
        self.setObjectName('drop')
        self.setAcceptDrops(True)
        self.setProperty('over', False)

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
    card.setProperty('class', 'card')
    card.setObjectName('card')
    lay = QVBoxLayout(card)
    lay.setContentsMargins(16, 14, 16, 14)
    lay.setSpacing(8)
    lab = QLabel(label_text)
    lab.setObjectName('cardLabel')
    hint = QLabel(hint_text)
    hint.setObjectName('cardHint')
    hint.setWordWrap(True)
    lay.addWidget(lab)
    lay.addWidget(combo)
    lay.addWidget(hint)
    return card


class ConvertScreen(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(16)

        # chdman install banner
        self.banner = QFrame()
        self.banner.setObjectName('toolBanner')
        bl = QHBoxLayout(self.banner)
        bl.setContentsMargins(18, 13, 18, 13)
        bt = QVBoxLayout()
        b1 = QLabel('أداة التحويل مش متثبتة')
        b1.setObjectName('bannerText')
        b2 = QLabel('محتاجين أداة chdman الرسمية عشان التحويل. نزّلها مرة واحدة وهتفضل جاهزة.')
        b2.setObjectName('bannerSub')
        bt.addWidget(b1)
        bt.addWidget(b2)
        bl.addLayout(bt, 1)
        self.dl_bar = QProgressBar()
        self.dl_bar.setRange(0, 100)
        self.dl_bar.setFixedWidth(200)
        self.dl_bar.hide()
        self.btn_install = QPushButton('نزّل الأداة')
        self.btn_install.setObjectName('primary')
        self.btn_install.clicked.connect(app.install_tool)
        bl.addWidget(self.dl_bar)
        bl.addWidget(self.btn_install)
        root.addWidget(self.banner)

        # system + format cards
        cards = QHBoxLayout()
        cards.setSpacing(16)
        self.sel_system = QComboBox()
        for sid, name in SYSTEMS:
            self.sel_system.addItem(name, sid)
        self.sel_system.currentIndexChanged.connect(lambda _i: app.set_pref('system', self.sel_system.currentData()))
        cards.addWidget(_card('النظام', self.sel_system, 'نوع التحويل بيتحدد من الملف نفسه؛ اختيار النظام بيساعد في مطابقة الغلاف.'))
        self.sel_format = QComboBox()
        self.sel_format.addItem('تلقائي (CHD)', 'auto')
        self.sel_format.addItem('CHD مضغوطة', 'chd')
        cards.addWidget(_card('صيغة الإخراج', self.sel_format, 'CHD هي صيغة الإخراج المتاحة دلوقتي.'))
        root.addLayout(cards)

        # chips
        chips = QHBoxLayout()
        chips.setSpacing(8)
        cl = QLabel('الصيغ المدعومة:')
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
        self.drop.dropped.connect(app.enqueue)
        dl = QVBoxLayout(self.drop)
        dl.setContentsMargins(24, 34, 24, 34)
        dl.setSpacing(6)
        self.drop.setMinimumHeight(240)
        up = QLabel()
        up.setPixmap(art.icon('upload', '#7dbcff', 40).pixmap(40, 40))
        up.setAlignment(Qt.AlignmentFlag.AlignCenter)
        t = QLabel('ضيف ملفات الألعاب')
        t.setObjectName('dropTitle')
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h = QLabel('سحّب الملفات أو الأرشيف هنا، أو اختار من جهازك')
        h.setObjectName('dropHint')
        h.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        self.btn_files = QPushButton(art.icon('folder', '#ffffff', 16), 'استعراض الملفات')
        self.btn_files.setObjectName('browse')
        self.btn_files.clicked.connect(self._pick)
        btn_row.addWidget(self.btn_files)
        btn_row.addStretch(1)
        dl.addWidget(up)
        dl.addWidget(t)
        dl.addWidget(h)
        dl.addSpacing(10)
        dl.addLayout(btn_row)
        dl.addSpacing(8)
        art_row = QHBoxLayout()
        art_row.setDirection(QHBoxLayout.Direction.LeftToRight)
        art_pix = art.gamepad_pixmap(340, faint=True)
        art_lab = QLabel()
        art_lab.setPixmap(art_pix)
        art_lab.setFixedSize(art_pix.width() // 2, art_pix.height() // 2)
        art_row.addWidget(art_lab)
        art_row.addStretch(1)
        dl.addLayout(art_row)
        root.addWidget(self.drop)

        # output row
        out = QHBoxLayout()
        out.setSpacing(10)
        ol = QLabel('فولدر الحفظ')
        ol.setObjectName('outLabel')
        self.out_path = QLabel('جنب الملف الأصلي')
        self.out_path.setObjectName('outPath')
        self.btn_out = QPushButton(art.icon('folder', '#8ea9cf', 15), 'استعراض...')
        self.btn_out.clicked.connect(self._pick_out)
        self.btn_out_reset = QPushButton('جنب الأصل')
        self.btn_out_reset.setObjectName('ghost')
        self.btn_out_reset.clicked.connect(lambda: self.app.set_out_dir(None))
        out.addWidget(ol)
        out.addWidget(self.out_path, 1)
        out.addWidget(self.btn_out_reset)
        out.addWidget(self.btn_out)
        root.addLayout(out)

        # box art checkbox
        chk_row = QHBoxLayout()
        chk_row.setSpacing(7)
        self.chk_boxart = QCheckBox('دوّر على الغلاف المناسب')
        self.chk_boxart.toggled.connect(lambda on: app.set_pref('boxart', on))
        info = QLabel('!')
        info.setObjectName('infoDot')
        info.setToolTip('بيطابق اسم اللعبة مع مكتبة الأغلفة المدمجة وبيحفظ الصورة جنب ملف CHD. بيشتغل بس لما تختار نظام معيّن من فوق.')
        chk_row.addWidget(self.chk_boxart)
        chk_row.addWidget(info)
        chk_row.addStretch(1)
        root.addLayout(chk_row)

        # bottom bar
        bottom = QFrame()
        bottom.setObjectName('bottomBar')
        bb = QHBoxLayout(bottom)
        bb.setContentsMargins(20, 15, 20, 15)
        st = QVBoxLayout()
        st.setSpacing(2)
        self.bstat_title = QLabel('جاهز للتحويل')
        self.bstat_title.setObjectName('bstatTitle')
        self.bstat_sub = QLabel('اختار النظام وضيف ملفاتك، والباقي علينا.')
        self.bstat_sub.setObjectName('bstatSub')
        st.addWidget(self.bstat_title)
        st.addWidget(self.bstat_sub)
        bb.addLayout(st, 1)
        self.btn_start = QPushButton(art.icon('convert', '#ffffff', 20), 'حوّل الألعاب')
        self.btn_start.setObjectName('convertBtn')
        self.btn_start.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.btn_start.clicked.connect(app.start_queue)
        bb.addWidget(self.btn_start)
        root.addWidget(bottom)
        root.addStretch(1)

    def _pick(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, 'اختار ملفات الألعاب', '',
            'Game files (*.cue *.gdi *.toc *.bin *.iso *.zip *.7z *.rar)')
        if files:
            self.app.enqueue(files)

    def _pick_out(self):
        d = QFileDialog.getExistingDirectory(self, 'اختار فولدر الحفظ')
        if d:
            self.app.set_out_dir(d)

    def refresh(self):
        s = self.app
        self.banner.setVisible(not s.chdman_path())
        self.btn_out_reset.setVisible(bool(s.queue.out_dir))
        self.out_path.setText(s.queue.out_dir or 'جنب الملف الأصلي')
        self.out_path.setLayoutDirection(Qt.LayoutDirection.LeftToRight if s.queue.out_dir else Qt.LayoutDirection.RightToLeft)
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
        self.btn_start.setText('بيحوّل...' if running else 'حوّل الألعاب')
        if running:
            self.bstat_title.setText('التحويل شغال')
            self.bstat_sub.setText('تابع التقدّم من شاشة الطابور.')
        elif not has_tool:
            self.bstat_title.setText('أداة التحويل مش متثبتة')
            self.bstat_sub.setText('نزّل chdman من البانر فوق الأول.')
        elif not queued:
            self.bstat_title.setText('جاهز للتحويل')
            self.bstat_sub.setText('اختار النظام وضيف ملفاتك، والباقي علينا.')
        else:
            self.bstat_title.setText('جاهز للتحويل')
            self.bstat_sub.setText(f'{queued} ملفات في الطابور.' if queued > 1 else 'ملف واحد في الطابور.')


class QueueItem(QFrame):
    def __init__(self, app, it):
        super().__init__()
        self.setProperty('class', 'qItem')
        self.setObjectName('qItem')
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 9, 14, 9)
        lay.setSpacing(10)
        name = QLabel(it['label'])
        name.setObjectName('qName')
        name.setToolTip(it['input'])
        lay.addWidget(name, 1)
        badge = QLabel(KIND.get(it['mode'], it['mode']))
        badge.setObjectName('qBadge')
        lay.addWidget(badge)
        if it.get('cover'):
            cb = QLabel(COVER.get(it['cover'], it['cover']))
            cb.setObjectName('coverBadge')
            cb.setProperty('found', it['cover'] == 'found')
            lay.addWidget(cb)
        mid = QVBoxLayout()
        mid.setSpacing(4)
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(int(it['pct']))
        bar.setFixedWidth(170)
        bar.setProperty('ok', it['status'] == 'done')
        bar.setProperty('err', it['status'] == 'error')
        st = QLabel()
        st.setObjectName('qStatus')
        st.setProperty('state', it['status'] if it['status'] in ('done', 'error') else '')
        txt = STATUS.get(it['status'], it['status'])
        if it['status'] == 'running':
            txt += f" {int(it['pct'])}\u066a"
        if it['status'] == 'error':
            txt = (ERR.get(it['error']) or ERR['chdman_failed']) + ((': ' + it['reason']) if it.get('reason') else '')
        st.setText(txt)
        mid.addWidget(bar)
        mid.addWidget(st)
        lay.addLayout(mid)
        if it['status'] in ('queued', 'running'):
            x = QPushButton('إلغاء')
            x.setObjectName('qCancel')
            x.clicked.connect(lambda: app.cancel_item(it['id']))
            lay.addWidget(x)
        elif it['status'] == 'done':
            f = QPushButton('افتح الفولدر')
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
        t = QLabel('طابور التحويل')
        t.setObjectName('screenTitle')
        self.count = QLabel('')
        self.count.setObjectName('cardHint')
        btn_clear = QPushButton('مسح اللي خلص')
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
        self.list.setSpacing(8)
        self.list.addStretch(1)
        self.scroll.setWidget(self.body)
        root.addWidget(self.scroll, 1)
        self.empty = QLabel('الطابور فاضي. ضيف ملفات من شاشة التحويل.')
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
        self.count.setText(f'{len(items)} ملف' if items else '')


class SettingsScreen(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(14)
        t = QLabel('الإعدادات')
        t.setObjectName('screenTitle')
        root.addWidget(t)

        def row(title, sub):
            f = QFrame()
            f.setObjectName('setRow')
            lay = QHBoxLayout(f)
            lay.setContentsMargins(18, 14, 18, 14)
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
            return lay

        r = row('مكان الحفظ الافتراضي', 'فيه تتحط ملفات CHD بعد التحويل.')
        self.set_beside = QPushButton('جنب الملف الأصلي')
        self.set_beside.setObjectName('toggle')
        self.set_beside.clicked.connect(lambda: app.set_out_dir(None))
        self.set_dir = QPushButton('فولدر معيّن')
        self.set_dir.setObjectName('toggle')
        self.set_dir.clicked.connect(self._pick)
        r.addWidget(self.set_beside)
        r.addWidget(self.set_dir)

        r = row('الغلاف التلقائي', 'دوّر على غلاف اللعبة بعد كل تحويل ناجح.')
        self.set_boxart = QCheckBox('مفعّل')
        self.set_boxart.toggled.connect(lambda on: app.set_pref('boxart', on))
        r.addWidget(self.set_boxart)

        r = row('أداة التحويل chdman', '')
        self.tool_info = r.itemAt(0).layout().itemAt(1).widget()
        btn_re = QPushButton('نزّل/حدّث الأداة')
        btn_re.clicked.connect(app.install_tool)
        btn_dir = QPushButton('افتح فولدر الأداة')
        btn_dir.setObjectName('ghost')
        btn_dir.clicked.connect(app.open_tool_dir)
        r.addWidget(btn_re)
        r.addWidget(btn_dir)
        root.addStretch(1)

    def _pick(self):
        d = QFileDialog.getExistingDirectory(self, 'اختار فولدر الحفظ')
        if d:
            self.app.set_out_dir(d)

    def refresh(self):
        has = self.app.chdman_path()
        self.tool_info.setText('متثبتة وجاهزة - إصدار ' + str(self.app.pin_version()) if has else 'مش متثبتة. نزّلها مرة واحدة وهتفضل جاهزة.')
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
        t = QLabel('أدوات')
        t.setObjectName('screenTitle')
        root.addWidget(t)
        f = QFrame()
        f.setObjectName('setRow')
        lay = QHBoxLayout(f)
        lay.setContentsMargins(18, 14, 18, 14)
        v = QVBoxLayout()
        v.setSpacing(3)
        a = QLabel('التحقق من ملف CHD')
        a.setObjectName('setTitle')
        b = QLabel('اتأكد إن ملف CHD سليم وميكتملش.')
        b.setObjectName('setSub')
        v.addWidget(a)
        v.addWidget(b)
        lay.addLayout(v, 1)
        btn = QPushButton('اختار ملف وافحصه')
        btn.setObjectName('primary')
        btn.clicked.connect(self._pick)
        lay.addWidget(btn)
        root.addWidget(f)
        self.box = QFrame()
        self.box.setObjectName('verifyBox')
        vb = QHBoxLayout(self.box)
        vb.setContentsMargins(18, 14, 18, 14)
        self.v_bar = QProgressBar()
        self.v_bar.setRange(0, 100)
        self.v_status = QLabel('')
        vb.addWidget(self.v_bar, 1)
        vb.addWidget(self.v_status)
        self.box.hide()
        root.addWidget(self.box)
        root.addStretch(1)

    def refresh(self):
        pass

    def _pick(self):
        f, _ = QFileDialog.getOpenFileName(self, 'اختار ملف CHD', '', 'CHD (*.chd)')
        if f:
            self.v_bar.setProperty('ok', False)
            self.v_bar.setProperty('err', False)
            self.v_bar.setValue(0)
            self.app.verify(f)

    def on_verify(self, ev):
        self.box.show()
        if ev['state'] == 'running':
            self.v_bar.setValue(int(ev.get('pct') or 0))
            self.v_status.setText(f"بيفحص... {int(ev.get('pct') or 0)}%")
        elif ev['state'] == 'ok':
            self.v_bar.setValue(100)
            self.v_bar.setProperty('ok', True)
            self.v_status.setText('الملف سليم.')
        else:
            self.v_bar.setProperty('err', True)
            self.v_status.setText('فيه مشكلة: ' + (ev.get('reason') or ''))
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
        logo.setFixedSize(88, 88)
        root.addWidget(logo, 0, Qt.AlignmentFlag.AlignCenter)
        t = QLabel('محوّل ألعاب زمان')
        t.setObjectName('aboutTitle')
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(t)
        en = QLabel('Zaman Games Converter')
        en.setObjectName('aboutEn')
        en.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(en)
        ver = QLabel('الإصدار ' + app.version)
        ver.setObjectName('aboutMuted')
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(ver)
        legal = QLabel('حوّل نسخ أقراصك اللي بتملكها بس. البرنامج مش بييجي معاه أي ألعاب أو ملفات نظام.')
        legal.setObjectName('aboutLegal')
        legal.setWordWrap(True)
        legal.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addSpacing(14)
        root.addWidget(legal)
        m1 = QLabel('بيستخدم أداة chdman الرسمية من مشروع MAME للتحويل.')
        m1.setObjectName('aboutMuted')
        m1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(m1)
        m2 = QLabel('© 2026 سنا للبرمجيات (Sana Software). كل الحقوق محفوظة.')
        m2.setObjectName('aboutMuted')
        m2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(m2)
        root.addStretch(1)

    def refresh(self):
        pass
