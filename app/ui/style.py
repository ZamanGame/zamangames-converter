# QSS theme: deep navy, glassy cards, blue glow accents, gradient buttons. Mirrors the app design.
import os

from ..resources import resource_path

_ASSETS = resource_path('assets').replace(chr(92), '/')

QSS = """
* { font-family: "Segoe UI", "Noto Kufi Arabic", Tahoma, sans-serif; color: #eaf1fb; }

#side {
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(12,25,50,242), stop:1 rgba(5,11,26,248));
  border-left: 1px solid rgba(130,190,255,34);
}
#brandName { font-size: 15px; font-weight: 700; }
#brandSub { color: #8ea9cf; font-size: 11px; }
#sideFoot { color: #8ea9cf; font-size: 10px; border-top: 1px solid rgba(120,180,255,40); padding-top: 10px; }

QPushButton#nav {
  background: transparent; border: 1px solid transparent; border-radius: 22px;
  color: #8ea9cf; font-size: 15px; padding: 12px 16px; text-align: left;
}
QPushButton#nav:hover { color: #eaf1fb; background: rgba(47,142,240,26); }
QPushButton#nav:checked {
  color: #ffffff;
  background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3a6fd8, stop:0.55 #4d9bf5, stop:1 #6cb1ff);
}
#navPill { background: #e8b64c; color: #20263a; font-size: 10px; font-weight: 700; border-radius: 8px; padding: 1px 7px; }

#pageTitle { font-size: 30px; font-weight: 800; }
#pageSub { color: #8ea9cf; font-size: 14px; }
#screenTitle { font-size: 18px; font-weight: 700; }

.card, #toolBanner, #bottomBar, #setRow, #verifyBox, .qItem, #queueEmpty {
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(21,44,82,155), stop:1 rgba(10,22,44,150));
  border: 1px solid rgba(130,190,255,36);
  border-radius: 16px;
}
#cardLabel { font-size: 15px; font-weight: 700; }
#cardHint { color: #8ea9cf; font-size: 12px; }
#bannerText { font-size: 14px; font-weight: 700; }
#bannerSub { color: #8ea9cf; font-size: 12px; }

QComboBox {
  background: rgba(6,14,30,190); border: 1px solid rgba(130,190,255,36); border-radius: 10px;
  padding: 10px 14px; font-size: 15px; min-height: 24px;
}
QComboBox:focus { border: 1px solid #58aaff; }
QComboBox::drop-down { border: none; width: 30px; }
QComboBox::down-arrow { image: url(__ASSETS__/ui/chevron-down.svg); width: 13px; height: 13px; }
QComboBox QAbstractItemView {
  background: #0d1e38; border: 1px solid rgba(120,180,255,60); color: #eaf1fb;
  selection-background-color: rgba(47,142,240,90); selection-color: white; padding: 6px; outline: none;
  border-radius: 10px;
}
QComboBox QAbstractItemView::item { min-height: 34px; padding: 4px 12px; border-radius: 7px; }
QComboBox QAbstractItemView::item:hover { background: rgba(47,142,240,40); }

#chip { background: rgba(14,30,58,150); border: 1px solid rgba(130,190,255,32); color: #93b2d8; border-radius: 12px; padding: 4px 13px; font-size: 12px; }
#chipsLabel { color: #8ea9cf; font-size: 13px; }

#drop {
  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(10,24,48,130), stop:1 rgba(6,14,30,160));
  border: 2px dashed rgba(88,170,255,75);
  border-radius: 18px;
}
#drop[over="true"] { background: rgba(47,142,240,34); border: 2px dashed #6cb1ff; }
#dropTitle { font-size: 19px; font-weight: 700; }
#dropHint { color: #8ea9cf; font-size: 13px; }

QPushButton {
  background: rgba(16,35,63,160); border: 1px solid rgba(120,180,255,40); border-radius: 10px;
  padding: 10px 18px; font-size: 14px;
}
QPushButton:hover { border: 1px solid rgba(88,170,255,160); }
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
  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #8fc6ff, stop:0.5 #4d9bf5, stop:1 #2a5fc9);
  border: none; border-radius: 13px; color: white; font-size: 17px; font-weight: 700; padding: 15px 44px;
}
#convertBtn:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #a5d2ff, stop:0.5 #6cb1ff, stop:1 #3a7ae0); }
#convertBtn:disabled { background: rgba(47,142,240,70); color: rgba(255,255,255,120); }

#outPath {
  background: rgba(6,14,30,190); border: 1px solid rgba(130,190,255,36); border-radius: 10px;
  padding: 10px 14px; font-size: 13px;
}
#outLabel { color: #8ea9cf; font-size: 14px; }

QCheckBox { font-size: 14px; spacing: 8px; }
QCheckBox::indicator { width: 18px; height: 18px; border-radius: 5px; border: 1px solid rgba(120,180,255,60); background: rgba(8,18,38,180); }
QCheckBox::indicator:checked { background: #2f8ef0; border: 1px solid #2f8ef0; image: url(__ASSETS__/ui/check.svg); }
#infoDot { color: #8ea9cf; border: 1px solid #8ea9cf; border-radius: 8px; font-size: 10px; min-width: 16px; max-width: 16px; min-height: 16px; max-height: 16px; qproperty-alignment: AlignCenter; }

#bstatTitle { font-size: 15px; font-weight: 700; }
#bstatSub { color: #8ea9cf; font-size: 12px; }

#qName { font-size: 14px; }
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

#setTitle { font-size: 14px; font-weight: 700; }
#setSub { color: #8ea9cf; font-size: 12px; }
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
