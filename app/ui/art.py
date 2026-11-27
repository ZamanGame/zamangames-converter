# Own artwork and icons, drawn for Zaman Games: a generic retro gamepad line drawing,
# pixel-Z motifs from the logo, gold wave accents. No third-party art.
from PySide6.QtCore import QByteArray, QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

ICON_PATHS = {
    'convert': '<path d="M4 7h13m0 0-3-3m3 3-3 3M20 17H7m0 0 3 3m-3-3 3-3"/>',
    'queue': '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 13 9 5 9-5"/>',
    'settings': '<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.14-1.4l2.1-1.63-2-3.46-2.48 1a7 7 0 0 0-2.42-1.4L13.66 2.5h-3.32l-.4 2.61a7 7 0 0 0-2.42 1.4l-2.48-1-2 3.46 2.1 1.63a7 7 0 0 0 0 2.8l-2.1 1.63 2 3.46 2.48-1a7 7 0 0 0 2.42 1.4l.4 2.61h3.32l.4-2.61a7 7 0 0 0 2.42-1.4l2.48 1 2-3.46-2.1-1.63c.09-.46.14-.93.14-1.4Z"/>',
    'tools': '<path d="M14.7 6.3a4.5 4.5 0 0 0-6 5.6L3 17.6V21h3.4l5.7-5.7a4.5 4.5 0 0 0 5.6-6l-2.8 2.8-2.1-.7-.7-2.1 2.6-3Z"/>',
    'about': '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8v.01"/>',
    'folder': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z"/>',
    'upload': '<path d="M12 16V4m0 0 4 4m-4-4L8 8"/><path d="M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
    'folder-plus': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z"/><path d="M12 10.5v6m-3-3h6"/>',
}


def _render(svg, w, h):
    pix = QPixmap(w, h)
    pix.fill(Qt.GlobalColor.transparent)
    r = QSvgRenderer(QByteArray(svg.encode('utf-8')))
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    r.render(p)
    p.end()
    return pix


def icon(name, color='#8ea9cf', size=20):
    body = ICON_PATHS[name]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{body}</svg>')
    pix = _render(svg, size * 2, size * 2)
    pix.setDevicePixelRatio(2)
    return QIcon(pix)


# Generic retro gamepad line art with a pixel-Z accent: our own drawing for empty states.
def _gamepad(stroke, px, waves=False):
    wave = ''
    if waves:
        wave = ('<g fill="none" stroke-linecap="round" opacity=".55">'
                '<path d="M10 136 C 45 130, 70 140, 105 135 S 165 129, 200 134" stroke="#a87f2f" stroke-width="1.6"/>'
                '<path d="M10 140 C 45 134.5, 70 144, 105 139.5 S 165 133.5, 200 138.5" stroke="#e5b04a" stroke-width="1.6"/></g>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 150" fill="none">'
        f'<g stroke="{stroke}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M60 44 h90 a26 26 0 0 1 26 26 c0 13 -4 27 -11 36 c-6 7 -17 7 -22 0 l-9 -16 h-58 l-9 16 c-5 7 -16 7 -22 0 c-7 -9 -11 -23 -11 -36 a26 26 0 0 1 26 -26 z"/>'
        '<path d="M62 72 v20 M52 82 h20"/>'
        '<circle cx="146" cy="74" r="6.5"/><circle cx="160" cy="88" r="6.5"/>'
        '<path d="M96 74 h12 M114 74 h12"/></g>'
        f'<g fill="{px}">'
        '<rect x="99" y="50" width="3.4" height="3.4" rx=".8"/><rect x="103.4" y="50" width="3.4" height="3.4" rx=".8"/><rect x="107.8" y="50" width="3.4" height="3.4" rx=".8"/>'
        '<rect x="107.8" y="54.4" width="3.4" height="3.4" rx=".8"/><rect x="103.4" y="58.8" width="3.4" height="3.4" rx=".8"/>'
        '<rect x="99" y="63.2" width="3.4" height="3.4" rx=".8"/><rect x="103.4" y="63.2" width="3.4" height="3.4" rx=".8"/><rect x="107.8" y="63.2" width="3.4" height="3.4" rx=".8"/>'
        '</g>' + wave + '</svg>')


