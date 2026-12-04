"""Design-System: Schwarz, Orange-Akzente, gebürstetes Metall – edel und rustikal."""
from __future__ import annotations

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QFont, QImage, QLinearGradient, QPainter, QPalette,
                           QPen, QRadialGradient)
from PySide6.QtWidgets import QApplication


class Col:
    BG0 = QColor("#09090a")
    BG1 = QColor("#111113")
    BG2 = QColor("#18181b")
    METAL_TOP = QColor("#3c3c42")
    METAL_MID = QColor("#26262a")
    METAL_BOT = QColor("#161619")
    EDGE = QColor("#45454c")
    EDGE_DARK = QColor("#050506")
    STEEL = QColor("#b9b6b0")
    TEXT = QColor("#ece7dd")
    TEXT_DIM = QColor("#8f8b84")
    TEXT_DARK = QColor("#140a03")
    ORANGE = QColor("#ff7a1a")
    ORANGE_HOT = QColor("#ffad5c")
    ORANGE_DEEP = QColor("#b84a08")
    RUST = QColor("#7a3210")
    ERROR = QColor("#ff4f38")


FONT_FAMILIES = ["Bahnschrift", "Barlow Condensed", "Oswald", "Roboto Condensed",
                 "Segoe UI", "DejaVu Sans Condensed", "Arial Narrow", "Sans Serif"]


def font(px: int, weight: QFont.Weight = QFont.Weight.DemiBold, spacing: float = 0.6) -> QFont:
    f = QFont()
    f.setFamilies(FONT_FAMILIES)
    f.setPixelSize(px)
    f.setWeight(weight)
    if spacing:
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, spacing)
    f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    return f


def mix(a: QColor, b: QColor, t: float) -> QColor:
    t = max(0.0, min(1.0, t))
    return QColor(round(a.red() + (b.red() - a.red()) * t),
                  round(a.green() + (b.green() - a.green()) * t),
                  round(a.blue() + (b.blue() - a.blue()) * t),
                  round(a.alpha() + (b.alpha() - a.alpha()) * t))


def alpha(c: QColor, a: int) -> QColor:
    out = QColor(c)
    out.setAlpha(max(0, min(255, a)))
    return out


# --- Textur gebürstetes Metall (einmal beim Start erzeugt, wie eine Bilddatei) --------

TEXTURE: QImage | None = None


def _make_brushed_texture(w: int = 640, h: int = 320, seed: int = 1981) -> QImage:
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    k = 48                                                     # horizontale Bürstenstriche
    c = np.cumsum(np.pad(noise, ((0, 0), (k, 0)), mode="wrap"), axis=1)
    streak = (c[:, k:] - c[:, :-k]) / np.sqrt(k)
    streak += rng.normal(0.0, 0.8, (h, 1)).astype(np.float32)  # Zeilen-Riefen
    grain = rng.normal(0.0, 0.35, (h, w)).astype(np.float32)   # feines Korn (rustikal)
    v = np.clip((streak * 0.9 + grain) / 3.0, -1.0, 1.0)
    a = (np.abs(v) * 26).astype(np.uint8)
    rgb = np.where(v[..., None] > 0, 255, 0).astype(np.uint8).repeat(3, axis=2)
    argb = np.dstack([rgb, a])                                  # RGBA
    img = QImage(argb.tobytes(), w, h, w * 4, QImage.Format.Format_RGBA8888)
    return img.copy()


def init_theme(app: QApplication) -> None:
    global TEXTURE
    TEXTURE = _make_brushed_texture()
    app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window, Col.BG1)
    pal.setColor(QPalette.ColorRole.WindowText, Col.TEXT)
    pal.setColor(QPalette.ColorRole.Base, QColor("#0d0d0f"))
    pal.setColor(QPalette.ColorRole.AlternateBase, QColor("#131316"))
    pal.setColor(QPalette.ColorRole.Text, Col.TEXT)
    pal.setColor(QPalette.ColorRole.Button, Col.METAL_MID)
    pal.setColor(QPalette.ColorRole.ButtonText, Col.TEXT)
    pal.setColor(QPalette.ColorRole.Highlight, Col.ORANGE)
    pal.setColor(QPalette.ColorRole.HighlightedText, Col.TEXT_DARK)
    pal.setColor(QPalette.ColorRole.ToolTipBase, Col.BG2)
    pal.setColor(QPalette.ColorRole.ToolTipText, Col.TEXT)
    pal.setColor(QPalette.ColorRole.PlaceholderText, Col.TEXT_DIM)
    pal.setColor(QPalette.ColorRole.Link, Col.ORANGE)
    app.setPalette(pal)
    app.setFont(font(13, QFont.Weight.Medium, 0.3))
    app.setStyleSheet(STYLESHEET)


