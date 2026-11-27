# QSS theme: deep navy, glassy cards, blue glow accents, gradient buttons. Mirrors the app design.
import os

from ..resources import resource_path

_ASSETS = resource_path('assets').replace(chr(92), '/')

QSS = """
* { font-family: "Segoe UI", "Noto Kufi Arabic", Tahoma, sans-serif; color: #eaf1fb; }

#side {
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(13,27,52,235), stop:1 rgba(8,18,38,245));
  border-left: 1px solid rgba(120,180,255,40);
}
#brandName { font-size: 15px; font-weight: 700; }
#brandSub { color: #8ea9cf; font-size: 10px; }
#sideFoot { color: #8ea9cf; font-size: 10px; border-top: 1px solid rgba(120,180,255,40); padding-top: 10px; }

QPushButton#nav {
  background: transparent; border: 1px solid transparent; border-radius: 19px;
  color: #8ea9cf; font-size: 14px; padding: 9px 14px; text-align: left;
}
QPushButton#nav:hover { color: #eaf1fb; background: rgba(47,142,240,26); }
QPushButton#nav:checked {
  color: #ffffff;
  background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2a4a9e, stop:0.6 #2f8ef0, stop:1 #58aaff);
}
#navPill { background: #e8b64c; color: #20263a; font-size: 10px; font-weight: 700; border-radius: 8px; padding: 1px 7px; }

#pageTitle { font-size: 25px; font-weight: 700; }
#pageSub { color: #8ea9cf; font-size: 13px; }
#screenTitle { font-size: 17px; font-weight: 700; }

.card, #toolBanner, #bottomBar, #setRow, #verifyBox, .qItem, #queueEmpty {
  background: rgba(16,35,63,140);
  border: 1px solid rgba(120,180,255,40);
  border-radius: 14px;
}
#cardLabel { font-size: 14px; font-weight: 700; }
#cardHint { color: #8ea9cf; font-size: 11px; }
#bannerText { font-size: 13px; font-weight: 700; }
#bannerSub { color: #8ea9cf; font-size: 11px; }

QComboBox {
  background: rgba(8,18,38,180); border: 1px solid rgba(120,180,255,40); border-radius: 9px;
  padding: 8px 12px; font-size: 14px; min-height: 22px;
}
QComboBox:focus { border: 1px solid #58aaff; }
QComboBox::drop-down { border: none; width: 30px; }
QComboBox::down-arrow { image: url(__ASSETS__/ui/chevron-down.svg); width: 13px; height: 13px; }
QComboBox QAbstractItemView {
  background: #0d1e38; border: 1px solid rgba(120,180,255,60); color: #eaf1fb;
  selection-background-color: #2f8ef0; selection-color: white; padding: 4px; outline: none;
}

#chip { background: rgba(16,35,63,160); border: 1px solid rgba(120,180,255,40); color: #8ea9cf; border-radius: 10px; padding: 2px 10px; font-size: 11px; }
#chipsLabel { color: #8ea9cf; font-size: 12px; }

#drop {
  background: rgba(11,26,51,120);
  border: 2px dashed rgba(88,170,255,90);
  border-radius: 17px;
}
#drop[over="true"] { background: rgba(47,142,240,26); border: 2px dashed #58aaff; }
#dropTitle { font-size: 17px; font-weight: 700; }
#dropHint { color: #8ea9cf; font-size: 12px; }

QPushButton {
  background: rgba(16,35,63,160); border: 1px solid rgba(120,180,255,40); border-radius: 9px;
  padding: 8px 16px; font-size: 13px;
}
QPushButton:hover { border: 1px solid #58aaff; }
QPushButton#primary, QPushButton#browse {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #58aaff, stop:0.6 #2f8ef0, stop:1 #2a4a9e);
  border: none; color: white; font-weight: 600;
}
QPushButton#primary:hover, QPushButton#browse:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7dbcff, stop:0.6 #58aaff, stop:1 #2f8ef0); }
QPushButton#primary:disabled { background: rgba(47,142,240,70); color: rgba(255,255,255,120); }
QPushButton#ghost { background: transparent; color: #8ea9cf; border: 1px solid transparent; }
QPushButton#ghost:hover { color: #eaf1fb; border: 1px solid rgba(120,180,255,40); }
QPushButton#toggle { color: #8ea9cf; }
QPushButton#toggle[on="true"] { color: #eaf1fb; border: 1px solid #58aaff; background: rgba(47,142,240,40); }

#convertBtn {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #58aaff, stop:0.55 #2f8ef0, stop:1 #2a4a9e);
  border: none; border-radius: 12px; color: white; font-size: 16px; font-weight: 700; padding: 13px 38px;
}
#convertBtn:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7dbcff, stop:0.55 #58aaff, stop:1 #2f8ef0); }
#convertBtn:disabled { background: rgba(47,142,240,70); color: rgba(255,255,255,120); }

#outPath {
  background: rgba(8,18,38,180); border: 1px solid rgba(120,180,255,40); border-radius: 9px;
  padding: 8px 12px; font-size: 12px;
}
#outLabel { color: #8ea9cf; font-size: 13px; }

QCheckBox { font-size: 13px; spacing: 7px; }
QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid rgba(120,180,255,60); background: rgba(8,18,38,180); }
QCheckBox::indicator:checked { background: #2f8ef0; border: 1px solid #2f8ef0; image: none; }
#infoDot { color: #8ea9cf; border: 1px solid #8ea9cf; border-radius: 8px; font-size: 10px; min-width: 16px; max-width: 16px; min-height: 16px; max-height: 16px; qproperty-alignment: AlignCenter; }

#bstatTitle { font-size: 14px; font-weight: 700; }
#bstatSub { color: #8ea9cf; font-size: 11px; }

#qName { font-size: 13px; }
#qBadge { background: rgba(47,142,240,40); color: #7dbcff; border: 1px solid rgba(120,180,255,40); border-radius: 9px; padding: 2px 9px; font-size: 10px; }
#coverBadge { color: #8ea9cf; border: 1px solid rgba(120,180,255,40); border-radius: 9px; padding: 2px 9px; font-size: 10px; }
#coverBadge[found="true"] { color: #3ec97e; }
#qStatus { color: #8ea9cf; font-size: 11px; }
#qStatus[state="done"] { color: #3ec97e; }
#qStatus[state="error"] { color: #f06a6a; }
#qCancel { background: transparent; border: none; color: #8ea9cf; font-size: 12px; }
#qCancel:hover { color: #f06a6a; background: rgba(240,106,106,30); border-radius: 7px; }

QProgressBar {
  background: rgba(8,18,38,200); border: 1px solid rgba(120,180,255,40); border-radius: 7px;
  min-height: 8px; max-height: 8px; text-align: center; font-size: 1px; color: transparent;
}
QProgressBar::chunk { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2f8ef0, stop:1 #58aaff); border-radius: 6px; }
QProgressBar[ok="true"]::chunk { background: #3ec97e; }
QProgressBar[err="true"]::chunk { background: #f06a6a; }

#setTitle { font-size: 13px; font-weight: 700; }
#setSub { color: #8ea9cf; font-size: 11px; }
#aboutTitle { font-size: 20px; font-weight: 700; }
#aboutEn { color: #8ea9cf; font-size: 12px; }
#aboutLegal { font-size: 13px; }
#aboutMuted { color: #8ea9cf; font-size: 11px; }
#queueEmpty { color: #8ea9cf; font-size: 13px; }

QScrollArea { background: transparent; border: none; }
QScrollBar:vertical { background: transparent; width: 8px; }
QScrollBar::handle:vertical { background: rgba(120,180,255,60); border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

QToolTip { background: #0d1e38; color: #eaf1fb; border: 1px solid rgba(120,180,255,60); padding: 6px 9px; font-size: 12px; }
"""
QSS = QSS.replace('__ASSETS__', _ASSETS)