def gamepad_pixmap(w, faint=False, waves=False):
    svg = _gamepad('#58aaff', '#58aaff', waves)
    h = round(w * 150 / 210)
    pix = _render(svg, w, h)
    if faint:
        out = QPixmap(pix.size())
        out.fill(Qt.GlobalColor.transparent)
        p = QPainter(out)
        p.setOpacity(0.13)
        p.drawPixmap(0, 0, pix)
        p.end()
        return out
    return pix


# Header decoration: soft curved light swooshes with pixel accents.
SWOOSH_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 150" fill="none">'
    '<defs><linearGradient id="sw" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#58aaff" stop-opacity="0"/><stop offset=".5" stop-color="#58aaff"/><stop offset="1" stop-color="#58aaff" stop-opacity="0"/></linearGradient></defs>'
    '<circle cx="380" cy="20" r="120" fill="#2f8ef0" opacity=".07"/>'
    '<circle cx="60" cy="-30" r="90" fill="#58aaff" opacity=".05"/>'
    '<path d="M-10 110 C 90 88, 150 108, 250 58 S 390 22, 470 44" stroke="url(#sw)" stroke-width="2" opacity=".35"/>'
    '<path d="M-10 128 C 90 106, 150 126, 250 76 S 390 40, 470 62" stroke="url(#sw)" stroke-width="1.5" opacity=".22"/>'
    '<path d="M-10 92 C 90 70, 150 90, 250 40 S 390 6, 470 26" stroke="url(#sw)" stroke-width="1.2" opacity=".15"/>'
    '<rect x="330" y="18" width="5" height="5" rx="1.2" fill="#58aaff" opacity=".35"/>'
    '<rect x="345" y="30" width="4" height="4" rx="1" fill="#58aaff" opacity=".25"/>'
    '<rect x="358" y="16" width="5" height="5" rx="1.2" fill="#f2b544" opacity=".5"/>'
    '</svg>')


def swoosh_pixmap(w):
    h = round(w * 150 / 460)
    pix = _render(SWOOSH_SVG, w * 2, h * 2)
    pix.setDevicePixelRatio(2)
    return pix


# Header badge: our pixel-Z gamepad line-art in a rounded gradient tile.
def header_tile_pixmap(size=64):
    inner = _gamepad('#ffffff', '#ffd97a').replace(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 150" fill="none">', '').replace('</svg>', '')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        f'<defs><linearGradient id="tg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#58aaff"/><stop offset=".55" stop-color="#2f8ef0"/>'
        f'<stop offset="1" stop-color="#2a4a9e"/></linearGradient></defs>'
        f'<rect x="1.5" y="1.5" width="61" height="61" rx="17" fill="url(#tg)"/>'
        f'<rect x="1.5" y="1.5" width="61" height="61" rx="17" fill="none" stroke="#7dbcff" stroke-opacity=".6"/>'
        f'<g transform="translate(10.5,17) scale(0.205)">{inner}</g></svg>')
    pix = _render(svg, size * 2, size * 2)
    pix.setDevicePixelRatio(2)
    return pix


# Sidebar footer art: our gamepad with gold waves and scattered pixel dots.
def sidebar_art_pixmap(w=210):
    base = gamepad_pixmap(w, waves=True)
    out = QPixmap(base.width(), base.height() + 14)
    out.fill(Qt.GlobalColor.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.drawPixmap(0, 0, base)
    dots = [(14, 18, 4, '#e5b04a', .8), (30, 8, 3, '#58aaff', .6), (176, 12, 3.4, '#e5b04a', .7),
            (196, 26, 3, '#58aaff', .55), (8, 40, 3, '#58aaff', .5), (186, 44, 4, '#e5b04a', .75),
            (22, 58, 2.6, '#e5b04a', .5), (200, 62, 2.6, '#58aaff', .45)]
    from PySide6.QtGui import QColor
    for x, y, r, c, a in dots:
        col = QColor(c)
        col.setAlphaF(a)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(col)
        p.drawRoundedRect(int(x * w / 210), int(y * w / 210), max(2, int(r * w / 210)), max(2, int(r * w / 210)), 1, 1)
    p.end()
    return out