STYLESHEET = """
QToolTip { background: #141416; color: #ece7dd; border: 1px solid #ff7a1a; padding: 5px 8px; }
QScrollBar:vertical { background: #0c0c0e; width: 13px; margin: 0; border-left: 1px solid #1f1f23; }
QScrollBar::handle:vertical { min-height: 36px; border: 1px solid #050506;
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #3a3a40, stop:0.45 #6a6a72, stop:1 #2e2e33); }
QScrollBar::handle:vertical:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
    stop:0 #b84a08, stop:0.45 #ff8c33, stop:1 #9a3e06); }
QScrollBar:horizontal { background: #0c0c0e; height: 13px; margin: 0; border-top: 1px solid #1f1f23; }
QScrollBar::handle:horizontal { min-width: 36px; border: 1px solid #050506;
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #3a3a40, stop:0.45 #6a6a72, stop:1 #2e2e33); }
QScrollBar::handle:horizontal:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
    stop:0 #b84a08, stop:0.45 #ff8c33, stop:1 #9a3e06); }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: none; }
QLineEdit { background: #0c0c0e; border: 1px solid #3a3a40; padding: 6px 9px; color: #ece7dd;
    selection-background-color: #ff7a1a; selection-color: #140a03; }
QLineEdit:focus { border: 1px solid #ff7a1a; }
QTreeView, QListView, QPlainTextEdit { background: #0c0c0e; alternate-background-color: #121215;
    border: 1px solid #2a2a2f; outline: 0; }
QTreeView::item { padding: 3px 2px; }
QTreeView::item:hover { background: rgba(255,122,26,0.10); }
QTreeView::item:selected { background: rgba(255,122,26,0.30); color: #ffffff; }
QHeaderView::section { color: #cfcac1; padding: 6px 8px; border: 0;
    border-right: 1px solid #0a0a0b; border-bottom: 2px solid #ff7a1a;
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #34343a, stop:1 #1b1b1e); }
QSplitter::handle { background: #18181b; }
QSplitter::handle:hover { background: #ff7a1a; }
QMenu { background: #141416; border: 1px solid #ff7a1a; padding: 4px; }
QMenu::item { padding: 6px 18px; }
QMenu::item:selected { background: #ff7a1a; color: #140a03; }
"""


# --- Zeichenhilfen -------------------------------------------------------------

def paint_metal(p: QPainter, r: QRectF, top: QColor = Col.METAL_TOP, mid: QColor = Col.METAL_MID,
                bot: QColor = Col.METAL_BOT, texture_alpha: float = 1.0) -> None:
    """Gebürstete Metallfläche mit Lichtkante oben und Schattenkante unten."""
    g = QLinearGradient(r.topLeft(), r.bottomLeft())
    g.setColorAt(0.0, top)
    g.setColorAt(0.48, mid)
    g.setColorAt(1.0, bot)
    p.fillRect(r, g)
    if TEXTURE is not None and texture_alpha > 0:
        p.save()
        p.setOpacity(texture_alpha)
        p.setClipRect(r)
        p.drawTiledPixmap(r, _texture_pixmap())
        p.restore()
    p.setPen(QPen(QColor(255, 255, 255, 34), 1))
    p.drawLine(QPointF(r.left() + 1, r.top() + 0.5), QPointF(r.right() - 1, r.top() + 0.5))
    p.setPen(QPen(QColor(0, 0, 0, 150), 1))
    p.drawLine(QPointF(r.left() + 1, r.bottom() - 0.5), QPointF(r.right() - 1, r.bottom() - 0.5))


_TEX_PIXMAP = None


def _texture_pixmap():
    """QPixmap der Textur (Grafikressource; wird einmalig aus TEXTURE erzeugt)."""
    global _TEX_PIXMAP
    if _TEX_PIXMAP is None:
        from PySide6.QtGui import QPixmap
        _TEX_PIXMAP = QPixmap.fromImage(TEXTURE)
    return _TEX_PIXMAP


def paint_rivet(p: QPainter, c: QPointF, radius: float = 3.0) -> None:
    """Niete: Schatten, gewölbter Stahlkopf, Glanzpunkt."""
    p.save()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0, 170))
    p.drawEllipse(c + QPointF(0.6, 0.9), radius, radius)
    g = QRadialGradient(c - QPointF(radius * 0.35, radius * 0.4), radius * 1.4)
    g.setColorAt(0.0, QColor("#e9e6e0"))
    g.setColorAt(0.45, QColor("#8a8780"))
    g.setColorAt(1.0, QColor("#2a2927"))
    p.setBrush(QBrush(g))
    p.drawEllipse(c, radius, radius)
    p.restore()


def paint_rivets(p: QPainter, r: QRectF, inset: float = 9.0, radius: float = 3.0) -> None:
    for pt in (QPointF(r.left() + inset, r.top() + inset), QPointF(r.right() - inset, r.top() + inset),
               QPointF(r.left() + inset, r.bottom() - inset), QPointF(r.right() - inset, r.bottom() - inset)):
        paint_rivet(p, pt, radius)


def paint_engraved_text(p: QPainter, r: QRectF, text: str, f: QFont, color: QColor,
                        flags=Qt.AlignmentFlag.AlignCenter, glow: QColor | None = None) -> None:
    """Gravierte Schrift: dunkle Kante oben, Lichtkante unten, optional Glut."""
    p.save()
    p.setFont(f)
    if glow is not None:
        for d, a in ((3, 24), (2, 40), (1, 60)):
            p.setPen(alpha(glow, a))
            for dx, dy in ((-d, 0), (d, 0), (0, -d), (0, d)):
                p.drawText(r.translated(dx, dy), flags, text)
    p.setPen(QColor(0, 0, 0, 200))
    p.drawText(r.translated(0, -1), flags, text)
    p.setPen(QColor(255, 255, 255, 40))
    p.drawText(r.translated(0, 1), flags, text)
    p.setPen(color)
    p.drawText(r, flags, text)
    p.restore()


def orange_gradient(r: QRectF) -> QLinearGradient:
    g = QLinearGradient(r.topLeft(), r.bottomLeft())
    g.setColorAt(0.0, QColor("#ffb267"))
    g.setColorAt(0.42, QColor("#ff7a1a"))
    g.setColorAt(1.0, QColor("#a94306"))
    return g
