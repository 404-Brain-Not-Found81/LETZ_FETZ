"""Vektor-Symbole (eigene SVG-Pfade, eckige Linienenden) – beliebig skalierbar."""
from __future__ import annotations

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

_S = 'fill="none" stroke="{c}" stroke-width="2" stroke-linecap="square" stroke-linejoin="miter"'

ICONS: dict[str, str] = {
    "flag_de": '<path fill="#000" d="M0 4h24v5.33H0z"/><path fill="#D00" d="M0 9.33h24v5.34H0z"/><path fill="#FFCE00" d="M0 14.67h24V20H0z"/>',
    "flag_en": '<path fill="#fff" d="M0 4h24v16H0z"/><path fill="#CE1124" d="M10 4h4v16h-4zM0 10h24v4H0z"/>',
    # Hauptmenü
    "compress": f'<g {_S}><path d="M2 12h6M5 9l3 3-3 3M22 12h-6M19 9l-3 3 3 3"/>'
                '<path d="M12 3v18" stroke-dasharray="2 2"/></g>',
    "convert": f'<g {_S}><path d="M4 8h14M14 4l4 4-4 4M20 16H6M10 12l-4 4 4 4"/></g>',
    "both": f'<g {_S}><path d="M2 7h5M4 5l3 2-3 2M22 7h-5M20 5l-3 2 3 2"/>'
            '<path d="M5 15h13M15 12l3 3-3 3M19 21H6"/></g>'
            '<path d="M12 1.5l-2 4h3l-2 4" fill="none" stroke="{c}" stroke-width="1.6"/>',
    "calendar": f'<g {_S}><rect x="3" y="5" width="18" height="16"/><path d="M3 10h18M7 2v6M17 2v6M7 14h3v3H7z"/></g>',
    "clock": f'<g {_S}><circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 3"/></g>',
    "calculator": f'<g {_S}><rect x="4" y="2" width="16" height="20"/><rect x="7" y="5" width="10" height="4"/>'
                  '<path d="M8 13h3M9.5 11.5v3M14 13h3M8 18h3M14 17l3 2M17 17l-3 2"/></g>',
    "table": f'<g {_S}><rect x="2" y="3" width="20" height="18"/><path d="M2 9h20M2 15h20M9 9v12M16 9v12"/></g>',
    "mp4": f'<g {_S}><path d="M2 4h12v16H2zM6 8l5 4-5 4zM16 8v9l5-2V6l-5 2"/><circle cx="14" cy="18" r="2"/><circle cx="19" cy="16" r="2"/></g>',
    "bedj": f'<g {_S}><path d="M3 13v-2a9 9 0 0 1 18 0v2M3 13h4v8H3zM17 13h4v8h-4zM10 15l4 4M14 15l-4 4"/></g>',
    "bookmark": f'<g {_S}><path d="M5 3h14v18l-7-5-7 5zM9 7h6"/></g>',
    "shortprompts": f'<g {_S}><path d="m4 6 6 6-6 6M13 18h7"/></g>',
    "copy": f'<g {_S}><path d="M8 6h12v15H8zM5 17H3V3h13v3"/></g>',
    "add": f'<g {_S}><path d="M12 3v18M3 12h18"/></g>',
    # Aktionen
    "bolt": '<path d="M13.5 1.5L4 13.5h6.5L9 22.5l10-12.5h-6.5z" fill="{c}" stroke="{c}" '
            'stroke-width="1" stroke-linejoin="miter"/>',
    "folder": f'<g {_S}><path d="M2.5 5.5h7l2 2.5h10v12h-19z"/><path d="M2.5 10h19"/></g>',
    "folder_ok": f'<g {_S}><path d="M2.5 5.5h7l2 2.5h10v12h-19z"/><path d="M8 14l3 3 5-5.5"/></g>',
    "images": f'<g {_S}><path d="M2.5 4.5h19v15h-19z"/><path d="M2.5 16l5-5.5 4.5 4.5 3-3 6.5 6.5"/>'
              '<path d="M15.5 8h2v2h-2z"/></g>',
    "select": f'<g {_S}><path d="M3.5 3.5h17v17h-17z"/><path d="M8 12l3 3 5.5-6"/></g>',
    "archive": f'<g {_S}><path d="M2.5 3.5h19v5h-19zM4.5 8.5v12h15v-12M9.5 12.5h5"/></g>',
    "back": f'<g {_S}><path d="M10 5l-7 7 7 7M3.5 12H21"/></g>',
    "ok": f'<g {_S}><path d="M4 12.5l5 5L20 6.5"/></g>',
    "cancel": f'<g {_S}><path d="M5 5l14 14M19 5L5 19"/></g>',
    "up": f'<g {_S}><path d="M12 21V4M5 10.5L12 3.5l7 7"/></g>',
    "down": f'<g {_S}><path d="M12 3v17M5 13.5l7 7 7-7"/></g>',
    "search": f'<g {_S}><circle cx="10" cy="10" r="6"/><path d="M14.5 14.5L21 21"/></g>',
    "home": f'<g {_S}><path d="M2.5 11L12 3.5l9.5 7.5M5 9.5v11h5v-6h4v6h5v-11"/></g>',
    "desktop": f'<g {_S}><path d="M2.5 3.5h19v13h-19zM8 21h8M12 16.5V21"/></g>',
    "file": f'<g {_S}><path d="M5 2.5h9.5l4.5 4.5v14.5H5z"/><path d="M14.5 2.5V7H19"/>'
            '<path d="M8 13h8M8 17h5"/></g>',
    "gauge1": f'<g {_S}><path d="M4 14h4v7H4zM10 9h4v12h-4zM16 3h4v18h-4z"/></g>'
              '<path d="M4 14h4v7H4z" fill="{c}"/>',
    "gauge2": f'<g {_S}><path d="M4 14h4v7H4zM10 9h4v12h-4zM16 3h4v18h-4z"/></g>'
              '<path d="M4 14h4v7H4zM10 9h4v12h-4z" fill="{c}"/>',
    "gauge3": '<path d="M4 14h4v7H4zM10 9h4v12h-4zM16 3h4v18h-4z" fill="{c}" stroke="{c}" stroke-width="2"/>',
    # Fenstersteuerung
    "resolution": f'<g {_S}><path d="M2.5 3.5h19v13h-19zM8 21h8M12 16.5V21"/>'
                  '<path d="M6 10.5V7h3.5M18 9.5V13h-3.5"/></g>',
    "minimize": f'<g {_S}><path d="M5 18h14"/></g>',
    "fullscreen": f'<g {_S}><path d="M3.5 9V3.5H9M15 3.5h5.5V9M20.5 15v5.5H15M9 20.5H3.5V15"/></g>',
    "restore": f'<g {_S}><path d="M9 3.5V9H3.5M20.5 9H15V3.5M15 20.5V15h5.5M3.5 15H9v5.5"/></g>',
    "close": f'<g {_S}><path d="M5 5l14 14M19 5L5 19"/></g>',
    "warn": f'<g {_S}><path d="M12 2.5l10 18H2z"/><path d="M12 9v5M12 17v1"/></g>',
}


def _svg(name: str, color: QColor) -> bytes:
    body = ICONS[name].replace("{c}", color.name())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{body}</svg>').encode()


def pixmap(name: str, size: int, color: QColor, dpr: float = 1.0) -> QPixmap:
    px = QPixmap(round(size * dpr), round(size * dpr))
    px.fill(Qt.GlobalColor.transparent)
    renderer = QSvgRenderer(QByteArray(_svg(name, color)))
    p = QPainter(px)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(p, QRectF(0, 0, px.width(), px.height()))
    p.end()
    px.setDevicePixelRatio(dpr)
    return px


def paint_icon(p: QPainter, name: str, rect: QRectF, color: QColor) -> None:
    """Zeichnet ein Symbol direkt (gestochen scharf bei jeder Bildschirmskalierung)."""
    renderer = QSvgRenderer(QByteArray(_svg(name, color)))
    renderer.render(p, rect)


def app_icon() -> QIcon:
    icon = QIcon()
    for s in (16, 24, 32, 48, 64, 128, 256):
        px = QPixmap(s, s)
        px.fill(QColor("#0b0b0c"))
        p = QPainter(px)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QColor("#ff7a1a"))
        p.drawRect(0, 0, s - 1, s - 1)
        m = s * 0.14
        QSvgRenderer(QByteArray(_svg("bolt", QColor("#ff7a1a")))).render(p, QRectF(m, m, s - 2 * m, s - 2 * m))
        p.end()
        icon.addPixmap(px)
    return icon
